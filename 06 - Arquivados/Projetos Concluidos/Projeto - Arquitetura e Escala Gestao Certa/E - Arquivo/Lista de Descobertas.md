---
tags: projeto, paegc, descobertas, gargalos
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Lista viva de descobertas tecnicas durante a execucao do Projeto PAEGC'}
  - {doc: 'Como Operar', why: 'Referencia de fila de descobertas prevista na secao 2 do Como Operar'}
---

SE encontrando novo acoplamento, trava de banco, rota lenta, divergencia de esquema ou risco operacional durante qualquer trabalho do PAEGC:
  registrar o fato medido e a fonte nesta lista antes de editar o codigo
SENAO:
  nenhuma acao necessaria

> Escopo: fila de descobertas tecnicas abertas e triadas do Projeto - Arquitetura e Escala Gestao Certa | nao substitui os Gaps nem o Diario

# Lista de Descobertas — PAEGC

1. **VPS adiantada em relacao ao PC (`2026-12-12` — SSH somente-leitura):** `/opt/gestaocerta/app` esta no commit `eeed8fd` (`LUM-33` `bb46818` ate `LUM-41`), com `16` arquivos modificados fora de commit e `2` novos servicos (`atendimento_confirmacao_pedido.py`, `atendimento_segundo_pedido.py`), enquanto o PC (`E:\Banco de Dados Monavi\app`) esta em `c01589c`. Reconciliacao obrigatoria em `T01` antes de qualquer edicao no ERP.
2. **Bomba de escrita a cada 15s em todas as abas abertas (`2026-12-12` — leitura de `frontend/atendimento.js:2515-2537`):** `checarBadgeSilencioso()` dispara `GET /conversas` a cada 15 segundos mesmo quando o usuario esta fora da aba Atendimento, acionando `listar_conversas` que abre `db.transacao()` e sincroniza pedidos/IA.
3. **Backlog TCP limitado no servidor HTTP atual (`2026-12-12` — `ss -tlnp` na VPS):** `ThreadingHTTPServer` escuta em `127.0.0.1:8770` com backlog `LISTEN 0 5` atras do `Caddy`. Em picos ou travas de threads, conexoes excedentes enfrentam fila de 5 posicoes.
4. **KDS chamando OSRM e Google Maps dentro de transacao de escrita (`2026-12-12` — `backend/despacho_service.py:7472-7525, 10662`):** `obter_kds_rotas` abre `db.transacao()` e executa `_resolver_grupos_sugeridos_v2_con` -> `_obter_matriz_rua_con` (OSRM + ate 25 chamadas sequenciais ao Google Distance Matrix).
5. **Conflito de PK simples em 51 tabelas para multi-loja (`2026-12-12` — inspecao de `monavi_novo.db`):** `51` das `119` tabelas nao tem `empresa_id` e usam PK simples (`caixa_diario.dia_operacional`, `integracoes_api.id`, `ecm_config.chave`, `insumos.id`, `fichas.id`), inviabilizando schema unico sem reescrever PKs/FKs e consolidando a escolha por Schema-por-Empresa (`emp_1..emp_N`) no PostgreSQL 16.
6. **Estados volateis em RAM e script de deploy unico (`2026-12-12` — varredura backend + `deploy_gestaocerta_vps.ps1`):** `5` dicionarios em memoria (`_ponte_ultimo_ping_em`, `_jobs_estado`/`_jobs_cancel`, `_status_coletor`, `_wpp_lotes`, `_LOGIN_FALHAS`) e `6` scripts locais no PC que leem `monavi_novo.db` exigem tratamento explicito em `T03` e `T04`/`T05`.
7. **Webhooks do WhatsApp fora de `/api/v1/atendimento/*` + Caddy SSE (`2026-12-12` — `docker inspect monavi-evolution` + `server.py:395-418`):** a Evolution API dispara eventos para `/api/v1/webhooks/whatsapp` (e multi-loja usa `/api/v1/e/{slug}/webhooks/whatsapp`). O `Caddyfile` precisa do matcher `@atendimento` com todas essas rotas + `flush_interval -1` para SSE.
8. **`BaseHTTPRequestHandler` incompatibilidade direta com WSGI + fan-out SSE (`2026-12-12` — `backend/server.py`):** `Pedido` (`2.951` linhas) escreve direto em `self.wfile` (inclusive downloads binarios), inviabilizando wrapper WSGI direto; solucao segura via `BoundedThreadingHTTPServer` (`request_queue_size = 512`, `ThreadPoolExecutor`, socket timeout `35s`, `SIGTERM` limpo) + `1` thread `NotificadorPostgres` (`LISTEN`) com fan-out `queue.Queue` por processo web e loops de fundo (`cw_service`, `foody_service`, `_retomar_ia_whatsapp_ao_subir`, `atendimento_followup_proativo`) isolados dos processos web.
9. **Contrato completo de `/api/v1/atendimento/resumo-badge` e resposta visual imediata no mobile (`2026-12-12` — `frontend/atendimento.js:266-318, 2427-2432`):** o endpoint leve precisa devolver `{ ok: true, resumo: { com_nao_lidas, travadas_humano }, handoffs_pendentes: [...] }` (com filtro `LUM-41`) em `db.leitura()`, e o clique mobile precisa atualizar `S.selecionadaId` + `atualizarClasseMobile()` antes do `await carregarDetalhe()`.
10. **Risco de *Split-Brain* nos 3 scripts SSH ao vivo + tabelas novas na VPS + janela quente de 7d em `raw_json` (`2026-12-12` — `02 - Recursos/scripts/` + VPS SQLite):** `auditar_vinculos_caixa.py`, `coletar_mobile_t3.py` e `verificar_consolidacao_dia.py` leem e gravam ao vivo na VPS (exigem `app.env` + `db.py` e quarentena `0440` do `.db` antigo na virada), enquanto os outros `3` operam offline sobre `.db.gz`. Na VPS existem tabelas novas alem das `119` do PC (`atendimento_pedidos_cw_ia`, `atendimento_confirmacao_pedido`, `atendimento_contatos_internos`, `atendimento_followup_agradecimento`), exigindo introspeccao dinamica em `T04`/`T05` e janela quente de `7` dias em `cw_pedidos.raw_json`.
11. **VPS com `Swap: 0` e alteracoes nao comitadas em `db.py` / `clientes_service.py` (`2026-12-12` — `free -m` + `git diff` VPS):** `backend/db.py` (`54 +-`) e `clientes_service.py` (`141 +++++-`) possuem mudancas vivas fora de commit na VPS; antes da virada do PostgreSQL 16 (`T05`), provisionar `/swapfile` de `2 GB` (`vm.swappiness=10`) e tuning explicito de memoria (`shared_buffers = 1GB`).
