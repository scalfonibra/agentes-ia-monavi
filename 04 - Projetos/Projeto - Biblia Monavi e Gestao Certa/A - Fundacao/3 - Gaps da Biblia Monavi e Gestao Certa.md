---
tags: projeto, fundacao, bmgc, gaps
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do projeto BMGC'}
  - {doc: '2 - Situacao Atual da Biblia Monavi e Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: '4 - Caminho da Biblia Monavi e Gestao Certa', why: 'Proximo documento da fundacao'}
---

SE decidindo o que atacar nos proximos dias com base no Projeto Mestre:
  ler esta tabela de gaps para verificar a distancia medida ate o destino
SENAO:
  nenhuma acao necessaria

> Escopo: responde "o que falta" no nivel do Projeto Mestre `BMGC` com medida verificavel por gap | nao detalha os versiculos individuais (ver `B - Base/Pagina 1..3`)

# 3 - Gaps da Biblia Monavi e Gestao Certa

Status: rascunho baseado no inventario de `2026-12-03`.

| Id | Distancia (o que falta fechar) | Destino (secao do doc 1) | Hoje (secao do doc 2) | Medida (criterio verificavel) |
|---|---|---|---|---|
| BG01 [FECHADO 2026-12-03] | Consolidar todo o historico (`v0.1` a `v2.53.5`) e pendencias em 1 projeto mestre paginado (Livro/Capitulo/Versiculo) com pouco texto. | 1. A vontade | O retrato (`9` Livros, `22` Capitulos, `78` Versiculos em `3` Paginas) | `3` arquivos `Pagina 1..3` + fundacao completa em `04 - Projetos/` validados sem erros (`sim`). |
| BG02 | Reconciliar documentos macro em `03 - Crescimento/` (`2 - Situacao Atual`, `3 - Gaps`, `5 - Sequencia`), hoje parados em `v2.36`/`v2.45`, com o estado real `v2.53.5`. | 2. O que muda para os agentes | Retrato (`03 - Crescimento/` defasado) | `100%` dos documentos de `03 - Crescimento/` atualizados para `2026-12-03` (`sim`/`nao`). |
| BG03 | Fechar **Fase 2 — Colaboradores** no cruzamento Extrato Pluggy ⇄ Folha (CPF, frequencia, coluna `Extrato`, baixa automatica em Fiados e DRE `6.1`). | 1. A vontade (Financeiro) | O que ja existe (so Fase 1 Entregadores em `v2.53.0`) | Testes locais + conferencia independente + deploy na VPS validados para Folha de Colaboradores (`sim`/`nao`). |
| BG04 | Resolver visibilidade da fatura de Cartao de Credito no Pluggy (`Itau Empresas Visa final 8288`: puxar itens da fatura ou permitir rateio multi-categoria no lancamento da fatura) e zerar fila pendente de Extratos/Caixa Out-Nov. | 1. A vontade (Financeiro) | O que nao foi medido (`0` lancamentos detalhados do cartao no banco) | Fatura detalhada/rateavel no ERP (`sim`/`nao`) e `0` lancamentos/caixas criticos em aberto no mes fechado (`sim`/`nao`). |
| BG05 | Concluir ajustes finos pendentes nos portais externos (`99Food`: foto Pizza P + opcional *Turbine sua Pizza*; `iFood`: sabores doces `3629930`/`3629931` ao repor estoque) e baixar fiados `pendente` no CW. | 1. A vontade (Cardapio/Financeiro) | O retrato (`Diario - 2026-12-02` e run `479`) | `100%` dos itens operacionais pendentes de portais concluidos ou arquivados (`sim`/`nao`). |
| BG06 | Acompanhar o ciclo de medicao `7 / 15 / 30 dias` do Engenheiro de Cardapio (`09/12`, `17/12`, `01/01`), estruturar retencao de clientes (`Etapa 5`) e fechar 1o mes completo de DRE (Nov/2026) com atualizacao de insumos. | 1. A vontade | O retrato (`Etapa 4.3` agendada para `09/12 10:00`) | `1` DRE mensal fechada sem pendencia + ciclos `7/15/30d` registrados (`sim`/`nao`). |
| BG07 | Executar a Fase 3 (`G07`): importar acervo da mentoria Dellamarque em `02 - Recursos/`, definir rotina semanal de alertas proativos e agendar `sincronizar_backups.ps1` no Windows. | 1. A vontade | Retrato (`7` skills atuais; sem rotina semanal proativa nem cron Windows off-site) | `sincronizar_backups.ps1` agendado + acervo importado + `>= 1` ciclo proativo liberado e rodando (`sim`/`nao`). |

## Gaps ainda sem retrato

- Numero exato de caixas de Outubro/Novembro e linhas do Extrato Pluggy aguardando conciliacao manual na base de producao.
- Lista final de materiais da mentoria do Dellamarque que o Leonardo deseja importar para `02 - Recursos/`.
