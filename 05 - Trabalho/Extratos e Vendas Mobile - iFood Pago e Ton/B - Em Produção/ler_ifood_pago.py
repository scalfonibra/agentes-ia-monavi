# -*- coding: utf-8 -*-
import json
import re
import subprocess
import sys
import time
from pathlib import Path

AD = r"C:\Users\Home\.t3\userdata\device\targets\t3-f6b793d27bb02be01bcc7d3a\agent-device.cmd"
OUT_DIR = Path(r"E:\Agentes IA Monavi\05 - Trabalho\Extratos e Vendas Mobile - iFood Pago e Ton\B - Em Produção")
OUT_DIR.mkdir(parents=True, exist_ok=True)

RX_DATE = re.compile(r'\[text\]\s+"(\d{2}/\d{2}/\d{4})"')
RX_SALDO = re.compile(r'\[text\]\s+"Saldo do dia:\s*([^"]+)"')
RX_ITEM = re.compile(r'\[group\]\s+"([^"]+)"')
RX_VAL = re.compile(r'([+-])\s*R\$\s*([\d.]+,\d{2})')

def run_ad(*args):
    p = subprocess.run([AD, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    return p.returncode, p.stdout + "\n" + p.stderr

pages = []
current_date = None
stop_date_reached = False

for step in range(45):
    rc, out = run_ad("snapshot")
    lines = out.splitlines()
    page_items = []
    dates_seen = []
    for ln in lines:
        m_d = RX_DATE.search(ln)
        if m_d:
            d = m_d.group(1)
            dates_seen.append(d)
            page_items.append({"kind": "date", "date": d})
            continue
        m_s = RX_SALDO.search(ln)
        if m_s:
            page_items.append({"kind": "saldo", "saldo": m_s.group(1).replace("\u00a0", " ")})
            continue
        m_i = RX_ITEM.search(ln)
        if m_i:
            txt = m_i.group(1).replace("\u00a0", " ").strip()
            if RX_VAL.search(txt):
                page_items.append({"kind": "item", "raw": txt})

    pages.append({"step": step, "dates": dates_seen, "entries": page_items})
    print(f"Step {step:02d}: dates={dates_seen} | items={sum(1 for x in page_items if x['kind']=='item')}", flush=True)

    # Parar se todas as datas vistas nesta tela forem anteriores a outubro/2026 (ex.: setembro/2026)
    if dates_seen:
        parsed = []
        for d in dates_seen:
            dd, mm, yyyy = map(int, d.split("/"))
            parsed.append((yyyy, mm, dd))
        if max(parsed) < (2026, 10, 1):
            print("Atingiu datas anteriores a 01/10/2026. Parando.", flush=True)
            stop_date_reached = True
            break

    rc_s, out_s = run_ad("scroll", "down", "0.65")
    if "at-edge" in out_s or "scroll_no_progress" in out_s:
        print(f"Fim da rolagem detectado no step {step}: {out_s.strip()[:120]}", flush=True)
        # Ler última tela após encostar no fim
        rc2, out2 = run_ad("snapshot")
        last_items = []
        last_dates = []
        for ln in out2.splitlines():
            m_d = RX_DATE.search(ln)
            if m_d:
                last_dates.append(m_d.group(1))
                last_items.append({"kind": "date", "date": m_d.group(1)})
            elif RX_ITEM.search(ln):
                txt = RX_ITEM.search(ln).group(1).replace("\u00a0", " ").strip()
                if RX_VAL.search(txt):
                    last_items.append({"kind": "item", "raw": txt})
        pages.append({"step": step + 1, "dates": last_dates, "entries": last_items})
        break
    time.sleep(0.35)

out_file = OUT_DIR / "extrato_ifood_pago_raw_pages.json"
out_file.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Salvo {len(pages)} telas em {out_file}", flush=True)
