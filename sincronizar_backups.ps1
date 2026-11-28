# Sincronizacao de backups da VPS para o PC local (Off-site)
$ErrorActionPreference = "Stop"
$DEST_DIR = "E:\Agentes IA Monavi\backups-vps-offsite"
$SSH_KEY = "C:\Users\Home\.ssh\monavi_vps_ed25519"
$VPS_HOST = "root@189.24.7.6"
$VPS_BACKUP_DIR = "/var/lib/gestaocerta/backups"

if (!(Test-Path -Path $DEST_DIR)) {
    New-Item -ItemType Directory -Path $DEST_DIR -Force | Out-Null
}

Write-Host "=== Sincronizando backups da VPS para o PC local ===" -ForegroundColor Cyan
Write-Host "Origem: ${VPS_HOST}:${VPS_BACKUP_DIR}/*.db.gz"
Write-Host "Destino: $DEST_DIR"

& scp -i $SSH_KEY -o StrictHostKeyChecking=accept-new "${VPS_HOST}:${VPS_BACKUP_DIR}/*.db.gz" "$DEST_DIR"

$files = Get-ChildItem -Path $DEST_DIR -Filter "*.db.gz" | Sort-Object LastWriteTime -Descending
Write-Host "`nBackups presentes no PC ($($files.Count) arquivos):" -ForegroundColor Green
$files | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
