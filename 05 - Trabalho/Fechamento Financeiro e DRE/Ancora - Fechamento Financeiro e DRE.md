---
tags: dellos, trabalho, tor, dre, financeiro
Data de Criacao: 2026-12-07
Ultima Atualizacao: 2026-12-07
connects_to:
  - {doc: '01 - Sistema/Arquitetura.md', why: 'Define a anatomia deste trabalho'}
  - {doc: '04 - Projetos/Projeto - Biblia Monavi e Gestao Certa/B - Base/Pagina 3 - Livros VII a IX.md', why: 'Controla os versiculos de Pluggy, Extratos e DRE (Livro VII)'}
---

SE retomando o trabalho Fechamento Financeiro e DRE:
  ler esta ancora, C - Pronto e Pagina 3 do BMGC antes de agir
SENAO:
  nenhuma acao necessaria

> Escopo: auditoria mensal da DRE ponta a ponta, limpeza dos extratos pendentes e evolucao Pluggy/Cartao Itaú `8288` (`Livro VII`) + Caixas Retroativos (`Livro VI 2:3`).

# Âncora — Fechamento Financeiro e DRE

## Objetivo

Fechar e auditar mensalmente a **DRE Gerencial Oficial** da Pizzaria Monavi no Gestão Certa (`Livro VII 3:3`), mapear pendências residuais de extratos e caixas retroativos, e preparar as próximas entregas técnicas (`Livro VII 1:3` Cartão Itaú `8288` / Rateio + `Livro V 2:3` Folha Colaboradores Fase 2).

## Contexto e fontes

- Banco auditado em produção (somente leitura `?mode=ro`): `/var/lib/gestaocerta/db/monavi_novo.db` em `2026-12-07`.
- Módulo oficial utilizado: `dre_service.obter_dre({"mes": ["2026-11"]})` pós-deploy `a742c61` (já com separação `4.4 Taxas de Entrega` × `6.4 Entregadores Fixos` aplicada em `ff9434d`).

## O que falta

| Lacuna | Hoje | Alvo | Medida |
|---|---|---|---|
| Auditoria da 1ª DRE mensal (`Livro VII 3:3`) | **Concluída (`2026-11`)** em [Relatorio - Auditoria DRE Ponta a Ponta 2026-11.md](C%20-%20Pronto/Relatorio%20-%20Auditoria%20DRE%20Ponta%20a%20Ponta%202026-11.md) | Replicar todo dia 05 do mês seguinte | 100% vendas fechadas + cruzamento Compras × CMV + provisões `1/12` verificadas |
| Zerar `108` extratos pendentes (`Livro VII 2:4`) | `58` Out + `42` Nov + `8` Dez (`R$ 6.968,44`) | `0` pendentes em Out/Nov/Dez | Fila `Pendentes` zerada no Gestão Certa |
| Cartão Itaú Empresas Visa `8288` + Rateio (`Livro VII 1:3`) | Conta `id=4` detectada no Pluggy (`R$ 1.809,05`), sem sync de transações `CREDIT` | Fatura item a item ou rateio multi-categoria no extrato | `pluggy_service.py` + `extrato_service.py` em produção |
| Lançar DAS, Gás GLP, Aluguel, Sistemas, Contabilidade e Provisões `1/12` | `fin_despesas_recorrentes` com `0` registros; categorias zeradas em Nov/26 | Despesas fixas mensais e `1/12` recorrentes ativos | Lucro Líquido refletindo impostos e provisões |
| Caixas retroativos Out/Nov (`Livro VI 2:3`) | `28` dias Out (`223` ped.) + `15` dias Nov (`66` ped.) + `2` dias Dez (`11` ped.) | Caixas conferidos | Pendências residuais quitadas na tela Caixa |

## Entregáveis

1. [x] `C - Pronto/Relatorio - Auditoria DRE Ponta a Ponta 2026-11.md` — Auditoria completa da 1ª DRE mensal (`2026-11`), cruzamento `CMV Teórico × Compras Reais`, avaliação de `1/12` / despesas zeradas, mapa de `108` extratos pendentes, diagnóstico de Caixas Retroativos, Fiados e Cartão `8288`.
2. [ ] Implementação `Livro VII 1:3` (Cartão Itaú `8288` Pluggy + Rateio multi-categoria de fatura).
3. [ ] Mutirão de classificação dos `108` extratos pendentes + cadastro de despesas recorrentes e provisões `1/12`.
