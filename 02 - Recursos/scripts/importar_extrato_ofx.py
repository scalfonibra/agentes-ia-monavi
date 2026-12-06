#!/usr/bin/env python3
"""
Importador reutilizável de extratos OFX para o Gestão Certa (Monavi).

Reutiliza diretamente o `extrato_service.py` do ERP (mesmo parser OFX com
deduplicação SHA-256 por FITID, registro em `fin_extrato_importacoes`,
auto-classificação de contas próprias / maquininhas / regras aprendidas e
conciliação automática de Pix do Caixa) + complemento para descrições nativas
da maquininha Ton/Stone (`Recebimento vendas`, `Recebimento de vendas`,
`Pix | Maquininha`).

Uso (local ou na VPS):
  python3 importar_extrato_ofx.py \
      --ofx /caminho/extrato.ofx \
      --conta-id 6 \
      --db /var/lib/gestaocerta/db/monavi_novo.db \
      --backend /opt/gestaocerta/app/backend \
      --auto-classificar \
      --classificar-ton
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

_RE_TON_MAQUININHA = re.compile(
    r"(^recebimento\s+(de\s+)?vendas\b|\bpix\s*\|\s*maquininha\b)",
    re.IGNORECASE,
)


def _fmt_brl(centavos: int) -> str:
    sinal = "-" if centavos < 0 else ""
    v = abs(int(centavos)) / 100.0
    txt = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sinal}R$ {txt}"


def _resolver_conta(con: sqlite3.Connection, conta_id: int | None, conta_nome: str | None) -> dict:
    if conta_id is not None:
        row = con.execute(
            "SELECT id, nome, banco, saldo_inicial_centavos, eh_teste FROM fin_contas_bancarias WHERE id = ?",
            (int(conta_id),),
        ).fetchone()
        if not row:
            raise SystemExit(f"Erro: conta_id={conta_id} não encontrada em fin_contas_bancarias.")
        return dict(row)

    if conta_nome:
        row = con.execute(
            "SELECT id, nome, banco, saldo_inicial_centavos, eh_teste "
            "FROM fin_contas_bancarias WHERE lower(nome) LIKE lower(?) AND eh_teste = 0 ORDER BY id LIMIT 1",
            (f"%{conta_nome.strip()}%",),
        ).fetchone()
        if not row:
            raise SystemExit(f"Erro: nenhuma conta encontrada contendo '{conta_nome}'.")
        return dict(row)

    raise SystemExit("Erro: informe --conta-id ou --conta-nome.")


def _classificar_ton_maquininha(db_mod, extrato_service, conta_id: int, eh_teste: int) -> int:
    ts = db_mod.agora()
    atualizados = 0
    with db_mod.transacao() as con:
        rows = con.execute(
            """SELECT id, descricao
                 FROM fin_extrato_movimentos
                WHERE empresa_id = ?
                  AND conta_id = ?
                  AND eh_teste = ?
                  AND tipo = 'credito'
                  AND status_conciliacao = 'pendente'""",
            (extrato_service.EMPRESA_PADRAO, conta_id, eh_teste),
        ).fetchall()
        for r in rows:
            desc_norm = extrato_service._norm_texto(r["descricao"] or "")
            if _RE_TON_MAQUININHA.search(desc_norm):
                con.execute(
                    """UPDATE fin_extrato_movimentos
                          SET status_conciliacao = 'conciliado',
                              destino_tipo = 'maquininha',
                              observacao = 'Auto-classificado: repasse Ton / Maquininha',
                              atualizado_em = ?
                        WHERE id = ? AND status_conciliacao = 'pendente'""",
                    (ts, int(r["id"])),
                )
                atualizados += 1
    return atualizados


def main() -> int:
    ap = argparse.ArgumentParser(description="Importa extrato OFX no banco do Gestão Certa.")
    ap.add_argument("--ofx", required=True, help="Caminho do arquivo .ofx")
    ap.add_argument("--conta-id", type=int, default=None, help="ID da conta em fin_contas_bancarias")
    ap.add_argument("--conta-nome", default=None, help="Trecho do nome da conta (se --conta-id não for informado)")
    ap.add_argument("--db", required=True, help="Caminho do banco SQLite (monavi_novo.db)")
    ap.add_argument(
        "--backend",
        default=r"E:\Banco de Dados Monavi\app\backend",
        help="Pasta backend do Gestão Certa (default: local)",
    )
    ap.add_argument("--arquivo-nome", default=None, help="Nome amigável do arquivo salvo no histórico")
    ap.add_argument("--auto-classificar", action="store_true", help="Executa auto_classificar_pendentes após importar")
    ap.add_argument(
        "--classificar-ton",
        action="store_true",
        help="Classifica créditos nativos Ton ('Recebimento vendas', 'Pix | Maquininha') como maquininha",
    )
    ap.add_argument("--dry-run", action="store_true", help="Apenas analisa o OFX e mostra resumo sem gravar no banco")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Imprime saída estruturada em JSON")
    args = ap.parse_args()

    ofx_path = Path(args.ofx)
    if not ofx_path.is_file():
        raise SystemExit(f"Erro: arquivo OFX não encontrado: {ofx_path}")

    db_path = Path(args.db)
    if not db_path.is_file():
        raise SystemExit(f"Erro: banco SQLite não encontrado: {db_path}")

    backend_dir = Path(args.backend)
    if not backend_dir.is_dir():
        raise SystemExit(f"Erro: pasta backend não encontrada: {backend_dir}")

    # Configura variáveis de ambiente ANTES de importar db/extrato_service
    os.environ["DB_PATH"] = str(db_path)
    os.environ["GESTAOCERTA_DB_PATH"] = str(db_path)
    os.environ["MONAVI_DB_PATH"] = str(db_path)
    sys.path.insert(0, str(backend_dir))

    import db  # type: ignore
    import extrato_service  # type: ignore

    # Garante que db aponte exatamente para o arquivo solicitado
    if hasattr(db, "BANCO"):
        db.BANCO = str(db_path)
    if hasattr(db, "DB_PATH"):
        db.DB_PATH = str(db_path)

    raw_bytes = ofx_path.read_bytes()
    texto = extrato_service._decodificar_texto(raw_bytes)
    movimentos = extrato_service._parse_ofx(texto)

    con_ro = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con_ro.row_factory = sqlite3.Row
    try:
        conta = _resolver_conta(con_ro, args.conta_id, args.conta_nome)
    finally:
        con_ro.close()

    total_cred = sum(m["valor_centavos"] for m in movimentos if m["tipo"] == "credito")
    total_deb = sum(m["valor_centavos"] for m in movimentos if m["tipo"] == "debito")
    datas = sorted(m["data_movimento"] for m in movimentos)

    if args.dry_run:
        resumo = {
            "modo": "dry_run",
            "conta": conta,
            "arquivo": ofx_path.name,
            "qtd_movimentos": len(movimentos),
            "periodo_inicio": datas[0] if datas else "",
            "periodo_fim": datas[-1] if datas else "",
            "entradas_centavos": total_cred,
            "saidas_centavos": total_deb,
            "liquido_centavos": total_cred - total_deb,
        }
        print(json.dumps(resumo, ensure_ascii=False, indent=2))
        return 0

    nome_hist = args.arquivo_nome or ofx_path.name
    res_imp = extrato_service.importar_extrato(
        conta["id"],
        raw_bytes,
        arquivo_nome=nome_hist,
        formato="ofx",
        eh_teste=int(conta["eh_teste"] or 0),
    )

    res_auto = None
    if args.auto_classificar:
        res_auto = extrato_service.auto_classificar_pendentes(
            {"conta_id": conta["id"], "eh_teste": int(conta["eh_teste"] or 0)}
        )

    ton_qtd = 0
    if args.classificar_ton:
        ton_qtd = _classificar_ton_maquininha(db, extrato_service, int(conta["id"]), int(conta["eh_teste"] or 0))

    # Relatório final da conta + integridade
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    try:
        ic = con.execute("PRAGMA integrity_check").fetchone()[0]
        fk = len(con.execute("PRAGMA foreign_key_check").fetchall())
        dist = [
            dict(r)
            for r in con.execute(
                """SELECT status_conciliacao, COALESCE(destino_tipo, '') AS destino_tipo,
                          COUNT(*) AS qtd, SUM(valor_centavos) AS total_centavos
                     FROM fin_extrato_movimentos
                    WHERE conta_id = ?
                    GROUP BY status_conciliacao, destino_tipo
                    ORDER BY status_conciliacao, destino_tipo""",
                (conta["id"],),
            ).fetchall()
        ]
        sal = con.execute(
            """SELECT SUM(CASE WHEN tipo='credito' THEN valor_centavos ELSE 0 END) AS cred,
                      SUM(CASE WHEN tipo='debito' THEN valor_centavos ELSE 0 END) AS deb
                 FROM fin_extrato_movimentos WHERE conta_id = ?""",
            (conta["id"],),
        ).fetchone()
        pendentes = [
            dict(r)
            for r in con.execute(
                """SELECT data_movimento, tipo, valor_centavos, descricao
                     FROM fin_extrato_movimentos
                    WHERE conta_id = ? AND status_conciliacao = 'pendente'
                    ORDER BY data_movimento DESC, id DESC""",
                (conta["id"],),
            ).fetchall()
        ]
    finally:
        con.close()

    saldo_atual = int(conta["saldo_inicial_centavos"] or 0) + int(sal["cred"] or 0) - int(sal["deb"] or 0)

    saida = {
        "ok": True,
        "conta": {"id": conta["id"], "nome": conta["nome"], "banco": conta["banco"]},
        "importacao": res_imp["resumo"],
        "auto_classificacao": res_auto,
        "ton_maquininha_classificados": ton_qtd,
        "distribuicao_conta": dist,
        "saldo_atual_centavos": saldo_atual,
        "pendentes_qtd": len(pendentes),
        "pendentes": pendentes,
        "integridade": {"integrity_check": ic, "foreign_key_errors": fk},
    }

    if args.as_json:
        print(json.dumps(saida, ensure_ascii=False, indent=2))
    else:
        r = res_imp["resumo"]
        print(f"Conta: #{conta['id']} {conta['nome']} ({conta['banco']})")
        print(f"Período: {r['periodo_inicio']} a {r['periodo_fim']}")
        print(f"Linhas: total={r['linhas_total']} | novas={r['linhas_novas']} | duplicadas={r['linhas_duplicadas']}")
        print(f"Auto-classificação padrão: {res_auto}")
        print(f"Ton Maquininha classificados: {ton_qtd}")
        print(f"Saldo atual da conta: {_fmt_brl(saldo_atual)}")
        print(f"Integridade: {ic} | FK errors: {fk}")
        print("\nDistribuição na conta:")
        for d in dist:
            print(f"  - {d['status_conciliacao']:10s} | {d['destino_tipo'] or '-':15s} | {d['qtd']:3d}x | {_fmt_brl(d['total_centavos'])}")
        print(f"\nPendentes ({len(pendentes)}):")
        for p in pendentes:
            print(f"  - {p['data_movimento']} | {p['tipo']:7s} | {_fmt_brl(p['valor_centavos']):>11s} | {p['descricao']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
