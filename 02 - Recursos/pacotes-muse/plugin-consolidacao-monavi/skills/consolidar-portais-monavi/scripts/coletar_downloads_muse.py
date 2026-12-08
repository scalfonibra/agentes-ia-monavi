#!/usr/bin/env python3
"""
Coletor universal de downloads dos 5 portais da Pizzaria Monavi para o Muse.

- Varre automaticamente as pastas de download recentes (Downloads do Windows,
  pasta de downloads do navegador do T3 e/ou --pasta-downloads customizada).
- Detecta o portal pelo conteudo binario (99Food .zip, iFood .xlsx mesmo quando
  baixado com extensao .zip, Rede .xlsx, Pluxee .xlsx, Tuna .csv/.xlsx).
- Faz triagem de Pluxee sem liquido apuravel (100% ANTECIPADO) para
  Pluxee_Agendados/ para evitar falso erro HTTP 400.
- Aceita --url-99 e --url-ifood para baixar diretamente URLs assinadas sem
  depender de dialogos "Salvar como".
- Chama consolidar_planilhas.py e (com --verificar) verificar_consolidacao_dia.py
  localizados na mesma pasta scripts/ deste pacote.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import io
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile

SCRIPTS_DIR = Path(__file__).resolve().parent
CONSOLIDADOR = SCRIPTS_DIR / "consolidar_planilhas.py"
VERIFICADOR = SCRIPTS_DIR / "verificar_consolidacao_dia.py"
PASTA_WINDOWS = Path(r"E:\Agentes IA Monavi\Planilhas Monavi Entrada")
PASTA_ENTRADA_PADRAO = PASTA_WINDOWS if PASTA_WINDOWS.exists() else (Path.home() / "monavi_planilhas_entrada")

PASTAS_DOWNLOAD_PADRAO = [
    Path.home() / "Downloads",
    Path.home() / "downloads",
    Path("/tmp"),
    Path.home() / ".t3" / "userdata" / "server-browser" / "downloads",
]

EXTENSOES_IGNORAR = {".crdownload", ".tmp", ".part", ".ini", ".lnk", ".bat", ".exe", ".msi", ".ps1", ".md", ".txt", ".json", ".png", ".jpg", ".jpeg", ".pdf"}


def _num_br(val: object) -> float | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if not s:
        return None
    s = re.sub(r"[R$\s]", "", s)
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def _pluxee_tem_liquido_apuravel(raw: bytes) -> bool:
    """Alinhado ao importador do Gestao Certa: aceita se houver TOTAL LIQUIDO > 0 ou linha PAGO."""
    try:
        import openpyxl  # type: ignore

        wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
        ws = wb[wb.sheetnames[0]]
        for r in range(1, min(ws.max_row + 1, 30)):
            vals = [ws.cell(r, c).value for c in range(1, min(ws.max_column + 1, 16))]
            joined = " ".join(str(v or "") for v in vals).upper()
            if "TOTAL LÍQUIDO" in joined or "TOTAL LIQUIDO" in joined:
                for v in reversed(vals):
                    num = _num_br(v)
                    if num is not None:
                        return num > 0.0
        for r in range(1, min(ws.max_row + 1, 120)):
            for c in range(1, min(ws.max_column + 1, 12)):
                v = str(ws.cell(r, c).value or "").strip().upper()
                if v == "PAGO":
                    return True
    except Exception:
        return True
    return False


def _detectar_tipo(raw: bytes) -> tuple[str | None, str]:
    """Identifica o portal pelo conteudo binario. Retorna (None, '') se nao for planilha dos 5 portais."""
    if raw[:2] == b"PK":
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                nomes = zf.namelist()
                if any(n.lower().endswith(".xlsx") for n in nomes):
                    # 99Food vem como .zip contendo _Dados do pedido(...).xlsx
                    if any("dados do pedido" in n.lower() or "order" in n.lower() for n in nomes):
                        return "99food", ".zip"
                    return None, ""
                if "xl/workbook.xml" in nomes or any(n.startswith("xl/") for n in nomes):
                    texto = ""
                    for n in ("xl/sharedStrings.xml", "xl/worksheets/sheet1.xml"):
                        if n in nomes:
                            texto += zf.read(n)[:30000].decode("utf-8", errors="ignore").lower()
                    if "id completo do pedido" in texto or "incentivo promocional do ifood" in texto:
                        return "ifood", ".xlsx"
                    if "tuna" in texto or "autorizador de pagamento" in texto:
                        return "tuna", ".xlsx"
                    if "userede" in texto or "taxa mdr" in texto or "extrato para simples confer" in texto:
                        return "rede", ".xlsx"
                    if "pluxee" in texto or "rede captura" in texto:
                        if not _pluxee_tem_liquido_apuravel(raw):
                            return "pluxee_agendado", ".xlsx"
                        return "pluxee", ".xlsx"
        except Exception:
            return None, ""
        return None, ""

    amostra_csv = raw[:8192].decode("utf-8", errors="ignore").lower()
    if "autorizador de pagamento" in amostra_csv or "tuna split" in amostra_csv:
        return "tuna", ".csv"
    return None, ""


def coletar_recentes(
    pastas: list[Path],
    pasta_entrada: Path,
    minutos: int,
    dry_run: bool = False,
) -> list[Path]:
    copiados: list[Path] = []
    limite = time.time() - (minutos * 60)
    candidatos: list[Path] = []
    for base in pastas:
        if not base.is_dir():
            continue
        # Em Downloads do usuario, evita varrer subpastas gigantes de projetos; no T3 varre recursivamente.
        it = base.rglob("*") if "server-browser" in str(base).lower() else base.glob("*")
        for p in it:
            if not p.is_file():
                continue
            if p.suffix.lower() in EXTENSOES_IGNORAR:
                continue
            try:
                st = p.stat()
            except OSError:
                continue
            if st.st_size > 200 and st.st_mtime >= limite:
                candidatos.append(p)

    candidatos.sort(key=lambda p: p.stat().st_mtime)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    vistos_hash: set[int] = set()

    for arq in candidatos:
        try:
            raw = arq.read_bytes()
        except OSError:
            continue
        chave = hash((len(raw), raw[:512], raw[-512:]))
        if chave in vistos_hash:
            continue
        portal, ext = _detectar_tipo(raw)
        if not portal:
            continue
        vistos_hash.add(chave)

        if portal == "pluxee_agendado":
            pasta_ag = pasta_entrada / "Pluxee_Agendados"
            destino = pasta_ag / f"pluxee_agendado_{stamp}_{arq.stem[:8]}{ext}"
            print(f"[PLUXEE AGENDADO] <- {arq.name} ({len(raw)} bytes) -> Pluxee_Agendados/{destino.name}")
            if not dry_run:
                pasta_ag.mkdir(parents=True, exist_ok=True)
                shutil.copy2(arq, destino)
            continue

        destino = pasta_entrada / f"{portal}_{stamp}_{arq.stem[:8]}{ext}"
        print(f"[COLETA] {portal.upper()} <- {arq} ({len(raw)} bytes) -> {destino.name}")
        if not dry_run:
            pasta_entrada.mkdir(parents=True, exist_ok=True)
            shutil.copy2(arq, destino)
        copiados.append(destino)

    return copiados


def baixar_url_direta(url: str, pasta_entrada: Path, prefixo: str) -> Path:
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    portal, ext = _detectar_tipo(raw)
    if not ext:
        ext = ".xlsx" if prefixo == "ifood" else ".zip"
    nome = f"{portal or prefixo}_{stamp}{ext}"
    destino = pasta_entrada / nome
    pasta_entrada.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(raw)
    print(f"[DOWNLOAD DIRETO] {(portal or prefixo).upper()} ({len(raw)} bytes) -> {destino}")
    return destino


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Coleta downloads dos 5 portais Monavi e consolida no Gestao Certa.")
    parser.add_argument("--minutos", type=int, default=60, help="Janela em minutos para buscar downloads recentes.")
    parser.add_argument("--pasta-downloads", type=Path, action="append", default=None, help="Pasta extra de downloads para varrer.")
    parser.add_argument("--pasta-entrada", type=Path, default=PASTA_ENTRADA_PADRAO, help="Pasta de entrada do consolidador.")
    parser.add_argument("--env", type=Path, default=None, help="Caminho alternativo para .env.gestaocerta.")
    parser.add_argument("--url-99", type=str, default=None, help="URL assinada da 99Food para baixar direto.")
    parser.add_argument("--url-ifood", type=str, default=None, help="URL assinada do e-mail do iFood (salva como .xlsx).")
    parser.add_argument("--so-coletar", action="store_true", help="Apenas coleta para a pasta de entrada sem consolidar.")
    parser.add_argument("--dry-run", action="store_true", help="Simula a coleta sem copiar nem consolidar.")
    parser.add_argument("--verificar", action="store_true", help="Executa verificar_consolidacao_dia.py apos consolidar.")
    parser.add_argument("--dia-alvo", type=str, default=None, help="Dia alvo AAAA-MM-DD repassado ao verificador.")
    args = parser.parse_args()

    pastas = list(PASTAS_DOWNLOAD_PADRAO)
    if args.pasta_downloads:
        pastas = list(args.pasta_downloads) + pastas

    if args.url_99 and not args.dry_run:
        baixar_url_direta(args.url_99, args.pasta_entrada, prefixo="99food")
    if args.url_ifood and not args.dry_run:
        baixar_url_direta(args.url_ifood, args.pasta_entrada, prefixo="ifood")

    copiados = coletar_recentes(pastas, args.pasta_entrada, args.minutos, dry_run=args.dry_run)
    print(f"Total coletado das pastas de download: {len(copiados)} arquivo(s).")

    if args.dry_run or args.so_coletar:
        return 0

    cmd_cons = [sys.executable, str(CONSOLIDADOR), "--pasta", str(args.pasta_entrada)]
    if args.env:
        cmd_cons += ["--env", str(args.env)]
    print("\n--- Executando consolidar_planilhas.py ---")
    rc = subprocess.run(cmd_cons, check=False).returncode

    if args.verificar and VERIFICADOR.is_file():
        cmd_ver = [sys.executable, str(VERIFICADOR)]
        if args.env:
            cmd_ver += ["--env", str(args.env)]
        if args.dia_alvo:
            cmd_ver += ["--dia-alvo", args.dia_alvo]
        print("\n--- Executando verificar_consolidacao_dia.py ---")
        vrc = subprocess.run(cmd_ver, check=False).returncode
        if vrc != 0:
            return vrc
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
