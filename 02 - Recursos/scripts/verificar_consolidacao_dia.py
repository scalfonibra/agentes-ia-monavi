#!/usr/bin/env python3
"""
Gate fail-closed de verificação da consolidação diária (Pizzaria Monavi / Gestão Certa).

1. Consulta GET /api/v1/canais/faltantes com a chave de E:\\Agentes IA Monavi\\.env.gestaocerta.
2. Exibe o status exato de iFood, 99Food e Rede (dias_faltantes, dias_em_fechamento,
   ultima_importacao_em).
3. Com --auditar-vps --dias AAAA-MM-DD[,AAAA-MM-DD], lê o banco da VPS em modo
   estritamente somente leitura (mode=ro) para listar:
   - Resumo e pendências de apps (ifood / food99)
   - maquininha_vendas por operadora (conciliadas vs. vendas soltas)
   - Pedidos diretos com conferido != 1 cruzados com despacho_paradas + despacho_viagens
     e sugestões de casamento por valor + janela de entrega.
4. Retorna código 0 somente quando dias_faltantes não contém o dia alvo (padrão: D-1),
   e código 2 se algum portal ainda estiver faltando.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.request

ENV_PADRAO = Path(r"E:\Agentes IA Monavi\.env.gestaocerta")
SSH_KEY = Path(r"C:\Users\Home\.ssh\monavi_vps_ed25519")
VPS_HOST = "root@189.24.7.6"
DB_PATH = "/var/lib/gestaocerta/db/monavi_novo.db"
BACKEND_DIR = "/opt/gestaocerta/app/backend"
VENV_PY = "/opt/gestaocerta/venv/bin/python"


def _configurar_stdout_utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _carregar_env(env_path: Path) -> tuple[str, str]:
    url = "https://app.gestaocerta.io"
    token = ""
    if env_path.is_file():
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            linha = raw.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            k, _, v = linha.partition("=")
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k == "GESTAOCERTA_URL" and v:
                url = v.rstrip("/")
            elif k == "GESTAOCERTA_API_TOKEN":
                token = v
    return url, token


def consultar_faltantes(url: str, token: str) -> dict:
    req = urllib.request.Request(
        f"{url}/api/v1/canais/faltantes",
        method="GET",
        headers={"Accept": "application/json", "X-API-Key": token},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def auditar_vps_somente_leitura(dias: list[str]) -> int:
    dias_json = json.dumps(dias)
    script = f'''
import json, os, sys
from pathlib import Path

env_p = Path(os.environ.get("ENV_FILE", "/etc/gestaocerta/app.env"))
if env_p.is_file():
    for ln in env_p.read_text(encoding="utf-8", errors="replace").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or "=" not in ln:
            continue
        k, _, v = ln.partition("=")
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v
sys.path.insert(0, "{BACKEND_DIR}")
os.environ.setdefault("DB_PATH", "{DB_PATH}")
import db

dias = {dias_json}
_con_ctx = db.leitura()
con = _con_ctx.__enter__()
raw_cw, join_cw = db._sql_raw_cw_pedidos(con)

for dia in dias:
    print(f"\\n==================== AUDITORIA VPS (RO) — {{dia}} ====================")
    apps = con.execute("""
        SELECT p.sales_channel,
               COUNT(*) as total_cw,
               SUM(CASE WHEN cf.id IS NOT NULL THEN 1 ELSE 0 END) as com_linha_fin,
               SUM(CASE WHEN cf.valor_liquido_centavos IS NOT NULL THEN 1 ELSE 0 END) as com_liquido,
               ROUND(SUM(p.total_centavos)/100.0, 2) as bruto_rs
        FROM cw_pedidos p
        LEFT JOIN canal_pedidos_financeiro cf ON cf.cw_pedido_id = p.id
        WHERE p.dia_operacional = ? AND p.sales_channel IN ('ifood', 'food99')
        GROUP BY p.sales_channel
    """, (dia,)).fetchall()
    print("[APPS RESUMO]")
    for a in apps:
        print(" ", dict(a))

    pend_apps = con.execute("""
        SELECT p.display_id, p.sales_channel, p.cliente_nome,
               ROUND(p.total_centavos/100.0, 2) as bruto_rs,
               p.created_at, p.external_order_id,
               cf.id as cf_id, cf.valor_liquido_centavos
        FROM cw_pedidos p
        LEFT JOIN canal_pedidos_financeiro cf ON cf.cw_pedido_id = p.id
        WHERE p.dia_operacional = ? AND p.sales_channel IN ('ifood', 'food99')
          AND (cf.id IS NULL OR cf.valor_liquido_centavos IS NULL)
        ORDER BY p.sales_channel, CAST(p.display_id AS INTEGER)
    """, (dia,)).fetchall()
    if pend_apps:
        print(f"[APPS SEM LINHA/LIQUIDO ({{len(pend_apps)}})]")
        for pa in pend_apps:
            print(f"  #{{pa['display_id']}} | {{pa['sales_channel']}} | R$ {{pa['bruto_rs']:.2f}} | {{pa['cliente_nome']}} | ext={{pa['external_order_id']}} | cf={{pa['cf_id']}} | liq={{pa['valor_liquido_centavos']}}")

    print("[MAQUININHA_VENDAS]")
    maqs = con.execute("""
        SELECT operadora, conciliacao_status, COUNT(*) as qtd,
               ROUND(SUM(valor_bruto_centavos)/100.0, 2) as bruto_rs,
               ROUND(SUM(COALESCE(valor_liquido_centavos,0))/100.0, 2) as liq_rs
        FROM maquininha_vendas
        WHERE dia_operacional = ?
        GROUP BY operadora, conciliacao_status
    """, (dia,)).fetchall()
    for m in maqs:
        print(" ", dict(m))

    soltas = con.execute("""
        SELECT id, operadora, data_venda, hora_venda, modalidade, bandeira, nsu, autorizacao,
               ROUND(valor_bruto_centavos/100.0, 2) as bruto_rs, status_venda, conciliacao_status
        FROM maquininha_vendas
        WHERE dia_operacional = ? AND COALESCE(conciliacao_status, '') != 'conciliado'
        ORDER BY hora_venda, id
    """, (dia,)).fetchall()
    if soltas:
        print(f"[MAQUININHA VENDAS SOLTAS / NAO CONCILIADAS ({{len(soltas)}})]")
        for s in soltas:
            print(" ", dict(s))

    diretos_pend = con.execute(f"""
        SELECT p.id, p.cw_order_id, p.display_id, p.sales_channel, p.order_type,
               p.cliente_nome, ROUND(p.total_centavos/100.0, 2) as bruto_rs,
               p.created_at, {{raw_cw}} AS raw_json,
               c.conferido, c.modalidade_efetiva, c.maquininha_id, c.observacao,
               dp.chegou_em, dp.entregue_em, dp.forma_pagamento_cobrada,
               dv.saida_em, dv.concluida_em, e.nome as motoboy
        FROM cw_pedidos p{{join_cw}}
        LEFT JOIN caixa_pedido_conferencia c ON c.cw_pedido_id = p.id
        LEFT JOIN despacho_paradas dp ON (CAST(dp.cw_order_id AS TEXT) = CAST(p.cw_order_id AS TEXT) OR CAST(dp.cw_order_id AS TEXT) = CAST(p.id AS TEXT))
        LEFT JOIN despacho_viagens dv ON dv.id = dp.viagem_id
        LEFT JOIN entregadores e ON e.id = dv.entregador_id
        WHERE p.dia_operacional = ?
          AND p.sales_channel NOT IN ('ifood', 'food99')
          AND COALESCE(p.eh_lanche_equipe, 0) = 0
          AND COALESCE(c.conferido, 0) != 1
        ORDER BY CAST(p.display_id AS INTEGER), p.id
    """, (dia,)).fetchall()
    print(f"[DIRETOS PENDENTES ({{len(diretos_pend)}})]")
    for d in diretos_pend:
        raw = json.loads(d['raw_json'] or '{{}}')
        pgs = [(x.get('payment_method'), x.get('total')) for x in (raw.get('payments') or [])]
        sugestoes = [
            f"{{s['operadora']}} {{s['hora_venda']}} {{s['modalidade']}} {{s['bandeira']}} NSU={{s['nsu']}} R${{s['bruto_rs']}}"
            for s in soltas
            if abs(float(s['bruto_rs']) - float(d['bruto_rs'])) < 0.02
        ]
        print(f"  #{{d['display_id']}} | {{d['order_type']}} | R$ {{d['bruto_rs']:.2f}} | {{d['cliente_nome']}} | ped={{str(d['created_at'])[11:19]}} | saida={{str(d['saida_em'] or '')[11:19]}} | cheg={{str(d['chegou_em'] or '')[11:19]}} | ent={{str(d['entregue_em'] or d['concluida_em'] or '')[11:19]}} | mot={{d['motoboy']}} | cw={{pgs}} | dp={{d['forma_pagamento_cobrada']}} | obs={{d['observacao']}} | cand={{sugestoes}}")
_con_ctx.__exit__(None, None, None)
'''
    proc = subprocess.run(
        [
            "ssh",
            "-i",
            str(SSH_KEY),
            "-o",
            "StrictHostKeyChecking=no",
            VPS_HOST,
            f"{VENV_PY} -",
        ],
        input=script,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return proc.returncode


def main(argv: list[str] | None = None) -> int:
    _configurar_stdout_utf8()
    ontem = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    parser = argparse.ArgumentParser(description="Gate de verificação da consolidação diária.")
    parser.add_argument("--env", type=Path, default=ENV_PADRAO, help="Caminho do .env.gestaocerta.")
    parser.add_argument("--dia-alvo", type=str, default=ontem, help="Dia operacional alvo (AAAA-MM-DD, padrão D-1).")
    parser.add_argument("--auditar-vps", action="store_true", help="Audita banco da VPS em modo somente leitura.")
    parser.add_argument("--dias", type=str, default=None, help="Lista separada por vírgula para --auditar-vps.")
    args = parser.parse_args(argv)

    url, token = _carregar_env(args.env)
    if not token:
        print(f"ERRO: GESTAOCERTA_API_TOKEN ausente em {args.env}", file=sys.stderr)
        return 1

    try:
        dados = consultar_faltantes(url, token)
    except urllib.error.HTTPError as exc:
        print(f"ERRO HTTP {exc.code} ao consultar {url}/api/v1/canais/faltantes", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ERRO de conexão ao consultar {url}/api/v1/canais/faltantes: {exc}", file=sys.stderr)
        return 1

    canais = dados.get("canais") or {}
    print(f"=== GATE FALTANTES ({url}) | dia_operacional_atual={dados.get('dia_operacional_atual')} | dia_alvo={args.dia_alvo} ===")
    faltantes_alvo: list[str] = []
    for nome in ("ifood", "food99", "rede"):
        info = canais.get(nome) or {}
        df = info.get("dias_faltantes") or []
        defech = info.get("dias_em_fechamento") or []
        ult = info.get("ultima_importacao_em")
        if args.dia_alvo in df:
            faltantes_alvo.append(nome)
        print(f"  - {nome:6s}: dias_faltantes={df} | em_fechamento={defech} | ultima_importacao_em={ult}")

    if args.auditar_vps:
        dias_aud = [d.strip() for d in (args.dias or args.dia_alvo).split(",") if d.strip()]
        rc_vps = auditar_vps_somente_leitura(dias_aud)
        if rc_vps != 0:
            return rc_vps

    if faltantes_alvo:
        print(f"\n[FALHA GATE] Portal(is) ainda faltante(s) para {args.dia_alvo}: {', '.join(faltantes_alvo)}")
        return 2

    print(f"\n[OK GATE] Nenhum portal pendente em dias_faltantes para {args.dia_alvo}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
