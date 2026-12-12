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
$remoteList = & ssh -i $SSH_KEY -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new $VPS_HOST "for p in ${VPS_BACKUP_DIR}/*.db.gz ${VPS_BACKUP_DIR}/pg_*.dump; do [ -f `"`$p`" ] || continue; sz=`$(stat -c '%s' `"`$p`"); sha=`$(sha256sum `"`$p`" | awk '{print `$1}'); printf '%s|%s|%s\n' `"`$p`" `"`$sz`" `"`$sha`"; done"
if ($LASTEXITCODE -ne 0) { throw "Falha ao listar backups na VPS via SSH." }

$novos = 0
$expectedSha = @{}
foreach ($line in $remoteList) {
    if (-not $line -or -not $line.Contains("|")) { continue }
    $parts = $line.Split("|")
    if ($parts.Count -lt 3) { continue }
    $remotePath = $parts[0].Trim()
    $remoteSize = [int64]$parts[1].Trim()
    $remoteSha = $parts[2].Trim().ToLowerInvariant()
    $fileName = [System.IO.Path]::GetFileName($remotePath)
    $localPath = Join-Path $DEST_DIR $fileName
    $expectedSha[$fileName] = $remoteSha

    $precisaBaixar = $true
    if (Test-Path $localPath) {
        $localSize = (Get-Item $localPath).Length
        if ($localSize -eq $remoteSize) {
            $localSha = (Get-FileHash -Path $localPath -Algorithm SHA256).Hash.ToLowerInvariant()
            if ($localSha -eq $remoteSha) {
                $precisaBaixar = $false
            }
        }
    }

    if ($precisaBaixar) {
        $localTmp = "$localPath.tmp"
        if (Test-Path $localTmp) { Remove-Item -Force $localTmp }
        Write-Host "Baixando: $fileName ($remoteSize bytes)..." -ForegroundColor Yellow
        & scp -i $SSH_KEY -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new "${VPS_HOST}:${remotePath}" "$localTmp"
        if ($LASTEXITCODE -ne 0) {
            if (Test-Path $localTmp) { Remove-Item -Force $localTmp }
            throw "Falha ao baixar $fileName via SCP."
        }
        $tmpSize = (Get-Item $localTmp).Length
        $tmpSha = (Get-FileHash -Path $localTmp -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($tmpSize -ne $remoteSize -or $tmpSha -ne $remoteSha) {
            Remove-Item -Force $localTmp
            throw "Checksum/tamanho divergente apos download de $fileName."
        }
        Move-Item -Force $localTmp $localPath
        $novos++
    }
}

Write-Host "`n=== 2. VALIDANDO INTEGRIDADE GZIP E PG_DUMP DOS BACKUPS NO PC ===" -ForegroundColor Cyan
python -c "
import gzip, pathlib
dest = pathlib.Path(r'$DEST_DIR')
files = sorted(dest.glob('*.db.gz'))
for f in files:
    with gzip.open(f, 'rb') as gz:
        while gz.read(65536):
            pass
print(f'Integridade gzip OK em {len(files)}/{len(files)} arquivos.')
"
if ($LASTEXITCODE -ne 0) { throw "Falha na verificacao de integridade gzip local!" }

$pgDumps = Get-ChildItem -Path $DEST_DIR -Filter "pg_*.dump" -File
$pgRestoreCmd = Get-Command pg_restore -ErrorAction SilentlyContinue
foreach ($dmp in $pgDumps) {
    if ($dmp.Length -lt 5) { throw "Dump PG vazio/truncado: $($dmp.Name)" }
    $fs = [System.IO.File]::OpenRead($dmp.FullName)
    try {
        $buf = New-Object byte[] 5
        $read = $fs.Read($buf, 0, 5)
        if ($read -lt 5 -or [System.Text.Encoding]::ASCII.GetString($buf) -ne "PGDMP") {
            throw "Assinatura PGDMP invalida em $($dmp.Name)"
        }
    } finally {
        $fs.Dispose()
    }
    if ($expectedSha.ContainsKey($dmp.Name)) {
        $shaAtual = (Get-FileHash -Path $dmp.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($shaAtual -ne $expectedSha[$dmp.Name]) {
            throw "SHA256 divergente em $($dmp.Name)"
        }
    }
    if ($pgRestoreCmd) {
        $prevEap = $ErrorActionPreference
        $ErrorActionPreference = "Continue"
        $listOut = (& $pgRestoreCmd.Source --list $dmp.FullName 2>&1 | Out-String)
        $listRc = $LASTEXITCODE
        if ($listRc -ne 0) {
            $ErrorActionPreference = $prevEap
            if ($listOut -match 'unsupported version') {
                Write-Warning "pg_restore local mais antigo que $($dmp.Name); integridade PGDMP/SHA256 confirmada."
                continue
            }
            throw "pg_restore --list falhou em $($dmp.Name): $listOut"
        }
        $restOut = (& $pgRestoreCmd.Source $dmp.FullName 2>&1 | Out-String)
        $restRc = $LASTEXITCODE
        $ErrorActionPreference = $prevEap
        if ($restRc -ne 0) {
            if ($restOut -match 'unsupported version') {
                Write-Warning "pg_restore local mais antigo que $($dmp.Name); integridade PGDMP/SHA256 confirmada."
                continue
            }
            throw "pg_restore completo falhou em $($dmp.Name): $restOut"
        }
    }
}
Write-Host ("Integridade pg_*.dump OK em {0}/{0} arquivos." -f $pgDumps.Count) -ForegroundColor Cyan

$files = Get-ChildItem -Path $DEST_DIR -File | Where-Object { $_.Name -like "*.db.gz" -or $_.Name -like "pg_*.dump" } | Sort-Object LastWriteTime -Descending
Set-Content -Path $STAMP_FILE -Value $HOJE -NoNewline
Write-Host "`nSincronizacao concluida: $novos arquivo(s) novo(s) baixado(s). Total local: $($files.Count) arquivos." -ForegroundColor Green
$files | Select-Object -First 10 Name, Length, LastWriteTime | Format-Table -AutoSize
