#!/usr/bin/env bash
set -euo pipefail

TMP_DIR="/tmp/dellos_restore_test_20261128"
mkdir -p "${TMP_DIR}"
cd "${TMP_DIR}"

LATEST_APP=$(ls -t /var/lib/gestaocerta/backups/app_*.db.gz | head -n 1)
LATEST_MASTER=$(ls -t /var/lib/gestaocerta/backups/master_*.db.gz | head -n 1)
LATEST_EMP=$(ls -t /var/lib/gestaocerta/backups/empresa_2_*.db.gz | head -n 1)

echo "=== TESTANDO RESTAURACAO DO BANCO PRINCIPAL ==="
echo "Arquivo: ${LATEST_APP}"
gzip -dc "${LATEST_APP}" > app_restore.db
APP_CHECK=$(sqlite3 app_restore.db "PRAGMA integrity_check;")
APP_TABLES=$(sqlite3 app_restore.db "SELECT count(*) FROM sqlite_master WHERE type='table';")
echo "Resultado APP: integridade=${APP_CHECK}, total_tabelas=${APP_TABLES}"

echo "=== TESTANDO RESTAURACAO DO BANCO MASTER ==="
echo "Arquivo: ${LATEST_MASTER}"
gzip -dc "${LATEST_MASTER}" > master_restore.db
MASTER_CHECK=$(sqlite3 master_restore.db "PRAGMA integrity_check;")
MASTER_TABLES=$(sqlite3 master_restore.db "SELECT count(*) FROM sqlite_master WHERE type='table';")
echo "Resultado MASTER: integridade=${MASTER_CHECK}, total_tabelas=${MASTER_TABLES}"

echo "=== TESTANDO RESTAURACAO DO BANCO EMPRESA_2 ==="
echo "Arquivo: ${LATEST_EMP}"
gzip -dc "${LATEST_EMP}" > emp_restore.db
EMP_CHECK=$(sqlite3 emp_restore.db "PRAGMA integrity_check;")
EMP_TABLES=$(sqlite3 emp_restore.db "SELECT count(*) FROM sqlite_master WHERE type='table';")
echo "Resultado EMPRESA_2: integridade=${EMP_CHECK}, total_tabelas=${EMP_TABLES}"

cd /tmp
rm -rf "${TMP_DIR}"
echo "=== TESTE DE RESTAURACAO CONCLUIDO COM SUCESSO ==="
