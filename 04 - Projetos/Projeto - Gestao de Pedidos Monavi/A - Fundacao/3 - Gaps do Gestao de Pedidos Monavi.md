---
tags: fundacao, gaps, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: 'README', why: 'Indexa as seis distâncias que o GPM precisa fechar'}
---

SE avaliando se um trabalho fechou um gap do GPM:
  comparar o resultado medido com a medida do gap e registrar a evidência na Situação Atual
SENAO:
  nenhuma ação necessária

> Escopo: seis distâncias entre a operação atual e a desejada, com medidas de fechamento | as rotas estão no Caminho.

# 3 - Gaps do Gestão de Pedidos Monavi

A linha de base é o retrato de 12–13/12/2026. [2 - Situação Atual](2%20-%20Situacao%20Atual%20do%20Gestao%20de%20Pedidos%20Monavi.md)

As referências às seções do destino abaixo apontam para o documento 1. [1 - Destino Desejado](1%20-%20Destino%20Desejado%20do%20Gestao%20de%20Pedidos%20Monavi.md)

## G01 — Base unificada e catálogo

- **Distância** — pedidos e catálogo ainda têm regras de identificação, disponibilidade e preço incompletas no ERP.
- **Destino** — §§ 1 e 2, dados no banco próprio e catálogo reaproveitado no fluxo de pedidos.
- **Hoje** — Situação Atual §§ 2 e 3, com erros no espelho, preço mínimo ausente e itens de marketplaces sem vínculo.
- **Medida objetiva** — em SQLite e PostgreSQL, os cinco grupos medidos aceitam repetição dentro dos limites, itens e opções `MISSING` ficam visíveis como em falta e indisponíveis para compra, e o preço “A partir de” corresponde à combinação de menor custo permitida. Reprocessar uma entrada por polling e webhook gera um único pedido. Um item sem `item_id` de cada marketplace entra com os dados originais e é vinculado quando existe de-para, ou fica disponível para revisão.

## G02 — Gestor ao vivo, retirada e KDS

- **Distância** — o KDS existente ainda precisa receber do Gestor nativo os pedidos liberados, as retiradas e as mudanças de estado.
- **Destino** — §§ 1 e 2, atendimento e cozinha operam a mesma fila no ERP.
- **Hoje** — Situação Atual §§ 1 e 3, com entradas e KDS existentes e referência operacional no portal externo.
- **Medida objetiva** — pedidos de Site, iFood e 99Food aparecem uma vez no Gestor ao vivo e os avanços elegíveis retornam ao CardápioWeb pela API autorizada. Um `pending_online_payment` fica fora do KDS até a confirmação. Uma retirada percorre preparo, pronto e retirada concluída sem entrar em rota. O cancelamento de cada marketplace exibe a orientação de tratar no portal externo.

## G03 — Impressão térmica e numeração do dia

- **Distância** — o ERP precisa operar a impressão no PC do caixa e atribuir números de pedido concorrentes com virada de dia operacional.
- **Destino** — §§ 1 e 2, impressão térmica acionada no Gestão Certa.
- **Hoje** — Situação Atual §§ 2 e 4, com Epson TM-T20 confirmada e configuração de impressão do CardápioWeb pendente de observação.
- **Medida objetiva** — a Epson TM-T20 imprime uma via legível no PC real do caixa e permite reimpressão identificada. Em PostgreSQL, a criação concorrente gera zero números duplicados no mesmo dia operacional. O teste de 05:59:59 e de 06:00 confirma a troca de sequência no horário definido.

## G04 — PDV e cobertura de entrega

- **Distância** — o lançamento manual e a avaliação dos polígonos precisam funcionar no ERP com o catálogo, Clientes, Fiados e Despacho existentes.
- **Destino** — §§ 1 a 3, lançamento no PDV, retirada rápida e preservação do repasse e das regras de equipe.
- **Hoje** — Situação Atual §§ 1 a 3, com PDV e 15 polígonos mapeados no CardápioWeb, além de módulos do ERP disponíveis para reaproveitamento.
- **Medida objetiva** — os 15 polígonos são conferidos com pontos de cobertura, bloqueio e prioridade, com a taxa e o prazo esperados sem alterar o repasse por km. O caixa finaliza uma retirada sem cliente, um fiado com reflexo na Folha e um lanche de equipe com CMV sem venda ou desconto em Folha. Troca e divisão de pagamento, edição e cancelamento de item mantêm totais e histórico coerentes.

## G05 — Caixa Operacional do Dia

- **Distância** — a conferência existente precisa sustentar o fechamento operacional com dinheiro físico, dinheiro em rota e vendas por forma de pagamento.
- **Destino** — §§ 1 e 2, Caixa do Dia conduzido no Gestão Certa, com o dinheiro em rota visível para a operação.
- **Hoje** — Situação Atual §§ 1, 3 e 4, com Conferência de Caixa e de Entregas existentes e etapas de fechamento do portal a observar com a loja aberta.
- **Medida objetiva** — um dia de referência fecha com abertura, suprimento, sangria, vendas e recebimentos de fiado conciliados em centavos. O valor a entregar aparece em rota até a conferência, passa à gaveta uma única vez e respeita a Trava Vermelha. Os totais mantêm o corte das 06:00 e a visão por forma de pagamento.

## G06 — Site próprio, cupons e fidelidade

- **Distância** — o domínio da Monavi ainda usa a vitrine e os recursos de compra do CardápioWeb.
- **Destino** — §§ 1 e 2, site próprio, cupons e pontos no Gestão Certa a partir da Etapa 6.
- **Hoje** — Situação Atual §§ 1, 2 e 4, com vitrine do CardápioWeb mapeada e checkout ao vivo pendente de observação.
- **Medida objetiva** — um pedido de entrega e um de retirada entram diretamente no banco do ERP pelo site próprio. Um cupom elegível aplica o desconto correto, um inelegível é rejeitado e o acúmulo e o resgate de pontos batem com as regras aprovadas. Um pedido de cada marketplace continua entrando pela ponte CardápioWeb.

## Gaps sem retrato

Todos os seis têm linha de base. Faltam as medições específicas da tela de impressão (G03), do fechamento após as 18h (G05) e do checkout em funcionamento (G06). [2 - Situação Atual](2%20-%20Situacao%20Atual%20do%20Gestao%20de%20Pedidos%20Monavi.md)
