# -*- coding: utf-8 -*-
# Sincronizacao incremental segura de backups da VPS para o PC local (Off-site)
$ErrorActionPreference = "Stop"
$DEST_DIR = "E:\Agentes IA Monavi\backups-vps-offsite"
$SSH_KEY = "C:\Users\Home\.ssh\monavi_vps_ed25519"
$VPS_HOST = "root@189.24.7.6"
$VPS_BACKUP_DIR = "/var/lib/gestaocerta/backups"
$STAMP_FILE = Join-Path $DEST_DIR ".ultima_sincronizacao.txt"
$HOJE = Get-Date -Format "yyyy-MM-dd"

if (!(Test-Path -Path $DEST_DIR)) {
    New-Item -ItemType Directory -Path $DEST_DIR -Force | Out-Null
}

if ((Test-Path $STAMP_FILE) -and ((Get-Content $STAMP_FILE -Raw).Trim() -eq $HOJE)) {
    Write-Host "Backup off-site ja sincronizado hoje ($HOJE). Saindo." -ForegroundColor Gray
    exit 0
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
Set-Content -Path $STAMP_FILE -Value $HOJE -NoNewline
Write-Host "`nSincronizacao concluida: $novos arquivo(s) novo(s) baixado(s). Total local: $($files.Count) arquivos." -ForegroundColor Green
$files | Select-Object -First 10 Name, Length, LastWriteTime | Format-Table -AutoSize
