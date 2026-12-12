---
tags: projeto, paegc, plano, arquitetura, postgresql
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Documento principal do Projeto PAEGC'}
  - {doc: '4 - Caminho da Arquitetura e Escala Gestao Certa', why: 'Traduz as rotas tecnicas do Caminho em mudancas por arquivo'}
  - {doc: '5 - Sequencia da Arquitetura e Escala Gestao Certa', why: 'Espelha a sequencia T01 a T06 com criterios de verificacao'}
---

SE executando, auditando ou revisando qualquer etapa de T01 a T06 do Projeto PAEGC:
  consultar este plano detalhado de implementacao
SENAO:
  nenhuma acao necessaria

> Escopo: plano de implementacao v2 do Projeto - Arquitetura e Escala Gestao Certa (PAEGC) com as 7 blindagens da auditoria somente-leitura | nao executa mudancas no ERP nem substitui os cinco documentos da fundacao

# Plano de Implementacao — PAEGC (Revisao v2)

## 1. Objetivo e decisoes fechadas

Eliminar definitivamente os travamentos concorrentes (`database is locked`) e quedas em cascata no **ERP Gestao Certa** (`v2.55.8`), isolando dominios operacionais para que **KDS, entregas/GPS, atendimento (WhatsApp/iFood/99Food), robos de IA e recebimento de pedidos** funcionem simultaneamente sem que a falha ou manutencao de um setor derrube outro — preservando 100% da sinergia de dados para a operacao atual da **Pizzaria Monavi**, para a futura **pagina web propria de pedidos** e para escalar o sistema a multiplas pizzarias.

Decisoes fechadas pelo Leonardo em `2026-12-12`:
1. **Topologia Citadel (DHH + Fowler/Newman):** `2` processos web independentes (`gc-core:8770` + `gc-atendimento:8771`) sobre `BoundedThreadingHTTPServer` nativo atras do **Caddy**, mais `2` robos de fundo (`gc-worker-ia` + `gc-worker-integracoes`).
2. **Banco de Dados:** **PostgreSQL 16** local na VPS (`127.0.0.1:5432`) com **Schema-por-Empresa** (`public` + `emp_1`, `emp_2`... via `SET LOCAL search_path`), pools isolados e `statement_timeout = 3s`.
3. **Sem Redis agora ("Just Use Postgres")** com as **3 travas tecnicas:** `UNLOGGED` restrito a dados descartaveis/regeneraveis, `LISTEN / NOTIFY` apenas como campainha em `1` conexao dedicada por processo web sobre dado ja gravado em tabela duravel, e fila `FOR UPDATE SKIP LOCKED` sem HTTP em transacao + poda frequente.

---

## 2. Descobertas criticas da auditoria somente-leitura (`189.24.7.6` vs PC)

- **VPS adiantada e com working tree modificado:** `/opt/gestaocerta/app` esta no commit **`eeed8fd`** (`LUM-33` `bb46818` ate `LUM-41`), com **`16` arquivos modificados fora de commit** (incluindo `backend/db.py` com `BUSY_TIMEOUT_MS = 15000`, `_garantir_wal`, `_begin_immediate` e corte do `sincronizar` fora do PC oficial; `backend/clientes_service.py` `+141`; `backend/server.py` `+23`; `frontend/atendimento.js` `+352`; `frontend/styles.css` `+174`) e arquivos nao rastreados vitais (`atendimento_confirmacao_pedido.py`, `atendimento_segundo_pedido.py`, `pedido_ia_cw.py`, `areas_entrega_cw.json`, `extensao_chat/`, `test_extensao_dom.js` e `4` suites `test_*.py`). O PC (`E:\Banco de Dados Monavi\app`) segue em `c01589c` e `backup-vps\gestaocerta` em `da52906`.
- **Gargalos ainda ativos na VPS viva (`eeed8fd`):**
  1. `checarBadgeSilencioso()` em [atendimento.js:2515-2537](file:///E:/Banco%20de%20Dados%20Monavi/app/frontend/atendimento.js#L2515-L2537) disparando `GET /api/v1/atendimento/conversas` a cada `15s` em **todas as abas abertas do ERP**.
  2. `listar_conversas` e `obter_conversa_detalhe` abrindo `db.transacao()` em requisicoes `GET`.
  3. `obter_kds_rotas` ([despacho_service.py:10662](file:///E:/Banco%20de%20Dados%20Monavi/app/backend/despacho_service.py#L10662)) chamando OSRM e ate `25` requisicoes Google Distance Matrix ([despacho_service.py:7472-7525](file:///E:/Banco%20de%20Dados%20Monavi/app/backend/despacho_service.py#L7472-L7525)) com transacao de escrita aberta.
  4. `ThreadingHTTPServer` escutando `127.0.0.1:8770` com backlog TCP `LISTEN 0 5` (`ss -tlnp`) e VPS operando com **`Swap: 0`** (`7.935 MB` de RAM total).
- **Janelas e areas protegidas:** publicacao na VPS permitida apenas entre **`06:15` e `17:30`** mediante backup previo e autorizacao do Leonardo (`18:00-06:00` bloqueado). Permanecem protegidos `extensao_chat/`, `backend/test_extensao_dom.js`, a logica de seguranca de `auth_service.py` e os interruptores `whatsapp_ativo` / `whatsapp_ia_auto_ativo`.

---

## 3. As 7 Blindagens da Revisao v2

1. **Roteamento completo do `Caddyfile` para Webhooks de WhatsApp e SSE (`T03` e `T06`):**
   - `monavi-evolution` (`127.0.0.1:8080`) envia webhooks para `https://app.gestaocerta.io/api/v1/webhooks/whatsapp` (e `server.py:395-418` tambem trata `/api/v1/atendimento/whatsapp/webhook` e `/api/v1/e/{slug}/webhooks/whatsapp`). Roteando apenas `/api/v1/atendimento/*`, 100% dos webhooks do WhatsApp cairiam em `gc-core:8770`.
   - Solucao: matcher `@atendimento` no `Caddyfile` cobrindo `/api/v1/atendimento/*`, `/api/v1/webhooks/whatsapp` e `/api/v1/e/*/webhooks/whatsapp` para `127.0.0.1:8771`, com `flush_interval -1` e exclusao de compressao bufferizada nas rotas SSE (`text/event-stream`).
2. **`BoundedThreadingHTTPServer` nativo em `server.py` + `1` listener `LISTEN/NOTIFY` por processo (`T03` e `T06`):**
   - `Pedido(BaseHTTPRequestHandler)` (`2.951` linhas) escreve direto em `self.wfile` (incluindo downloads binarios e streaming) e nao implementa WSGI.
   - Solucao em `T03`: substituir `ThreadingHTTPServer` por `BoundedThreadingHTTPServer` em `backend/server.py` com `request_queue_size = 512`, `ThreadPoolExecutor` (`32` workers em `gc-core`, `24` em `gc-atendimento`), socket timeout (`35s`) e *graceful shutdown* no `SIGTERM`.
   - Solucao em `T06`: `1` unico thread `NotificadorPostgres` por processo web mantendo `1` conexao dedicada `LISTEN` no PostgreSQL e fazendo *fan-out* em memoria (`queue.Queue`) para clientes SSE em pool dedicado, sem consumir threads nem conexoes do pool de API.
3. **Reconciliacao fiel do working tree da VPS + introspeccao dinamica de tabelas (`T01`, `T04`, `T05`):**
   - `backend/db.py` (`54 +-`) e `backend/clientes_service.py` (`141 +++++-`) **estao modificados sem commit na VPS**, e o banco vivo (`monavi_novo.db`) ja possui novas tabelas alem das `119` do snapshot antigo do PC (`atendimento_pedidos_cw_ia`, `atendimento_confirmacao_pedido`, `atendimento_contatos_internos`, `atendimento_followup_agradecimento`).
   - Solucao: `T01` traz commits + working tree modificado + untracked da VPS para o PC; `T04` e `T05` usam introspeccao dinamica do catalogo de tabelas em vez da contagem fixa `119`.
4. **Contrato exato de `GET /api/v1/atendimento/resumo-badge` + clique mobile instantaneo (`T02`):**
   - Unificar URL como `GET /api/v1/atendimento/resumo-badge` (`api('/resumo-badge')` em `frontend/atendimento.js`), executando via `db.leitura()` (`< 2 ms`) com filtro de contatos internos (`LUM-41`) e retornando exatamente `{ ok: true, resumo: { com_nao_lidas, travadas_humano }, handoffs_pendentes: [{ id, cliente_nome, handoff_tipo, handoff_motivo, handoff_mensagem_id, handoff_em }] }`.
   - No clique mobile (`atendimento.js:2427-2432`), atualizar `S.selecionadaId` e chamar `atualizarClasseMobile()` **imediatamente antes** de `await carregarDetalhe()`, somado ao `pointerdown` congelando `renderLista()` durante o toque.
5. **Isolamento explicito dos `4` loops de fundo do `main()` conforme `GC_MODO` (`T03`):**
   - `server.py:2937-2947` sobe `cw_service.iniciar()`, `foody_service.iniciar()`, `_retomar_ia_whatsapp_ao_subir()` e `atendimento_followup_proativo.iniciar_loop()`.
   - Solucao: em `GC_MODO=core` ou `GC_MODO=atendimento`, nenhum desses `4` loops inicia nos processos HTTP; `cw_service` e `foody_service` rodam em `gc-worker-integracoes`, e `_retomar_ia_whatsapp_ao_subir`, debounce `6s` e `atendimento_followup_proativo` rodam em `gc-worker-ia` (`GC_MODO=all` fica restrito ao desenvolvimento local simples).
6. **Prevencao de *Split-Brain* nos `6` scripts do PC + janela quente de `7` dias em `raw_json` (`T04` e `T05`):**
   - **Grupo A (ao vivo via SSH, leitura e escrita):** `auditar_vinculos_caixa.py` (`--aplicar-seguros --confirmar`), `coletar_mobile_t3.py` (`--importar`) e `verificar_consolidacao_dia.py` (`--auditar-vps`) passam a ler `/etc/gestaocerta/app.env` e usar `db.leitura()`/`db.transacao()` diretamente no banco vivo da VPS.
   - **Grupo B (offline sobre backups):** `sincronizar_backups.ps1`, `radar_retencao_monavi.py` e `alerta_proativo_monavi.py` continuam usando `/var/lib/gestaocerta/backups/` e `backups-vps-offsite/`, onde `backup_diario.sh` as `06:15` gera `*.pgdump` e o espelho SQLite `monavi_novo_AAAA-MM-DD.db.gz`.
   - Na virada (`T05`), mover `monavi_novo.db` antigo para `/var/lib/gestaocerta/db/legado_pre_pg/monavi_novo_pre_pg.db` (`0440`), e manter `raw_json` quente nos ultimos `7` dias em `cw_pedidos` arquivando `> 7` dias para `cw_pedidos_bruto` (`COALESCE(p.raw_json, b.raw_json)`).
7. **Swap de `2 GB` + orcamento de RAM do PostgreSQL 16 na VPS (`T05`):**
   - Criar `/swapfile` de `2 GB` (`chmod 600`, `vm.swappiness=10`) na VPS e ajustar `shared_buffers = 1GB`, `effective_cache_size = 4GB`, `work_mem = 8MB` e `max_connections = 80`, mantendo folga acima de `4 GB` livres.

---

## 4. Arquitetura Alvo (Citadel v2 + PostgreSQL 16)

```mermaid
flowchart TB
    subgraph Clientes["Trafego em Horario de Pico (18h-06h)"]
        WEB_CLI["Painel, KDS, Entregador GPS, Caixa/DRE\ne Futura Pagina Web Propria de Pedidos"]
        CHAT_CLI["Atendimento Web/Mobile, Webhooks WhatsApp\n(Evolution), Ponte iFood/99Food e Chat"]
    end

    CADDY["Caddy (:80 / :443)\nProxy Reverso na VPS (flush_interval -1 em SSE)"]

    subgraph Web["2 Processos Web (BoundedThreadingHTTPServer backlog 512)"]
        CORE["gc-core.service (127.0.0.1:8770, 32 threads)\nPedidos, KDS, Entregas/GPS, Gestao\n(Zero HTTP externo, pool isolado, timeout 3s)"]
        ATD["gc-atendimento.service (127.0.0.1:8771, 24 threads)\n@atendimento: /api/v1/atendimento/*,\n/api/v1/webhooks/whatsapp e /api/v1/e/*/webhooks/whatsapp"]
    end

    subgraph Workers["2 Robos de Fundo Independentes (sem loops no HTTP)"]
        WIA["gc-worker-ia.service\nGemini, Audio, Debounce 6s, Envio WhatsApp,\nRetomada + Follow-up 3 min + Circuit Breaker"]
        WINT["gc-worker-integracoes.service\nCardapioWeb 30s, Mapas OSRM/Google, Foody,\nPluggy e Fechamento 06:15"]
    end

    subgraph PG["PostgreSQL 16 Local (127.0.0.1:5432) + Swap 2 GB"]
        PUB[("Schema public\nmaster_empresas, logins, sessoes")]
        EMP1[("Schema emp_1 (Monavi) ... emp_N\nTodas as tabelas dinamicas + cw_pedidos_bruto (>7d)\n+ eventos_dominio + fila_tarefas (SKIP LOCKED)\n+ UNLOGGED (GPS ao vivo, cache rotas, estado_operacional)")]
    end

    subgraph ScriptsPC["Scripts do PC (02 - Recursos/scripts)"]
        GRPA["Grupo A (SSH ao vivo via db.py + app.env)\nauditar_vinculos_caixa, coletar_mobile_t3, verificar_consolidacao"]
        GRPB["Grupo B (Offline backups das 06:15)\nsincronizar_backups, radar_retencao, alerta_proativo"]
    end

    WEB_CLI --> CADDY
    CHAT_CLI --> CADDY
    CADDY -->|"Demais rotas e /api/v1/*"| CORE
    CADDY -->|"Matcher @atendimento"| ATD
    CORE & ATD -->|"Leitura MVCC sem lock\nEscrita < 5ms + evento/fila"| EMP1
    ATD & CORE -.->|"1 thread NotificadorPostgres (LISTEN)\n+ fan-out SSE + leitura por cursor"| EMP1
    EMP1 <-->|"FOR UPDATE SKIP LOCKED\n(claim curto -> HTTP fora -> grava)"| WIA & WINT
    GRPA -->|"SSH + db.leitura/transacao"| PG
    PG -->|"pg_dump + espelho .db.gz 06:15"| GRPB
```

---

## 5. Detalhamento dos Trabalhos `T01` a `T06`

### T01 — Reconciliacao VPS (`eeed8fd` + dirty + untracked) -> PC e Simulador de Pico (`G01`)
*Nenhum arquivo de producao alterado nesta etapa; trabalho isolado no PC.*

- **`E:\Banco de Dados Monavi\app` e `E:\Agentes IA Monavi\backup-vps\gestaocerta`:** extrair via SSH/tar somente-leitura o estado exato de `/opt/gestaocerta/app` e reconciliar os commits `bb46818..eeed8fd`, os `16` modificados (`db.py`, `clientes_service.py`, `server.py`, `atendimento.js`, `styles.css`, etc.) e os itens nao rastreados (`atendimento_confirmacao_pedido.py`, `atendimento_segundo_pedido.py`, `pedido_ia_cw.py`, `areas_entrega_cw.json`, `extensao_chat/`, `test_extensao_dom.js` e `4` arquivos `test_*.py`).
- **`backend/test_estresse_sexta_pico.py` (novo):** suite em copia temporaria isolada simulando simultaneamente `10` motoboys mandando GPS, `4` telas `GET /despacho/kds/rotas`, `6` abas chamando badge, `20` conversas concorrentes e mocks lentos de Gemini (`25s`) e OSRM/Google (`15s`), mais queda simulada de Atendimento.

### T02 — Limpeza de Gargalos Restantes, Badge Leve, KDS sem Mapas e Chat Mobile (`G02`)
- **`backend/atendimento_service.py` e `backend/server.py`:** criar `GET /api/v1/atendimento/resumo-badge` (`db.leitura()`, `< 2 ms`, filtro `LUM-41`) com contrato `{ ok: true, resumo: { com_nao_lidas, travadas_humano }, handoffs_pendentes: [...] }`; converter `listar_conversas` e `obter_conversa_detalhe?silencioso=1` para `db.leitura()`, movendo `_sincronizar_pedidos_abertos_hoje_con` para segundo plano e deixando `UPDATE nao_lidas=0` apenas no clique explicito em `db.transacao_leve()`.
- **`backend/despacho_service.py`:** converter `obter_kds_rotas`, `obter_kds_despacho`, `obter_rotas_sugeridas` e `previa_rota` para `db.leitura()` com `_obter_matriz_rua_con(..., somente_cache=True)`, enfileirando pares ausentes para calculo assincrono; em `registrar_gps_entregador`, gravar historico em `1` tabela (`entregas_gps_pontos`) mantendo `VIEW` compativel se alguma consulta ler `despacho_entregador_rastro`.
- **`frontend/atendimento.js`:** trocar `checarBadgeSilencioso()` para `api('/resumo-badge')`; enviar `?silencioso=1` no polling; adicionar `AbortController` (`10s`) e listeners `visibilitychange`/`pageshow`/`focus`/`online`; travar `renderLista()` no `pointerdown`; e atualizar `S.selecionadaId` + `atualizarClasseMobile()` **imediatamente antes** do `await carregarDetalhe()` no clique mobile.
- **`backend/db.py`:** adicionar `ContextVar` de transacao ativa com log acima de `300 ms` e bloqueio de `urlopen`/HTTP dentro de `db.transacao()` nos testes.

### T03 — Desacoplamento por Eventos, `BoundedThreadingHTTPServer` e Topologia Citadel (`G03`)
- **`backend/fila_service.py`, `backend/worker_ia.py`, `backend/worker_integracoes.py` (novos):** `fila_tarefas` (`chave_unica`, `lease_ate`) + `eventos_dominio`; migrar os `5` dicts em RAM (`_ponte_ultimo_ping_em`, `_jobs_estado`/`_jobs_cancel`, `_status_coletor`, `_wpp_lotes`, `_LOGIN_FALHAS`) para `estado_operacional`; cortar os `~12` acoplamentos diretos (incluindo `/api/v1/paradas/{id}/chat` via fila `< 3 ms`); adicionar disjuntores (*circuit breakers*) e `/api/v1/saude`.
- **`backend/server.py`, `deploy/Caddyfile`, `deploy/*.service` e [deploy_gestaocerta_vps.ps1](file:///E:/Agentes%20IA%20Monavi/02%20-%20Recursos/scripts/deploy_gestaocerta_vps.ps1):** implementar `BoundedThreadingHTTPServer` (`request_queue_size = 512`, `ThreadPoolExecutor` `32`/`24`, timeout `35s`, `SIGTERM` limpo) e `GC_MODO=core|atendimento|all` com os `4` loops do `main()` isolados nos workers; configurar `Caddyfile` (`@atendimento` cobrindo `/api/v1/atendimento/*`, `/api/v1/webhooks/whatsapp`, `/api/v1/e/*/webhooks/whatsapp` -> `:8771` + `flush_interval -1`); adicionar `-Servico` no `deploy_gestaocerta_vps.ps1`.

### T04 — Camada Dual `db.py` + PostgreSQL 16 (Schema-por-Empresa) (`G04`)
- **`backend/db.py`, `master_service.py`, `cw_service.py` e dialeto SQL:** adaptar `DB_ENGINE=sqlite|postgres` com `psycopg` v3, pools isolados, `SET LOCAL search_path TO emp_<id>, public`, `statement_timeout = '3s'` e `idle_in_transaction_session_timeout = '5s'`; shim para `auth_service.py` (`.lastrowid`, `sqlite_master`, `IntegrityError`); remover os `4` `sqlite3.connect` diretos; padronizar dialeto dual (`COALESCE`, `ON CONFLICT`, helpers de schema/data); manter `raw_json` quente por `7` dias em `cw_pedidos` e arquivar `> 7` dias em `cw_pedidos_bruto`; configurar `UNLOGGED TABLE` apenas em `despacho_entregador_posicoes`, `entregas_cache_rotas` e `estado_operacional`.

### T05 — Migracao 100%, Swap `2 GB`, Pacote do Dia `06:15`, Scripts PC e Virada (`G04`, `G05`)
- **`deploy/migrar_sqlite_para_postgres.py` (novo):** introspeccao dinamica de 100% das tabelas de `master.db`, `monavi_novo.db` (`emp_1`) e `empresas/empresa_*.db` (`emp_2..N`), com batimento linha a linha e centavo a centavo bloqueando qualquer divergencia != `0`.
- **Infra + [deploy/backup_diario.sh](file:///E:/Banco%20de%20Dados%20Monavi/app/deploy/backup_diario.sh) + `02 - Recursos/scripts/*`:** provisionar `/swapfile` `2 GB`, ajustar `postgresql.conf` (`shared_buffers=1GB`, `effective_cache_size=4GB`, `work_mem=8MB`, `max_connections=80`); colocar `monavi_novo.db` antigo em `legado_pre_pg/` (`0440`) apos a virada; migrar Grupo A (`auditar_vinculos_caixa.py`, `coletar_mobile_t3.py`, `verificar_consolidacao_dia.py`) para `app.env` + `db.py` ao vivo; no pacote `06:15`, rodar `pg_dump -Fc` testado, podar GPS `> 14d` e fila concluida, arquivar `raw_json > 7d` e exportar `monavi_novo_AAAA-MM-DD.db.gz` para Grupo B (`sincronizar_backups.ps1`, `radar_retencao_monavi.py`, `alerta_proativo_monavi.py`).

### T06 — Tempo Real SSE (`1` Listener `LISTEN / NOTIFY` + Fan-Out) e Base Loja Web (`G06`)
- **`backend/server.py`, `frontend/atendimento.js`, `frontend/kds.js`:** implementar `1` thread `NotificadorPostgres` por processo web escutando `LISTEN / NOTIFY` e distribuindo por `queue.Queue` para SSE em pool separado, com cursor incremental em tabela duravel e base em `gc-core` pronta para futura pagina web propria de pedidos.

---

## 6. Criterios de Verificacao
1. **`T01`–`T02`:** `python -m unittest backend/test_estresse_sexta_pico.py backend/test_atendimento_sem_lock.py` com `0` locks, `0` HTTP em `db.transacao()`, `p95 < 300 ms` e teste manual do Leonardo no celular.
2. **`T03`:** derrubar/travar `gc-atendimento` e `gc-worker-ia` mantendo `gc-core` com `100%` `HTTP 200`, mais verificacao dos webhooks `/api/v1/webhooks/whatsapp` e `/api/v1/e/*/webhooks/whatsapp` no matcher `@atendimento`.
3. **`T04`:** rodar todas as `32+` suites `backend/test_*.py` em `DB_ENGINE=sqlite` e `DB_ENGINE=postgres` com `0` regressoes.
4. **`T05`:** `python deploy/migrar_sqlite_para_postgres.py --verificar` com `0` divergencias em 100% das tabelas dinamicas + validacao de Grupo A no Postgres via SSH e Grupo B no `.db.gz` exportado + virada as `06:15` com rollback `DB_ENGINE=sqlite` testado.
