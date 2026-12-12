#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Coletor unificado e seguro de extratos e vendas no celular Android (T3 Device Panel).

Substitui scripts com caminhos e datas fixas para os 3 apps financeiros da Monavi:
  - ifood_pago : Pizzaria Monavi - Ifood (conta_id=14, com.movilepay / br.com.movilepay.banking.application)
  - ton_lourdes: Maria de Lourdes dos Santos Silva (conta_id=6, maquininha_id=2, user 0)
  - ton_galego : Francisco José da Silva (conta_id=5, maquininha_id=3, Dual App XSpace user 999)

Regras de segurança integradas:
  1. Auto-detecta o `agent-device.cmd` ativo (ou usa `--cmd`).
  2. Consulta no banco da VPS em modo `?mode=ro` a última data importada (`MAX(data_movimento)`)
     de cada conta para rolar apenas o necessário.
  3. Trava Anti-Dual-App: em `ton_galego`, NUNCA executa `open br.com.stone.ton` (que
     reabriria a instância `user 0` de Ton Lourdes); valida explicitamente o nome
     `Francisco José da Silva` no snapshot e aborta se detectar `Maria de Lourdes`.
  4. Prova Matemática de Saldo Diário: exige erro `R$ 0,00` entre saldo inicial/final
     e soma dos movimentos (tratando itens `"Retenção"` sem sinal no accessibility label
     do iFood Pago e descartando linhas cortadas sem título).
  5. Permite importar via backup prévio na VPS (`--importar`) apenas quando `erro == 0`
     e encerrar a sessão do celular com `--fechar-conexao`.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess
import sys
import time

TARGETS_DIR = Path(r"C:\Users\Home\.t3\userdata\device\targets")
OUT_DIR = Path(r"E:\Agentes IA Monavi\05 - Trabalho\Extratos e Vendas Mobile - iFood Pago e Ton\B - Em Produção")
VPS_HOST = "root@189.24.7.6"
DB_PATH = "/var/lib/gestaocerta/db/monavi_novo.db"
BACKUP_DIR = "/var/backups/gestaocerta"
BACKEND_DIR = "/opt/gestaocerta/app/backend"
VENV_PY = "/opt/gestaocerta/venv/bin/python"
DEVICE_ID_PADRAO = "LZVOOB7HVSKFZDHU"

CONTAS_APP = {
    "ifood_pago": {
        "conta_id": 14,
        "maquininha_id": None,
        "package": "br.com.movilepay.banking.application",
        "nome_conta": "Pizzaria Monavi - Ifood",
        "esperar_nome": None,
        "bloqueia_open": False,
    },
    "ton_lourdes": {
        "conta_id": 6,
        "maquininha_id": 2,
        "package": "br.com.stone.ton",
        "nome_conta": "Maria de Lourdes dos Santos Silva",
        "esperar_nome": "Maria de Lourdes",
        "bloqueia_open": False,
    },
    "ton_galego": {
        "conta_id": 5,
        "maquininha_id": 3,
        "package": "br.com.stone.ton",
        "nome_conta": "Francisco José da Silva",
        "esperar_nome": "Francisco José da Silva",
        "bloqueia_open": True,
    },
}

MESES_PT = {
    "jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
    "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12,
}

RX_IFOOD_DATE = re.compile(r'\[text\]\s+"(\d{2}/\d{2}/\d{4})"')
RX_SALDO_DIA = re.compile(r'\[text\]\s+"Saldo do dia:\s*([^"]+)"')
RX_IFOOD_GROUP = re.compile(r'\[group\]\s+"([^"]+)"')
RX_IFOOD_VAL = re.compile(r'([+-])\s*R\$\s*([\d.]+,\d{2})')

RX_TON_DATE = re.compile(r'\[text\]\s+"(\d{1,2})\s+(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)\s+(\d{4})"', re.I)
RX_TON_BTN = re.compile(r'\[(?:button|group)\]\s+"([^"]+)"')
RX_TON_VAL = re.compile(r'([+-]?)\s*R\$\s*([\d.]+,\d{2})')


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


def _rodar_ssh_python(script: str) -> tuple[int, str, str]:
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
        input=script,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=60,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def encontrar_agent_device_cmd(cmd_explicit: str | None = None) -> Path:
    """Retorna o caminho de agent-device.cmd ativo no T3 Device Panel."""
    if cmd_explicit:
        p = Path(cmd_explicit)
        if not p.is_file():
            raise FileNotFoundError(f"agent-device.cmd nao encontrado em: {p}")
        return p
    if not TARGETS_DIR.is_dir():
        raise FileNotFoundError(f"Pasta de targets do T3 Device nao existe: {TARGETS_DIR}. Rode device_open primeiro.")
    candidatos = sorted(
        TARGETS_DIR.glob("*/agent-device.cmd"),
        key=lambda x: x.stat().st_mtime,
        reverse=True,
    )
    if not candidatos:
        raise FileNotFoundError(f"Nenhum agent-device.cmd ativo encontrado em {TARGETS_DIR}. Chame device_open antes.")
    return candidatos[0]


def run_ad(cmd_path: Path, *args: str, timeout: int = 35) -> tuple[int, str]:
    proc = subprocess.run(
        [str(cmd_path), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )
    return proc.returncode, (proc.stdout + "\n" + proc.stderr).strip()


def consultar_ultimas_datas_vps() -> dict[int, str | None]:
    """Consulta MAX(data_movimento) em leitura no banco ativo da VPS para contas 14, 6 e 5."""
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
res = {{}}
with db.leitura() as con:
    for cid in (14, 6, 5):
        row = con.execute(
            "SELECT MAX(data_movimento) FROM fin_extrato_movimentos WHERE conta_id = ? AND COALESCE(eh_teste,0) = 0",
            (cid,),
        ).fetchone()
        res[cid] = row[0] if row and row[0] else None
print(json.dumps(res))
'''
    rc, out, err = _rodar_ssh_python(script)
    if rc != 0:
        raise RuntimeError(f"Falha ao consultar ultimas datas na VPS: {err or out}")
    dados = json.loads(out.strip().splitlines()[-1])
    return {int(k): v for k, v in dados.items()}


def _centavos_brl(texto: str) -> int:
    s = texto.replace("R$", "").replace("\u00a0", "").replace(" ", "").strip()
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    return int(round(float(s) * 100))


def _deduplicar_paginas(pages: list[dict]) -> list[dict]:
    stream: list[dict] = []
    for p in pages:
        ents = p["entries"]
        if not stream:
            stream.extend(ents)
            continue
        max_ov = min(len(stream), len(ents))
        ov = 0
        for k in range(max_ov, 0, -1):
            if stream[-k:] == ents[:k]:
                ov = k
                break
        stream.extend(ents[ov:])
    return stream


def _checar_tela_ton(cmd_path: Path, app_key: str) -> tuple[bool, str]:
    cfg = CONTAS_APP[app_key]
    if not cfg["bloqueia_open"]:
        rc_o, out_o = run_ad(cmd_path, "open", cfg["package"])
        if rc_o != 0:
            return False, f"Falha ao abrir {cfg['package']}: {out_o}"
        time.sleep(1.5)

    _, snap = run_ad(cmd_path, "snapshot", "--force-full")
    if "Entrar" in snap and "Sua sessão expirou" in snap:
        return False, f"Sessao expirada em {app_key}. Peca ao Leonardo para refazer o login no celular."

    if app_key == "ton_galego":
        if "Maria de Lourdes" in snap:
            return False, (
                "BLOQUEIO ANTI-DUAL-APP: A tela atual pertence a 'Maria de Lourdes' (Ton Lourdes, user 0), "
                "nao ao 'Francisco José da Silva' (Ton Galego / Dual App XSpace). "
                "NUNCA rode 'open br.com.stone.ton' para Ton Galego; peca ao Leonardo para abrir a conta duplicada."
            )
        if "Francisco José" not in snap and "Extrato" not in snap and "Dinheiro na carteira" not in snap:
            return False, (
                "Ton Galego (Francisco José da Silva) nao detectado na tela atual. "
                "Peca ao Leonardo para abrir a Ton duplicada do Francisco no celular."
            )
    return True, snap


def _abrir_extrato_se_na_home(cmd_path: Path, app_key: str, snap_atual: str) -> None:
    if app_key == "ifood_pago":
        m = re.search(r'@(\S+)\s+\[[^\]]+\]\s+"[^"]*Ver extrato[^"]*"', snap_atual, re.I)
        if m:
            run_ad(cmd_path, "press", f"@{m.group(1)}", "--settle")
            time.sleep(2.5)
    else:
        m = re.search(r'@(\S+)\s+\[[^\]]+\]\s+"Dinheiro na carteira[^"]*Extrato[^"]*"', snap_atual, re.I)
        if m:
            run_ad(cmd_path, "press", f"@{m.group(1)}", "--settle")
            time.sleep(3.0)


def _eh_titulo_vazio_ifood(raw_txt: str) -> bool:
    """Detecta itens cortados no topo do scroll sem titulo antes do valor (ex.: '- R$ 116,18')."""
    sem_val = RX_IFOOD_VAL.sub("", raw_txt).strip(" ,;-")
    return not sem_val


def _extrair_ifood_pago(cmd_path: Path, desde_iso: str, max_steps: int = 45) -> dict:
    run_ad(cmd_path, "open", CONTAS_APP["ifood_pago"]["package"])
    time.sleep(1.8)
    _, snap0 = run_ad(cmd_path, "snapshot", "--force-full")
    if "Entrar" in snap0 and ("Ver extrato" not in snap0 and "Saldo do dia" not in snap0):
        raise RuntimeError("iFood Pago pediu login ('Entrar'). Solicite ao Leonardo para destravar no celular.")

    _abrir_extrato_se_na_home(cmd_path, "ifood_pago", snap0)

    # Data limite para capturar tambem o dia anterior e fechar a prova de saldo
    dt_lim = (datetime.strptime(desde_iso, "%Y-%m-%d") - timedelta(days=5)).strftime("%Y-%m-%d")
    pages: list[dict] = []

    for step in range(max_steps):
        _, out = run_ad(cmd_path, "snapshot", "--force-full")
        page_items: list[dict] = []
        dates_iso: list[str] = []
        for ln in out.splitlines():
            md = RX_IFOOD_DATE.search(ln)
            if md:
                dd, mm, yyyy = md.group(1).split("/")
                iso = f"{yyyy}-{mm}-{dd}"
                dates_iso.append(iso)
                page_items.append({"kind": "date", "iso": iso, "date_br": md.group(1)})
                continue
            ms = RX_SALDO_DIA.search(ln)
            if ms:
                page_items.append({"kind": "saldo", "saldo": ms.group(1).replace("\u00a0", " ").strip()})
                continue
            mg = RX_IFOOD_GROUP.search(ln)
            if mg:
                txt = mg.group(1).replace("\u00a0", " ").strip()
                if RX_IFOOD_VAL.search(txt) and not _eh_titulo_vazio_ifood(txt):
                    page_items.append({"kind": "item", "raw": txt})

        pages.append({"step": step, "dates": dates_iso, "entries": page_items})
        print(f"  [iFood Pago step {step:02d}] datas={sorted(set(dates_iso))} itens={sum(1 for x in page_items if x['kind']=='item')}", flush=True)

        if dates_iso and max(dates_iso) < dt_lim:
            break
        _, out_s = run_ad(cmd_path, "scroll", "down", "0.45")
        if "at-edge" in out_s or "scroll_no_progress" in out_s:
            _, out_last = run_ad(cmd_path, "snapshot", "--force-full")
            last_items = []
            for ln in out_last.splitlines():
                md = RX_IFOOD_DATE.search(ln)
                if md:
                    dd, mm, yyyy = md.group(1).split("/")
                    last_items.append({"kind": "date", "iso": f"{yyyy}-{mm}-{dd}", "date_br": md.group(1)})
                elif RX_SALDO_DIA.search(ln):
                    last_items.append({"kind": "saldo", "saldo": RX_SALDO_DIA.search(ln).group(1).replace("\u00a0", " ").strip()})
                elif RX_IFOOD_GROUP.search(ln):
                    txt = RX_IFOOD_GROUP.search(ln).group(1).replace("\u00a0", " ").strip()
                    if RX_IFOOD_VAL.search(txt) and not _eh_titulo_vazio_ifood(txt):
                        last_items.append({"kind": "item", "raw": txt})
            pages.append({"step": step + 1, "dates": [], "entries": last_items})
            break
        time.sleep(0.35)

    stream = _deduplicar_paginas(pages)
    return _montar_e_provar_movimentos("ifood_pago", stream, desde_iso, eh_ifood=True)


def _extrair_ton(cmd_path: Path, app_key: str, desde_iso: str, max_steps: int = 40) -> dict:
    ok, snap_or_err = _checar_tela_ton(cmd_path, app_key)
    if not ok:
        raise RuntimeError(snap_or_err)

    _abrir_extrato_se_na_home(cmd_path, app_key, snap_or_err)
    dt_lim = (datetime.strptime(desde_iso, "%Y-%m-%d") - timedelta(days=3)).strftime("%Y-%m-%d")
    pages: list[dict] = []

    for step in range(max_steps):
        _, out = run_ad(cmd_path, "snapshot", "--force-full")
        if app_key == "ton_galego" and "Maria de Lourdes" in out:
            raise RuntimeError("BLOQUEIO ANTI-DUAL-APP durante leitura do extrato: detectada tela da Maria de Lourdes.")
        entries: list[dict] = []
        dates_iso: list[str] = []
        for ln in out.splitlines():
            md = RX_TON_DATE.search(ln)
            if md:
                dd, mm_s, yyyy = int(md.group(1)), md.group(2).lower(), int(md.group(3))
                iso = f"{yyyy:04d}-{MESES_PT[mm_s]:02d}-{dd:02d}"
                dates_iso.append(iso)
                entries.append({"kind": "date", "iso": iso, "date_br": f"{dd:02d}/{MESES_PT[mm_s]:02d}/{yyyy:04d}"})
                continue
            ms = RX_SALDO_DIA.search(ln)
            if ms:
                entries.append({"kind": "saldo", "saldo": ms.group(1).replace("\u00a0", " ").strip()})
                continue
            mb = RX_TON_BTN.search(ln)
            if mb:
                txt = mb.group(1).replace("\u00a0", " ").strip()
                if "R$" in txt and any(
                    k in txt
                    for k in ("jade ", "Transferência", "Recebimento", "Dinheiro Guardado", "Cobrança", "Pagamento", "Pix", "Venda")
                ):
                    entries.append({"kind": "item", "raw": txt})

        pages.append({"step": step, "dates": dates_iso, "entries": entries})
        print(f"  [{app_key} step {step:02d}] datas={sorted(set(dates_iso))} itens={sum(1 for x in entries if x['kind']=='item')}", flush=True)

        if dates_iso and max(dates_iso) < dt_lim:
            break
        _, out_s = run_ad(cmd_path, "scroll", "down", "0.45")
        if "at-edge" in out_s or "scroll_no_progress" in out_s:
            break
        time.sleep(0.35)

    stream = _deduplicar_paginas(pages)
    return _montar_e_provar_movimentos(app_key, stream, desde_iso, eh_ifood=False)


def _montar_e_provar_movimentos(app_key: str, stream: list[dict], desde_iso: str, eh_ifood: bool) -> dict:
    cur_iso: str | None = None
    by_date: dict[str, list[dict]] = {}
    saldos: dict[str, int] = {}
    date_order: list[str] = []

    for e in stream:
        if e["kind"] == "date":
            cur_iso = e["iso"]
            if cur_iso not in by_date:
                by_date[cur_iso] = []
                date_order.append(cur_iso)
        elif e["kind"] == "saldo" and cur_iso and cur_iso not in saldos:
            saldos[cur_iso] = _centavos_brl(e["saldo"])
        elif e["kind"] == "item" and cur_iso:
            raw_t = e["raw"]
            rx = RX_IFOOD_VAL if eh_ifood else RX_TON_VAL
            m = rx.search(raw_t)
            if not m:
                continue
            sinal = "-" if m.group(1) == "-" else "+"
            val_c = _centavos_brl(m.group(2))
            sem_val = rx.sub("", raw_t)
            if eh_ifood:
                partes = [x.strip() for x in sem_val.split(",") if x.strip()]
                desc = ", ".join(partes)
            else:
                partes = [x.strip() for x in sem_val.split(",")]
                limpas = [x for x in partes if x and not x.lower().startswith("jade ")]
                desc = " - ".join(limpas) if limpas else raw_t.strip()
            if not desc:
                continue
            item = {"sinal": sinal, "valor_centavos": val_c, "descricao": desc}
            # Evita duplicar exatamente o mesmo item cortado na borda entre paginas
            if by_date[cur_iso] and by_date[cur_iso][-1] == item:
                continue
            by_date[cur_iso].append(item)

    erros_dias: list[dict] = []
    final_movs: list[dict] = []
    dias_validados: list[str] = []

    for idx, d in enumerate(date_order):
        if d < desde_iso:
            continue
        movs_d = by_date[d]
        s_cur = saldos.get(d)
        d_prev = date_order[idx + 1] if idx + 1 < len(date_order) else None
        s_prev = saldos.get(d_prev) if d_prev else None

        delta = sum(m["valor_centavos"] if m["sinal"] == "+" else -m["valor_centavos"] for m in movs_d)
        # Regra do iFood Pago: itens "Retencao" as vezes vêm marcados como '+' no label
        if eh_ifood and s_cur is not None and s_prev is not None and (s_cur - s_prev) != delta:
            candidatos_ret = [m for m in movs_d if m["sinal"] == "+" and "reten" in m["descricao"].lower()]
            if candidatos_ret:
                delta_corr = delta - 2 * sum(m["valor_centavos"] for m in candidatos_ret)
                if (s_cur - s_prev) == delta_corr:
                    for m in candidatos_ret:
                        m["sinal"] = "-"
                    delta = delta_corr

        status_prova = "sem_saldo_anterior"
        if s_cur is not None and s_prev is not None:
            esp = s_cur - s_prev
            if esp == delta:
                status_prova = "OK"
            else:
                status_prova = f"DIFF {(delta - esp)/100:+.2f}"
                erros_dias.append({"data": d, "delta": delta, "esperado": esp})

        dias_validados.append(f"{d}: {status_prova} ({len(movs_d)} movs)")
        yyyy, mm, dd = d.split("-")
        for m in movs_d:
            final_movs.append({"data": d, "data_br": f"{dd}/{mm}/{yyyy}", **m})

    hoje_s = datetime.now().strftime("%Y-%m-%d")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / f"extrato_{app_key}_{desde_iso}_a_{hoje_s}.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Data", "Descricao", "Valor"])
        for m in final_movs:
            v = m["valor_centavos"] / 100.0
            if m["sinal"] == "-":
                v = -v
            w.writerow([m["data_br"], m["descricao"], f"{v:.2f}".replace(".", ",")])

    return {
        "app": app_key,
        "conta_id": CONTAS_APP[app_key]["conta_id"],
        "desde": desde_iso,
        "csv_path": str(csv_path),
        "qtd_movimentos": len(final_movs),
        "erros_saldo": erros_dias,
        "dias_validados": dias_validados,
        "ok": len(erros_dias) == 0,
    }


def importar_csv_vps(conta_id: int, csv_path: Path, backup_feito: bool) -> dict:
    """Cria backup (se ainda nao feito nesta execucao) e importa via extrato_service na VPS."""
    raw_csv = csv_path.read_text(encoding="utf-8")
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    script = f'''
import json, os, shutil, subprocess, sys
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

import db, extrato_service

if not {str(backup_feito)}:
    os.makedirs("{BACKUP_DIR}", exist_ok=True)
    if db.eh_postgres():
        subprocess.run(
            ["pg_dump", "-Fc", "--no-owner", "--no-acl", db.pg_dsn(), "-f", "{BACKUP_DIR}/pre_mobile_{stamp}.dump"],
            check=True,
        )
    else:
        shutil.copy2(os.environ["DB_PATH"], "{BACKUP_DIR}/pre_mobile_{stamp}.db")

csv_bytes = {json.dumps(raw_csv)}.encode("utf-8")
res_imp = extrato_service.importar_extrato({int(conta_id)}, csv_bytes, {json.dumps(csv_path.name)}, "csv")
res_cls = extrato_service.auto_classificar_pendentes({{"conta_id": {int(conta_id)}}})
print(json.dumps({{"importacao": res_imp, "auto_classificacao": res_cls}}, ensure_ascii=False, default=str))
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
        input=script,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=90,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Erro ao importar CSV na VPS (conta {conta_id}): {proc.stderr or proc.stdout}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


def fechar_conexao_celular(cmd_path: Path | None) -> int:
    if cmd_path and cmd_path.is_file():
        rc, out = run_ad(cmd_path, "close")
        print(f"[MOBILE] agent-device close (rc={rc}): {out}")
    else:
        print("[MOBILE] Nenhum agent-device.cmd ativo para fechar.")
    print(
        f"LEMBRETE OBRIGATORIO: chame agora device_close(hostId='local', deviceId='{DEVICE_ID_PADRAO}', shutdown=false) "
        "e avise o Leonardo que a conexao foi encerrada com seguranca e o celular ja pode ser desligado."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    _configurar_utf8()
    ap = argparse.ArgumentParser(description="Coletor seguro de extratos mobile (iFood Pago, Ton Lourdes, Ton Galego).")
    ap.add_argument("--app", choices=("ifood_pago", "ton_lourdes", "ton_galego"), help="App especifico para ler.")
    ap.add_argument("--cmd", type=str, default=None, help="Caminho explicito do agent-device.cmd.")
    ap.add_argument("--desde", type=str, default=None, help="Data inicial YYYY-MM-DD (padrao: MAX(data_movimento) da VPS).")
    ap.add_argument("--max-steps", type=int, default=40, help="Maximo de passos de rolagem.")
    ap.add_argument("--importar", action="store_true", help="Importa na VPS com backup previo se erro de saldo == 0.")
    ap.add_argument("--checar-datas-vps", action="store_true", help="Apenas mostra MAX(data_movimento) das 3 contas na VPS (?mode=ro).")
    ap.add_argument("--fechar-conexao", action="store_true", help="Encerra sessao agent-device imediatamente.")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Imprime saida em JSON.")
    args = ap.parse_args(argv)

    if args.checar_datas_vps:
        datas = consultar_ultimas_datas_vps()
        if args.as_json:
            print(json.dumps(datas, ensure_ascii=False, indent=2))
        else:
            for cid, dt in datas.items():
                print(f"  conta_id={cid:2d}: ultima_data={dt}")
        return 0

    try:
        cmd_path = encontrar_agent_device_cmd(args.cmd)
    except FileNotFoundError as exc:
        if args.fechar_conexao:
            return fechar_conexao_celular(None)
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2

    if args.fechar_conexao:
        return fechar_conexao_celular(cmd_path)

    if not args.app:
        ap.error("Informe --app {ifood_pago,ton_lourdes,ton_galego}, --checar-datas-vps ou --fechar-conexao.")

    desde = args.desde
    if not desde:
        datas = consultar_ultimas_datas_vps()
        ult = datas.get(CONTAS_APP[args.app]["conta_id"])
        desde = ult or (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

    print(f"[MOBILE] Iniciando coleta de {args.app} (desde {desde}) usando {cmd_path.name}...")
    if args.app == "ifood_pago":
        res = _extrair_ifood_pago(cmd_path, desde, max_steps=args.max_steps)
    else:
        res = _extrair_ton(cmd_path, args.app, desde, max_steps=args.max_steps)

    if not res["ok"]:
        print(f"ERRO PROVA DE SALDO em {args.app}: {res['erros_saldo']}", file=sys.stderr)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        return 3

    if args.importar:
        if res["qtd_movimentos"] == 0:
            res["importacao"] = {"status": "nada_novo"}
        else:
            res["importacao"] = importar_csv_vps(
                res["conta_id"], Path(res["csv_path"]), backup_feito=False
            )

    if args.as_json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(
            f"[OK] {args.app} | movs={res['qtd_movimentos']} | erros={len(res['erros_saldo'])} | csv={res['csv_path']}"
        )
        for dv in res["dias_validados"]:
            print(f"   - {dv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
