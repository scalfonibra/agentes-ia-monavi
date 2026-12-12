---
tags: projeto, paegc, base, auditoria, vps
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Documento de referencia tecnica na gaveta B - Base do Projeto PAEGC'}
  - {doc: '2 - Situacao Atual da Arquitetura e Escala Gestao Certa', why: 'Fornece todos os numeros medidos em 2026-12-12 na VPS e no PC'}
---

SE verificando estado de partida da infraestrutura, divergencia de codigo VPS vs PC ou inventario SQLite para migracao ao PostgreSQL 16:
  consultar os dados medidos nesta auditoria antes de alterar arquivos ou banco
SENAO:
  nenhuma acao necessaria

> Escopo: registro tecnico somente-leitura obtido em 2026-12-12 na VPS (189.24.7.6) e no PC (E:\Banco de Dados Monavi\app e E:\Agentes IA Monavi) | nao substitui os cinco documentos da fundacao nem executa alteracoes

# Auditoria Inicial VPS vs PC (2026-12-12)

## 1. Infraestrutura medida na VPS (`189.24.7.6`)

| Item | Valor medido em 2026-12-12 | Fonte |
|---|---|---|
| Memoria RAM | `7.935 MB` totais (`1.453 MB` em uso, `6.481 MB` disponiveis, `Swap: 0`) | `free -m` via SSH somente-leitura |
| Disco (`/dev/sda1`) | `96 GB` totais, `21 GB` usados, `76 GB` livres (`22%`) em `/var/lib/gestaocerta` | `df -h /var/lib/gestaocerta` |
| Proxy reverso | `Caddy` escutando `:80` e `:443` (`LISTEN 0 4096`) com `reverse_proxy 127.0.0.1:8770` | `/etc/caddy/Caddyfile` e `ss -tlnp` |
| Servidor Python atual | `ThreadingHTTPServer` em `127.0.0.1:8770` com fila TCP `LISTEN 0 5` | `ss -tlnp` e `backend/server.py` |
| Bancos instalados | `psql`, `nginx`, `redis-server` ausentes no host | `which psql nginx redis-server` |
| Container WhatsApp | `monavi-evolution` em `127.0.0.1:8080` (`bridge`), webhook apontando para `https://app.gestaocerta.io/api/v1/webhooks/whatsapp` | `docker ps` e `docker inspect monavi-evolution` |
| Arquivos de banco na VPS | `monavi_novo.db` (`231 MB`), `master.db` (`60 KB`), subdiretorio `empresas/` e `midia_atendimento/`; tabelas novas alem das `119` do PC (`atendimento_pedidos_cw_ia`, `atendimento_confirmacao_pedido`, `atendimento_contatos_internos`, `atendimento_followup_agradecimento`) | `ls -lh /var/lib/gestaocerta/db/` e `sqlite3 ... ?mode=ro` |
| Versao em `VERSION` | `2.55.8` | `/opt/gestaocerta/app/VERSION` |

## 2. Divergencia de codigo VPS vs PC vs Espelho

| Ambiente | Commit Git | Situacao encontrada em 2026-12-12 |
|---|---|---|
| VPS (`/opt/gestaocerta/app`) | `eeed8fd` | Commits `bb46818` (`LUM-33`: IA fora da trava de escrita), `28f305f`, `7f9830c`, `62d6cbb`, `eeed8fd` + `16` arquivos modificados sem commit (incluindo `backend/db.py` `54 +-` com `BUSY_TIMEOUT_MS = 15000`, `_garantir_wal`, `_begin_immediate` e corte de `sincronizar` fora do PC oficial; `backend/clientes_service.py` `141 +++++-`; `backend/server.py` `23 +`; `frontend/atendimento.js` `352 +++++++++++--`; `frontend/styles.css` `174 ++++++-`) + itens nao rastreados (`backend/atendimento_confirmacao_pedido.py`, `backend/atendimento_segundo_pedido.py`, `backend/pedido_ia_cw.py`, `backend/areas_entrega_cw.json`, `extensao_chat/`, `backend/test_extensao_dom.js`, `test_atendimento_sem_lock.py` e `4` suites `test_*.py`) |
| PC oficial (`E:\Banco de Dados Monavi\app`) | `c01589c` | Atrasado em relacao a VPS tanto nos commits `bb46818..eeed8fd` quanto nos `16` arquivos modificados e nao rastreados da VPS (incluindo `db.py` e `clientes_service.py`), mantendo igual apenas `VERSION` e modulos nao alterados apos `c01589c` |
| Espelho (`E:\Agentes IA Monavi\backup-vps\gestaocerta`) | `da52906` | Historico Git distinto, desatualizado em relacao a producao |

## 3. Pontos de travamento confirmados na VPS viva (`eeed8fd`) e no codigo

- Mesmo apos `bb46818` (`LUM-33`) mover o Gemini de `ingerir_mensagem_ponte` para fora da trava de escrita, permanecem ativos na VPS em `eeed8fd`:
  - `listar_conversas` (`backend/atendimento_service.py:7971, 7990, 8004`) abrindo `db.transacao()`, sincronizando pedidos abertos do dia e chamando IA proativa em `GET /conversas`.
  - `obter_conversa_detalhe` (`backend/atendimento_service.py:8393`) abrindo `db.transacao()` em polling `GET`.
  - `checarBadgeSilencioso()` (`frontend/atendimento.js:2515-2537`) rodando a cada `15s` em todas as abas abertas do ERP chamando `GET /conversas`.
  - `obter_kds_rotas` (`backend/despacho_service.py:10652`) e `_obter_matriz_rua_con` / `_preencher_pares_google_distance_matrix` (`backend/despacho_service.py:7472-7525`) chamando OSRM e ate `25` requisicoes Google Distance Matrix dentro de `db.transacao()`, alem de `registrar_gps_entregador` (`despacho_service.py:14866`) gravando rastro em duas tabelas historicas (`despacho_entregador_rastro` e `entregas_gps_pontos`).

## 4. Inventario SQLite e dependencias locais (PC `E:\Banco de Dados Monavi\app`)

| Metrica | Quantidade | Observacao |
|---|---|---|
| Arquivos Python backend (nao-teste) | `35` (`96.998` linhas) | `32` arquivos de teste (`13.555` linhas) |
| Tabelas na copia local `monavi_novo.db` | `119` (`68` com `empresa_id`, `51` sem) | As `51` sem `empresa_id` incluem `caixa_diario(dia_operacional)`, `integracoes_api(id)`, `ecm_config(chave)`, `entregas_config(chave)`, `insumos(id)` e `fichas(id)` com PK simples |
| Chamadas `.execute` / `executemany` / `executescript` | `2.954` em `28` arquivos | `11` `executescript` em `5` arquivos |
| Uso de `db.transacao()` / `transacao_leve()` / `leitura()` | `285` / `21` / `181` | `7` `sqlite3.connect` diretos (`master_service.py:77,223,731`, `cw_service.py:3481`, `db.py` e `foody_service.py:1567` inativo) |
| Dialeto SQLite especifico | `110` `IFNULL`, `61` `INSERT OR IGNORE`, `5` `INSERT OR REPLACE`, `112` `ON CONFLICT`, `90` `.lastrowid`, `94` `sqlite_master`, `59` `PRAGMA`, `74` `strftime`/`julianday`, `12` `COLLATE NOCASE`, `106` `AUTOINCREMENT`, `7` `rowid`, `4` `json_extract` | `auth_service.py` (protegido) contem `1` `sqlite_master`, `3` `.lastrowid`, `3` `ON CONFLICT` e `15` referencias `sqlite3` |
| Scripts locais no PC que acessam dados da VPS | `6` scripts em `02 - Recursos/scripts/` | **Grupo A (ao vivo via SSH com leitura e escrita):** `auditar_vinculos_caixa.py`, `coletar_mobile_t3.py`, `verificar_consolidacao_dia.py`. **Grupo B (offline sobre `.db.gz` / backup):** `sincronizar_backups.ps1`, `radar_retencao_monavi.py`, `alerta_proativo_monavi.py` |
