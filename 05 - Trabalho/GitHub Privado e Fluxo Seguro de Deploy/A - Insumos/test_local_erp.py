# -*- coding: utf-8 -*-
import gzip
import os
import py_compile
import shutil
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

ERP_ROOT = Path(r"E:\Banco de Dados Monavi\app")
if not (ERP_ROOT / "backend" / "server.py").exists():
    ERP_ROOT = Path(r"E:\Agentes IA Monavi\backup-vps\gestaocerta")
BACKEND_DIR = ERP_ROOT / "backend"
BACKUPS_DIR = Path(r"E:\Agentes IA Monavi\backups-vps-offsite")

print("=== 1. VALIDANDO COMPILACAO PYTHON DE TODOS OS MODULOS DO ERP ===")
py_files = list(ERP_ROOT.glob("*.py")) + list(BACKEND_DIR.glob("*.py"))
for py_file in sorted(py_files):
    py_compile.compile(str(py_file), doraise=True)
print(f"Sucesso: {len(py_files)} arquivos Python compilados com 0 erros de sintaxe.")

print("\n=== 2. SUBINDO SERVIDOR LOCAL ISOLADO (PORTA 18770) COM COPIA DO BANCO ===")
with tempfile.TemporaryDirectory() as tmpdir:
    tmp_path = Path(tmpdir)
    db_dir = tmp_path / "db"
    db_dir.mkdir(parents=True, exist_ok=True)
    secrets_dir = tmp_path / "secrets"
    secrets_dir.mkdir(parents=True, exist_ok=True)

    app_gz = sorted(BACKUPS_DIR.glob("app_*.db.gz"))[-1]
    master_gz = sorted(BACKUPS_DIR.glob("master_*.db.gz"))[-1]

    app_db = db_dir / "monavi_novo.db"
    master_db = db_dir / "master.db"

    with gzip.open(app_gz, "rb") as f_in, open(app_db, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    with gzip.open(master_gz, "rb") as f_in, open(master_db, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)

    os.environ["DB_PATH"] = str(app_db)
    os.environ["MONAVI_DATA_DIR"] = str(tmp_path)
    os.environ["MONAVI_SECRETS_DIR"] = str(secrets_dir)
    os.environ["MONAVI_FRONTEND_DIR"] = str(ERP_ROOT / "frontend")
    os.environ["MONAVI_EXIGIR_SENHA_LEGADA"] = "0"
    os.environ["HOST"] = "127.0.0.1"
    os.environ["PORT"] = "18770"

    sys.path.insert(0, str(BACKEND_DIR))
    os.chdir(str(BACKEND_DIR))

    import master_service
    import server

    master_service.garantir_bootstrap()
    ThreadingHTTPServer.allow_reuse_address = True
    httpd = ThreadingHTTPServer(("127.0.0.1", 18770), server.Pedido)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    rotas = [
        "/",
        "/entregador.html",
        "/kds-despacho.html",
        "/kds-rotas.html",
        "/fiados.js",
        "/despacho.js",
        "/api/v1/auth/status",
    ]
    for rota in rotas:
        url = f"http://127.0.0.1:18770{rota}"
        with urlopen(url, timeout=5) as resp:
            body = resp.read()
            print(f"GET {rota:22s} -> HTTP {resp.status} ({len(body)} bytes)")
            assert resp.status == 200, f"Status inesperado em {rota}: {resp.status}"

    httpd.shutdown()
    httpd.server_close()

print("\n=== TESTE LOCAL DO ERP GESTAO CERTA CONCLUIDO COM 100% DE SUCESSO ===")
