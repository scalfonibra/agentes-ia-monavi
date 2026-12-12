---
tags: projeto, paegc, fundacao, situacao-atual
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto PAEGC'}
  - {doc: '1 - Destino Desejado da Arquitetura e Escala Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: '3 - Gaps da Arquitetura e Escala Gestao Certa', why: 'Proximo documento da fundacao'}
  - {doc: 'Auditoria Inicial VPS vs PC (2026-12-12)', why: 'Base detalhada de onde vieram todas as medicoes abaixo'}
---

SE precisando saber o retrato real atual do servidor, banco e codigo do Gestao Certa antes de planejar ou executar um trabalho do PAEGC:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: fotografia tecnica verificada em 2026-12-12 na VPS (189.24.7.6), no PC (E:\Banco de Dados Monavi\app) e em E:\Agentes IA Monavi | nao define solucoes nem gaps

# 2 - Situacao Atual da Arquitetura e Escala Gestao Certa

## 1. Resumo em uma tela

Em `2026-12-12`, o Gestao Certa (`v2.55.8`) roda na VPS Hostinger dentro de **um unico processo Python** (`ThreadingHTTPServer`, `127.0.0.1:8770`, fila TCP `5`) atras do proxy reverso `Caddy`, compartilhando um arquivo SQLite principal de `231 MB` em WAL (`monavi_novo.db`). A VPS (`eeed8fd`, com `16` arquivos modificados localmente) ja recebeu a correcao parcial da IA no chat (`bb46818`, `LUM-33`), mas **continuam ativos na producao** bloqueios graves de escrita no KDS/mapas (`despacho_service.py`), em `listar_conversas` e `obter_conversa_detalhe` (`atendimento_service.py`), o polling global `checarBadgeSilencioso()` a cada `15s` em todas as abas (`frontend/atendimento.js`) e o acoplamento sincrono de todos os modulos no mesmo processo.

## 2. O retrato (medido em `2026-12-12`)

| Dimensao | Medicao atual | Fonte e data |
|---|---|---|
| VPS Hostinger (`189.24.7.6`) | `7.935 MB` RAM (`6.481 MB` disponiveis, `Swap: 0`), `76 GB` livres em `/dev/sda1`, proxy `Caddy` ativo em `:80/:443` | SSH somente-leitura `free -m`, `df -h`, `ss -tlnp` (`2026-12-12`) |
| Servidor web | `1` processo Python (`gestaocerta.service`) com `ThreadingHTTPServer`, backlog `5`, subindo `cw_service`, `foody_service` e `atendimento_followup_proativo` na mesma memoria | `backend/server.py:2937-2947` e `ss -tlnp` (`2026-12-12`) |
| Base de codigo e divergencia | VPS em `eeed8fd` (`16` modificados + `8` nao rastreados + `2` servicos novos); PC em `c01589c` (`35` arquivos backend com `96.998` linhas + `32` testes com `13.555` linhas); espelho em `da52906` | `git log`/`sha256sum` VPS vs PC (`2026-12-12`) |
| Banco SQLite na VPS | `monavi_novo.db` (`231 MB`), `master.db` (`60 KB`), `empresas/*.db`; na copia local (`40 MB`): `119` tabelas (`68` com `empresa_id`, `51` sem) | `ls -lh` na VPS e `sqlite_master` (`2026-12-12`) |
| Gargalos restantes confirmados | `checarBadgeSilencioso()` chama `GET /conversas` a cada `15s` em qualquer aba; `listar_conversas` (`7971`) e `obter_conversa_detalhe` (`8393`) abrem `db.transacao()`; `obter_kds_rotas` (`10662`) chama OSRM + ate `25` Google Maps em `db.transacao()` | `frontend/atendimento.js:2515-2537`, VPS `atendimento_service.py`, `despacho_service.py:7472-7525` (`2026-12-12`) |
| Acoplamento e estados volateis | `~12` chamadas diretas entre `despacho_service`, `atendimento_service` e `cw_service`; `5` estados ao vivo em RAM (`_ponte_ultimo_ping_em`, `_jobs_estado`, `_status_coletor`, `_wpp_lotes`, `_LOGIN_FALHAS`) | Varredura AST/regex no backend (`2026-12-12`) |
| Dependencias locais de SQLite | `6` scripts do PC em `02 - Recursos/scripts/` abrem `monavi_novo.db` localmente; `4` `sqlite3.connect` diretos fora de `db.py` | Varredura `E:\Agentes IA Monavi` e `backend/*.py` (`2026-12-12`) |

## 3. O que ja existe e se aproveita

- **Camada `backend/db.py`:** centraliza `leitura()`, `transacao()`, `transacao_leve()` e `usar_empresa()` com `ContextVar`, reduzindo a superficie de adaptacao para PostgreSQL 16 (salvo `4` conexoes diretas em `master_service.py` e `cw_service.py`).
- **Correcao `LUM-33` (`bb46818`) na VPS:** separou o Gemini da trava de escrita em `ingerir_mensagem_ponte` e `gerar_sugestao_conversa` e trouxe o teste `backend/test_atendimento_sem_lock.py`.
- **Proxy `Caddy` e esteira de deploy/backup:** `Caddyfile` ja encaminha `app.gestaocerta.io` por proxy reverso local; `deploy_gestaocerta_vps.ps1` e `backup_diario.sh` ja executam compilacao previa, backup e verificacao HTTP.

## 4. O que nao foi medido

- Consumo real de RAM sob carga de sexta-feira a noite com PostgreSQL 16 + `4` processos (`gc-core`, `gc-atendimento`, `gc-worker-ia`, `gc-worker-integracoes`) na VPS de `8 GB`.
- Taxa exata de reconexao SSE em rede movel 4G dos entregadores e atendentes antes da implantacao da campainha `LISTEN / NOTIFY`.
- Conteudo linha a linha dos `16` arquivos modificados sem commit na VPS (sera auditado na tarefa `T01`).
