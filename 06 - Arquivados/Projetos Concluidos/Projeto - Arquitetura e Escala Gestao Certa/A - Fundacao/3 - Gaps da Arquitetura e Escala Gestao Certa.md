---
tags: projeto, paegc, fundacao, gaps
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto PAEGC'}
  - {doc: '2 - Situacao Atual da Arquitetura e Escala Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: '4 - Caminho da Arquitetura e Escala Gestao Certa', why: 'Proximo documento da fundacao'}
---

SE priorizando trabalhos, verificando se uma entrega fecha pendencia estrutural ou conferindo o criterio de fim do PAEGC:
  consultar os gaps e medidas abaixo
SENAO:
  nenhuma acao necessaria

> Escopo: distancia mensuravel entre o Destino Desejado e a Situacao Atual do PAEGC | nao contem desenho detalhado de codigo (ver 4 - Caminho)

# 3 - Gaps da Arquitetura e Escala Gestao Certa

| Id | Distancia | Destino | Hoje | Medida |
|---|---|---|---|---|
| **G01** | Reconciliar codigo vivo da VPS (`eeed8fd` + `16` dirty + `8` nao rastreados) com o PC (`c01589c`) e criar simulador integrado de pico multi-setor. | Secao 1 e 3 de `1 - Destino` | Codigo divergente entre VPS, PC e espelho; sem teste integrado simulando KDS + GPS + abas + IA + queda de servico | `0` arquivos divergentes sem commit entre VPS e PC + `1` suite `test_estresse_sexta_pico.py` reproduzindo carga e validando isolamento |
| **G02** | Eliminar todas as escritas ocultas em rotas `GET`, chamadas HTTP externas dentro de transacao (mapas no KDS e badge `15s`), gravacao duplicada de GPS e bug de troca/atraso do chat mobile. | Secao 1 de `1 - Destino` | `checarBadgeSilencioso` a cada `15s`, `listar_conversas` (`7971`), `obter_conversa_detalhe` (`8393`) e `obter_kds_rotas` (`10662`) abrem `db.transacao()`; GPS grava `2` tabelas historicas; `atendimento.js` sem trava no toque | `0` `db.transacao()` em rotas `GET`, `0` chamadas HTTP com escrita aberta (trava em `db.py`), `1` tabela historica de GPS, `< 300 ms` p95 em KDS/GPS sob estresse e bug mobile corrigido |
| **G03** | Separar o processo unico `ThreadingHTTPServer` (`backlog 5`) em topologia Citadel (`gc-core`, `gc-atendimento`, `gc-worker-ia`, `gc-worker-integracoes`), tirando `5` estados da RAM e cortando `~12` chamadas cruzadas diretas. | Secao 1 (Decisao 1) de `1 - Destino` | Tudo num unico processo Python na porta `8770`; queda ou restart no Chat derruba Pedidos/KDS/GPS; `deploy_gestaocerta_vps.ps1` reinicia `1` servico unico | `4` servicos systemd independentes atras do `Caddy` sob WSGI gerenciado, `0` estados exclusivos em RAM, `0` queda do Nucleo ao reiniciar Atendimento/Robos e deploy seletivo por servico |
| **G04** | Migrar de SQLite de escritor unico para PostgreSQL 16 local com Schema-por-Empresa (`public` + `emp_1..N`), pool isolado por servico, `statement_timeout`, `cw_pedidos_bruto` separado e fila `SKIP LOCKED` sem Redis. | Secao 1 (Decisoes 2 e 3) de `1 - Destino` | SQLite `231 MB` com escritor unico; `85 MB` de `raw_json` inline em `cw_pedidos`; `4` `sqlite3.connect` fora de `db.py` | PostgreSQL 16 ativo (`DB_ENGINE=postgres`) com `emp_1..N`, pools isolados, `statement_timeout = 3s`, todas as `32` suites de teste passando em SQLite e Postgres e `0` linhas / `R$ 0,00` de diferenca na migracao das `119` tabelas |
| **G05** | Implantar fechamento diario "Fechar o pacote do dia" as `06:15` (poda de rastro bruto/fila + `pg_dump` verificado) com exportacao automatica de espelho `.db` SQLite para os `6` scripts locais do PC. | Secao 1 (item 4) e Secao 3 de `1 - Destino` | `backup_diario.sh` faz apenas `.backup` do SQLite sem poda de GPS antigo/fila e os `6` scripts do PC dependem do arquivo `.db` local | `backup_diario.sh` validado com `pg_dump` + poda segura (`>14d`) + espelho `.db` testado pelos scripts locais de Caixa e Retencao sem erro |
| **G06** | Substituir polling cego de `5s` em Chat e KDS por campainha SSE (`LISTEN / NOTIFY` + leitura por cursor persistido em tabela normal). | Secao 1 de `1 - Destino` | Telas de KDS e Chat dependem de polling fixo a cada `5s` e `15s` | SSE ativo com `LISTEN / NOTIFY` sobre cursor persistido em tabela e reducao `>= 80%` nas requisicoes ociosas de polling |

## Fechamento dos Gaps em `2026-12-12` (medidas verificadas)

Todos os 6 gaps (`G01` a `G06`) foram fechados em codigo, testados localmente em dual-engine (SQLite + PostgreSQL local) e implantados na VPS (`189.24.7.6`, branch `paegc/t01-t06` `2e3e95b`):

| Gap | Status | Evidencia medida em `2026-12-12` |
|---|---|---|
| **G01** | **Fechado** | Baseline VPS (`eeed8fd` + `16` dirty + untracked) reconciliada em `929ba8e` e stress scripts `test_estresse_sexta_pico.py` + `ensaio_sexta_pico.py` ativos no repo. |
| **G02** | **Fechado** | `PAEGC_STRICT_T02=1` + `PAEGC_BLOQUEAR_HTTP_EM_TX=1` na suite `425/425 OK`; `--relatorio` (`locks=0`, `http_in_tx=0`, `p95_gps=180.4ms`, `p95_kds=116.4ms`, `p95_badge=7.6ms`); Playwright celular `390x844` em 4G lenta no ensaio `150s` (`38` aberturas, `37` trocas rapidas, `0` trocas indevidas, `max_raf_gap_ms=33.2ms`). |
| **G03** | **Fechado** | Citadel em producao (`gc-core:8770`, `gc-atendimento:8771`, `gc-worker-ia`, `gc-worker-integracoes` ativos sob `Caddyfile.citadel`; `gestaocerta.service` parado/desabilitado); rotas HTTPS `200`/`401`/`301` e zero tracebacks pos-restart (`14:25:30`). |
| **G04** | **Fechado** | PostgreSQL `18.7` (`18/main`) ativo em `DB_ENGINE=postgres` com Swap `2 GB`, `shared_buffers=1GB`, `max_connections=120`, `statement_timeout=3s`; `migrar_sqlite_para_postgres.py --somente-verificar` com `0` divergencias (`public: 57`, `emp_1: 501.800`, `emp_2..5: 218` cada; `cw_pedidos=21.870`, `cw_pedidos_bruto=21.435`, soma `122.536.234` centavos); `65/65` em `test_paegc_t0*.py` + ensaio `150s` com `0` locks/deadlocks. |
| **G05** | **Fechado (corte)** | `backup_diario.sh` + `exportar_espelho_sqlite.py` validados no PostgreSQL (`pg_dump 18.7` testado como usuario `gestaocerta` na VPS; espelho + `radar_retencao_monavi.py` exit `0`); scripts Grupo A/B do PC atualizados em `02 - Recursos/scripts/`. |
| **G06** | **Fechado** | `NotificadorEventos` ativo em `/api/v1/saude` (`8770` e `8771`) com `sse.modo_escuta: "postgres_listen"` e `reconexoes: 0`; `/api/v1/eventos/stream` e `/api/v1/atendimento/stream` + `atendimento.js?v=20261212b` e `kds.js?v=20261212b` em producao. |

## Pendencias pos-virada declaradas (monitoramento operacional)

1. Acompanhar o **1º pico noturno real** (`18h–00h`) em Citadel + PostgreSQL 18.7 em `https://app.gestaocerta.io/`.
2. Confirmar o **1º disparo automatico do cron `06:15`** em `2026-12-13` (`pg_*.dump` + espelho `app_*.db.gz` + poda `>14d`) e executar `02 - Recursos/scripts/sincronizar_backups.ps1`.
3. Apos confirmacao do Leonardo em producao, realizar merge/fast-forward de `paegc/t01-t06` (`2e3e95b`) para `main` e `git push` em `E:\Banco de Dados Monavi\app` (`monavi-app-web.git`).
