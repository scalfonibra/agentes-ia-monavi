# -*- coding: utf-8 -*-
"""Reparo idempotente e auditável dos dados misturados entre Tales Dimitri (id=3) e Igor Rafael (id=70).

Uso:
  python reparar_dados_tales_igor.py --db <caminho_db>           # dry-run somente leitura
  python reparar_dados_tales_igor.py --db <caminho_db> --aplicar # aplica e verifica
"""
from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import sqlite3
import sys


def _resolver_backend_dir(explicit: str | None) -> Path:
    candidatos = []
    if explicit:
        candidatos.append(Path(explicit))
    candidatos.extend([
        Path(r"E:\Banco de Dados Monavi\app\backend"),
        Path("/opt/gestaocerta/app/backend"),
    ])
    for cand in candidatos:
        if (cand / "db.py").exists() and (cand / "entregadores_service.py").exists():
            return cand
    raise FileNotFoundError("Diretório backend do Gestão Certa não encontrado. Informe --backend-dir.")


def _coletar_retrato(con: sqlite3.Connection) -> dict:
    ents = [
        dict(r)
        for r in con.execute(
            """SELECT id, codigo, nome, apelidos_json, cw_cliente_id, telefone, ativo,
                      google_sub, email_google, status_aprovacao
               FROM entregadores WHERE id IN (3, 70) ORDER BY id"""
        ).fetchall()
    ]
    lanc58 = con.execute(
        """SELECT id, dia_operacional, entregador_id, entregador_nome, categoria,
                  valor_centavos, cw_order_id, origem, descricao
           FROM entregadores_lancamentos WHERE id=58"""
    ).fetchone()
    folha28 = [
        dict(r)
        for r in con.execute(
            """SELECT id, dia_operacional, entregador_id, entregador_nome, entregas_qtd,
                      diaria_centavos, taxas_centavos, gratificacao_centavos,
                      adiantamento_centavos, desconto_cw_centavos, desconto_dia_centavos,
                      total_centavos, status_pagamento, origem
               FROM entregadores_folha_dia
               WHERE empresa_id=1 AND dia_operacional='2026-11-28'
               ORDER BY entregador_nome"""
        ).fetchall()
    ]
    ranking_sem = [
        dict(r)
        for r in con.execute(
            """SELECT posicao, entregador_id, entregador_nome, entregas, dias_qtd,
                      pontos, elegivel, eh_vencedor
               FROM entregas_ranking
               WHERE tipo_periodo='semana' AND referencia='2026-11-23'
               ORDER BY posicao ASC, pontos DESC"""
        ).fetchall()
    ]
    seq_row = con.execute(
        "SELECT valor FROM despacho_config WHERE empresa_id=1 AND chave='entregador_codigo_seq'"
    ).fetchone()
    idx_cod = con.execute(
        "SELECT name FROM sqlite_master WHERE type='index' AND name='idx_entregadores_emp_codigo'"
    ).fetchone()
    tales_sem = con.execute(
        """SELECT COALESCE(SUM(entregas_qtd), 0) AS entregas,
                  COALESCE(SUM(total_centavos), 0) AS total_centavos
           FROM entregadores_folha_dia
           WHERE empresa_id=1 AND dia_operacional >= '2026-11-23' AND dia_operacional <= '2026-11-29'
             AND entregador_id=3"""
    ).fetchone()
    return {
        "entregadores": ents,
        "lancamento_58": dict(lanc58) if lanc58 else None,
        "folha_2026_11_28": folha28,
        "tales_consolidado_semana": dict(tales_sem) if tales_sem else None,
        "ranking_semana_2026_11_23": ranking_sem,
        "entregador_codigo_seq": seq_row["valor"] if seq_row else None,
        "idx_entregadores_emp_codigo": bool(idx_cod),
    }


def _validar_pre_condicoes(con: sqlite3.Connection) -> None:
    e3 = con.execute("SELECT id, nome, cw_cliente_id FROM entregadores WHERE id=3").fetchone()
    if not e3 or e3["nome"] != "Tales Dimitri" or str(e3["cw_cliente_id"] or "") != "43204080":
        raise RuntimeError(f"Pré-condição falhou para entregador id=3: {dict(e3) if e3 else None}")

    e70 = con.execute("SELECT id, nome, codigo FROM entregadores WHERE id=70").fetchone()
    if not e70 or e70["nome"] != "Igor Rafael" or str(e70["codigo"] or "") != "E21":
        raise RuntimeError(f"Pré-condição falhou para entregador id=70: {dict(e70) if e70 else None}")

    ped = con.execute(
        "SELECT cw_order_id, display_id, dia_operacional, cliente_nome FROM cw_pedidos WHERE cw_order_id='313007600'"
    ).fetchone()
    if (
        not ped
        or str(ped["display_id"] or "") != "55"
        or str(ped["dia_operacional"] or "") != "2026-11-28"
        or str(ped["cliente_nome"] or "") != "Thales Dimitri"
    ):
        raise RuntimeError(f"Pré-condição falhou para cw_pedidos 313007600: {dict(ped) if ped else None}")

    l58 = con.execute(
        "SELECT id, cw_order_id, valor_centavos, entregador_id FROM entregadores_lancamentos WHERE id=58"
    ).fetchone()
    if not l58 or str(l58["cw_order_id"] or "") != "313007600" or int(l58["valor_centavos"] or 0) != -7600:
        raise RuntimeError(f"Pré-condição falhou para entregadores_lancamentos id=58: {dict(l58) if l58 else None}")


def executar_reparo(db_alvo: Path, aplicar: bool, backend_dir: Path) -> dict:
    ro_con = sqlite3.connect(f"file:{db_alvo}?mode=ro", uri=True)
    ro_con.row_factory = sqlite3.Row
    try:
        _validar_pre_condicoes(ro_con)
        antes = _coletar_retrato(ro_con)
    finally:
        ro_con.close()

    if not aplicar:
        return {"modo": "dry-run", "db": str(db_alvo), "antes": antes}

    os.environ["DB_PATH"] = str(db_alvo)
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))

    import db  # noqa: E402
    import entregadores_service  # noqa: E402

    with db.usar_empresa(1, str(db_alvo)):
        db.migrar()
        with db.transacao() as con:
            cfg = entregadores_service._cfg(con)
            l58 = con.execute(
                "SELECT entregador_id, entregador_nome FROM entregadores_lancamentos WHERE id=58"
            ).fetchone()
            moveu_lancamento = False
            if l58 and (int(l58["entregador_id"] or 0) != 3 or l58["entregador_nome"] != "Tales Dimitri"):
                con.execute(
                    """UPDATE entregadores_lancamentos
                       SET entregador_id=3, entregador_nome='Tales Dimitri'
                       WHERE id=58 AND cw_order_id='313007600'"""
                )
                moveu_lancamento = True
            fundidos = entregadores_service._reparar_cadastro(con)
            folha_res = entregadores_service._recalcular_folha_dia_con(con, "2026-11-28", forcar=False)
            rank_res = entregadores_service._gravar_ranking_semana(con, cfg, date(2026, 11, 23), forcar=True)
            integridade = con.execute("PRAGMA integrity_check").fetchone()[0]
        with db.leitura() as con_r:
            depois = _coletar_retrato(con_r)

    return {
        "modo": "aplicado",
        "db": str(db_alvo),
        "moveu_lancamento_58": moveu_lancamento,
        "fundidos": fundidos,
        "folha_recalculo": folha_res,
        "ranking_semana_recalculo": rank_res,
        "integrity_check": integridade,
        "antes": antes,
        "depois": depois,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Repara mistura Tales x Igor e inicializa trava E##.")
    parser.add_argument("--db", required=True, help="Caminho absoluto do arquivo SQLite alvo.")
    parser.add_argument("--aplicar", action="store_true", help="Aplica as correções (sem esta flag, apenas dry-run).")
    parser.add_argument("--backend-dir", default=None, help="Pasta backend/ do Gestão Certa.")
    args = parser.parse_args()

    db_alvo = Path(args.db).resolve()
    if not db_alvo.exists():
        raise FileNotFoundError(f"Banco não encontrado: {db_alvo}")
    backend_dir = _resolver_backend_dir(args.backend_dir)

    res = executar_reparo(db_alvo, aplicar=bool(args.aplicar), backend_dir=backend_dir)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
