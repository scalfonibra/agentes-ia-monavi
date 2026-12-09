# -*- coding: utf-8 -*-
import argparse
import csv
import json
import re
import subprocess
import time
from pathlib import Path

AD = r"C:\Users\Home\.t3\userdata\device\targets\t3-f6b793d27bb02be01bcc7d3a\agent-device.cmd"
OUT_DIR = Path(r"E:\Agentes IA Monavi\05 - Trabalho\Extratos e Vendas Mobile - iFood Pago e Ton\B - Em Produção")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MESES = {
    "jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
    "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12,
}
RX_DATE = re.compile(r'\[text\]\s+"(\d{1,2})\s+(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)\s+(\d{4})"', re.I)
RX_SALDO = re.compile(r'\[text\]\s+"Saldo do dia:\s*([^"]+)"')
RX_BTN = re.compile(r'\[button\]\s+"([^"]+)"')
RX_VAL = re.compile(r'([+-]?)\s*R\$\s*([\d.]+,\d{2})')


def run_ad(*args):
    p = subprocess.run([AD, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    return p.returncode, p.stdout + "\n" + p.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nome", required=True, help="lourdes ou galego")
    ap.add_argument("--desde", required=True, help="YYYY-MM-DD (inclui esta data em diante)")
    ap.add_argument("--max-steps", type=int, default=40)
    args = ap.parse_args()

    pages = []
    for step in range(args.max_steps):
        rc, out = run_ad("snapshot", "--force-full")
        entries = []
        dates_iso = []
        for ln in out.splitlines():
            md = RX_DATE.search(ln)
            if md:
                dd, mm_s, yyyy = int(md.group(1)), md.group(2).lower(), int(md.group(3))
                iso = f"{yyyy:04d}-{MESES[mm_s]:02d}-{dd:02d}"
                dates_iso.append(iso)
                entries.append({"kind": "date", "iso": iso, "raw": md.group(0)})
                continue
            ms = RX_SALDO.search(ln)
            if ms:
                entries.append({"kind": "saldo", "saldo": ms.group(1).replace("\u00a0", " ").strip()})
                continue
            mb = RX_BTN.search(ln)
            if mb:
                txt = mb.group(1).replace("\u00a0", " ").strip()
                if "R$" in txt and ("jade " in txt or "Transferência" in txt or "Recebimento" in txt or "Dinheiro" in txt or "Pagamento" in txt or "Pix" in txt or "Venda" in txt):
                    entries.append({"kind": "item", "raw": txt})

        pages.append({"step": step, "dates": dates_iso, "entries": entries})
        print(f"Step {step:02d}: dates={dates_iso} | items={sum(1 for x in entries if x['kind']=='item')}", flush=True)

        if dates_iso and max(dates_iso) < args.desde:
            print(f"Atingiu datas anteriores a {args.desde}. Parando.", flush=True)
            break

        rc_s, out_s = run_ad("scroll", "down", "0.45")
        if "at-edge" in out_s or "scroll_no_progress" in out_s:
            print(f"Fim da rolagem no step {step}.", flush=True)
            break
        time.sleep(0.35)

    raw_path = OUT_DIR / f"extrato_ton_{args.nome}_raw.json"
    raw_path.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")

    # Unir páginas removendo sobreposição exata
    stream = []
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

    cur_iso = None
    by_date = {}
    saldos = {}
    date_order = []
    for e in stream:
        if e["kind"] == "date":
            cur_iso = e["iso"]
            if cur_iso not in by_date:
                by_date[cur_iso] = []
                date_order.append(cur_iso)
        elif e["kind"] == "saldo":
            if cur_iso and cur_iso not in saldos:
                v = e["saldo"].replace("R$", "").replace(" ", "")
                saldos[cur_iso] = int(round(float(v.replace(".", "").replace(",", ".")) * 100))
        elif e["kind"] == "item" and cur_iso:
            raw_t = e["raw"]
            m = RX_VAL.search(raw_t)
            if not m:
                continue
            sinal = "-" if m.group(1) == "-" else "+"
            val_c = int(round(float(m.group(2).replace(".", "").replace(",", ".")) * 100))
            # Limpar valor monetario antes do split para nao sobrar centavos na descricao
            sem_val = RX_VAL.sub("", raw_t)
            partes = [x.strip() for x in sem_val.split(",")]
            limpas = [x for x in partes if x and not x.lower().startswith("jade ")]
            desc = " - ".join(limpas) if limpas else raw_t
            by_date[cur_iso].append({
                "sinal": sinal,
                "valor_centavos": val_c,
                "descricao": desc,
            })

    print(f"\n=== PROVA MATEMATICA TON {args.nome.upper()} (>= {args.desde}) ===")
    final_movs = []
    erros = 0
    for idx, d in enumerate(date_order):
        if d < args.desde:
            continue
        movs_d = by_date[d]
        delta = sum(m["valor_centavos"] if m["sinal"] == "+" else -m["valor_centavos"] for m in movs_d)
        s_cur = saldos.get(d)
        d_prev = date_order[idx + 1] if idx + 1 < len(date_order) else None
        s_prev = saldos.get(d_prev) if d_prev else None
        ok_str = "?"
        if s_cur is not None and s_prev is not None:
            esp = s_cur - s_prev
            if esp == delta:
                ok_str = "OK"
            else:
                ok_str = f"DIFF {(delta - esp)/100:+.2f}"
                erros += 1
        print(f"  {d} ({len(movs_d):2d} movs) | delta={delta/100:+9.2f} | saldo={(s_cur or 0)/100:8.2f} | ant({d_prev})={(s_prev or 0)/100:8.2f} | {ok_str}")
        yyyy, mm, dd = d.split("-")
        for m in movs_d:
            final_movs.append({"data": d, "data_br": f"{dd}/{mm}/{yyyy}", **m})

    csv_path = OUT_DIR / f"extrato_ton_{args.nome}_{args.desde}_a_2026-12-09.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Data", "Descricao", "Valor"])
        for m in final_movs:
            v = m["valor_centavos"] / 100.0
            if m["sinal"] == "-":
                v = -v
            w.writerow([m["data_br"], m["descricao"], f"{v:.2f}".replace(".", ",")])
    print(f"\nTotal movs: {len(final_movs)} | Erros saldo: {erros} | CSV: {csv_path}")
    for i, m in enumerate(final_movs, 1):
        print(f"  {i:02d}. {m['data']} | {m['sinal']} R$ {m['valor_centavos']/100:8.2f} | {m['descricao']}")


if __name__ == "__main__":
    main()
