#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditor determinístico de vínculos de caixa, maquininhas e extratos bancários (Gestão Certa / Monavi).

Executa no banco da VPS em modo ESTRITAMENTE SOMENTE LEITURA (`?mode=ro`) por padrão e separa
os achados em três blocos objetivos:
  1. [AUTO_SEGUROS_1A1]              : Pares 1:1 inequívocos (auto-conferência de fiado, maquininha<->pedido,
                                       espelho Rede Pix<->PIX QRS, Pix Itaú/Stone<->pedido ou complemento,
                                       PIX QRS Rede<->extrato, duplicidade Pluggy/OFX, transferência Ton->Itaú).
  2. [SUGESTOES_COMPOSTAS_OU_DIF]    : Cruzamentos compostos (1 venda = soma de 2 pedidos do mesmo cliente,
                                       2 vendas seguidas <=3min = 1 pedido, 2 Pix = 1 pedido, diferença <=R$5).
  3. [EXIGE_DECISAO_HUMANA]          : Cartão sem registro em nenhuma operadora, vendas pagas soltas sem par,
                                       pares ambíguos e extratos bancários sem regra clara (+ informativo de gaveta).

Somente com `--aplicar-seguros --confirmar` o script cria backup prévio na VPS e aplica os
vínculos determinísticos aprovados em `[AUTO_SEGUROS_1A1]`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import subprocess
import sys

VPS_HOST = "root@189.24.7.6"
DB_PATH = "/var/lib/gestaocerta/db/monavi_novo.db"
BACKUP_DIR = "/var/backups/gestaocerta"
BACKEND_DIR = "/opt/gestaocerta/app/backend"
VENV_PY = "/opt/gestaocerta/venv/bin/python"


def _configurar_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _ssh_key() -> Path:
    for nome in ("monavi_vps_ed25519", "gestaocerta_vps_ed25519"):
        cand = Path.home() / ".ssh" / nome
        if cand.is_file():
            return cand
    raise FileNotFoundError("Nenhuma chave SSH da VPS encontrada em ~/.ssh/ (monavi_vps_ed25519 ou gestaocerta_vps_ed25519).")


_ENV_LOADER_REMOTE = '''
import os as _os
from pathlib import Path as _Path
_env_p = _Path(_os.environ.get("ENV_FILE", "/etc/gestaocerta/app.env"))
if _env_p.is_file():
    for _ln in _env_p.read_text(encoding="utf-8", errors="replace").splitlines():
        _ln = _ln.strip()
        if not _ln or _ln.startswith("#") or "=" not in _ln:
            continue
        _k, _, _v = _ln.partition("=")
        _k, _v = _k.strip(), _v.strip().strip('"').strip("'")
        if _k and _k not in _os.environ:
            _os.environ[_k] = _v
'''


def _rodar_auditoria_ro_vps(dias: list[str]) -> dict:
    dias_json = json.dumps(dias)
    remote_script = f'''
{_ENV_LOADER_REMOTE}
import json, os, re, sys, unicodedata
from datetime import datetime, timedelta

sys.path.insert(0, "{BACKEND_DIR}")
os.environ.setdefault("DB_PATH", "{DB_PATH}")
import db
import caixa_service

dias = sorted({dias_json})
dias_set = set(dias)
_con_ctx = db.leitura()
con = _con_ctx.__enter__()

def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def _tokens_nome(s):
    stop = {{"de", "da", "do", "das", "dos", "e", "ou", "pix", "recebido", "qrs", "transf", "transferencia", "cpf", "cnpj", "para", "ltda", "me", "sa", "cliente", "nao", "identificado"}}
    return [t for t in _norm(s).split() if len(t) >= 3 and t not in stop and not t.isdigit()]

# 1. Status Pluggy e Contas
pluggy = [dict(r) for r in con.execute("""
    SELECT p.conta_bancaria_id, cb.nome AS conta_nome, p.nome AS pluggy_nome,
           p.ultimo_sync_em, p.saldo_centavos
    FROM fin_pluggy_contas p
    LEFT JOIN fin_contas_bancarias cb ON cb.id = p.conta_bancaria_id
    ORDER BY p.conta_bancaria_id, p.id
""").fetchall()]

contas_ult = [dict(r) for r in con.execute("""
    SELECT cb.id, cb.nome, cb.banco,
           MAX(m.data_movimento) AS ultima_data_mov,
           SUM(CASE WHEN m.status_conciliacao = 'pendente' THEN 1 ELSE 0 END) AS pendentes_qtd
    FROM fin_contas_bancarias cb
    LEFT JOIN fin_extrato_movimentos m ON m.conta_id = cb.id AND COALESCE(m.eh_teste,0) = 0
    WHERE COALESCE(cb.eh_teste,0) = 0 AND COALESCE(cb.ativo,1) = 1
    GROUP BY cb.id
    ORDER BY cb.id
""").fetchall()]

dt_min = min(dias)
dt_max = max(dias)
dt_ext_ini = (datetime.strptime(dt_min, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
dt_ext_fim = (datetime.strptime(dt_max, "%Y-%m-%d") + timedelta(days=2)).strftime("%Y-%m-%d")
dt_fatias_ini = (datetime.strptime(dt_min, "%Y-%m-%d") - timedelta(days=3)).strftime("%Y-%m-%d")

# 2. Metadados de entrega/despacho e overrides para janela D-3 .. D_max
dias_expandidos = [
    r["dia_operacional"]
    for r in con.execute(
        "SELECT DISTINCT dia_operacional FROM cw_pedidos WHERE dia_operacional >= ? AND dia_operacional <= ? ORDER BY dia_operacional",
        (dt_fatias_ini, dt_max),
    ).fetchall()
]
for d in dias:
    if d not in dias_expandidos:
        dias_expandidos.append(d)
dias_expandidos = sorted(set(dias_expandidos))

meta_ped = {{}}
for r in con.execute("""
    SELECT p.id, p.cw_order_id, p.display_id, p.dia_operacional, p.order_type, p.cliente_nome, p.created_at,
           dp.chegou_em, dp.entregue_em, dp.forma_pagamento_cobrada AS dp_forma,
           aj.forma_pagamento_cobrada AS aj_forma,
           dv.saida_em, dv.concluida_em, e.nome AS motoboy
    FROM cw_pedidos p
    LEFT JOIN despacho_paradas dp
      ON (CAST(dp.cw_order_id AS TEXT) = CAST(p.cw_order_id AS TEXT) OR CAST(dp.cw_order_id AS TEXT) = CAST(p.id AS TEXT))
    LEFT JOIN despacho_pedido_ajustes aj
      ON aj.tipo_pedido = 'cw' AND aj.pedido_id = p.id
    LEFT JOIN despacho_viagens dv ON dv.id = dp.viagem_id
    LEFT JOIN entregadores e ON e.id = dv.entregador_id
    WHERE p.dia_operacional >= ? AND p.dia_operacional <= ?
      AND LOWER(COALESCE(p.sales_channel, '')) NOT IN ('ifood', 'food99', '99food', '99')
      AND COALESCE(p.eh_lanche_equipe, 0) = 0
      AND LOWER(COALESCE(p.status, '')) NOT IN ('canceled', 'cancelled', 'cancelado')
""", (dt_fatias_ini, dt_max)).fetchall():
    pid = int(r["id"])
    if pid not in meta_ped:
        meta_ped[pid] = dict(r)
    else:
        for k in ("chegou_em", "entregue_em", "dp_forma", "aj_forma", "saida_em", "concluida_em", "motoboy"):
            if not meta_ped[pid].get(k) and r[k]:
                meta_ped[pid][k] = r[k]

todas_fatias = []
fatias_alvo = []
for d in dias_expandidos:
    fats, _ = caixa_service._montar_fatias_dia(con, d)
    for f in fats:
        pid = int(f["cw_pedido_id"])
        mp = meta_ped.get(pid) or {{}}
        f["dia_operacional"] = d
        f["chegou_em"] = mp.get("chegou_em")
        f["entregue_em"] = mp.get("entregue_em")
        f["saida_em"] = mp.get("saida_em")
        f["concluida_em"] = mp.get("concluida_em")
        f["motoboy"] = mp.get("motoboy")
        f["forma_cobrada_app"] = mp.get("dp_forma") or mp.get("aj_forma")
        f["toks"] = _tokens_nome(f.get("cliente_nome"))
        todas_fatias.append(f)
        if d in dias_set:
            fatias_alvo.append(f)

# 3. Maquininha_vendas dos dias alvo (ESTRITAMENTE aprovadas/pagas, nunca negadas/expiradas/desfeitas)
placeholders_dias = ",".join("?" * len(dias))
todas_maq_alvo = [dict(r) for r in con.execute(f"""
    SELECT id, operadora, data_venda, hora_venda, dia_operacional, modalidade, bandeira,
           valor_bruto_centavos, valor_taxas_centavos, valor_liquido_centavos,
           nsu, autorizacao, status_venda, aprovada, conciliacao_status, cw_pedido_id, pagamento_idx
    FROM maquininha_vendas
    WHERE dia_operacional IN ({{placeholders_dias}})
      AND COALESCE(cancelada, 0) = 0
      AND COALESCE(aprovada, 1) = 1
      AND LOWER(COALESCE(status_venda, '')) NOT IN ('negada', 'desfeita', 'expirado', 'cancelada', 'estornada')
    ORDER BY dia_operacional, hora_venda, id
""", dias).fetchall()]
soltas = [m for m in todas_maq_alvo if (m.get("conciliacao_status") or "") != "conciliado"]

def _parse_hhmm(ts):
    if not ts or len(ts) < 16:
        return None
    try:
        return datetime.strptime(ts[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None

def _hora_venda_em_janela(mv, fat):
    if not mv.get("hora_venda") or not (fat.get("chegou_em") or fat.get("entregue_em") or fat.get("saida_em")):
        return None
    try:
        hv = datetime.strptime(f"{{mv['data_venda']}} {{mv['hora_venda'][:8]}}", "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None
    ini = _parse_hhmm(fat.get("chegou_em")) or _parse_hhmm(fat.get("saida_em"))
    fim = _parse_hhmm(fat.get("entregue_em")) or _parse_hhmm(fat.get("concluida_em")) or ini
    if not ini or not fim:
        return None
    return (ini - timedelta(minutes=5)) <= hv <= (fim + timedelta(minutes=15))

auto_seguros = []
usadas_fatias = set()  # (cw_pedido_id, pagamento_idx)
usados_maq_ids = set()
usados_ext_ids = set()

# BLOCO A0: Auto-conferir fiados (debt_book ja vai direto para a folha/fechamento semanal)
for f in fatias_alvo:
    if f["modalidade_efetiva"] == "fiado" and not f["conferido"]:
        chave = (int(f["cw_pedido_id"]), int(f["pagamento_idx"]))
        auto_seguros.append({{
            "tipo": "auto_conferir_fiado",
            "acao_api": "caixa_gravar_fatia",
            "payload": {{
                "dia_operacional": f["dia_operacional"],
                "cw_order_id": f["cw_order_id"],
                "cw_pedido_id": f["cw_pedido_id"],
                "pagamento_idx": f["pagamento_idx"],
                "modalidade_efetiva": "fiado",
            }},
            "dia": f["dia_operacional"],
            "valor_centavos": int(f["valor_base_centavos"] or 0),
            "detalhe": f"Pedido #{{f['display_id']}} (idx={{f['pagamento_idx']}}, {{f['cliente_nome']}}) — Fiado (debt_book) marcado como conferido",
        }})
        usadas_fatias.add(chave)

# BLOCO A1: Maquininha solta 1:1 com fatia aberta (mesmo dia_operacional + mesmo valor exato)
fatias_abertas_alvo = [
    f for f in fatias_alvo
    if not f["conferido"] and f["modalidade_efetiva"] != "fiado"
    and (int(f["cw_pedido_id"]), int(f["pagamento_idx"])) not in usadas_fatias
]
cand_por_maq = {{}}
cand_por_fat = {{}}
for mv in soltas:
    matches = [
        f for f in fatias_abertas_alvo
        if f["dia_operacional"] == mv["dia_operacional"]
        and int(f["valor_base_centavos"] or 0) == int(mv["valor_bruto_centavos"] or 0)
    ]
    cand_por_maq[mv["id"]] = matches
    for f in matches:
        cand_por_fat.setdefault((int(f["cw_pedido_id"]), int(f["pagamento_idx"])), []).append(mv)

for mv in soltas:
    ms = cand_por_maq.get(mv["id"], [])
    if len(ms) == 1:
        fat = ms[0]
        chave = (int(fat["cw_pedido_id"]), int(fat["pagamento_idx"]))
        ps = cand_por_fat.get(chave, [])
        if len(ps) == 1:
            mod_ef = fat["modalidade_efetiva"]
            app_cob = (fat.get("forma_cobrada_app") or "").lower()
            na_janela = _hora_venda_em_janela(mv, fat)
            app_trocou_cartao = app_cob in ("credito", "debito", "pix", "voucher", "cartao_credito", "cartao_debito")
            if mod_ef != "dinheiro" or na_janela is True or app_trocou_cartao:
                auto_seguros.append({{
                    "tipo": "maquininha_vs_pedido_1a1",
                    "acao_api": "POST /api/v1/maquininhas/vincular",
                    "payload": {{"maquininha_venda_id": mv["id"], "cw_pedido_id": fat["cw_pedido_id"], "pagamento_idx": fat["pagamento_idx"]}},
                    "dia": mv["dia_operacional"],
                    "valor_centavos": int(mv["valor_bruto_centavos"] or 0),
                    "detalhe": f"MAQ#{{mv['id']}} ({{mv['operadora']}} {{mv['modalidade']}} {{mv['bandeira']}} {{mv['hora_venda']}} NSU={{mv['nsu']}}) <-> Pedido #{{fat['display_id']}} idx={{fat['pagamento_idx']}} ({{fat['cliente_nome']}}, {{mod_ef}})",
                }})
                usados_maq_ids.add(mv["id"])
                usadas_fatias.add(chave)

# BLOCO A2: Espelho Rede Pix solta <-> PIX QRS no Itau #10 ja vinculado a um pedido
for mv in soltas:
    if mv["id"] in usados_maq_ids:
        continue
    if (mv.get("operadora") or "").lower() == "rede" and (mv.get("modalidade") or "").lower() == "pix":
        dv = mv["data_venda"]
        dt_fim_qrs = (datetime.strptime(dv, "%Y-%m-%d") + timedelta(days=2)).strftime("%Y-%m-%d")
        ddmm = f"{{dv[8:10]}}/{{dv[5:7]}}"
        qrs_rows = con.execute("""
            SELECT id, data_movimento, valor_centavos, descricao, status_conciliacao, observacao
            FROM fin_extrato_movimentos
            WHERE conta_id = 10 AND tipo = 'credito' AND COALESCE(eh_teste,0) = 0
              AND valor_centavos = ?
              AND data_movimento BETWEEN ? AND ?
              AND UPPER(descricao) LIKE '%PIX QRS%'
        """, (int(mv["valor_bruto_centavos"] or 0), mv["dia_operacional"], dt_fim_qrs)).fetchall()
        qrs_match = [q for q in qrs_rows if ddmm in (q["descricao"] or "") or len(qrs_rows) == 1]
        if len(qrs_match) == 1:
            q = qrs_match[0]
            obs_q = str(q["observacao"] or "")
            m_ped = re.search(r"Pedido #(\\d+)", obs_q)
            ped_cand = None
            if m_ped:
                disp = m_ped.group(1)
                ped_cand = [
                    f for f in todas_fatias
                    if f["dia_operacional"] == mv["dia_operacional"]
                    and str(f["display_id"]) == disp
                    and int(f["valor_base_centavos"] or 0) == int(mv["valor_bruto_centavos"] or 0)
                ]
            if not ped_cand:
                ped_cand = [
                    f for f in todas_fatias
                    if f["dia_operacional"] == mv["dia_operacional"]
                    and f"ext:{{q['id']}}" in str(f.get("observacao") or "")
                    and int(f["valor_base_centavos"] or 0) == int(mv["valor_bruto_centavos"] or 0)
                ]
            if len(ped_cand) == 1:
                fat = ped_cand[0]
                auto_seguros.append({{
                    "tipo": "maquininha_espelho_pix_qrs",
                    "acao_api": "maquininha_vincular_espelho_pix",
                    "payload": {{"maquininha_venda_id": mv["id"], "cw_pedido_id": fat["cw_pedido_id"], "pagamento_idx": fat["pagamento_idx"], "ext_id": q["id"]}},
                    "dia": mv["dia_operacional"],
                    "valor_centavos": int(mv["valor_bruto_centavos"] or 0),
                    "detalhe": f"MAQ#{{mv['id']}} (Rede Pix {{mv['hora_venda']}}) <-> espelho EXT#{{q['id']}} no Pedido #{{fat['display_id']}} ({{fat['cliente_nome']}})",
                }})
                usados_maq_ids.add(mv["id"])

# 4. Extratos bancarios no periodo [dt_ext_ini .. dt_ext_fim]
movs_pend = [dict(r) for r in con.execute("""
    SELECT id, conta_id, data_movimento, tipo, valor_centavos, descricao, documento, status_conciliacao, destino_tipo
    FROM fin_extrato_movimentos
    WHERE COALESCE(eh_teste,0) = 0
      AND data_movimento >= ? AND data_movimento <= ?
      AND status_conciliacao = 'pendente'
    ORDER BY data_movimento, id
""", (dt_ext_ini, dt_ext_fim)).fetchall()]

movs_todos_rec = [dict(r) for r in con.execute("""
    SELECT id, conta_id, data_movimento, tipo, valor_centavos, descricao, documento, status_conciliacao, destino_tipo
    FROM fin_extrato_movimentos
    WHERE COALESCE(eh_teste,0) = 0
      AND data_movimento >= ? AND data_movimento <= ?
    ORDER BY data_movimento, id
""", (dt_ext_ini, dt_ext_fim)).fetchall()]

# BLOCO B: Duplicidades Pluggy/OFX (mesma conta, data, tipo, valor + descricao normalizada identica com irmao conciliado)
conciliados_chave = {{}}
for m in movs_todos_rec:
    if m.get("status_conciliacao") == "conciliado":
        k = (m["conta_id"], m["data_movimento"], m["tipo"], int(m["valor_centavos"] or 0))
        conciliados_chave.setdefault(k, []).append(m)

for m in movs_pend:
    doc = str(m.get("documento") or "")
    k = (m["conta_id"], m["data_movimento"], m["tipo"], int(m["valor_centavos"] or 0))
    irmaos = conciliados_chave.get(k, [])
    m_desc_n = _norm(m.get("descricao"))
    irmaos_identicos = [ir for ir in irmaos if _norm(ir.get("descricao")) == m_desc_n]
    alvo_dup = None
    if len(irmaos_identicos) == 1:
        alvo_dup = irmaos_identicos[0]
    elif doc.startswith("pluggy:") and len(irmaos) == 1 and not str(irmaos[0].get("documento") or "").startswith("pluggy:"):
        alvo_dup = irmaos[0]
    if alvo_dup:
        auto_seguros.append({{
            "tipo": "duplicidade_pluggy_vs_extrato",
            "acao_api": f"POST /api/v1/financeiro/extrato/movimentos/{{m['id']}}/conciliar",
            "payload": {{"acao": "ignorar", "observacao": f"Duplicidade Pluggy do movimento #{{alvo_dup['id']}} já conciliado"}},
            "dia": m["data_movimento"],
            "valor_centavos": int(m["valor_centavos"] or 0),
            "detalhe": f"Mov#{{m['id']}} (conta {{m['conta_id']}}) duplica Mov#{{alvo_dup['id']}} ({{alvo_dup['descricao'][:55]}})",
        }})
        usados_ext_ids.add(m["id"])

# BLOCO C: PIX QRS Rede no Itau #10 -> busca em TODA a tabela maquininha_vendas pelo DD/MM
qrs_pend = [
    m for m in movs_pend
    if m["id"] not in usados_ext_ids
    and m["conta_id"] == 10
    and m["tipo"] == "credito"
    and "PIX QRS" in (m["descricao"] or "").upper()
]
for m in qrs_pend:
    m_desc = m["descricao"] or ""
    m_ddmm = re.search(r"(\d{{2}}/\d{{2}})", m_desc)
    data_ref_rede = None
    dt_prev_rede = None
    if m_ddmm:
        dd, mm = m_ddmm.group(1).split("/")
        yyyy = m["data_movimento"][:4]
        try:
            dt_r_obj = datetime.strptime(f"{{yyyy}}-{{mm}}-{{dd}}", "%Y-%m-%d")
            data_ref_rede = dt_r_obj.strftime("%Y-%m-%d")
            dt_prev_rede = (dt_r_obj - timedelta(days=1)).strftime("%Y-%m-%d")
        except ValueError:
            data_ref_rede = None
    if data_ref_rede:
        cands_r = [dict(r) for r in con.execute("""
            SELECT id, data_venda, hora_venda, dia_operacional, nsu, conciliacao_status
            FROM maquininha_vendas
            WHERE operadora = 'rede' AND modalidade = 'pix'
              AND COALESCE(cancelada, 0) = 0 AND COALESCE(aprovada, 1) = 1
              AND LOWER(COALESCE(status_venda, '')) NOT IN ('negada', 'desfeita', 'expirado', 'cancelada', 'estornada')
              AND valor_bruto_centavos = ?
              AND (data_venda IN (?, ?) OR dia_operacional IN (?, ?))
        """, (int(m["valor_centavos"] or 0), data_ref_rede, m["data_movimento"], data_ref_rede, dt_prev_rede)).fetchall()]
    else:
        cands_r = [dict(r) for r in con.execute("""
            SELECT id, data_venda, hora_venda, dia_operacional, nsu, conciliacao_status
            FROM maquininha_vendas
            WHERE operadora = 'rede' AND modalidade = 'pix'
              AND COALESCE(cancelada, 0) = 0 AND COALESCE(aprovada, 1) = 1
              AND LOWER(COALESCE(status_venda, '')) NOT IN ('negada', 'desfeita', 'expirado', 'cancelada', 'estornada')
              AND valor_bruto_centavos = ?
              AND data_venda = ?
        """, (int(m["valor_centavos"] or 0), m["data_movimento"])).fetchall()]
    if len(cands_r) == 1:
        r = cands_r[0]
        dest = "repasse_canal" if (r.get("conciliacao_status") == "conciliado") else "maquininha"
        auto_seguros.append({{
            "tipo": "pix_qrs_rede_itau",
            "acao_api": f"POST /api/v1/financeiro/extrato/movimentos/{{m['id']}}/conciliar",
            "payload": {{"acao": "classificar", "destino_tipo": dest, "observacao": f"PIX QRS Rede MAQ#{{r['id']}} (dia {{r['dia_operacional']}})"}},
            "dia": m["data_movimento"],
            "valor_centavos": int(m["valor_centavos"] or 0),
            "detalhe": f"Mov#{{m['id']}} ({{m_desc[:50]}}) -> {{dest}} (MAQ#{{r['id']}} status={{r['conciliacao_status']}})",
        }})
        usados_ext_ids.add(m["id"])

# BLOCO D: Pix Recebido (#9, #10 sem PIX QRS, #11) <-> Fatia aberta (incl. idx>=1) ou manual sem [ext:]
OWN_KEYS = ("JACIARA", "LEONARDO", "MARIA DE LOURDES", "FRANCISCO JOSE", "PIZZARIA MONAVI", "SCALFONI")
pix_creds = [
    m for m in movs_pend
    if m["id"] not in usados_ext_ids
    and m["conta_id"] in (9, 10, 11)
    and m["tipo"] == "credito"
    and "PIX QRS" not in (m["descricao"] or "").upper()
    and "PIX" in (m["descricao"] or "").upper()
    and not any(k in (m["descricao"] or "").upper() for k in OWN_KEYS)
]
def _fatia_elegivel_pix(f):
    if (int(f["cw_pedido_id"]), int(f["pagamento_idx"])) in usadas_fatias:
        return False
    if f["modalidade_efetiva"] == "fiado":
        return False
    obs = str(f.get("observacao") or "")
    ja_tem_origem = any(k in obs for k in ("Planilha", "Pix banco", "[ext:", "TON", "Ton", "REDE", "MAQ#"))
    if not f["conferido"]:
        return f["modalidade_efetiva"] in ("pix", "pix_online", "dinheiro")
    return (
        f.get("origem") == "manual"
        and f["modalidade_efetiva"] in ("pix", "pix_online")
        and not ja_tem_origem
    )

fatias_pix_cand = [f for f in todas_fatias if _fatia_elegivel_pix(f)]
cand_ext_fat = {{}}
cand_fat_ext = {{}}
for m in pix_creds:
    m_dt = datetime.strptime(m["data_movimento"], "%Y-%m-%d")
    dias_validos = {{(m_dt + timedelta(days=k)).strftime("%Y-%m-%d") for k in (-2, -1, 0)}}
    etoks = set(_tokens_nome(m["descricao"]))
    matches = []
    for f in fatias_pix_cand:
        if f["dia_operacional"] not in dias_validos:
            continue
        if int(f["valor_base_centavos"] or 0) != int(m["valor_centavos"] or 0):
            continue
        nome_comum = etoks.intersection(f["toks"])
        if f["modalidade_efetiva"] == "dinheiro" and not nome_comum:
            continue
        if f["conferido"] and not nome_comum and f["modalidade_efetiva"] not in ("pix", "pix_online"):
            continue
        matches.append((f, list(nome_comum)))
    cand_ext_fat[m["id"]] = matches
    for f, _ in matches:
        cand_fat_ext.setdefault((int(f["cw_pedido_id"]), int(f["pagamento_idx"])), []).append(m)

for m in pix_creds:
    ms = cand_ext_fat.get(m["id"], [])
    if len(ms) == 1:
        fat, nc = ms[0]
        chave = (int(fat["cw_pedido_id"]), int(fat["pagamento_idx"]))
        cands_mesma_fat = cand_fat_ext.get(chave, [])
        # Se houver mais de 1 extrato de mesmo valor, so desempata se este for o UNICO com nome em comum com o cliente
        if len(cands_mesma_fat) > 1 and nc:
            outros_com_nome = [
                om for om in cands_mesma_fat
                if om["id"] != m["id"] and set(_tokens_nome(om["descricao"])).intersection(fat["toks"])
            ]
            eh_unico_1a1 = len(outros_com_nome) == 0
        else:
            eh_unico_1a1 = len(cands_mesma_fat) == 1
        if eh_unico_1a1:
            # Se fatia ja conferida manualmente mas sem nome comum e em outra data, so casar se mesmo dia ou se for o unico candidato Pix em D/D-1
            mesmo_dia_ou_d1 = fat["dia_operacional"] in (
                m["data_movimento"],
                (datetime.strptime(m["data_movimento"], "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d"),
            )
            if not fat["conferido"] or nc or mesmo_dia_ou_d1:
                usar_vincular = (not fat["conferido"]) and int(fat["pagamento_idx"]) == 0 and not fat.get("maquininha_venda_id") and not fat.get("maquininha_id")
                auto_seguros.append({{
                    "tipo": "pix_itau_vs_pedido_1a1",
                    "acao_api": f"POST /api/v1/financeiro/extrato/movimentos/{{m['id']}}/conciliar" if usar_vincular else "classificar_e_atualizar_fatia",
                    "payload": (
                        {{"acao": "vincular_pedido", "cw_pedido_id": fat["cw_pedido_id"]}}
                        if usar_vincular else {{
                            "mov_id": m["id"],
                            "cw_pedido_id": fat["cw_pedido_id"],
                            "cw_order_id": fat["cw_order_id"],
                            "display_id": fat["display_id"],
                            "dia_operacional": fat["dia_operacional"],
                            "pagamento_idx": fat["pagamento_idx"],
                            "cliente_nome": fat["cliente_nome"],
                            "descricao_mov": m["descricao"],
                            "conta_id": m["conta_id"],
                        }}
                    ),
                    "dia": fat["dia_operacional"],
                    "valor_centavos": int(m["valor_centavos"] or 0),
                    "detalhe": f"Mov#{{m['id']}} (c#{{m['conta_id']}} {{m['data_movimento']}} {{m['descricao'][:48]}}) <-> Pedido #{{fat['display_id']}} idx={{fat['pagamento_idx']}} ({{fat['cliente_nome']}})",
                }})
                usados_ext_ids.add(m["id"])
                usadas_fatias.add(chave)

# BLOCO E: Saidas Ton (#5/#6) pareadas 1:1 com entradas no Itau (#9/#10) ou titular proprio
ton_saidas = [
    m for m in movs_pend
    if m["id"] not in usados_ext_ids
    and m["conta_id"] in (5, 6)
    and m["tipo"] == "debito"
    and "TRANSFER" in (m["descricao"] or "").upper()
]
itau_entradas = [
    m for m in movs_todos_rec
    if m["conta_id"] in (9, 10)
    and m["tipo"] == "credito"
]
for m in ton_saidas:
    m_dt = m["data_movimento"]
    m_next = (datetime.strptime(m_dt, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    cands_i = [
        e for e in itau_entradas
        if int(e["valor_centavos"] or 0) == int(m["valor_centavos"] or 0)
        and e["data_movimento"] in (m_dt, m_next)
    ]
    eh_prop = any(k in (m["descricao"] or "").upper() for k in ("JACIARA", "LEONARDO", "PIZZARIA MONAVI"))
    if len(cands_i) == 1 or eh_prop:
        det_c = f" -> entrada Itau Mov#{{cands_i[0]['id']}} (conta {{cands_i[0]['conta_id']}})" if len(cands_i) == 1 else " -> titular proprio"
        auto_seguros.append({{
            "tipo": "transferencia_ton_itau",
            "acao_api": f"POST /api/v1/financeiro/extrato/movimentos/{{m['id']}}/conciliar",
            "payload": {{"acao": "classificar", "destino_tipo": "transferencia", "observacao": f"Transferência Ton -> Itaú{{det_c}}"}},
            "dia": m["data_movimento"],
            "valor_centavos": int(m["valor_centavos"] or 0),
            "detalhe": f"Mov#{{m['id']}} (conta {{m['conta_id']}} {{m['descricao'][:48]}}){{det_c}}",
        }})
        usados_ext_ids.add(m["id"])

# 5. [SUGESTOES_COMPOSTAS_OU_DIFERENCA]
sugestoes = []
fatias_restantes = [
    f for f in fatias_alvo
    if not f["conferido"] and f["modalidade_efetiva"] != "fiado"
    and (int(f["cw_pedido_id"]), int(f["pagamento_idx"])) not in usadas_fatias
]
maqs_restantes = [mv for mv in soltas if mv["id"] not in usados_maq_ids]
exts_cred_rest = [
    m for m in movs_pend
    if m["id"] not in usados_ext_ids and m["tipo"] == "credito" and m["conta_id"] in (9, 10, 11)
    and "PIX QRS" not in (m["descricao"] or "").upper()
]

# 5a. 1 venda maquininha == soma de 2 fatias abertas do mesmo cliente no dia
for mv in maqs_restantes:
    v_m = int(mv["valor_bruto_centavos"] or 0)
    f_dia = [f for f in fatias_restantes if f["dia_operacional"] == mv["dia_operacional"] and (f.get("cliente_nome") or "") != "Cliente não identificado"]
    for i in range(len(f_dia)):
        for j in range(i + 1, len(f_dia)):
            f1, f2 = f_dia[i], f_dia[j]
            if _norm(f1.get("cliente_nome")) == _norm(f2.get("cliente_nome")):
                if int(f1["valor_base_centavos"]) + int(f2["valor_base_centavos"]) == v_m:
                    sugestoes.append({{
                        "tipo": "1_maq_soma_2_pedidos",
                        "dia": mv["dia_operacional"],
                        "detalhe": f"MAQ#{{mv['id']}} ({{mv['operadora']}} {{mv['modalidade']}} R${{v_m/100:.2f}}) == Pedido #{{f1['display_id']}} (R${{f1['valor_base_rs']:.2f}}) + Pedido #{{f2['display_id']}} (R${{f2['valor_base_rs']:.2f}}) de {{f1['cliente_nome']}}",
                    }})

# 5b. 2 vendas maquininha seguidas (<= 3 min) == 1 fatia aberta no dia
for i in range(len(maqs_restantes)):
    for j in range(i + 1, len(maqs_restantes)):
        m1, m2 = maqs_restantes[i], maqs_restantes[j]
        if m1["dia_operacional"] != m2["dia_operacional"]:
            continue
        t1 = _parse_hhmm(f"{{m1['data_venda']}} {{m1['hora_venda']}}")
        t2 = _parse_hhmm(f"{{m2['data_venda']}} {{m2['hora_venda']}}")
        if t1 and t2 and abs((t2 - t1).total_seconds()) <= 180:
            soma_m = int(m1["valor_bruto_centavos"] or 0) + int(m2["valor_bruto_centavos"] or 0)
            for f in fatias_restantes:
                if f["dia_operacional"] == m1["dia_operacional"] and int(f["valor_base_centavos"] or 0) == soma_m:
                    sugestoes.append({{
                        "tipo": "2_maq_1_pedido",
                        "dia": m1["dia_operacional"],
                        "detalhe": f"MAQ#{{m1['id']}} (R${{m1['valor_bruto_centavos']/100:.2f}}) + MAQ#{{m2['id']}} (R${{m2['valor_bruto_centavos']/100:.2f}}) == Pedido #{{f['display_id']}} ({{f['cliente_nome']}}, R${{f['valor_base_rs']:.2f}})",
                    }})

# 5c. 2 Pix no extrato == 1 fatia aberta ou diferenca <= R$ 5,00 com nome em comum
for f in fatias_restantes:
    d_f = f["dia_operacional"]
    d_next = (datetime.strptime(d_f, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    exts_viz = [e for e in exts_cred_rest if e["data_movimento"] in (d_f, d_next)]
    val_f = int(f["valor_base_centavos"] or 0)
    for i in range(len(exts_viz)):
        for j in range(i + 1, len(exts_viz)):
            if int(exts_viz[i]["valor_centavos"]) + int(exts_viz[j]["valor_centavos"]) == val_f:
                sugestoes.append({{
                    "tipo": "2_pix_1_pedido",
                    "dia": d_f,
                    "detalhe": f"EXT#{{exts_viz[i]['id']}} (R${{exts_viz[i]['valor_centavos']/100:.2f}}) + EXT#{{exts_viz[j]['id']}} (R${{exts_viz[j]['valor_centavos']/100:.2f}}) == Pedido #{{f['display_id']}} ({{f['cliente_nome']}}, R${{f['valor_base_rs']:.2f}})",
                }})
    for e in exts_viz:
        nc = set(_tokens_nome(e["descricao"])).intersection(f["toks"])
        diff = int(e["valor_centavos"] or 0) - val_f
        if nc and 0 < abs(diff) <= 500:
            sugestoes.append({{
                "tipo": "diferenca_valor_nome_comum",
                "dia": d_f,
                "detalhe": f"EXT#{{e['id']}} (R${{e['valor_centavos']/100:.2f}} {{e['descricao'][:35]}}) vs Pedido #{{f['display_id']}} ({{f['cliente_nome']}}, R${{f['valor_base_rs']:.2f}}, diff={{diff/100:+.2f}})",
            }})

# 6. [EXIGE_DECISAO_HUMANA] (sem fiados; dinheiro vai apenas como informativo de gaveta)
dinheiro_qtd = 0
dinheiro_cent = 0
humano = {{
    "cartao_sem_maquininha": [],
    "pares_ambiguos_ou_outros_pedidos": [],
    "maquininha_vendas_soltas": [],
    "extratos_pendentes": [],
}}

for f in fatias_restantes:
    mod_ef = f["modalidade_efetiva"]
    if mod_ef == "dinheiro":
        dinheiro_qtd += 1
        dinheiro_cent += int(f["valor_base_centavos"] or 0)
        continue
    item_p = {{
        "id": f["cw_pedido_id"],
        "display_id": f["display_id"],
        "pagamento_idx": f["pagamento_idx"],
        "dia": f["dia_operacional"],
        "order_type": f.get("order_type"),
        "cliente_nome": f["cliente_nome"],
        "valor_rs": round(int(f["valor_base_centavos"] or 0) / 100.0, 2),
        "pm": mod_ef,
        "motoboy": f.get("motoboy"),
        "entregue_em": f.get("entregue_em") or f.get("concluida_em"),
        "forma_cobrada_app": f.get("forma_cobrada_app"),
        "observacao": f.get("observacao"),
    }}
    tem_cand_maq = any(
        int(mv["valor_bruto_centavos"] or 0) == int(f["valor_base_centavos"] or 0)
        and mv["dia_operacional"] == f["dia_operacional"]
        for mv in todas_maq_alvo
    )
    if mod_ef in ("credito", "debito", "voucher") and not cand_fat_ext.get((int(f["cw_pedido_id"]), int(f["pagamento_idx"]))) and not tem_cand_maq:
        humano["cartao_sem_maquininha"].append(item_p)
    else:
        humano["pares_ambiguos_ou_outros_pedidos"].append(item_p)

for mv in maqs_restantes:
    humano["maquininha_vendas_soltas"].append({{
        "id": mv["id"],
        "dia": mv["dia_operacional"],
        "operadora": mv["operadora"],
        "hora_venda": mv["hora_venda"],
        "modalidade": mv["modalidade"],
        "bandeira": mv["bandeira"],
        "nsu": mv["nsu"],
        "valor_rs": round(int(mv["valor_bruto_centavos"] or 0) / 100.0, 2),
        "status_venda": mv["status_venda"],
    }})

for m in movs_pend:
    if m["id"] in usados_ext_ids:
        continue
    humano["extratos_pendentes"].append({{
        "id": m["id"],
        "conta_id": m["conta_id"],
        "data_movimento": m["data_movimento"],
        "tipo": m["tipo"],
        "valor_rs": round(int(m["valor_centavos"] or 0) / 100.0, 2),
        "descricao": m["descricao"],
    }})

print(json.dumps({{
    "dias": dias,
    "pluggy": pluggy,
    "contas_ult": contas_ult,
    "auto_seguros_1a1": auto_seguros,
    "sugestoes_compostas_ou_diferenca": sugestoes,
    "dinheiro_gaveta_informativo": {{"qtd": dinheiro_qtd, "total_rs": round(dinheiro_cent / 100.0, 2)}},
    "exige_decisao_humana": humano,
}}, ensure_ascii=False))
_con_ctx.__exit__(None, None, None)
'''
    proc = subprocess.run(
        [
            "ssh",
            "-i",
            str(_ssh_key()),
            "-o",
            "StrictHostKeyChecking=no",
            VPS_HOST,
            f"{VENV_PY} -",
        ],
        input=remote_script,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=90,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Erro SSH na auditoria RO: {proc.stderr or proc.stdout}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


def aplicar_vinculos_seguros_vps(acoes: list[dict]) -> dict:
    """Cria backup prévio na VPS e aplica somente ações determinísticas [AUTO_SEGUROS_1A1]."""
    if not acoes:
        return {"aplicados": 0, "backup": None, "resultados": []}
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    acoes_json = json.dumps(acoes, ensure_ascii=False)
    remote_apply = f'''
{_ENV_LOADER_REMOTE}
import json, os, shutil, subprocess, sys
sys.path.insert(0, "{BACKEND_DIR}")
os.environ.setdefault("DB_PATH", "{DB_PATH}")

import caixa_service, db, extrato_service, maquininha_import_service

os.makedirs("{BACKUP_DIR}", exist_ok=True)
if db.eh_postgres():
    bkp = "{BACKUP_DIR}/pre_vinculos_{stamp}.dump"
    subprocess.run(["pg_dump", "-Fc", "--no-owner", "--no-acl", db.pg_dsn(), "-f", bkp], check=True)
else:
    bkp = "{BACKUP_DIR}/pre_vinculos_{stamp}.db"
    shutil.copy2(os.environ["DB_PATH"], bkp)

acoes = {acoes_json}
resultados = []
for a in acoes:
    tipo = a["tipo"]
    pl = a["payload"]
    if tipo == "auto_conferir_fiado":
        with db.transacao() as con:
            caixa_service._gravar_lancamento_fatia(
                con,
                dia_operacional=pl["dia_operacional"],
                cw_order_id=str(pl["cw_order_id"]),
                pagamento_idx=int(pl["pagamento_idx"]),
                modalidade_efetiva="fiado",
                maquininha_id=None,
                conferido_in=1,
                observacao="Fiado conferido automaticamente (debt_book)",
                origem="api_agente",
            )
        resultados.append({{"tipo": tipo, "ok": True, "detalhe": a["detalhe"]}})
    elif tipo == "maquininha_vs_pedido_1a1":
        maquininha_import_service.vincular_venda_manual(
            int(pl["maquininha_venda_id"]),
            int(pl["cw_pedido_id"]),
            int(pl.get("pagamento_idx") or 0),
        )
        resultados.append({{"tipo": tipo, "ok": True, "detalhe": a["detalhe"]}})
    elif tipo == "maquininha_espelho_pix_qrs":
        with db.transacao() as con:
            conf_ant = con.execute(
                "SELECT observacao FROM caixa_pedido_conferencia WHERE cw_pedido_id = ? AND pagamento_idx = ?",
                (int(pl["cw_pedido_id"]), int(pl.get("pagamento_idx") or 0)),
            ).fetchone()
            obs_ant = conf_ant["observacao"] if conf_ant else None
        maquininha_import_service.vincular_venda_manual(
            int(pl["maquininha_venda_id"]),
            int(pl["cw_pedido_id"]),
            int(pl.get("pagamento_idx") or 0),
        )
        if obs_ant and "[ext:" in obs_ant:
            with db.transacao() as con:
                con.execute(
                    "UPDATE caixa_pedido_conferencia SET observacao = ? WHERE cw_pedido_id = ? AND pagamento_idx = ?",
                    (f"{{obs_ant}} · Espelho Rede MAQ#{{pl['maquininha_venda_id']}}"[:180], int(pl["cw_pedido_id"]), int(pl.get("pagamento_idx") or 0)),
                )
        resultados.append({{"tipo": tipo, "ok": True, "detalhe": a["detalhe"]}})
    elif a.get("acao_api") == "classificar_e_atualizar_fatia":
        mov_id = int(pl["mov_id"])
        dia_op = pl["dia_operacional"]
        dia_br = f"{{dia_op[8:10]}}/{{dia_op[5:7]}}"
        obs_ext = f"Venda Pix Caixa: Pedido #{{pl['display_id']}}" + (f" ({{str(pl['cliente_nome'])[:45]}})" if pl.get("cliente_nome") else "") + f" · {{dia_br}}"
        if int(pl["pagamento_idx"]) > 0:
            obs_ext += f" (fatia idx={{pl['pagamento_idx']}})"
        r = extrato_service.conciliar_movimento(mov_id, {{"acao": "classificar", "destino_tipo": "repasse_canal", "observacao": obs_ext[:180]}})
        with db.transacao() as con:
            conta_row = con.execute("SELECT nome FROM fin_contas_bancarias WHERE id = ?", (int(pl["conta_id"]),)).fetchone()
            conta_nome = str(conta_row["nome"] if conta_row else "Extrato")[:80]
            conf_ant = con.execute(
                "SELECT conferido, maquininha_id, maquininha_venda_id, observacao FROM caixa_pedido_conferencia WHERE cw_pedido_id = ? AND pagamento_idx = ?",
                (int(pl["cw_pedido_id"]), int(pl["pagamento_idx"])),
            ).fetchone()
            tag_ext = f"Pix banco ({{conta_nome}}) [ext:{{mov_id}}]: {{str(pl.get('descricao_mov') or '')[:60]}}"
            if conf_ant and int(conf_ant["conferido"] or 0) == 1:
                obs_nova = f"{{conf_ant['observacao']}} · {{tag_ext}}"[:180] if conf_ant["observacao"] else tag_ext[:180]
                con.execute(
                    "UPDATE caixa_pedido_conferencia SET observacao = ?, atualizado_em = ? WHERE cw_pedido_id = ? AND pagamento_idx = ?",
                    (obs_nova, db.agora(), int(pl["cw_pedido_id"]), int(pl["pagamento_idx"])),
                )
            else:
                caixa_service._gravar_lancamento_fatia(
                    con,
                    dia_operacional=dia_op,
                    cw_order_id=str(pl["cw_order_id"]),
                    pagamento_idx=int(pl["pagamento_idx"]),
                    modalidade_efetiva="pix",
                    maquininha_id=None,
                    conferido_in=1,
                    observacao=tag_ext[:180],
                    origem="manual",
                )
        resultados.append({{"tipo": tipo, "mov_id": mov_id, "ok": bool(r.get("ok"))}})
    else:
        mov_id = int(a["acao_api"].split("/movimentos/")[1].split("/")[0])
        r = extrato_service.conciliar_movimento(mov_id, pl)
        resultados.append({{"tipo": tipo, "mov_id": mov_id, "ok": bool(r.get("ok"))}})
print(json.dumps({{"aplicados": len(resultados), "backup": bkp, "resultados": resultados}}, ensure_ascii=False))
'''
    proc = subprocess.run(
        [
            "ssh",
            "-i",
            str(_ssh_key()),
            "-o",
            "StrictHostKeyChecking=no",
            VPS_HOST,
            f"sudo -u gestaocerta {VENV_PY} -",
        ],
        input=remote_apply,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=90,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Erro ao aplicar vinculos na VPS: {proc.stderr or proc.stdout}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _imprimir_relatorio(dados: dict) -> None:
    print(f"=== AUDITORIA DE VINCULOS E PENDENCIAS (RO) | dias={dados['dias']} ===")
    print("\n[STATUS CONTAS & PLUGGY]")
    pluggy_por_conta = {}
    for p in dados["pluggy"]:
        pluggy_por_conta.setdefault(p["conta_bancaria_id"], []).append(p.get("ultimo_sync_em"))
    for c in dados["contas_ult"]:
        syncs = [s for s in pluggy_por_conta.get(c["id"], []) if s]
        sync_str = f" | pluggy_sync={max(syncs)}" if syncs else ""
        print(f"  - #{c['id']:2d} {c['nome']:36s} | ult_mov={c['ultima_data_mov']} | pend={c['pendentes_qtd']}{sync_str}")

    autos = dados["auto_seguros_1a1"]
    print(f"\n[AUTO_SEGUROS_1A1] ({len(autos)} candidato(s) inequivocos)")
    if not autos:
        print("  (nenhum vinculo 1:1 automatico pendente nos dias consultados)")
    for i, a in enumerate(autos, 1):
        print(f"  {i:02d}. [{a['tipo']}] {a['dia']} | R$ {a['valor_centavos']/100:.2f} | {a['detalhe']}")

    sugs = dados.get("sugestoes_compostas_ou_diferenca") or []
    print(f"\n[SUGESTOES_COMPOSTAS_OU_DIFERENCA] ({len(sugs)})")
    for s in sugs:
        print(f"  - [{s['tipo']}] ({s['dia']}) {s['detalhe']}")

    din = dados.get("dinheiro_gaveta_informativo") or {}
    print(f"\n[GAVETA DINHEIRO (INFORMATIVO)] {din.get('qtd', 0)} pedido(s) | R$ {float(din.get('total_rs') or 0):.2f}")

    hum = dados["exige_decisao_humana"]
    print("\n[EXIGE_DECISAO_HUMANA]")
    print(f"  * Cartao sem nenhuma maquininha ({len(hum['cartao_sem_maquininha'])}):")
    for p in hum["cartao_sem_maquininha"]:
        print(f"      - #{p['display_id']} ({p['dia']}) idx={p['pagamento_idx']} | R$ {p['valor_rs']:.2f} | {p['pm']} | {p['cliente_nome']} | motoboy={p['motoboy']} | ent={p['entregue_em']} | app={p.get('forma_cobrada_app')}")
    print(f"  * Pedidos ambiguos/outros ({len(hum['pares_ambiguos_ou_outros_pedidos'])}):")
    for p in hum["pares_ambiguos_ou_outros_pedidos"]:
        print(f"      - #{p['display_id']} ({p['dia']}) idx={p['pagamento_idx']} | R$ {p['valor_rs']:.2f} | {p['pm']} | {p['cliente_nome']}")
    print(f"  * Maquininha vendas pagas soltas sem par 1:1 ({len(hum['maquininha_vendas_soltas'])}):")
    for m in hum["maquininha_vendas_soltas"]:
        print(f"      - MAQ#{m['id']} ({m['dia']} {m['hora_venda']}) | {m['operadora']} {m['modalidade']} {m['bandeira']} | R$ {m['valor_rs']:.2f} | NSU={m['nsu']} | st={m['status_venda']}")
    print(f"  * Extratos bancarios pendentes sem regra automatica ({len(hum['extratos_pendentes'])}):")
    for e in hum["extratos_pendentes"]:
        print(f"      - Mov#{e['id']} (conta #{e['conta_id']} {e['data_movimento']} {e['tipo']}) | R$ {e['valor_rs']:.2f} | {e['descricao'][:75]}")


def main(argv: list[str] | None = None) -> int:
    _configurar_utf8()
    ontem = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    anteontem = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")
    ap = argparse.ArgumentParser(description="Auditoria segura (?mode=ro) de vinculos Caixa + Maquininha + Extratos.")
    ap.add_argument("--dias", type=str, default=f"{anteontem},{ontem}", help="Dias operacionais separados por virgula (padrao: D-2,D-1).")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Imprime JSON estruturado.")
    ap.add_argument("--aplicar-seguros", action="store_true", help="Aplica apenas os pares 1:1 seguros apos backup previo.")
    ap.add_argument("--confirmar", action="store_true", help="Obrigatorio junto com --aplicar-seguros para autorizar escrita.")
    args = ap.parse_args(argv)

    dias = [d.strip() for d in args.dias.split(",") if d.strip()]
    dados = _rodar_auditoria_ro_vps(dias)

    if args.aplicar_seguros:
        if not args.confirmar:
            print("ERRO: --aplicar-seguros exige --confirmar explicito apos revisao do Agente Principal.", file=sys.stderr)
            return 2
        res_ap = aplicar_vinculos_seguros_vps(dados["auto_seguros_1a1"])
        dados["aplicacao"] = res_ap
        if res_ap.get("aplicados"):
            dados["pos_aplicacao"] = _rodar_auditoria_ro_vps(dias)

    if args.as_json:
        print(json.dumps(dados, ensure_ascii=False, indent=2))
    else:
        _imprimir_relatorio(dados)
        if "aplicacao" in dados:
            print(f"\n[APLICACAO] backup={dados['aplicacao'].get('backup')} | aplicados={dados['aplicacao'].get('aplicados')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
