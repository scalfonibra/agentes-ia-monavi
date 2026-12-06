---
tags: projeto, fundacao, bmgc, situacao-atual
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do projeto BMGC'}
  - {doc: '1 - Destino Desejado da Biblia Monavi e Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: '3 - Gaps da Biblia Monavi e Gestao Certa', why: 'Proximo documento da fundacao'}
---

SE precisando saber de onde sairam os dados que montaram a Arvore Biblica:
  consultar este retrato e suas fontes medidas em `2026-12-03`
SENAO:
  nenhuma acao necessaria

> Escopo: responde "onde estamos" em fatos e numeros medidos antes e na abertura do projeto `BMGC` | nao prescreve ordem de ataque (isso e a Sequencia)

# 2 - Situacao Atual da Biblia Monavi e Gestao Certa

Status: rascunho preenchido com fatos medidos em `2026-12-03` (para conferencia humana).

## 1. Resumo em uma tela

Ate `2026-12-03`, a Pizzaria Monavi e o ERP Gestao Certa acumularam **135 commits de evolucao no ERP** (`v0.1` a `v2.53.5`), **18 commits de governanca no workspace** (`agentes-ia-monavi`), **482 turnos anteriores na thread principal**, **3 threads paralelas** e **7 pastas em `05 - Trabalho/`**. Parte relevante da fundacao macro (`03 - Crescimento/`) parou de ser atualizada por volta de `2026-11-28`, enquanto novas frentes seguiram avancando rapidamente (Extensao Conciliador `v2.3.5`, Open Finance Pluggy, DRE 10 linhas, Engenheiro de Cardapio `C2`, App do Entregador ao vivo, Cruzamento Pluggy × Folha Fase 1 e Alinhamento 1:1 dos 3 portais). O risco real era perder a visibilidade do todo e das pendencias abertas entre modulos.

## 2. O retrato

| Indicador medido | Valor em `2026-12-03` | Fonte exata |
|---|---|---|
| Commits totais do ERP Gestao Certa (`v0.1` `32711c5` → `v2.53.5` `050cd5d`) | `135` commits | `git -C "E:\Banco de Dados Monavi\app" log --oneline --reverse` |
| Versao em producao na VPS (`app.gestaocerta.io`) | `v2.53.5` (`050cd5d`, `HTTP 200 OK`) | `01 - Sistema/Estado.json` e thread principal run `480` |
| Commits do workspace DellOS (`agentes-ia-monavi`) | `18` commits (`9f0f581` → `e743323`) | `git -C "E:\Agentes IA Monavi" log --oneline --reverse` |
| Threads top-level ativas/historicas no projeto | `4` threads (`Agente Monavi`, `Mapear produtos`, `Revisor e Corretor`, `Fruta Baixa`) | `t3_thread_list` em `2026-12-03` |
| Skills e Rules locais instaladas | `28` skills + `12` rules | `.claude/skills/` e `.claude/rules/` em `2026-12-03` |
| Projetos pre-existentes em `04 - Projetos/` | `1` (`Projeto - Engenheiro de Cardapio Monavi`) | Listagem de `04 - Projetos/` em `2026-12-03` |
| Pastas de trabalhos em `05 - Trabalho/` | `7` trabalhos (Fases 1, 2 e Etapa 8) | Listagem de `05 - Trabalho/` em `2026-12-03` |
| Tarefa agendada ativa no T3 | `1` (`Reavaliacao 7 dias` para `09/12/2026 10:00`) | `list_scheduled_tasks` em `2026-12-03` |
| Arvore unica paginada cobrindo toda a historia (`BMGC`) | `9` Livros, `22` Capitulos, `78` Versiculos em `3` Paginas criados agora | `04 - Projetos/Projeto - Biblia Monavi e Gestao Certa/B - Base/` |

## 3. O que ja existe

- **ERP Gestao Certa (`E:\Banco de Dados Monavi\app`):** nucleo multiempresa (`master.db`), CardapioWeb API + webhook, Cardapio/CMV, Area de Clientes, KDS Cozinha/Despacho, App `/entregador` ao vivo, Equipe/Folha/Fiados (Fase 1 Pluggy), Caixa lado a lado + tags `#XXXX ↗`, Extrato Pluggy c/ regras aprendidas, DRE 10 degraus e Fruta Baixa + Engenheiro de Cardapio `C2`.
- **Extensao Conciliador Monavi (`v2.3.5`):** coleta e conciliacao de Rede, Tuna, iFood, 99Food e Pluxee.
- **Governanca DellOS v4 (`E:\Agentes IA Monavi`):** `CLAUDE.md`, `01 - Sistema/`, `02 - Recursos/`, `03 - Crescimento/`, `04 - Projetos/` e `05 - Trabalho/`.

## 4. O que nao foi medido

- Quantidade exata de lancamentos `Pendentes` atuais na aba **Extratos (Pluggy)** e de caixas retroativos abertos de Outubro/Novembro na producao (nao consultados nesta sessao para nao depender de consultas pesadas em horario comercial/madrugada).
- Listagem completa dos materiais ainda guardados externamente da mentoria do Dellamarque (`G07`), pois dependem de fornecimento e liberacao do Leonardo.
- Lista detalhada de itens do Cartao de Credito `Itau Empresas Visa final 8288` fora da conta corrente no Pluggy.
