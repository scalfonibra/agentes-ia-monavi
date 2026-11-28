# -*- coding: utf-8 -*-
# Sincronizacao incremental segura de backups da VPS para o PC local (Off-site)
$ErrorActionPreference = "Stop"
$DEST_DIR = "E:\Agentes IA Monavi\backups-vps-offsite"
$SSH_KEY = "C:\Users\Home\.ssh\monavi_vps_ed25519"
$VPS_HOST = "root@189.24.7.6"
$VPS_BACKUP_DIR = "/var/lib/gestaocerta/backups"

if (!(Test-Path -Path $DEST_DIR)) {
    New-Item -ItemType Directory -Path $DEST_DIR -Force | Out-Null
}

Write-Host "=== 1. LISTANDO BACKUPS DISPONIVEIS NA VPS ===" -ForegroundColor Cyan
$remoteList = & ssh -i $SSH_KEY -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new $VPS_HOST "stat -c '%n|%s' ${VPS_BACKUP_DIR}/*.db.gz 2>/dev/null || true"
if ($LASTEXITCODE -ne 0) { throw "Falha ao listar backups na VPS via SSH." }

$novos = 0
foreach ($line in $remoteList) {
    if (-not $line -or -not $line.Contains("|")) { continue }
    $parts = $line.Split("|")
    $remotePath = $parts[0].Trim()
    $remoteSize = [int64]$parts[1].Trim()
    $fileName = [System.IO.Path]::GetFileName($remotePath)
    $localPath = Join-Path $DEST_DIR $fileName

    $precisaBaixar = $true
    if (Test-Path $localPath) {
        $localSize = (Get-Item $localPath).Length
        if ($localSize -eq $remoteSize) {
            $precisaBaixar = $false
        }
    }

    if ($precisaBaixar) {
        Write-Host "Baixando: $fileName ($remoteSize bytes)..." -ForegroundColor Yellow
        & scp -i $SSH_KEY -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new "${VPS_HOST}:${remotePath}" "$localPath"
        if ($LASTEXITCODE -ne 0) { throw "Falha ao baixar $fileName via SCP." }
        $novos++
    }
}

Write-Host "`n=== 2. VALIDANDO INTEGRIDADE GZIP DOS BACKUPS NO PC ===" -ForegroundColor Cyan
python -c "
import gzip, pathlib
dest = pathlib.Path(r'$DEST_DIR')
files = sorted(dest.glob('*.db.gz'))
for f in files:
    with gzip.open(f, 'rb') as gz:
        while gz.read(65536):
            pass
print(f'Integridade gzip OK em {len(files)}/ {len(files)} arquivos.')
"
if ($LASTEXITCODE -ne 0) { throw "Falha na verificacao de integridade gzip local!" }

$files = Get-ChildItem -Path $DEST_DIR -Filter "*.db.gz" | Sort-Object LastWriteTime -Descending
Write-Host "`nSincronizacao concluida: $novos arquivo(s) novo(s) baixado(s). Total local: $($files.Count) arquivos." -ForegroundColor Green
$files | Select-Object -First 10 Name, Length, LastWriteTime | Format-Table -AutoSize
