---
tags: projeto, paegc, fundacao, caminho
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto PAEGC'}
  - {doc: '3 - Gaps da Arquitetura e Escala Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: '5 - Sequencia da Arquitetura e Escala Gestao Certa', why: 'Proximo documento da fundacao'}
  - {doc: 'Plano - Implementacao PAEGC Revisado', why: 'Detalhamento arquivo por arquivo das rotas na revisao v2'}
---

SE desenhando solucao tecnica, escolhendo onde gravar estado ou verificando como um modulo se comunica com outro no PAEGC:
  aplicar as rotas e travas deste documento
SENAO:
  nenhuma acao necessaria

> Escopo: rotas tecnicas escolhidas para fechar os gaps G01 a G06 do PAEGC | nao define prazos ou ordem de execucao (ver 5 - Sequencia)

# 4 - Caminho da Arquitetura e Escala Gestao Certa

## Rota 1 (`G01`) — Reconciliacao VPS -> PC e Simulador de Pico

- **O que existe:** codigo vivo na VPS em `eeed8fd` com `16` modificados (incluindo `backend/db.py` `54 +-` e `backend/clientes_service.py` `141 +++++-`) e itens nao rastreados (`atendimento_confirmacao_pedido.py`, `atendimento_segundo_pedido.py`, `pedido_ia_cw.py`, `areas_entrega_cw.json`, `extensao_chat/`, `test_extensao_dom.js` e `4` suites `test_*.py`).
- **O que muda:** gerar snapshot somente-leitura completo da VPS (commits + dirty + untracked) para reconciliar `E:\Banco de Dados Monavi\app` e `backup-vps\gestaocerta` antes de qualquer patch; construir `backend/test_estresse_sexta_pico.py` sobre copia isolada simulando simultaneamente `10` motoboys (GPS), `4` telas KDS, `6` abas com badge, `20` conversas e OSRM/Gemini lentos (`15–25s`) + queda simulada do servico de Atendimento.
- **Quem usa:** time de desenvolvimento/auditoria no PC antes de toda entrega.

## Rota 2 (`G02`) — Limpeza de Transacoes, KDS sem Mapas, Badge Leve e Chat Mobile

- **O que existe:** `LUM-33` ja tirou o Gemini da trava de escrita em `ingerir_mensagem_ponte`, mas permanecem travando o banco: `obter_kds_rotas` / `_obter_matriz_rua_con` (mapas OSRM + Google), `listar_conversas`, `obter_conversa_detalhe`, `checarBadgeSilencioso()` (`15s` em todas as abas), `registrar_gps_entregador` em 2 tabelas historicas e `frontend/atendimento.js` sem protecao de toque/reconexao.
- **O que muda:**
  1. `GET /api/v1/atendimento/resumo-badge` somente-leitura (`< 2 ms`, filtro `LUM-41`) retornando `{ ok: true, resumo: { com_nao_lidas, travadas_humano }, handoffs_pendentes: [...] }` para substituir `GET /conversas` no `checarBadgeSilencioso()` (`api('/resumo-badge')`).
  2. `listar_conversas` e `obter_conversa_detalhe?silencioso=1` convertidos para `db.leitura()`, movendo sincronizacao de pedidos para o worker em fundo e zerando `nao_lidas` em transacao curta apenas no clique explicito.
  3. `obter_kds_rotas`, `obter_rotas_sugeridas` e `previa_rota` operando com `somente_cache=True` dentro de `db.leitura()`; pares faltantes entram em fila assincrona fora de transacao.
  4. `registrar_gps_entregador` grava historico em `1` tabela (`entregas_gps_pontos`) mantendo `VIEW` compativel se alguma consulta ler `despacho_entregador_rastro`.
  5. `frontend/atendimento.js` ganha trava no `pointerdown` contra re-render em `renderLista()`, atualizacao imediata de `S.selecionadaId` + `atualizarClasseMobile()` antes do `await carregarDetalhe()` no clique mobile, `AbortController` (`10s`) e listeners `visibilitychange`/`pageshow`/`focus`/`online`.
  6. `backend/db.py` ganha alerta de transacao `> 300 ms` e trava de teste reprovando qualquer chamada HTTP com `transacao()` aberta.

## Rota 3 (`G03`) — Topologia Citadel (2 Processos Web `BoundedThreadingHTTPServer` + 2 Robos sob Caddy)

- **O que existe:** `Caddy` na VPS apontando tudo para `127.0.0.1:8770` (`ThreadingHTTPServer` com backlog `5` e `4` loops de fundo subindo no `main()`); container `monavi-evolution` enviando webhooks para `/api/v1/webhooks/whatsapp`; `5` estados ao vivo em dicts RAM; `~12` chamadas sincronas diretas entre `despacho_service`, `atendimento_service` e `cw_service`; `deploy_gestaocerta_vps.ps1` reiniciando `1` servico unico.
- **O que muda:**
  1. **`gc-core.service` (`127.0.0.1:8770`):** Pedidos, KDS, Entregas/GPS, Caixa, DRE, Gestao e base da futura pagina web propria de pedidos, servidos por `BoundedThreadingHTTPServer` nativo (`request_queue_size = 512`, `ThreadPoolExecutor` `32` threads, socket timeout `35s`, `SIGTERM` limpo) sem nenhum dos `4` loops de fundo no `main()`.
  2. **`gc-atendimento.service` (`127.0.0.1:8771`):** matcher `@atendimento` no `Caddy` cobrindo `/api/v1/atendimento/*`, `/api/v1/webhooks/whatsapp` e `/api/v1/e/*/webhooks/whatsapp` (com `flush_interval -1` para SSE), em `BoundedThreadingHTTPServer` (`24` threads) sem loops de fundo. Queda ou reinicio aqui nao afeta Nucleo, KDS, GPS nem recebimento de pedidos.
  3. **`gc-worker-ia.service` e `gc-worker-integracoes.service`:** IA/Gemini/WhatsApp/debounce `6s`/retomada/follow-up isolados dos integradores (`cw_service` 30s, `foody_service`, mapas OSRM/Google, Pluggy, fechamento `06:15`), com disjuntores (*circuit breakers*) por API externa e endpoint `/api/v1/saude`.
  4. **Desacoplamento e pontas soltas:** cortar chamadas diretas entre dominios usando tabelas `eventos_dominio` + `fila_tarefas` (incluindo o chat do entregador `/api/v1/paradas/{id}/chat`, onde `gc-core` apenas grava na fila em `< 3 ms`); mover os `5` estados da RAM (`_ponte_ultimo_ping_em`, `_jobs_estado`/`_jobs_cancel`, `_status_coletor`, `_wpp_lotes`, `_LOGIN_FALHAS`) para `estado_operacional`; atualizar `deploy_gestaocerta_vps.ps1` com parametro `-Servico`.

## Rota 4 (`G04` e `G05`) — PostgreSQL 16 (Schema-por-Empresa), Swap 2 GB, Anti-Split-Brain e Pacote do Dia

- **O que existe:** SQLite `231 MB` com novas tabelas alem das `119` da copia antiga do PC (`atendimento_pedidos_cw_ia`, `atendimento_confirmacao_pedido`, `atendimento_contatos_internos`, `atendimento_followup_agradecimento`), `51+` tabelas sem `empresa_id` (muitas com PK simples), `85 MB` de `raw_json` inline em `cw_pedidos`, `4` `sqlite3.connect` fora de `db.py`, `auth_service.py` protegido, VPS com `Swap: 0` e `6` scripts locais no PC divididos em Grupo A (3 ao vivo via SSH com escrita) e Grupo B (3 offline).
- **O que muda:**
  1. **Schema-por-Empresa no PostgreSQL 16 local (`127.0.0.1:5432`):** `public` para `master_*` e `emp_1` (Monavi), `emp_2..emp_N` para cada empresa via `SET LOCAL search_path TO emp_<id>, public`, usando introspeccao dinamica 100% das tabelas do schema. Todas as tabelas da Monavi continuam juntas em `emp_1` com `100%` de sinergia de leitura entre pedidos, entregas, chat, caixa e DRE.
  2. **Adaptador dual em `backend/db.py` (`DB_ENGINE=sqlite|postgres`) + `psycopg` v3:** pools de conexao isolados por servico (`gc-core`, `gc-atendimento`, `workers`), `statement_timeout = '3s'` e `idle_in_transaction_session_timeout = '5s'` nos servicos ao vivo, e compatibilidade automatica para `auth_service.py` (`.lastrowid`, `sqlite_master`, `IntegrityError`) sem alterar sua logica de seguranca; roteamento das `4` conexoes diretas de `master_service.py` e `cw_service.py` pelo `db.py`; padronizacao de SQL dual (`COALESCE`, `ON CONFLICT`, helpers de schema/data).
  3. **Infra, Swap `2 GB` e anti-split-brain na virada (`T05`):** provisionar `/swapfile` de `2 GB` (`chmod 600`, `vm.swappiness=10`) e configurar `shared_buffers = 1GB`, `effective_cache_size = 4GB`, `work_mem = 8MB` e `max_connections = 80`. Na virada com `DB_ENGINE=postgres`, mover `monavi_novo.db` antigo para `legado_pre_pg/` (`0440`); atualizar os `3` scripts **Grupo A** (`auditar_vinculos_caixa.py`, `coletar_mobile_t3.py`, `verificar_consolidacao_dia.py`) para usar `app.env` + `db.py` ao vivo no Postgres da VPS.
  4. **3 Travas tecnicas obrigatorias (sem Redis):**
     - `UNLOGGED TABLE` exclusivamente para dados regeneraveis (`despacho_entregador_posicoes`, `entregas_cache_rotas`, `estado_operacional`), considerando que esvaziam apos queda abrupta; nunca para pedidos, mensagens, caixa ou `fila_tarefas`.
     - `LISTEN / NOTIFY` operando apenas como campainha em `1` thread dedicada por processo web (`NotificadorPostgres`) com fan-out via `queue.Queue`; todo dado real nasce gravado antes em tabela duravel com ID/cursor sequencial para recuperacao apos reconexao.
     - Fila `FOR UPDATE SKIP LOCKED` com claim curto + `lease_ate`, zero HTTP dentro de transacao e remocao periodica de tarefas concluidas para evitar acumulacao de tuplas mortas.
  5. **"Fechar o Pacote do Dia" (`G05`):** manter `raw_json` quente nos ultimos `7` dias em `cw_pedidos` (`< 3 MB`) e mover `> 7` dias para `cw_pedidos_bruto` (`COALESCE(p.raw_json, b.raw_json)`); as `06:15` em `backup_diario.sh`, executar `pg_dump -Fc` com teste de restauracao, podar rastro bruto GPS (`> 14` dias) e tarefas concluidas, e gerar o espelho `monavi_novo_AAAA-MM-DD.db.gz` para manter os `3` scripts **Grupo B** (`sincronizar_backups.ps1`, `radar_retencao_monavi.py`, `alerta_proativo_monavi.py`) funcionando offline no PC.

## Rota 5 (`G06`) — Tempo Real via SSE (`1` Listener + Fan-Out)

- **O que existe:** polling a cada `5s` em Chat e KDS.
- **O que muda:** endpoint SSE em `gc-atendimento` e `gc-core` consumindo o fan-out do thread unico `NotificadorPostgres` (`LISTEN / NOTIFY`) em pool proprio e consultando alteracoes a partir do ultimo `id`/cursor salvo, com fallback para sincronizacao na volta de rede (`online` / `visibilitychange`).

## Decisoes e pontos soltos resolvidos

- **Topologia Citadel (`2` web `BoundedThreadingHTTPServer` + `2` robos), Schema-por-Empresa e Sem Redis agora:** decididos pelo Leonardo em `2026-12-12`.
- **Pontos soltos e 7 blindagens v2 amarradas:** matcher `@atendimento` cobrindo `/api/v1/webhooks/whatsapp` + `flush_interval -1`; `BoundedThreadingHTTPServer` (`backlog 512`) + `1` listener `LISTEN` por processo web + loops isolados nos workers; reconciliacao completa do dirty tree (`db.py`, `clientes_service.py`) e introspeccao dinamica; contrato `/api/v1/atendimento/resumo-badge` + clique mobile imediato; divisao anti-split-brain Grupo A (SSH ao vivo via `app.env` + `db.py`) vs Grupo B (offline `.db.gz`) + quarentena `0440` + janela quente `7d` de `raw_json`; e `/swapfile` `2 GB` + tuning PostgreSQL.
