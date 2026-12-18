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
    [int]$TestSimulatedHour = -1,
    [ValidateSet('legado','core','atendimento','worker-ia','worker-integracoes','citadel','todos')]
    [string]$Servico = 'legado'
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
files = list(root.glob('*.py')) + list((root / 'backend').glob('*.py')) + list((root / 'deploy').glob('*.py'))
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
& tar --exclude='.git' --exclude='.secrets' --exclude='data' --exclude='__pycache__' --exclude='*.pyc' --exclude='*.bak*' --exclude='*.db*' -czf $tmpTar -C $SourceDir .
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
chmod 755 /opt/gestaocerta/app/deploy/backup_diario.sh /opt/gestaocerta/app/deploy/provisionar_postgres_vps.sh
if ! /opt/gestaocerta/venv/bin/python -c 'import psycopg, psycopg_pool' 2>/dev/null; then
    /opt/gestaocerta/venv/bin/pip install -q -r /opt/gestaocerta/app/requirements.txt
fi
'@
if ($Servico -eq 'legado') {
    $remoteCmd += "`n" + @'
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
} else {
    $cells = if ($Servico -in 'citadel','todos') {
        'core','atendimento','worker-ia','worker-integracoes'
    } else {
        $Servico.ToLowerInvariant()
    }
    $units = ($cells | ForEach-Object { "gc-$_.service" }) -join ' '
    if ($Servico -in 'citadel','todos') {
        $remoteCmd += "`n" + @'
cp -f /opt/gestaocerta/app/deploy/gc-*.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable gc-core.service gc-atendimento.service gc-worker-ia.service gc-worker-integracoes.service
if systemctl is-active --quiet gestaocerta.service; then systemctl stop gestaocerta.service; fi
systemctl disable gestaocerta.service 2>/dev/null || true
'@
    }
    $remoteCmd += "`nset -- $units`n" + @'
systemctl restart "$@"
sleep 2
for unit in "$@"; do
    systemctl is-active --quiet "$unit" || { echo "ERRO: $unit inativa" >&2; exit 1; }
    case "$unit" in
        gc-core.service) port=8770; modo_esp=core ;;
        gc-atendimento.service) port=8771; modo_esp=atendimento ;;
        *) continue ;;
    esac
    url="http://127.0.0.1:$port/api/v1/saude"
    ok_saude=0
    for tentativa in 1 2 3 4 5; do
        resp=$(curl -sS -w '\n%{http_code}' --max-time 3 "$url" 2>/dev/null) || resp=$'\n000'
        status=${resp##*$'\n'}
        body=${resp%$'\n'*}
        if [ "$status" = 200 ] && python3 -c 'import json, sys; d = json.loads(sys.argv[1]); sys.exit(0 if d.get("db_ok") is True and d.get("modo") == sys.argv[2] else 1)' "$body" "$modo_esp" 2>/dev/null; then
            ok_saude=1
            break
        fi
        sleep 1
    done
    if [ "$ok_saude" != 1 ]; then
        echo "ERRO: $url invalido para modo=$modo_esp" >&2
        exit 1
    fi
done
'@
    if ($Servico -in 'citadel','todos') {
        $remoteCmd += "`n" + @'
caddy_mudou=0
if [ -f /opt/gestaocerta/app/deploy/Caddyfile.citadel ] && ! cmp -s /opt/gestaocerta/app/deploy/Caddyfile.citadel /etc/caddy/Caddyfile; then
    caddy validate --config /opt/gestaocerta/app/deploy/Caddyfile.citadel --adapter caddyfile
    cp -n /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak.pre_citadel 2>/dev/null || true
    cp -f /opt/gestaocerta/app/deploy/Caddyfile.citadel /etc/caddy/Caddyfile
    caddy_mudou=1
fi
if [ "$caddy_mudou" = 1 ]; then
    systemctl restart caddy.service
elif ! systemctl is-active --quiet caddy.service; then
    systemctl start caddy.service
fi
'@
    }
}
# Windows PowerShell can append CRLF when piping to ssh.exe.
$remoteCmd | & ssh -i $SshKey -o BatchMode=yes -o ConnectTimeout=10 $VpsHost "sed 's/\r$//' | bash -s"
if ($LASTEXITCODE -ne 0) { throw "Erro na aplicacao ou healthcheck interno na VPS!" }

Write-Host "`n=== 5. VALIDANDO URL PUBLICA E SINCRONIZANDO GITHUB / ESPELHO ===" -ForegroundColor Cyan
$httpPublic = & curl.exe -s -o NUL -w "%{http_code}" --max-time 10 "https://app.gestaocerta.io/"
if ($httpPublic -ne "200") {
    throw "ALERTA: https://app.gestaocerta.io/ retornou HTTP $httpPublic!"
}
Write-Host "URL publica https://app.gestaocerta.io/ -> HTTP $httpPublic OK" -ForegroundColor Green

$branchAtual = (& git -C $SourceDir rev-parse --abbrev-ref HEAD).Trim()
if (-not $SkipGitPush -and -not $AllowDirty) {
    if ($branchAtual -eq 'main') {
        Write-Host "Sincronizando commit com GitHub (origin/main)..." -ForegroundColor Cyan
        & git -C $SourceDir push origin main --tags
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "Aviso: falha no git push para origin (verifique chave SSH/credencial do GitHub). Deploy na VPS ja esta ativo."
        }
    } else {
        Write-Warning "Branch atual '$branchAtual' nao eh 'main'; push para origin/main foi pulado."
    }
}

if ((Test-Path $MirrorDir) -and ($branchAtual -eq 'main')) {
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & git -C $MirrorDir fetch $SourceDir main:refs/remotes/local_source/main 2>$null
    & git -C $MirrorDir merge --ff-only refs/remotes/local_source/main 2>$null
    $ErrorActionPreference = $prevEap
}

Write-Host "`n=== DEPLOY CONCLUIDO E VALIDADO COM HTTP 200 OK ===" -ForegroundColor Green
