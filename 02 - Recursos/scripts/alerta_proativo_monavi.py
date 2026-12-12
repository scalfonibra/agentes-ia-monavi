# -*- coding: utf-8 -*-
"""
Motor deterministico de Alertas Proativos e Revisao de Insumos da Pizzaria Monavi.

Opera 100% em modo leitura sobre copia temporaria isolada do banco `monavi_novo.db`
(obtida via SSH em modo somente leitura da VPS, ou fallback no backup off-site mais recente),
reaproveitando os modulos auditados do backend do ERP Gestao Certa.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

WORKSPACE_DIR = Path(r"E:\Agentes IA Monavi")
ERP_BACKEND_DIR = Path(r"E:\Banco de Dados Monavi\app\backend")
OFFSITE_BACKUP_DIR = WORKSPACE_DIR / "backups-vps-offsite"
SSH_KEY = Path(r"C:\Users\Home\.ssh\monavi_vps_ed25519")
VPS_HOST = "root@189.24.7.6"
VPS_DB_PATH = "/var/lib/gestaocerta/db/monavi_novo.db"

REMOTE_BACKUP_STREAM_PY = r"""
import glob, gzip, os, shutil, sqlite3, sys, tempfile
db_engine = ''
env_path = '/etc/gestaocerta/app.env'
if os.path.isfile(env_path):
    with open(env_path, 'r', encoding='utf-8', errors='replace') as f_env:
        for raw in f_env:
            line = raw.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            k, _, v = line.partition('=')
            if k.strip() == 'DB_ENGINE':
                db_engine = v.strip().strip('"').strip("'").lower()
                break
src_path = '/var/lib/gestaocerta/db/monavi_novo.db'
if db_engine in ('postgres', 'postgresql', 'pg') or not os.path.isfile(src_path):
    espelhos = sorted(glob.glob('/var/lib/gestaocerta/backups/app_*.db.gz'), reverse=True)
    if not espelhos:
        raise FileNotFoundError('Nem SQLite ativo nem espelho app_*.db.gz encontrado na VPS.')
    with open(espelhos[0], 'rb') as f_gz:
        shutil.copyfileobj(f_gz, sys.stdout.buffer)
    sys.exit(0)
tmp_fd, tmp_path = tempfile.mkstemp(prefix='monavi_ro_', suffix='.db')
os.close(tmp_fd)
src = None
dst = None
try:
    src = sqlite3.connect(f'file:{src_path}?mode=ro', uri=True)
    dst = sqlite3.connect(tmp_path)
    src.backup(dst)
    dst.close()
    dst = None
    src.close()
    src = None
    with open(tmp_path, 'rb') as f_in, gzip.GzipFile(fileobj=sys.stdout.buffer, mode='wb', compresslevel=5) as gz_out:
        while True:
            chunk = f_in.read(262144)
            if not chunk:
                break
            gz_out.write(chunk)
finally:
    if dst is not None:
        dst.close()
    if src is not None:
        src.close()
    if os.path.exists(tmp_path):
        os.remove(tmp_path)
"""


def brl(valor_rs: float | None) -> str:
    if valor_rs is None:
        return "—"
    sinal = "-" if valor_rs < 0 else ""
    v = abs(float(valor_rs))
    txt = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sinal}R$ {txt}"


def brl_c(centavos: int | None) -> str:
    if centavos is None:
        return "—"
    return brl(centavos / 100.0)


def pct(valor: float | None) -> str:
    if valor is None:
        return "—"
    return f"{float(valor):.1f}%".replace(".", ",")


def check_disk_usage(path_target: Path) -> str | None:
    usage = shutil.disk_usage(path_target)
    used_pct = (usage.used / usage.total) * 100.0
    free_gb = usage.free / (1024 ** 3)
    if free_gb < 2.0 or used_pct >= 95.0:
        raise RuntimeError(
            f"Espaco critico em {path_target}: {used_pct:.1f}% usado ({free_gb:.2f} GB livres). Abortando criacao de copia temporaria."
        )
    if used_pct >= 80.0:
        return (
            f"Disco temporario ({path_target.drive or path_target}) em {used_pct:.1f}% usado "
            f"({free_gb:.1f} GB livres) — acima da faixa preventiva de 80%"
        )
    return None


def acquire_db_copy(fonte: str, tmp_dir: Path) -> tuple[Path, str]:
    db_dest = tmp_dir / "monavi_ro_copia.db"

    def try_vps() -> str | None:
        if not SSH_KEY.exists():
            return f"Chave SSH ausente: {SSH_KEY}"
        cmd = [
            "ssh",
            "-i",
            str(SSH_KEY),
            "-o",
            "BatchMode=yes",
            "-o",
            "ConnectTimeout=15",
            "-o",
            "StrictHostKeyChecking=accept-new",
            VPS_HOST,
            "python3 -",
        ]
        proc = subprocess.run(
            cmd,
            input=REMOTE_BACKUP_STREAM_PY.encode("utf-8"),
            capture_output=True,
            timeout=120,
        )
        if proc.returncode != 0:
            err = proc.stderr.decode("utf-8", errors="replace").strip()
            return f"SSH falhou (codigo {proc.returncode}): {err}"
        if not proc.stdout:
            return "SSH retornou payload vazio."
        raw_bytes = gzip.decompress(proc.stdout)
        db_dest.write_bytes(raw_bytes)
        return None

    def load_backup() -> str:
        backups = sorted(OFFSITE_BACKUP_DIR.glob("app_*.db.gz"), reverse=True)
        if not backups:
            raise FileNotFoundError(f"Nenhum backup app_*.db.gz encontrado em {OFFSITE_BACKUP_DIR}")
        chosen = backups[0]
        with gzip.open(chosen, "rb") as f_in, open(db_dest, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)
        return f"Backup off-site local (`{chosen.name}`)"

    if fonte == "vps":
        vps_err = try_vps()
        if vps_err is None:
            return db_dest, f"VPS em tempo real (`{VPS_HOST}:{VPS_DB_PATH}`, copia `sqlite3.backup` em `mode=ro`)"
        fb_desc = load_backup()
        return db_dest, f"{fb_desc} [Fallback automatico apos falha SSH: {vps_err}]"
    return db_dest, load_backup()


def open_ro_conn(db_path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def normalize_favorecido(desc: str) -> str:
    txt = str(desc or "").strip()
    m = re.search(r"Para:\s*([^\(\n]+)", txt, flags=re.IGNORECASE)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()[:55]
    # Remove codigos de terminal / sufixos numericos comuns
    cleaned = re.sub(r"^(PIX ENVIADO|SISPAG|PAGAMENTO|COMPRA|DEBITO|TED|DOC)\s+", "", txt, flags=re.I)
    cleaned = re.sub(r"\s*[-–]\s*\d{4,}.*$", "", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()[:55] or "(sem descricao)"


def build_report(db_path: Path, fonte_desc: str, modo: str, dias: int, aviso_disco: str | None = None) -> str:
    hoje_str = dt.date.today().isoformat()
    agora_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Configurar backend ERP para ler exclusivamente a copia temporaria
    os.environ["DB_PATH"] = str(db_path)
    if str(ERP_BACKEND_DIR) not in sys.path:
        sys.path.insert(0, str(ERP_BACKEND_DIR))

    import canal_financeiro_service
    import dre_service
    import fichas_service

    con = open_ro_conn(db_path)
    try:
        # Verificar ultima data operacional fechada com pedidos validos
        row_max = con.execute(
            """
            SELECT MAX(dia_operacional) AS max_dia,
                   MIN(dia_operacional) AS min_dia,
                   COUNT(*) AS total_validos,
                   SUM(CASE WHEN cmv_status = 'pendente_vinculo' THEN 1 ELSE 0 END) AS pendentes_cmv
              FROM cw_pedidos
             WHERE lower(ifnull(status, '')) NOT IN ('canceled', 'cancelled', 'cancelado')
               AND COALESCE(eh_lanche_equipe, 0) = 0
            """
        ).fetchone()
        max_dia_str = str(row_max["max_dia"] or hoje_str)
        # Se a ultima data for exatamente hoje (operacao de hoje ainda nem abriu/fechou), recua para ontem se houver dados ontem;
        # caso contrario usa max_dia_str (ex.: 2026-12-06 quando hoje e 2026-12-07 13h).
        max_date = dt.date.fromisoformat(max_dia_str)
        ini_cur = (max_date - dt.timedelta(days=dias - 1)).isoformat()
        fim_cur = max_date.isoformat()
        ini_prev = (max_date - dt.timedelta(days=(dias * 2) - 1)).isoformat()
        fim_prev = (max_date - dt.timedelta(days=dias)).isoformat()

        total_validos_base = int(row_max["total_validos"] or 0)
        pendentes_cmv_base = int(row_max["pendentes_cmv"] or 0)

        lines: list[str] = [
            f"# Alerta Proativo Monavi — {hoje_str}",
            "",
            f"- **Gerado em:** `{agora_str}`",
            f"- **Fonte de dados:** {fonte_desc} *(leitura pura, zero alteracao em producao)*",
            f"- **Modo:** `{modo}` | **Janela principal:** `{ini_cur}` a `{fim_cur}` ({dias} dias operacionais) vs semana anterior (`{ini_prev}` a `{fim_prev}`)",
            "",
        ]

        # Acumuladores para Top 3 Acoes Recomendadas
        acoes_cand: list[tuple[int, str]] = []

        # =====================================================================
        # BLOCO A — SEMANAL: MARGEM, CMV, PROMOCOES, CANAIS E DRE
        # =====================================================================
        if modo in ("semanal", "completo"):
            rc_cur = canal_financeiro_service.resumo_canais({"preset": ["personalizado"], "inicio": [ini_cur], "fim": [fim_cur]})
            rc_prev = canal_financeiro_service.resumo_canais({"preset": ["personalizado"], "inicio": [ini_prev], "fim": [fim_prev]})
            cons = rc_cur["consolidado"]
            cons_p = rc_prev["consolidado"]

            def var_pct(cur_v: float | None, prev_v: float | None) -> str:
                if cur_v is None or prev_v is None or prev_v == 0:
                    return "—"
                diff = ((cur_v - prev_v) / abs(prev_v)) * 100.0
                sinal = "+" if diff >= 0 else ""
                return f"{sinal}{diff:.1f}%".replace(".", ",")

            lines.extend([
                "---",
                "",
                "## 1. Resumo Semanal por Canal & Margem",
                "",
                f"- **Pedidos validos:** `{cons['pedidos_validos']}` (`{cons['liquidados_qtd']}` liquidados; `{cons['aguardando_planilha_qtd']}` aguardando planilha; `{cons['em_fechamento_qtd']}` em fechamento)",
                f"- **Faturamento pago pelo cliente:** **{brl(cons['pago_cliente_rs'])}** ({var_pct(cons['pago_cliente_rs'], cons_p['pago_cliente_rs'])} vs semana anterior) · Ticket medio: **{brl(cons['ticket_medio_rs'])}**",
                f"- **CMV teorico ({cons['pedidos_validos']} pedidos):** **{brl(cons['cmv_teorico_rs'])}** | Nos liquidados: **{brl(cons['cmv_liquidados_rs'])}**",
                f"- **Taxas de entrega pagas aos entregadores (4.4):** **{brl(cons['custo_entregas_rs'])}** (`{cons['entregas_vinculadas_qtd']}` entregas vinculadas)",
                f"- **Margem apos CMV e taxas de entrega:** **{brl(cons['margem_apos_entregas_rs'])}** (`{pct(cons['margem_apos_entregas_pct'])}` sobre liquido concil.) — semana anterior: {brl(cons_p['margem_apos_entregas_rs'])}",
                "",
                "| Canal | Pedidos | Liquidados | Pago Cliente | Liquido Canal (% fica) | CMV Teorico (todos) | Taxas Entrega | Margem apos Entregas | Var. Bruto vs Sem. Ant. |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ])

            prev_map = {c["canal"]: c for c in rc_prev.get("canais", [])}
            for c in rc_cur.get("canais", []):
                cp = prev_map.get(c["canal"], {})
                liq_txt = f"{brl(c['liquido_canal_rs'])} ({pct(c['fica_na_loja_pct'])})" if c["liquidados_qtd"] > 0 else "Aguardando"
                lines.append(
                    f"| **{c['rotulo_curto']}** | {c['pedidos_validos']} | {c['liquidados_qtd']} | "
                    f"{brl(c['pago_cliente_rs'])} | {liq_txt} | {brl(c['cmv_teorico_rs'])} | "
                    f"{brl(c['custo_entregas_rs'])} | {brl(c['margem_apos_entregas_rs'])} | "
                    f"{var_pct(c['pago_cliente_rs'], cp.get('pago_cliente_rs'))} |"
                )
            lines.append(
                f"| **TOTAL** | **{cons['pedidos_validos']}** | **{cons['liquidados_qtd']}** | "
                f"**{brl(cons['pago_cliente_rs'])}** | **{brl(cons['liquido_canal_rs'])} ({pct(cons['fica_na_loja_pct'])})** | "
                f"**{brl(cons['cmv_teorico_rs'])}** | **{brl(cons['custo_entregas_rs'])}** | "
                f"**{brl(cons['margem_apos_entregas_rs'])}** | **{var_pct(cons['pago_cliente_rs'], cons_p.get('pago_cliente_rs'))}** |"
            )
            lines.append("")

            # Desempenho de Incentivos / Cupons e Pedidos no Vermelho (usando mapa_por_pedidos + mapa_entregas_por_pedidos do ERP)
            validos_cur = con.execute(
                """
                SELECT *
                  FROM cw_pedidos
                 WHERE dia_operacional BETWEEN ? AND ?
                   AND lower(ifnull(status, '')) NOT IN ('canceled', 'cancelled', 'cancelado')
                   AND COALESCE(eh_lanche_equipe, 0) = 0
                 ORDER BY dia_operacional ASC, id ASC
                """,
                (ini_cur, fim_cur),
            ).fetchall()
            pids_cur = [int(p["id"]) for p in validos_cur]
            fin_map_cur = canal_financeiro_service.mapa_por_pedidos(con, pids_cur)
            ent_map_cur = canal_financeiro_service.mapa_entregas_por_pedidos(con, validos_cur)

            inc_por_canal: dict[str, dict] = {}
            red_rows: list[dict] = []
            for p in validos_cur:
                pid = int(p["id"])
                fin = fin_map_cur.get(pid)
                if fin is None:
                    continue
                st_canal = str(fin["status_canal"] or "").strip().lower()
                st_liq = str(fin["status_liquidacao"] or "").strip().lower()
                if st_canal in ("cancelado", "canceled", "cancelled") or st_liq != "liquidado":
                    continue
                canal_nm = str(fin["canal"] or "").strip()
                it_c = int(fin["valor_itens_centavos"] or 0)
                il_c = int(fin["incentivo_loja_centavos"] or 0)
                ip_c = int(fin["incentivo_plataforma_centavos"] or 0)
                tx_c = int(fin["taxas_totais_centavos"] or 0)
                lq_c = int(fin["valor_liquido_centavos"] or 0)
                cm_c = int(p["cmv_teorico_centavos"] or 0)
                ent_row = ent_map_cur.get(pid)
                en_c = int(ent_row["taxa_entregador_centavos"] or 0) if ent_row is not None else 0

                agg = inc_por_canal.setdefault(
                    canal_nm,
                    {"canal": canal_nm, "qtd": 0, "itens_c": 0, "inc_loja_c": 0, "inc_plat_c": 0, "taxas_c": 0, "liq_c": 0, "cmv_c": 0, "ent_c": 0},
                )
                agg["qtd"] += 1
                agg["itens_c"] += it_c
                agg["inc_loja_c"] += il_c
                agg["inc_plat_c"] += ip_c
                agg["taxas_c"] += tx_c
                agg["liq_c"] += lq_c
                agg["cmv_c"] += cm_c
                agg["ent_c"] += en_c

                sobra_antes_c = lq_c - cm_c
                sobra_final_c = lq_c - cm_c - en_c
                if lq_c <= 0 or sobra_final_c < 500:
                    red_rows.append({
                        "canal": canal_nm,
                        "dia_operacional": str(p["dia_operacional"]),
                        "display_id": p["display_id"],
                        "external_order_id": fin["external_order_id"],
                        "valor_itens_centavos": it_c,
                        "incentivo_loja_centavos": il_c,
                        "taxas_totais_centavos": tx_c,
                        "valor_liquido_centavos": lq_c,
                        "cmv_c": cm_c,
                        "ent_c": en_c,
                        "sobra_antes_ent_c": sobra_antes_c,
                        "sobra_final_c": sobra_final_c,
                    })

            inc_rows = [inc_por_canal[k] for k in sorted(inc_por_canal.keys())]
            red_rows.sort(key=lambda r: r["sobra_final_c"])

            lines.extend([
                "### 1.1 Cupons, Subsidios e Sobra Real nos Marketplaces (pedidos conciliados na janela)",
                "",
                "| Canal | Conciliados | Valor Itens | Incentivo Loja (% itens) | Subsidio App | Taxas App | Liquido Canal | CMV | Taxa Entregador | Sobra Final |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ])
            food99_inc_pct = 0.0
            food99_inc_rs = 0.0
            for ir in inc_rows:
                it_c = int(ir["itens_c"] or 0)
                il_c = int(ir["inc_loja_c"] or 0)
                ip_c = int(ir["inc_plat_c"] or 0)
                tx_c = int(ir["taxas_c"] or 0)
                lq_c = int(ir["liq_c"] or 0)
                cm_c = int(ir["cmv_c"] or 0)
                en_c = int(ir["ent_c"] or 0)
                sobra_c = lq_c - cm_c - en_c
                inc_pct = (100.0 * il_c / it_c) if it_c > 0 else 0.0
                if ir["canal"] == "food99":
                    food99_inc_pct = inc_pct
                    food99_inc_rs = il_c / 100.0
                lines.append(
                    f"| **{ir['canal']}** | {ir['qtd']} | {brl_c(it_c)} | {brl_c(il_c)} ({pct(inc_pct)}) | "
                    f"{brl_c(ip_c)} | {brl_c(tx_c)} | {brl_c(lq_c)} | {brl_c(cm_c)} | {brl_c(en_c)} | **{brl_c(sobra_c)}** |"
                )
            lines.append("")
            if food99_inc_pct >= 25.0:
                acoes_cand.append((
                    95,
                    f"**Revisar descontos financiados pela loja na 99Food:** na semana `{ini_cur}`–`{fim_cur}`, os incentivos da loja na 99Food consumiram **{brl(food99_inc_rs)}** ({pct(food99_inc_pct)} do valor de tabela dos itens nos pedidos conciliados). Avaliar teto de cupom/combo em cima do CMV real para aumentar a sobra por pedido."
                ))

            estrito_neg = [r for r in red_rows if int(r["valor_liquido_centavos"] or 0) <= 0 or int(r["sobra_antes_ent_c"] or 0) < 0]
            apos_ent_neg = [r for r in red_rows if int(r["sobra_final_c"] or 0) < 0]
            margem_baixa = [r for r in red_rows if 0 <= int(r["sobra_final_c"] or 0) < 500]

            lines.extend([
                "### 1.2 Pedidos no Vermelho ou com Margem Critica (< R$ 5,00 apos CMV e Entrega)",
                "",
                f"- **Prejuizo antes da entrega (`liquido <= 0` ou `liquido - CMV < 0`):** `{len(estrito_neg)}` pedido(s)",
                f"- **Prejuizo apos taxa de entrega (`liquido - CMV - entrega < 0`):** `{len(apos_ent_neg)}` pedido(s)",
                f"- **Margem critica positiva (`R$ 0,00` a `R$ 4,99` de sobra final):** `{len(margem_baixa)}` pedido(s)",
                "",
            ])
            if red_rows:
                lines.extend([
                    "| Dia | Canal | Pedido | Itens | Incentivo Loja | Taxas | Liquido Canal | CMV | Entrega | Sobra Final |",
                    "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
                ])
                for rr in red_rows[:15]:
                    ped_lbl = f"#{rr['display_id']}" if rr["display_id"] else str(rr["external_order_id"])[-6:]
                    lines.append(
                        f"| {rr['dia_operacional']} | {rr['canal']} | {ped_lbl} | {brl_c(rr['valor_itens_centavos'])} | "
                        f"{brl_c(rr['incentivo_loja_centavos'])} | {brl_c(rr['taxas_totais_centavos'])} | "
                        f"{brl_c(rr['valor_liquido_centavos'])} | {brl_c(rr['cmv_c'])} | {brl_c(rr['ent_c'])} | "
                        f"**{brl_c(rr['sobra_final_c'])}** |"
                    )
                lines.append("")
                if apos_ent_neg:
                    pior = apos_ent_neg[0]
                    ped_pior = f"#{pior['display_id']}" if pior["display_id"] else str(pior["external_order_id"])[-6:]
                    acoes_cand.append((
                        100,
                        f"**Cortar pedidos no vermelho apos entrega ({len(apos_ent_neg)} caso(s) na semana):** pior caso em `{pior['canal']}` pedido `{ped_pior}` ({pior['dia_operacional']}), com incentivo loja de {brl_c(pior['incentivo_loja_centavos'])} e sobra final de **{brl_c(pior['sobra_final_c'])}**."
                    ))
            else:
                lines.append("Nenhum pedido valido abaixo de R$ 5,00 de sobra final na janela.")
                lines.append("")

            # DRE Mes Anterior Fechado + Mes Atual Parcial
            mes_atual = max_date.strftime("%Y-%m")
            first_day_cur = max_date.replace(day=1)
            prev_month_date = first_day_cur - dt.timedelta(days=1)
            mes_ant = prev_month_date.strftime("%Y-%m")

            dre_ant = dre_service.obter_dre({"mes": [mes_ant]})
            dre_cur = dre_service.obter_dre({"mes": [mes_atual]})
            r_ant = dre_ant["resumo"]
            r_cur = dre_cur["resumo"]

            lines.extend([
                f"### 1.3 DRE Gerencial Oficial (`{mes_ant}` fechado + `{mes_atual}` parcial)",
                "",
                "| Indicador DRE | " + mes_ant + " (Fechado) | " + mes_atual + " (Parcial) |",
                "|---|---:|---:|",
                f"| Pedidos validos / liquidados | {r_ant['pedidos_validos']} / {r_ant['liquidados_qtd']} | {r_cur['pedidos_validos']} / {r_cur['liquidados_qtd']} |",
                f"| 1. Receita Bruta (liquidados) | {brl(r_ant['receita_bruta_rs'])} | {brl(r_cur['receita_bruta_rs'])} |",
                f"| 3. Receita Operacional Liquida | {brl(r_ant['receita_operacional_liquida_rs'])} | {brl(r_cur['receita_operacional_liquida_rs'])} |",
                f"| 4.1-4.3 CMV Teorico (Fichas) | {brl(r_ant['cmv_rs'])} | {brl(r_cur['cmv_rs'])} |",
                f"| 4.4 Taxas de Entrega (Entregadores) | {brl(r_ant['custo_entregas_rs'])} | {brl(r_cur['custo_entregas_rs'])} |",
                f"| 5. Margem de Contribuicao | **{brl(r_ant['margem_contribuicao_rs'])}** ({pct(r_ant['margem_contribuicao_pct'])}) | **{brl(r_cur['margem_contribuicao_rs'])}** ({pct(r_cur['margem_contribuicao_pct'])}) |",
                f"| 6. Despesas com Pessoal (ja sem dupla contagem 4.4) | {brl(r_ant['despesas_pessoal_rs'])} | {brl(r_cur['despesas_pessoal_rs'])} |",
                f"| 8. Resultado Operacional (EBITDA) | {brl(r_ant['resultado_operacional_rs'])} | {brl(r_cur['resultado_operacional_rs'])} |",
                f"| **10. Lucro Liquido** | **{brl(r_ant['lucro_liquido_rs'])}** ({pct(r_ant['lucro_liquido_pct'])}) | **{brl(r_cur['lucro_liquido_rs'])}** ({pct(r_cur['lucro_liquido_pct'])}) |",
                "",
                f"**Benchmarks DRE ({mes_ant}):**",
                "",
            ])
            for b in dre_ant.get("benchmarks", []):
                tag = b["status"].upper()
                lines.append(f"- **[{tag}] {b['nome']}:** `{pct(b['valor_pct'])}` (meta `{b['faixa']}`) — {b['mensagem']}")
                if b["status"] in ("critico", "atencao"):
                    acoes_cand.append((
                        80 if b["status"] == "critico" else 65,
                        f"**Benchmark `{b['nome']}` em {tag} ({mes_ant}):** `{pct(b['valor_pct'])}` frente a meta `{b['faixa']}` — {b['mensagem']}"
                    ))
            lines.append("")

            # Saude dos dados / Prova dos Nove
            dias_pend_rows = con.execute(
                """
                SELECT p.dia_operacional,
                       SUM(CASE WHEN lower(ifnull(p.sales_channel,''))='ifood' THEN 1 ELSE 0 END) AS ifood_tot,
                       SUM(CASE WHEN lower(ifnull(p.sales_channel,''))='ifood' AND cpf.id IS NOT NULL THEN 1 ELSE 0 END) AS ifood_liq,
                       SUM(CASE WHEN lower(ifnull(p.sales_channel,'')) IN ('food99','99food','99') THEN 1 ELSE 0 END) AS f99_tot,
                       SUM(CASE WHEN lower(ifnull(p.sales_channel,'')) IN ('food99','99food','99') AND cpf.id IS NOT NULL THEN 1 ELSE 0 END) AS f99_liq
                  FROM cw_pedidos p
                  LEFT JOIN canal_pedidos_financeiro cpf ON cpf.cw_pedido_id = p.id
                 WHERE p.dia_operacional BETWEEN ? AND ?
                   AND lower(ifnull(p.status,'')) NOT IN ('canceled','cancelled','cancelado')
                   AND COALESCE(p.eh_lanche_equipe,0) = 0
                 GROUP BY p.dia_operacional
                 ORDER BY p.dia_operacional
                """,
                (ini_cur, fim_cur),
            ).fetchall()
            dias_falt_ifood = [r["dia_operacional"] for r in dias_pend_rows if int(r["ifood_tot"] or 0) > int(r["ifood_liq"] or 0)]
            dias_falt_99 = [r["dia_operacional"] for r in dias_pend_rows if int(r["f99_tot"] or 0) > int(r["f99_liq"] or 0)]

            stamp_file = OFFSITE_BACKUP_DIR / ".ultima_sincronizacao.txt"
            stamp_txt = stamp_file.read_text(encoding="utf-8").strip() if stamp_file.exists() else "nao encontrada"

            lines.extend([
                "### 1.4 Prova dos Nove & Saude da Base",
                "",
                f"- **Pedidos sem vinculo de ficha (`pendente_vinculo` na base inteira de `{total_validos_base}` pedidos):** `{pendentes_cmv_base}`",
                f"- **Lanche da equipe na semana (separado de vendas):** `{rc_cur['lanche_equipe']['qtd']}` pedido(s) · CMV `{brl(rc_cur['lanche_equipe']['cmv_rs'])}`",
                f"- **Dias com pedidos ainda sem planilha na semana:** iFood `{dias_falt_ifood or 'nenhum'}` · 99Food `{dias_falt_99 or 'nenhum'}`",
                f"- **Ultima sincronizacao off-site registrada no PC:** `{stamp_txt}`",
                *( [f"- **Alerta preventivo de disco:** {aviso_disco}"] if aviso_disco else [] ),
                "",
            ])
            if dias_falt_99 or dias_falt_ifood:
                acoes_cand.append((
                    85,
                    f"**Fechar conciliacao dos portais na semana:** ha pedidos sem planilha em 99Food (`{', '.join(dias_falt_99) or '0'}`) e/ou iFood (`{', '.join(dias_falt_ifood) or '0'}`)."
                ))

        # =====================================================================
        # BLOCO B — INSUMOS, FICHAS FORA DA META E FORNECEDORES (LIVRO IX 2:1)
        # =====================================================================
        if modo in ("insumos", "completo"):
            f_res = fichas_service.resumo()
            insumos_list = f_res.get("insumos", [])
            fichas_list = f_res.get("fichas", [])

            # Quantas fichas ativas usam cada insumo (direto na versao ativa)
            uso_rows = con.execute(
                """
                SELECT fi.insumo_id, COUNT(DISTINCT fv.ficha_id) AS fichas_qtd
                  FROM ficha_itens fi
                  JOIN ficha_versoes fv ON fv.id = fi.ficha_versao_id AND fv.ativa = 1
                  JOIN fichas f ON f.id = fv.ficha_id AND f.ativo = 1
                 WHERE fi.insumo_id IS NOT NULL
                 GROUP BY fi.insumo_id
                """
            ).fetchall()
            uso_map = {r["insumo_id"]: int(r["fichas_qtd"] or 0) for r in uso_rows}

            hoje_dt = dt.date.today()
            ins_ativos = [i for i in insumos_list if i.get("ativo", True)]
            com_data = []
            gt20 = 0
            gt30 = 0
            datas_vig = []
            for ins in ins_ativos:
                vd = str(ins.get("vigente_desde") or "").strip()
                idade = None
                if vd:
                    try:
                        d_vd = dt.date.fromisoformat(vd[:10])
                        idade = (hoje_dt - d_vd).days
                        datas_vig.append(vd[:10])
                        if idade >= 20:
                            gt20 += 1
                        if idade >= 30:
                            gt30 += 1
                    except ValueError:
                        pass
                com_data.append({
                    **ins,
                    "idade_dias": idade,
                    "fichas_qtd": uso_map.get(ins["id"], 0),
                })

            min_vd = min(datas_vig) if datas_vig else "—"
            max_vd = max(datas_vig) if datas_vig else "—"

            lines.extend([
                "---",
                "",
                "## 2. Revisao de Insumos, Fornecedores & Fichas Tecnicas",
                "",
                f"- **Insumos ativos:** `{len(ins_ativos)}` | **Vigencia mais antiga:** `{min_vd}` | **Mais recente:** `{max_vd}`",
                f"- **Cotacoes com `>= 20` dias desde a ultima atualizacao:** `{gt20}` (`{gt30}` com `>= 30` dias)",
                "",
                "### 2.1 Top 15 Insumos Mais Usados nas Fichas Ativas",
                "",
                "| Codigo | Insumo | Uso (Fichas) | Preco Vigente | Qtd Compra | Vigente Desde | Idade (dias) |",
                "|---|---|---:|---:|---|---|---:|",
            ])
            top_ins = sorted(
                com_data,
                key=lambda x: (-x["fichas_qtd"], -(x["idade_dias"] or 0), x["nome"]),
            )[:15]
            for ins in top_ins:
                idade_txt = str(ins["idade_dias"]) if ins["idade_dias"] is not None else "—"
                lines.append(
                    f"| `{ins['id']}` | {ins['nome']} | {ins['fichas_qtd']} | {brl(ins.get('preco_rs'))} | "
                    f"{ins.get('qtd_compra')} {ins.get('unidade')} | {ins.get('vigente_desde') or '—'} | {idade_txt} |"
                )
            lines.append("")

            if gt30 > 0:
                acoes_cand.append((
                    90,
                    f"**Atualizar cotacoes de insumos vencidas (`{gt30}` insumos com `>= 30` dias, desde `{min_vd}`):** priorizar os itens de maior impacto (queijo, farinha, calabresa, frango, caixas) usando `atualizar-insumos-monavi`."
                ))
            elif gt20 > 0:
                acoes_cand.append((
                    60,
                    f"**Programar revisao de precos de insumos (`{gt20}` itens entre 20 e 29 dias desde `{min_vd}`):** conferir notas recentes de fornecedores antes de fechar 30 dias."
                ))

            # Pagamentos recentes a fornecedores / insumos no extrato (ultimos 30 dias)
            de_extr = (hoje_dt - dt.timedelta(days=30)).isoformat()
            ext_rows = con.execute(
                """
                SELECT m.data_movimento, m.valor_centavos, m.descricao, m.observacao,
                       c.codigo AS cat_cod, c.nome AS cat_nome
                  FROM fin_extrato_movimentos m
                  LEFT JOIN fin_categorias_dre c ON c.id = m.categoria_id
                 WHERE m.data_movimento >= ?
                   AND COALESCE(m.eh_teste, 0) = 0
                   AND lower(ifnull(m.tipo, '')) = 'debito'
                 ORDER BY m.data_movimento DESC
                """,
                (de_extr,),
            ).fetchall()

            kw_re = re.compile(
                r"(atacad|assa[ií]|mercad|distribuidor|frio|latic|embal|ultragaz|supergas|queijo|farinha|frigor|hortifruti|ceasa|ambev|coca|suprimento|alimento)",
                re.IGNORECASE,
            )
            cats_ins = {
                "compra_insumos_alimentos",
                "compra_bebidas_sobremesas",
                "compra_embalagens_descartaveis",
                "gas_cozinha_glp",
            }
            forn_agg: dict[str, dict] = {}
            for er in ext_rows:
                desc = str(er["descricao"] or "")
                cat_cod = str(er["cat_cod"] or "").strip()
                if cat_cod:
                    if cat_cod not in cats_ins:
                        continue
                elif not kw_re.search(desc):
                    continue
                fav = normalize_favorecido(desc)
                entry = forn_agg.setdefault(fav, {"qtd": 0, "total_c": 0, "ult_data": str(er["data_movimento"]), "cat": er["cat_nome"] or "Sem categoria"})
                entry["qtd"] += 1
                entry["total_c"] += abs(int(er["valor_centavos"] or 0))
                if str(er["data_movimento"]) > entry["ult_data"]:
                    entry["ult_data"] = str(er["data_movimento"])

            lines.extend([
                f"### 2.2 Pagamentos Recentes de Insumos / Estoque no Extrato (ultimos 30 dias desde `{de_extr}`)",
                "",
            ])
            if forn_agg:
                lines.extend([
                    "| Fornecedor / Descricao | Categoria | Lancamentos | Total Pago | Ultima Compra |",
                    "|---|---|---:|---:|---|",
                ])
                for fav, info in sorted(forn_agg.items(), key=lambda kv: -kv[1]["total_c"])[:15]:
                    lines.append(
                        f"| {fav} | {info['cat']} | {info['qtd']} | {brl_c(info['total_c'])} | {info['ult_data']} |"
                    )
                lines.append("")
            else:
                lines.append("Nenhum pagamento de insumos/fornecedores classificado nos ultimos 30 dias.")
                lines.append("")

            # Fichas com CMV alto (> 35%) ou margem abaixo da meta (separando Cozinha vs Bebidas revendidas)
            bebida_re = re.compile(r"^(guaran[aá]|coca[- ]?cola|[aá]gua|suco|fanta|sprite|pepsi|kuat)\b", re.IGNORECASE)
            cozinha_alerta = []
            bebidas_alerta = []
            for f in fichas_list:
                if not f.get("ativo"):
                    continue
                pv = float(f.get("preco_venda_rs") or 0.0)
                cmv_p = f.get("cmv_pct")
                alvo = float(f.get("margem_alvo") or 0.0)
                if pv <= 0 or cmv_p is None:
                    continue
                margem_real_pct = 100.0 - float(cmv_p) - float(f.get("taxa_pct") or 0.0)
                alvo_pct = alvo * 100.0 if alvo <= 1.0 else alvo
                if float(cmv_p) > 35.0 or (alvo_pct > 0 and margem_real_pct < alvo_pct):
                    item_f = {
                        **f,
                        "margem_real_pct": margem_real_pct,
                        "alvo_pct": alvo_pct,
                    }
                    eh_bebida = (str(f.get("categoria") or "").strip().lower() == "bebida") or bool(bebida_re.search(str(f.get("nome") or "")))
                    if eh_bebida:
                        bebidas_alerta.append(item_f)
                    else:
                        cozinha_alerta.append(item_f)

            cozinha_alerta.sort(key=lambda x: -float(x.get("cmv_pct") or 0.0))
            bebidas_alerta.sort(key=lambda x: -float(x.get("cmv_pct") or 0.0))

            lines.extend([
                "### 2.3 Top 10 Fichas de Cozinha / Pizzas com Maior Pressao de CMV (> 35% ou abaixo da meta)",
                "",
            ])
            if cozinha_alerta:
                lines.extend([
                    "| Codigo | Ficha | Tamanho | Custo Total | Preco Venda | CMV % | Margem Real % | Alvo % |",
                    "|---|---|---|---:|---:|---:|---:|---:|",
                ])
                for fa in cozinha_alerta[:10]:
                    lines.append(
                        f"| `{fa['id']}` | {fa['nome']} | {fa.get('tamanho_base') or '—'} | "
                        f"{brl(fa.get('custo_total_rs'))} | {brl(fa.get('preco_venda_rs'))} | "
                        f"**{pct(fa.get('cmv_pct'))}** | {pct(fa.get('margem_real_pct'))} | {pct(fa.get('alvo_pct'))} |"
                    )
                lines.append("")
                top_f = cozinha_alerta[0]
                if float(top_f.get("cmv_pct") or 0) >= 40.0:
                    acoes_cand.append((
                        75,
                        f"**Rever precificacao / ficha de cozinha com maior CMV ({top_f['id']} — {top_f['nome']}):** CMV teorico esta em **{pct(top_f['cmv_pct'])}** (custo {brl(top_f['custo_total_rs'])} vs venda {brl(top_f['preco_venda_rs'])})."
                    ))
            else:
                lines.append("Todas as fichas ativas de cozinha estao dentro da faixa de CMV <= 35% e margem alvo.")
                lines.append("")

            lines.extend([
                "### 2.4 Margem das Bebidas Revendidas (comparativo separado de cozinha)",
                "",
            ])
            if bebidas_alerta:
                lines.extend([
                    "| Codigo | Bebida | Custo Compra | Preco Venda | CMV % | Margem Real % | Alvo % |",
                    "|---|---|---:|---:|---:|---:|---:|",
                ])
                for fb in bebidas_alerta[:10]:
                    lines.append(
                        f"| `{fb['id']}` | {fb['nome']} | "
                        f"{brl(fb.get('custo_total_rs'))} | {brl(fb.get('preco_venda_rs'))} | "
                        f"{pct(fb.get('cmv_pct'))} | {pct(fb.get('margem_real_pct'))} | {pct(fb.get('alvo_pct'))} |"
                    )
                lines.append("")
            else:
                lines.append("Nenhuma bebida cadastrada fora da faixa de meta.")
                lines.append("")

        # =====================================================================
        # BLOCO C — TOP 3 ACOES RECOMENDADAS
        # =====================================================================
        acoes_sorted = sorted(acoes_cand, key=lambda x: -x[0])[:3]
        lines.extend([
            "---",
            "",
            "## 3. Top 3 Acoes Recomendadas (Conferencia antes das 18h)",
            "",
        ])
        if acoes_sorted:
            for idx, (_prio, txt) in enumerate(acoes_sorted, 1):
                lines.append(f"{idx}. {txt}")
        else:
            lines.append("1. Operacao dentro dos parametros saudaveis na janela analisada; manter acompanhamento semanal e checagem de insumos.")
        lines.extend([
            "",
            "> **Trava operacional:** este relatorio e estritamente somente leitura. Nenhuma alteracao de preco, promocao, cardapio ou Pix e executada sem sua aprovacao explicita.",
            "",
        ])
        return "\n".join(lines)
    finally:
        con.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Alerta Proativo Monavi (somente leitura).")
    parser.add_argument("--modo", choices=("semanal", "insumos", "completo"), default="completo")
    parser.add_argument("--fonte", choices=("vps", "backup"), default="vps")
    parser.add_argument("--dias", type=int, default=7)
    parser.add_argument("--salvar", type=str, default="")
    args = parser.parse_args()

    aviso_disco = check_disk_usage(Path(tempfile.gettempdir()))
    tmp_dir = Path(tempfile.mkdtemp(prefix="monavi_alerta_"))
    marker = tmp_dir / ".dellos-temporario"
    marker.write_text(
        f"dono=alerta_proativo_monavi.py\n"
        f"finalidade=Copia isolada somente leitura do banco para calculo de alertas\n"
        f"momento={dt.datetime.now().isoformat()}\n"
        f"caminho={tmp_dir}\n",
        encoding="utf-8",
    )

    try:
        db_copy, fonte_desc = acquire_db_copy(args.fonte, tmp_dir)
        report = build_report(db_copy, fonte_desc, args.modo, max(1, args.dias), aviso_disco=aviso_disco)
        if args.salvar:
            out_path = Path(args.salvar)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(report, encoding="utf-8")
            print(f"[OK] Relatorio salvo em: {out_path}")
        print(report)
        return 0
    finally:
        # Limpeza obrigatoria de copia temporaria (seguranca.md)
        import gc
        gc.collect()
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir, ignore_errors=False)
        if tmp_dir.exists():
            raise RuntimeError(f"Falha ao remover diretorio temporario: {tmp_dir}")


if __name__ == "__main__":
    raise SystemExit(main())
