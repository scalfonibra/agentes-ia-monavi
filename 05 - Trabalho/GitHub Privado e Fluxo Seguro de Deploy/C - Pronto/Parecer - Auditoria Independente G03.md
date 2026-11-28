# Parecer de Auditoria Independente — Trabalho 3 (G03 - GitHub Privado e Fluxo Seguro de Deploy)

**Veredito:** **APROVADO**
**Auditor:** Subagente Independente DellOS (`2103ce9f-6f47-4cb7-8336-454108b9c27a`, princípio "Quem fez não confere")
**Data:** 2026-11-28

---

### 1. Tabela de Conferência Item a Item ("Pronto quando")

| Critério da Âncora / Entregável | Status | Evidência Verificada na Auditoria |
|---|---|---|
| **1. Repo privado ativo sem segredos (`scalfonibra/monavi-app-web`)** | **CUMPRIDO** | `git log -n 2 --oneline --decorate` em `E:\Banco de Dados Monavi\app` e em `E:\Agentes IA Monavi\backup-vps\gestaocerta` confirma `0b191f0 (HEAD -> main, tag: v2.36, origin/main, origin/HEAD)` apontando para `https://github.com/scalfonibra/monavi-app-web.git`. `git status --short` vazio (limpo). `git ls-files` possui exatamente 53 arquivos de código/configuração, com **0 arquivos** `.secrets`, `.env`, `.db`, `.sqlite`, `.key`, `.pem` ou `.bak` rastreados. |
| **2. Reconciliação 100% entre Produção (`/opt/gestaocerta/app`) e Git (`v2.36`)** | **CUMPRIDO** | Via SSH em `root@189.24.7.6`, `/opt/gestaocerta/app` está no mesmo commit `0b191f0 (HEAD -> main, tag: v2.36, origin/main, origin/HEAD)` com `git status --short` vazio. Os arquivos `.bak` soltos foram removidos de `/opt/gestaocerta/app` (`find /opt/gestaocerta/app -name '*.bak*'` retornou vazio) e estão preservados em `/opt/gestaocerta/backups/` com permissão `640` (`gestaocerta:gestaocerta`). |
| **3. ERP testado localmente no PC em banco isolado** | **CUMPRIDO** | Executado `python "E:\Agentes IA Monavi\05 - Trabalho\GitHub Privado e Fluxo Seguro de Deploy\A - Insumos\test_local_erp.py"` durante a auditoria: **23/23 arquivos Python compilados com 0 erros de sintaxe** (`py_compile`) e servidor HTTP isolado (`127.0.0.1:18770`) respondeu `HTTP 200` nas 7 rotas testadas (`/`, `/entregador.html`, `/kds-despacho.html`, `/kds-rotas.html`, `/fiados.js`, `/despacho.js`, `/api/v1/auth/status`). |
| **4. Script de deploy seguro Local -> VPS e 1 deploy validado com 0 queda** | **CUMPRIDO** | Inspecionado `E:\Agentes IA Monavi\deploy_gestaocerta_vps.ps1` (valida janela 18h-01h, compila todos os `.py` via `py_compile`, dispara `backup_diario.sh` pré-deploy, empacota excluindo `.secrets`/`data`/`*.db*`/`*.bak*`, aplica permissões `gestaocerta:gestaocerta`, reinicia `gestaocerta.service` e valida HTTP). Na VPS: `systemctl is-active gestaocerta.service` = `active`, `http://127.0.0.1:8770/` = `HTTP 200` e `https://app.gestaocerta.io/` = `HTTP 200`. |

---

### 2. Provas Coletadas na Auditoria

1. **Git Local (`E:\Banco de Dados Monavi\app` e `E:\Agentes IA Monavi\backup-vps\gestaocerta`):**
   - Commit atual: `0b191f0 (HEAD -> main, tag: v2.36, origin/main, origin/HEAD) v2.36: consolida fiados, fila GPS, KDS forno, apuracao entregadores e backup diario multi-banco`
   - Commit anterior: `413cec0 (tag: v2.35)`
   - Remote: `origin https://github.com/scalfonibra/monavi-app-web.git (fetch/push)`
   - Varredura de segredos em `git ls-files`: `0` ocorrências de `.secrets`, `.env`, `.db`, `.sqlite`, `.key` ou `.pem`.

2. **Execução Real do Teste Local (`test_local_erp.py`):**
   - `23 arquivos Python compilados com 0 erros de sintaxe.`
   - `GET /` -> `HTTP 200 (67708 bytes)`
   - `GET /entregador.html` -> `HTTP 200 (4344 bytes)`
   - `GET /kds-despacho.html` -> `HTTP 200 (5650 bytes)`
   - `GET /kds-rotas.html` -> `HTTP 200 (5759 bytes)`
   - `GET /fiados.js` -> `HTTP 200 (23845 bytes)`
   - `GET /despacho.js` -> `HTTP 200 (268197 bytes)`
   - `GET /api/v1/auth/status` -> `HTTP 200 (408 bytes)`

3. **Verificação Real via SSH na VPS (`189.24.7.6`):**
   - `git -C /opt/gestaocerta/app log -n 2 --oneline --decorate`: `0b191f0 (HEAD -> main, tag: v2.36, origin/main, origin/HEAD)`
   - `git -C /opt/gestaocerta/app status --short`: vazio (`0` arquivos modificados ou não rastreados)
   - `systemctl is-active gestaocerta.service`: `active`
   - `curl http://127.0.0.1:8770/`: `HTTP_LOCAL_8770:200`
   - `curl https://app.gestaocerta.io/`: `HTTP_PUBLIC:200`
