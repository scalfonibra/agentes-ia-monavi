#!/usr/bin/env python3
"""
Coleta arquivos baixados pelo navegador compartilhado do T3 Code
(C:\\Users\\Home\\.t3\\userdata\\server-browser\\downloads) e/ou baixa URL direta
(ex.: 99Food signed URL) sem abrir janela 'Salvar como', identifica o portal
automaticamente, copia para 'E:\\Agentes IA Monavi\\Planilhas Monavi Entrada'
e executa consolidar_planilhas.py.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile

T3_DOWNLOADS = Path(r"C:\Users\Home\.t3\userdata\server-browser\downloads")
PASTA_ENTRADA = Path(r"E:\Agentes IA Monavi\Planilhas Monavi Entrada")
CONSOLIDADOR = Path(r"E:\Agentes IA Monavi\02 - Recursos\scripts\consolidar_planilhas.py")


def _detectar_tipo(raw: bytes) -> tuple[str, str]:
    """Retorna (prefixo_portal, extensao) a partir do conteudo do arquivo."""
    if raw[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                nomes = zf.namelist()
                if any(n.lower().endswith(".xlsx") for n in nomes):
                    return "99food", ".zip"
                if "xl/workbook.xml" in nomes or any(n.startswith("xl/") for n in nomes):
                    # E um .xlsx; identifica qual portal pelo texto interno
                    texto = ""
                    for n in ("xl/sharedStrings.xml", "xl/worksheets/sheet1.xml"):
                        if n in nomes:
                            texto += zf.read(n)[:20000].decode("utf-8", errors="ignore").lower()
                    if "id completo do pedido" in texto or "incentivo promocional do ifood" in texto:
                        return "ifood", ".xlsx"
                    if "tuna" in texto or "autorizador de pagamento" in texto:
                        return "tuna", ".xlsx"
                    if "userede" in texto or "taxa mdr" in texto or "extrato para simples confer" in texto:
                        return "rede", ".xlsx"
                    if "pluxee" in texto or "rede captura" in texto:
                        try:
                            import openpyxl
                            wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
                            ws = wb.active
                            tem_pago = False
                            for row in ws.iter_rows(values_only=True):
                                if any(str(c or "").strip().upper() == "PAGO" for c in row):
                                    tem_pago = True
                                    break
                            if not tem_pago:
                                return "pluxee_agendado", ".xlsx"
                        except Exception:
                            pass
                        return "pluxee", ".xlsx"
                    return "planilha", ".xlsx"
        except Exception:
            pass
        return "arquivo", ".zip"
    if raw[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        return "planilha", ".xls"
    return "planilha", ".csv"


def coletar_recentes(minutos: int, dry_run: bool = False) -> list[Path]:
    copiados: list[Path] = []
    if not T3_DOWNLOADS.is_dir():
        return copiados
    limite = time.time() - (minutos * 60)
    candidatos = [
        p for p in T3_DOWNLOADS.rglob("*")
        if p.is_file() and p.stat().st_size > 100 and p.stat().st_mtime >= limite
    ]
    candidatos.sort(key=lambda p: p.stat().st_mtime)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    vistos_hash: set[int] = set()
    for arq in candidatos:
        raw = arq.read_bytes()
        chave = hash((len(raw), raw[:512], raw[-512:]))
        if chave in vistos_hash:
            continue
        vistos_hash.add(chave)
        portal, ext = _detectar_tipo(raw)
        if portal == "pluxee_agendado":
            pasta_ag = PASTA_ENTRADA / "Pluxee_Agendados"
            destino = pasta_ag / f"pluxee_agendado_{stamp}_{arq.name[:8]}{ext}"
            print(f"[PLUXEE AGENDADO] <- {arq.name} ({len(raw)} bytes) -> Pluxee_Agendados/{destino.name} (aguardando liquidacao/taxa)")
            if not dry_run:
                pasta_ag.mkdir(parents=True, exist_ok=True)
                shutil.copy2(arq, destino)
            continue
        destino = PASTA_ENTRADA / f"{portal}_{stamp}_{arq.name[:8]}{ext}"
        print(f"[COLETA] {portal.upper()} <- {arq.name} ({len(raw)} bytes) -> {destino.name}")
        if not dry_run:
            PASTA_ENTRADA.mkdir(parents=True, exist_ok=True)
            shutil.copy2(arq, destino)
        copiados.append(destino)
    return copiados


def baixar_url_direta(url: str, prefixo: str = "99food") -> Path:
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    portal, ext = _detectar_tipo(raw)
    nome = f"{prefixo or portal}_{stamp}{ext}"
    destino = PASTA_ENTRADA / nome
    PASTA_ENTRADA.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(raw)
    print(f"[DOWNLOAD DIRETO] {portal.upper()} ({len(raw)} bytes) -> {destino}")
    return destino


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description="Coleta downloads do T3 e consolida no Gestão Certa.")
    parser.add_argument("--minutos", type=int, default=20, help="Janela em minutos para buscar downloads recentes no T3.")
    parser.add_argument("--url-99", type=str, default=None, help="URL assinada da 99Food para baixar direto sem janela Salvar Como.")
    parser.add_argument("--so-coletar", action="store_true", help="Apenas copia para Planilhas Monavi Entrada sem rodar consolidar_planilhas.py.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria copiado sem copiar nem consolidar.")
    args = parser.parse_args()

    if args.url_99 and not args.dry_run:
        baixar_url_direta(args.url_99, prefixo="99food")

    copiados = coletar_recentes(args.minutos, dry_run=args.dry_run)
    print(f"Total coletado do T3: {len(copiados)} arquivo(s).")

    if args.dry_run or args.so_coletar:
        return 0

    print("\n--- Executando consolidar_planilhas.py ---")
    proc = subprocess.run([sys.executable, str(CONSOLIDADOR)], check=False)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
