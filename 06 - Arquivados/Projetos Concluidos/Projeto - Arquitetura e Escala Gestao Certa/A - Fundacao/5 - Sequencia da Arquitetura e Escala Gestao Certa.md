---
tags: projeto, paegc, fundacao, sequencia
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto PAEGC'}
  - {doc: '4 - Caminho da Arquitetura e Escala Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: 'Estado', why: 'Espelha o estado e os trabalhos em curso desta sequencia'}
  - {doc: 'Plano - Implementacao PAEGC Revisado', why: 'Plano tecnico v2 correspondente a esta sequencia T01 a T06'}
---

SE escolhendo o proximo trabalho a iniciar, conferindo dependencias entre entregas ou validando criterios de pronto do PAEGC:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: ordem oficial dos trabalhos T01 a T06 do Projeto PAEGC, com donos, conferentes e criterios binarios de conclusao | nao substitui a especificacao tecnica em 4 - Caminho

# 5 - Sequencia da Arquitetura e Escala Gestao Certa

## 1. Onde paramos

Fundacao do projeto criada em `2026-12-12` apos auditoria somente-leitura na VPS (`eeed8fd` + `16` modificados) e no PC (`c01589c`). Nenhuma alteracao foi aplicada ao ERP nem a VPS. Aguardando autorizacao do Leonardo para executar `T01`.

## 2. O tamanho real

- **6 trabalhos estruturados (`T01` a `T06`)**, estimados em `3` a `4` semanas no PC com entregas faseadas para a VPS sempre entre `06:15` e `17:30`.
- **Divisao de papeis:** execucao no PC pelo Operador Principal T3 (com subagentes de codigo dentro dos limites de `01 - Sistema/Usuario.md`); conferencia independente (`"quem fez nao confere"`) por subagente auditor separado + aprovacao explicita do Leonardo antes de cada deploy na VPS.

## 3. As regras da Sequencia

```
SE iniciando ou publicando qualquer trabalho de T01 a T06:
  executar e aprovar todos os testes localmente em copia temporaria isolada do banco antes de propor envio para a VPS
  agendar qualquer publicacao ou reinicio na VPS exclusivamente entre 06:15 e 17:30 mediante backup previo e autorizacao do Leonardo
SENAO:
  nenhuma acao necessaria
```

## 4. A ordem

| ID | Trabalho | O que entrega | Gaps | Quem faz | Quem confere | Depende de | Pronto quando | Risco |
|---|---|---|---|---|---|---|---|---|
| **T01** | Reconciliacao VPS -> PC + Simulador de Pico | Diff completo VPS (`eeed8fd` + `16` dirty incl. `db.py` e `clientes_service.py` + untracked) vs PC (`c01589c`), base alinhada no PC + `test_estresse_sexta_pico.py` | G01 | Operador T3 (PC, copia segura) | Subagente Conferente + Leonardo | — | `0` divergencias ocultas entre VPS e PC e `test_estresse_sexta_pico.py` reproduzindo contendimento no codigo base | Medio (arquivos sujos e untracked na VPS nao podem ser perdidos) |
| **T02** | Limpeza de Gargalos, Badge Leve (`/resumo-badge`), KDS sem Mapas, GPS 1 Tabela e Chat Mobile | Rota `/api/v1/atendimento/resumo-badge` (com `handoffs_pendentes` e filtro `LUM-41`), `GET`s em `db.leitura()`, fila de mapas no KDS, trava anti-HTTP em `db.py`, GPS unificado e fix + resposta visual imediata em `atendimento.js` | G02 | Operador T3 | Subagente Conferente + teste manual do Leonardo no PC | T01 | `0` `db.transacao()` em rotas `GET`, trava em `db.py` verde, KDS/GPS `< 300 ms` p95 no estresse e chat mobile validado | Baixo (alto ganho imediato em SQLite) |
| **T03** | Desacoplamento por Eventos + Topologia Citadel (`BoundedThreadingHTTPServer` + Caddy `@atendimento` + 2 Workers) | `eventos_dominio`, `fila_tarefas`, `estado_operacional` (`5` dicts RAM), `BoundedThreadingHTTPServer` (`backlog 512`, `ThreadPoolExecutor`, `SIGTERM`), loops do `main()` isolados nos `2` workers, `Caddy` (`@atendimento` com webhooks WhatsApp + `flush_interval -1`) e `deploy_gestaocerta_vps.ps1 -Servico` | G03 | Operador T3 | Subagente Conferente (teste de derrubada + webhook Evolution) + Leonardo | T02 | Derrubar `gc-atendimento` ou workers mantem `gc-core` (Pedidos/KDS/GPS) respondendo `HTTP 200`, webhooks WhatsApp roteados a `:8771` e deploy seletivo validado | Medio (roteamento `Caddy` e sessao/SSE entre portas) |
| **T04** | Camada Dual `db.py` + Schema PostgreSQL 16 (por Empresa) + Teste nos 2 Bancos | `DB_ENGINE=sqlite\|postgres` (`psycopg` v3), schemas `public` + `emp_1..N` (introspeccao dinamica de tabelas), shim `auth_service.py`, `UNLOGGED` efemero, `statement_timeout 3s` e janela quente `7d` em `cw_pedidos.raw_json` + `cw_pedidos_bruto` | G04 | Operador T3 | Subagente Conferente | T01 (pode iniciar em paralelo apos T02) | Todas as `32+` suites backend (incluindo as novas suites da VPS) passando tanto em SQLite quanto em PostgreSQL 16 local no PC | Alto (dialeto SQL em `2.954` queries; mitigado mantendo compatibilidade dual) |
| **T05** | Script de Migracao `100%`, Swap `2 GB`, Pacote do Dia `06:15` + Anti-Split-Brain + Virada VPS | `migrar_sqlite_para_postgres.py` dinamico com batimento zero-diferenca, `/swapfile` `2 GB` + tuning PostgreSQL, Grupo A (`app.env` + `db.py` ao vivo no Postgres) vs Grupo B (`backup_diario.sh` com `pg_dump -Fc`, poda `>14d`, janela `7d` `raw_json` e espelho `.db.gz`), quarentena `0440` do `.db` antigo e virada as `06:15` | G04, G05 | Operador T3 + Leonardo | Subagente Conferente + batimento de Caixa/Retencao nos scripts locais | T03, T04 | Batimento tabela por tabela e centavo a centavo com `0` diferenca, `DB_ENGINE=postgres` ativo na VPS apos `06:15` e `6` scripts do PC operando sem split-brain | Alto (virada de dados; mitigado por janela `06:15` + rollback `DB_ENGINE=sqlite`) |
| **T06** | Tempo Real SSE (`1` Listener `LISTEN/NOTIFY` + Fan-Out) e Base para Loja Web Propria | `1` thread `NotificadorPostgres` (`LISTEN`) + fan-out `queue.Queue` por processo web em pool separado sobre cursor persistido, reduzindo polling de `5s` | G06 | Operador T3 | Subagente Conferente + teste de reconexao 4G | T03, T05 | Queda `>= 80%` nas requisicoes ociosas de polling sem prender conexoes de API e atualizacao imediata apos reconexao | Baixo |

## 5. Decisoes sobre pontos soltos

- As `5` pontas soltas levantadas na auditoria de `2026-12-12` estao alocadas: espelho `.db` (`T05`), `5` estados RAM (`T03`), `4` conexoes diretas + shim `auth_service.py` (`T04`), chat do entregador via fila (`T03`) e deploy seletivo (`T03`).

## 6. O que sobe ao humano

- Confirmacao para iniciar **`T01`** (coleta somente-leitura do estado atual de `/opt/gestaocerta/app` na VPS para reconciliar com o PC).
- Aprovacao explicita antes de cada publicacao na VPS (`T02`, `T03`, `T05` e `T06`), sempre dentro da janela `06:15–17:30`.
