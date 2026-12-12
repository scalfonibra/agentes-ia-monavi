---
tags: projeto, paegc, arquitetura, postgresql
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: '1 - Destino Desejado da Arquitetura e Escala Gestao Certa', why: 'O que o projeto quer'}
  - {doc: '2 - Situacao Atual da Arquitetura e Escala Gestao Certa', why: 'Onde o projeto esta'}
  - {doc: '3 - Gaps da Arquitetura e Escala Gestao Certa', why: 'O que falta'}
  - {doc: '4 - Caminho da Arquitetura e Escala Gestao Certa', why: 'Qual caminho'}
  - {doc: '5 - Sequencia da Arquitetura e Escala Gestao Certa', why: 'Em que ordem'}
  - {doc: 'Como Operar', why: 'Regras praticas de execucao deste projeto'}
  - {doc: 'Estado', why: 'Estado estruturado deste projeto'}
  - {doc: 'Auditoria Inicial VPS vs PC (2026-12-12)', why: 'Base tecnica de referencia da auditoria inicial'}
  - {doc: 'Plano - Implementacao PAEGC Revisado', why: 'Plano tecnico detalhado v2 com as 7 blindagens de producao'}
  - {doc: 'Lista de Descobertas', why: 'Fila viva de descobertas do projeto'}
  - {doc: '1 - Destino Desejado', why: 'Este projeto materializa o pilar de producao estavel e dados unificados da empresa'}
---

SE trabalhando no Projeto - Arquitetura e Escala Gestao Certa:
  ler `A - Fundacao/` primeiro (os cinco documentos, na ordem)
SENAO:
  nenhuma acao necessaria

> Escopo: README do Projeto - Arquitetura e Escala Gestao Certa (`PAEGC`), com suas cinco gavetas (`A - Fundacao/`, `B - Base/`, `C - Em Producao/`, `D - Pronto/`, `E - Arquivo/`) | nao traz o conteudo dos cinco documentos nem altera codigo do Gestao Certa

# Projeto - Arquitetura e Escala Gestao Certa

## Identificacao

- **Sigla:** PAEGC
- **Ancora no nivel acima:** `03 - Crescimento/1 - Destino Desejado.md` (pilar 2: dados unificados e producao estavel) e decisao arquitetural direta do Leonardo em `2026-12-12`.
- **Dono:** Operador Principal T3 (conduz e executa localmente no PC); Leonardo decide direcao e aprova cada publicacao.
- **Devolver para:** Leonardo
- **Status:** `concluido` (em producao na VPS `189.24.7.6` em `2026-12-12`; arquivado em `06 - Arquivados/Projetos Concluidos/Projeto - Arquitetura e Escala Gestao Certa` com pendencias pos-virada declaradas)

## Fundacao

- **1 - Destino Desejado:** `A - Fundacao/1 - Destino Desejado da Arquitetura e Escala Gestao Certa.md`
- **2 - Situacao Atual:** `A - Fundacao/2 - Situacao Atual da Arquitetura e Escala Gestao Certa.md`
- **3 - Gaps:** `A - Fundacao/3 - Gaps da Arquitetura e Escala Gestao Certa.md`
- **4 - Caminho:** `A - Fundacao/4 - Caminho da Arquitetura e Escala Gestao Certa.md`
- **5 - Sequencia:** `A - Fundacao/5 - Sequencia da Arquitetura e Escala Gestao Certa.md`
- **Como Operar:** `A - Fundacao/Como Operar.md`
- **Estado:** `A - Fundacao/Estado.json`

## Base, producao e entregas

- **Auditoria inicial:** `B - Base/Auditoria Inicial VPS vs PC (2026-12-12).md`
- **Plano detalhado v2:** `B - Base/Plano - Implementacao PAEGC Revisado.md`
- **Evidencia do ensaio geral (150s):** `D - Pronto/ensaio-sexta-20261212-132054/`
- **Descobertas arquivadas:** `E - Arquivo/Lista de Descobertas.md`

## Pendencias pos-virada declaradas (monitoramento operacional)

1. Acompanhar o 1º pico noturno real (`18h–00h`) em Citadel + PostgreSQL 18.7 (`https://app.gestaocerta.io/`).
2. Confirmar o 1º disparo automatico de `backup_diario.sh` as `06:15` em `2026-12-13` (`pg_*.dump` + espelho `app_*.db.gz`) e rodar `02 - Recursos/scripts/sincronizar_backups.ps1`.
3. Apos validacao do Leonardo em producao, executar merge/fast-forward de `paegc/t01-t06` (`2e3e95b`) para `main` e push em `monavi-app-web.git`.

## O que este projeto alimenta no macro

Elimina definitivamente os travamentos concorrentes (`database is locked`) e quedas em cascata no ERP Gestao Certa, separa o Nucleo operacional (`Pedidos`, `KDS`, `Entregas`, `Gestao`, base `loja_service.py`) do `Atendimento / Chat` e dos robos externos sob `Caddy`, e migra a persistencia de SQLite para **PostgreSQL** (`18.7` no Ubuntu 26.04 da VPS) em modelo multi-empresa (`Schema-por-Empresa`), preservando a compatibilidade dos scripts locais de Caixa e Retencao e preparando o sistema fechado para receber uma futura pagina web propria de pedidos.

## Pessoas e agentes

- **Leonardo (dono da Pizzaria Monavi):** define direcao arquitetural, valida testes locais de celular/operacao e autoriza publicacoes na VPS fora da janela `18:00–06:00`.
- **Operador Principal (T3 Code):** conduz reconciliacao VPS -> PC, desenvolvimento em copia isolada, testes de estresse e virada controlada em `T01` a `T06`.
- **Subagente Conferente (independente):** audita alteracoes, testes em dual-engine e batimento numerico antes de cada entrega ("quem fez nao confere").
