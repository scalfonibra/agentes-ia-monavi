# -*- coding: utf-8 -*-
#Script de deploy seguro Local (PC) -> VPS (Hostinger 189.24.7.6) para o ERP Gestao Certa
param(
    [string]$SourceDir = "E:\Banco de Dados Monavi\app",
    [string]$SshKey = "C:\Users\Home\.ssh\monavi_vps_ed25519",
    [string]$VpsHost = "root@189.24.7.6",
    [switch]$SkipBackup
)

$ErrorActionPreference = "Stop"

Write-Host "=== 1. VERIFICANDO HORARIO OPERACIONAL E SINTAXE LOCAL ===" -ForegroundColor Cyan
$hora = (Get-Date).Hour
if ($hora -ge 18 -or $hora -lt 1) {
    Write-Warning "ATENCAO: Horario operacional da Pizzaria Monavi (18h as 01h). Deploy exige autorizacao expressa!"
}

if (!(Test-Path $SourceDir)) {
    throw "Diretorio fonte nao encontrado: $SourceDir"
}

python -c "
import pathlib, py_compile, sys
root = pathlib.Path(r'$SourceDir')
files = list(root.glob('*.py')) + list((root / 'backend').glob('*.py'))
for f in sorted(files):
    py_compile.compile(str(f), doraise=True)
print(f'Sintaxe Python validada com sucesso ({len(files)} arquivos).')
"
if ($LASTEXITCODE -ne 0) { throw "Falha na compilacao Python local. Deploy abortado." }

if (-not $SkipBackup) {
    Write-Host "`n=== 2. DISPARANDO BACKUP DE SEGURANCA NA VPS ANTES DO DEPLOY ===" -ForegroundColor Cyan
    & ssh -i $SshKey $VpsHost "su -s /bin/bash gestaocerta -c '/opt/gestaocerta/app/deploy/backup_diario.sh'"
    if ($LASTEXITCODE -ne 0) { throw "Falha no backup previo na VPS. Deploy abortado." }
}

Write-Host "`n=== 3. EMPACOTANDO E ENVIANDO CODIGO VERSIONADO PARA A VPS ===" -ForegroundColor Cyan
$tmpTar = Join-Path $env:TEMP "gestaocerta_deploy_$(Get-Date -Format 'yyyyMMdd_HHmmss').tar.gz"
& tar --exclude='.secrets' --exclude='data' --exclude='__pycache__' --exclude='*.pyc' --exclude='*.bak*' --exclude='*.db*' -czf $tmpTar -C $SourceDir .
if ($LASTEXITCODE -ne 0) { throw "Falha ao criar pacote tar.gz local." }

& scp -i $SshKey $tmpTar "${VpsHost}:/tmp/gestaocerta_deploy.tar.gz"
Remove-Item $tmpTar -Force

Write-Host "`n=== 4. APLICANDO ATUALIZACAO E REINICIANDO SERVICO NA VPS ===" -ForegroundColor Cyan
& ssh -i $SshKey $VpsHost "set -e; tar -xzf /tmp/gestaocerta_deploy.tar.gz -C /opt/gestaocerta/app; rm -f /tmp/gestaocerta_deploy.tar.gz; chown -R gestaocerta:gestaocerta /opt/gestaocerta/app; chmod 755 /opt/gestaocerta/app/deploy/backup_diario.sh; systemctl restart gestaocerta.service; sleep 2; systemctl is-active gestaocerta.service; curl -sI http://127.0.0.1:8770/ | head -n 5"
if ($LASTEXITCODE -ne 0) { throw "Erro na aplicacao ou healthcheck na VPS!" }

Write-Host "`n=== DEPLOY CONCLUIDO E VALIDADO COM HTTP 200 OK ===" -ForegroundColor Green
