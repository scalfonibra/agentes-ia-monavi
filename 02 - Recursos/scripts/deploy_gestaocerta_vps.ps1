# -*- coding: utf-8 -*-
# Script de deploy seguro Local (PC) -> VPS (Hostinger 189.24.7.6) para o ERP Gestao Certa
param(
    [string]$SourceDir = "E:\Banco de Dados Monavi\app",
    [string]$MirrorDir = "E:\Agentes IA Monavi\backup-vps\gestaocerta",
    [string]$SshKey = "C:\Users\Home\.ssh\monavi_vps_ed25519",
    [string]$VpsHost = "root@189.24.7.6",
    [switch]$SkipBackup,
    [switch]$SkipGitPush,
    [switch]$AllowDirty,
    [switch]$ForceHorarioOperacional,
    [int]$TestSimulatedHour = -1
)

$ErrorActionPreference = "Stop"

Write-Host "=== 1. VERIFICANDO HORARIO OPERACIONAL, GIT E SINTAXE LOCAL ===" -ForegroundColor Cyan
$hora = if ($TestSimulatedHour -ge 0) { $TestSimulatedHour } else { (Get-Date).Hour }
if (($hora -ge 18 -or $hora -lt 1) -and -not $ForceHorarioOperacional) {
    throw "BLOQUEADO: Horario operacional da Pizzaria Monavi (18h as 01h). Para autorizar deploy em emergencia, passe -ForceHorarioOperacional."
}

if (!(Test-Path $SourceDir)) {
    throw "Diretorio fonte nao encontrado: $SourceDir"
}

if (-not $AllowDirty) {
    $gitStatus = & git -C $SourceDir status --short
    if ($gitStatus) {
        throw "BLOQUEADO: Existem alteracoes nao comitadas em $SourceDir. Faca commit antes do deploy (ou use -AllowDirty)."
    }
}

python -c "
import pathlib, py_compile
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
$scpExit = $LASTEXITCODE
Remove-Item $tmpTar -Force -ErrorAction SilentlyContinue
if ($scpExit -ne 0) { throw "Falha ao enviar pacote via SCP para a VPS." }

Write-Host "`n=== 4. APLICANDO ATUALIZACAO E VALIDANDO HEALTHCHECK NA VPS ===" -ForegroundColor Cyan
$remoteCmd = @'
set -e
tar --warning=no-unknown-keyword -xzf /tmp/gestaocerta_deploy.tar.gz -C /opt/gestaocerta/app
rm -f /tmp/gestaocerta_deploy.tar.gz
chown -R gestaocerta:gestaocerta /opt/gestaocerta/app
chmod 755 /opt/gestaocerta/app/deploy/backup_diario.sh
systemctl restart gestaocerta.service
sleep 2
STATUS=$(systemctl is-active gestaocerta.service)
if [ "$STATUS" != "active" ]; then
    echo "ERRO: gestaocerta.service esta $STATUS" >&2
    exit 1
fi
HTTP_LOCAL=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8770/)
if [ "$HTTP_LOCAL" != "200" ]; then
    echo "ERRO: Healthcheck local retornou HTTP $HTTP_LOCAL" >&2
    exit 1
fi
echo "Healthcheck VPS OK (service=$STATUS, http_local=$HTTP_LOCAL)"
'@
$remoteCmdUnix = $remoteCmd.Replace("`r`n", "`n")
$remoteCmdUnix | & ssh -i $SshKey -o BatchMode=yes -o ConnectTimeout=10 $VpsHost "bash -s"
if ($LASTEXITCODE -ne 0) { throw "Erro na aplicacao ou healthcheck interno na VPS!" }

Write-Host "`n=== 5. VALIDANDO URL PUBLICA E SINCRONIZANDO GITHUB / ESPELHO ===" -ForegroundColor Cyan
$httpPublic = & curl.exe -s -o NUL -w "%{http_code}" --max-time 10 "https://app.gestaocerta.io/"
if ($httpPublic -ne "200") {
    throw "ALERTA: https://app.gestaocerta.io/ retornou HTTP $httpPublic!"
}
Write-Host "URL publica https://app.gestaocerta.io/ -> HTTP $httpPublic OK" -ForegroundColor Green

# Atualiza a copia descompactada que o Brave da loja ja utiliza.
$chatInstalado = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'Downloads/Extensao_Chat_Monavi'
$chatFonte = Join-Path $SourceDir 'extensao_chat'
$manifestLocal = Join-Path $chatInstalado 'manifest.json'
if (Test-Path -LiteralPath $manifestLocal -PathType Leaf) {
    $nomeLocal = (Get-Content -Raw -Encoding UTF8 -LiteralPath $manifestLocal | ConvertFrom-Json).name
    $nomeFonte = (Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $chatFonte 'manifest.json') | ConvertFrom-Json).name
    if ($nomeLocal -eq $nomeFonte) {
        foreach ($arquivo in (Get-ChildItem -LiteralPath $chatFonte -File | Sort-Object { $_.Name -eq 'manifest.json' })) {
            $destino = Join-Path $chatInstalado $arquivo.Name
            Copy-Item -LiteralPath $arquivo.FullName -Destination $destino -Force
            if ((Get-FileHash -LiteralPath $destino).Hash -ne (Get-FileHash -LiteralPath $arquivo.FullName).Hash) {
                throw "Falha ao conferir extensao local: $destino"
            }
        }
        Write-Host "Extensao da loja atualizada no disco. Clique em Atualizar no popup do Brave."
    }
}

if (-not $SkipGitPush -and -not $AllowDirty) {
    Write-Host "Sincronizando commit com GitHub (origin/main)..." -ForegroundColor Cyan
    & git -C $SourceDir push origin main --tags
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Aviso: falha no git push para origin (verifique chave SSH/credencial do GitHub). Deploy na VPS ja esta ativo."
    }
}

if (Test-Path $MirrorDir) {
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & git -C $MirrorDir fetch $SourceDir main:refs/remotes/local_source/main 2>$null
    & git -C $MirrorDir merge --ff-only refs/remotes/local_source/main 2>$null
    $ErrorActionPreference = $prevEap
}

Write-Host "`n=== DEPLOY CONCLUIDO E VALIDADO COM HTTP 200 OK ===" -ForegroundColor Green
