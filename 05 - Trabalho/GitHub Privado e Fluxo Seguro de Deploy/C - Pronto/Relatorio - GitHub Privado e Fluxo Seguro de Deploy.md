---
tags: github, deploy, seguranca, trabalho, g03
Data de Criacao: 2026-11-28
Ultima Atualizacao: 2026-11-28
connects_to:
  - {doc: 'Ancora - GitHub Privado e Fluxo Seguro de Deploy', why: 'Ancora do trabalho G03 que governa esta entrega'}
---

SE operando, desenvolvendo ou publicando atualizacoes do ERP Gestao Certa (Trabalho 3 / G03):
  ler este relatorio e usar o script `deploy_gestaocerta_vps.ps1`
SENAO:
  nenhuma acao necessaria

> Escopo: reconciliacao do repositorio GitHub privado `scalfonibra/monavi-app-web`, validacao local do ERP no PC e validacao de 1 ciclo completo de deploy seguro Local -> VPS em 2026-11-28 | nao desliga o servico OpenBot na VPS (escopo do Trabalho 4 / G01)

# Relatorio - GitHub Privado e Fluxo Seguro de Deploy (G03)

## 1. Diagnostico e Reconciliacao dos Repositorios Git

Na inspecao completa entre o PC local e a VPS (`189.24.7.6`), identificamos e reconciliamos toda a cadeia de versionamento da Pizzaria Monavi na conta GitHub `scalfonibra`:

1. **Repositorio Principal do ERP (`https://github.com/scalfonibra/monavi-app-web.git`):**
   - **Estado encontrado:** o checkout local antigo em `E:\Banco de Dados Monavi\app` havia parado em `d72e179` (`v2.18` + rascunho local `v2.19` de `2026-11-25`). Na VPS, o checkout em `/var/lib/openbot/OpenBot/Shared/monavi-app-web` estava no commit `413cec0` (tag `v2.35`), porem a pasta de producao `/opt/gestaocerta/app` nao possuia `.git` proprio e continha **19 arquivos alterados/criados diretamente em producao** entre `2026-11-27 22:13` e `2026-11-28 00:39` (incluindo `backend/fiados_service.py`, `frontend/fiados.js`, melhorias de `fila-gps`, `kds-forno`, `apurar` e `deploy/backup_diario.sh`), alem de 3 arquivos `.bak` soltos.
   - **Acao executada:**
     - Presivado backup integral da pasta local `v2.19` em `E:\Banco de Dados Monavi\backups\app_v2.19_20261125` e salvo o modulo `email_service_legado_v219.py` em `02 - Recursos/`.
     - Removidos os 3 arquivos `.bak` soltos de dentro de `/opt/gestaocerta/app` (movidos para `/opt/gestaocerta/backups/` com permissao `640`).
     - Atualizado `.gitignore` (bloqueando `.secrets/`, `data/`, `*.bak*`, `.env*`, `*.db*`, `*.zip`, `*.log`, `__pycache__/`) e criado `.gitattributes` forcando `eol=lf` para evitar corrupcao de scripts `.sh` no Linux.
     - Consolidado e comitado o estado real de producao como **`v2.36` (commit `0b191f0`, tag `v2.36`)** e enviado (`git push`) para `https://github.com/scalfonibra/monavi-app-web.git`.
     - Sincronizados com o commit `0b191f0 (tag: v2.36, origin/main)` os tres pontos:
       1. PC (pasta oficial de execucao): `E:\Banco de Dados Monavi\app`
       2. PC (espelho no workspace): `E:\Agentes IA Monavi\backup-vps\gestaocerta`
       3. VPS (pasta de producao): `/opt/gestaocerta/app` (agora um checkout Git limpo pertencente a `gestaocerta:gestaocerta`).

2. **Repositorio do App Android Entregador (`https://github.com/scalfonibra/gestaocerta-entregador-apk.git`):**
   - Resgatado da VPS (commit `a028de4`, versao `1.0.3`, sincronizado com `origin/main`) e salvo localmente em `E:\Agentes IA Monavi\backup-vps\openbot-shared\gestaocerta-entregador-apk`.

3. **Autenticacao GitHub no PC (Windows Credential Manager):**
   - Credencial configurada diretamente no Git Credential Manager do Windows no PC de casa. Comandos `git fetch`, `git pull` e `git push` operam nativamente no PC sem depender do OpenBot na VPS.

## 2. Validacao do ERP Rodando Localmente no PC

- Instaladas/verificadas as dependencias Python 3.11 no PC (`openpyxl 3.1.5`, `Pillow 13.0.0`, `xlrd 2.0.2`).
- Criado e executado o script automatizado `A - Insumos/test_local_erp.py`:
  - **Compilacao:** `23/23` arquivos Python compilados via `py_compile` com `0` erros de sintaxe.
  - **Servidor HTTP local isolado (`127.0.0.1:18770`):** instanciado sobre copia temporaria isolada dos bancos de hoje (`monavi_novo.db` e `master.db`) sem tocar em portais externos:
    - `GET /` -> `HTTP 200` (`67.708` bytes)
    - `GET /entregador.html` -> `HTTP 200` (`4.344` bytes)
    - `GET /kds-despacho.html` -> `HTTP 200` (`5.650` bytes)
    - `GET /kds-rotas.html` -> `HTTP 200` (`5.759` bytes)
    - `GET /fiados.js` -> `HTTP 200` (`23.845` bytes)
    - `GET /despacho.js` -> `HTTP 200` (`268.197` bytes)
    - `GET /api/v1/auth/status` -> `HTTP 200` (`408` bytes)

## 3. Fluxo Seguro de Deploy Local -> VPS Validado

Criado o script oficial [deploy_gestaocerta_vps.ps1](file:///E:/Agentes%20IA%20Monavi/02%20-%20Recursos/scripts/deploy_gestaocerta_vps.ps1) em `02 - Recursos/scripts/`, que executa 5 travas em sequencia:
1. **Trava de horario e compilacao local:** alerta se estiver na janela das 18h-01h e compila todos os `23` arquivos Python (`py_compile`) antes de qualquer envio; se houver erro de sintaxe, aborta antes de tocar na VPS.
2. **Backup previo na VPS:** dispara `/opt/gestaocerta/app/deploy/backup_diario.sh` como usuario `gestaocerta` antes de atualizar (pode usar `-SkipBackup` apenas se um backup acabou de rodar).
3. **Empacotamento limpo:** empacota apenas o codigo versionado (excluindo `.secrets`, `data`, `__pycache__`, `*.bak*`, `*.db*`) e envia via SCP com a chave `monavi_vps_ed25519`.
4. **Aplicacao atomica e Healthcheck:** extrai em `/opt/gestaocerta/app`, ajusta dono `gestaocerta:gestaocerta` e `chmod 755` em `backup_diario.sh`, reinicia `gestaocerta.service` e confere `systemctl is-active` + `HTTP 200 OK` em `http://127.0.0.1:8770/` e `https://app.gestaocerta.io/`.

- **Ciclo real validado em `2026-11-28 10:22`:** deploy da `v2.36` (`0b191f0`) concluido com `gestaocerta.service` `active`, `HTTP/1.1 200 OK` local e `HTTP/2 200` em `https://app.gestaocerta.io/`.
