# Especificação Técnica — Sub-etapa `8.6`: Coletor Sob Demanda + Consolidação Guiada por Dia

> **Objetivo:** Permitir que o Leonardo baixe o coletor direto do Gestão Certa (para usar em casa, na pizzaria ou em qualquer Windows) e que, ao clicar em **`Consolidar tudo`** ou **`Consolidar dia`**, o programa **abra apenas na hora da tarefa, faça os downloads/uploads e feche sozinho ao terminar** (sem ficar rodando o tempo todo em segundo plano).

---

## 1. Regras Obrigatórias para o Agente Executor

- **Repositório oficial do ERP:** `E:\Banco de Dados Monavi\app` (partir sempre do `HEAD` atual `f9ec5f2`, preservando `625ee89`, `b7e4a25`, `5ba2a9b`, `7dedddd` e `f9ec5f2`).
- **Arquivos proibidos de alterar ou reverter:** `backend/db.py`, `backend/entregadores_service.py`, `backend/despacho_service.py`, `backend/equipe_service.py`, `backend/foody_service.py`, `frontend/entregadores.js` e seções de entregadores em `frontend/index.html`.
- **Ambiente:** implementar e testar **100% local primeiro**; **não** fazer `git push` nem deploy na VPS sem o `"sim"` explícito do Leonardo (e nunca na janela operacional `18h–01h`).
- **Segurança:** nunca armazenar senhas de portais, nunca tentar burlar CAPTCHA/2FA/Cloudflare, nunca usar `iframe` para login externo.

---

## 2. Arquitetura: Protocolo `gestaocerta://` (Sob Demanda) + Download no Próprio Site

### Por que funciona em qualquer PC sem rodar o tempo todo
1. **Instalação única por PC (sem precisar de Admin):**
   - O usuário baixa o pacote direto do botão **`Baixar Coletor PC`** (ao lado de **`Consolidar tudo`** no Início do Gestão Certa).
   - Ao descompactar e dar 2 cliques em `Instalar_Coletor_Monavi.bat`:
     - Verifica/instala dependências leves (`playwright` + Chromium ou usa Chrome/Edge já instalado no Windows).
     - Registra no registro do usuário (`HKCU\Software\Classes\gestaocerta`) o protocolo **`gestaocerta://`** apontando para `Iniciar_Coletor.vbs` / `server_coletor.py --uri "%1"`.
2. **Execução 100% sob demanda (abre, faz e fecha):**
   - No dia a dia, **nenhum processo fica rodando em segundo plano**.
   - Quando o usuário clica em **`Consolidar tudo`** ou **`Consolidar dia`** no `https://app.gestaocerta.io/`:
     1. O `app.js` tenta `GET http://127.0.0.1:8788/health` (timeout `800ms`).
     2. Se não estiver aberto ainda, o `app.js` dispara `window.location.href = 'gestaocerta://consolidar?...'` (ou abre um iframe oculto com `gestaocerta://`) para o Windows acordar o coletor na hora, e aguarda até `10s` pelo `/health` responder.
     3. Se após `10s` o `/health` ainda não responder (PC sem coletor instalado, ou celular): o modal avisa claramente *"Coletor não detectado neste PC"*, oferece o botão **`Baixar Coletor PC`** e o fallback **"Consolidar só dados já importados"**.
   - Assim que o job termina (`POST /jobs/{id}/encerrar` automático ou timeout de conclusão após o frontend baixar os arquivos e fechar o resumo): **o `server_coletor.py` encerra o processo e fecha sozinho!**

---

## 3. Alterações no ERP Gestão Certa (`E:\Banco de Dados Monavi\app`)

### A. Frontend (`frontend/app.js`)
1. **Botões no card *Dias Pendentes de Importação*:**
   - Cabeçalho ([app.js:8135](file:///E:/Banco%20de%20Dados%20Monavi/app/frontend/app.js#L8135)):
     - Botão principal: **`Consolidar tudo`** (`data-home-action="home-consolidar-auto"`).
     - Ao lado dele: link/botão discreto **`Baixar Coletor PC`** (`href="/api/v1/coletor/download"` / `download="Coletor_Portais_Monavi.zip"`).
   - Cada linha de dia ([app.js:8042](file:///E:/Banco%20de%20Dados%20Monavi/app/frontend/app.js#L8042)):
     - Botão da linha: **`Consolidar dia`** (`data-home-action="home-consolidar-dia"`).
2. **Leitura dos portais faltantes (`d.faltam`):**
   - **`Consolidar dia`**: pega `d.dia_operacional` e os portais faltantes apenas daquela linha.
   - **`Consolidar tudo`**: agrupa os portais únicos de `dias_pendentes` com `[data_inicio, data_fim]` por portal (**1 download por portal cobrindo todo o período**, sem repetir).
3. **Modal de Consolidação Guiada (`abrirModalConsolidacaoPortais`):**
   - Acorda o coletor via `gestaocerta://` (se não estiver respondendo em `127.0.0.1:8788`), envia `POST http://127.0.0.1:8788/jobs` e faz polling a cada `1.5s` em `GET http://127.0.0.1:8788/jobs/{job_id}`.
   - Mostra estado por portal:
     - `na_fila` → ⏳ Na fila
     - `abrindo` / `baixando` → 🔄 Baixando planilha...
     - `aguardando_login` → 🔒 **Precisa fazer login** (botões **`Focar janela`**, **`Já fiz login`** e **`Pular`**)
     - `aguardando_download_manual` (Pluxee Flutter Web, se necessário) → 📥 Aguardando clique em Exportar na janela aberta
     - `baixado` → o `app.js` baixa o `Blob` em `GET http://127.0.0.1:8788/jobs/{id}/arquivos/{arquivo_id}` e envia via `FormData` para `/api/v1/maquininhas/importar` (`rede`, `tuna`, `pluxee`) ou `/api/v1/canais/importar` (`ifood`, `food99`) usando a sessão já logada do usuário
     - `importado` → ✅ Conferido
     - `erro` / `pulado` → ⚠️ Aviso claro sem travar os demais
   - Ao final: chama `POST /api/v1/inicio/consolidar`, atualiza `loadInicio({ silent: false })`, manda `POST http://127.0.0.1:8788/shutdown` (para o coletor fechar na hora) e exibe o resumo final no modal.

### B. Backend (`backend/server.py` e `backend/inicio_service.py`)
1. **Rota `GET /api/v1/coletor/download` em `backend/server.py`:**
   - Empacota dinamicamente (em memória, via `zipfile.ZipFile`) os arquivos da pasta do coletor (`coletor_portais/`) em `Coletor_Portais_Monavi.zip` com `Content-Disposition: attachment; filename="Coletor_Portais_Monavi.zip"`.
   - Autenticada (mesma sessão já exigida pelo Gestão Certa).
2. **Ajuste em `backend/inicio_service.py` (`consolidar_automatico`):**
   - Garantir que `conciliar_vendas_con` **não** marque Pix online da Tuna como conferido sem planilha real da Tuna (Tuna só fecha via planilha `tuna-merchant-transactions-*.xlsx`).

---

## 4. Pacote do Coletor Local (`E:\Banco de Dados Monavi\app\coletor_portais\`)

Colocar dentro do próprio repositório do ERP (para estar sempre disponível na VPS para o download `/api/v1/coletor/download`):

- `Instalar_Coletor_Monavi.bat`:
  - Verifica Python 3 (se faltar, orienta instalação em 1 clique via `winget install Python.Python.3.12`), instala `playwright` se necessário e registra `HKCU\Software\Classes\gestaocerta` apontando para o launcher silencioso.
- `server_coletor.py` (`127.0.0.1:8788`):
  - **CORS + Private Network Access:** responde `OPTIONS` com `Access-Control-Allow-Origin` para `https://app.gestaocerta.io` e `http://127.0.0.1:8770`, `Access-Control-Allow-Private-Network: true`, `Access-Control-Allow-Methods: GET, POST, OPTIONS`, `Access-Control-Allow-Headers: Content-Type`.
  - **Perfil persistente por PC:** `%LOCALAPPDATA%\MonaviColetor\chrome-profile` (mantém sessões logadas em casa ou na pizzaria separadas e seguras).
  - **Auto-encerramento:** fecha o navegador e encerra o processo assim que recebe `/shutdown` ou após `120s` de inatividade depois de concluir o job.
  - **Endpoints:** `GET /health`, `POST /jobs`, `GET /jobs/{id}`, `POST /jobs/{id}/focar`, `POST /jobs/{id}/continuar`, `POST /jobs/{id}/pular`, `GET /jobs/{id}/arquivos/{arquivo_id}`, `POST /shutdown`.
- **Adaptadores (`portais/<nome>.py`) em ordem incremental:**
  1. `tuna.py` (Piloto — `console.tuna.uy` → Transações → Exportar `.xlsx`)
  2. `rede.py` (`meu.userede.com.br` → Vendas → Exportar `.xlsx`)
  3. `ifood.py` (`portal.ifood.com.br/reports-for-merchant`) e `food99.py` (`merchant.99app.com`)
  4. `pluxee.py` (`estabelecimentos.pluxee.com.br` — modo assistido capturando o `.xlsx` baixado)

---

## 5. Checklist de Validação Obrigatório (Local antes de GitHub/VPS)

1. `python -m py_compile` em todos os `.py` do ERP e do `coletor_portais/` + `node --check frontend/app.js`.
2. Testar `GET /api/v1/coletor/download` baixando `Coletor_Portais_Monavi.zip` e validando que contém `Instalar_Coletor_Monavi.bat`, `server_coletor.py` e `portais/`.
3. Testar no ERP local (`http://127.0.0.1:8770`) com coletor desligado e sem protocolo → fallback limpo no modal com botão `Baixar Coletor PC`.
4. Testar protocolo `gestaocerta://` + `Consolidar dia` piloto na **Tuna**: coletor abre sob demanda, pede login se deslogado (ou baixa direto se logado), sobe para `/api/v1/maquininhas/importar`, consolida o dia, atualiza o Início e **fecha o processo ao terminar**.
5. Testar `OPTIONS` CORS + `Access-Control-Allow-Private-Network: true` simulando `https://app.gestaocerta.io`.
6. Aguardar revisão do Leonardo e `"sim"` explícito antes de `git push` e deploy na VPS.
