---
tags: fundacao, caminho, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: 'README', why: 'Registra as rotas e as decisões que orientam o GPM'}
---

SE desenhando ou conferindo uma entrega do GPM:
  aplicar a rota do gap e as decisões operacionais registradas abaixo
SENAO:
  nenhuma ação necessária

> Escopo: reaproveitamento do ERP, rotas de entrega e decisões fechadas | a ordem dos trabalhos está na Sequência.

# 4 - Caminho do Gestão de Pedidos Monavi

Cada rota responde ao gap de mesmo identificador. [3 - Gaps](3%20-%20Gaps%20do%20Gestao%20de%20Pedidos%20Monavi.md)

## G01 — Base unificada e catálogo

- **O que o destino pede** — base única no ERP para pedidos e catálogo de todos os canais.
- **O que aproveita** — polling, webhook, pedidos importados e catálogo estruturado.
- **O que cria ou altera** — corrige a importação de `SUMMABLE` e `MISSING`, apresenta o preço mínimo de compra e introduz o de-para de marketplaces com preservação da origem.
- **Quem faz / quem confere** — Subagente GPT (Codex) / Operador Principal T3.
- **Pronto quando** — casos medidos de repetição, disponibilidade, preço, duplicação de entrada e item sem vínculo passam nos dois bancos locais.
- **Quem usa** — atendimento e módulos do ERP ao consultar o catálogo ou importar pedidos.

## G02 — Gestor ao vivo, retirada e KDS

- **O que o destino pede** — Gestor nativo com fila ao vivo e transições compartilhadas com a cozinha.
- **O que aproveita** — entrada CardápioWeb e KDS de Cozinha, Despacho e Rotas.
- **O que cria ou altera** — fila de pedidos, fluxo de retirada, trava de pagamento online e retorno autorizado de status pela ponte.
- **Quem faz / quem confere** — Subagente GPT (Codex) / Operador Principal T3.
- **Pronto quando** — os canais externos aparecem uma vez no Gestor, o KDS recebe só pedidos liberados e a retirada termina no balcão.
- **Quem usa** — atendente ao receber e avançar pedidos, cozinha ao preparar e balcão ao entregar a retirada.

## G03 — Impressão térmica e numeração do dia

- **O que o destino pede** — comprovante operacional com número do dia gerado no ERP e impresso no caixa.
- **O que aproveita** — dados dos pedidos do Gestor e a Epson TM-T20 já confirmada no PC do caixa.
- **O que cria ou altera** — sequência diária atômica e fluxo de impressão com execução local, conferência da via e reimpressão.
- **Quem faz / quem confere** — Subagente GPT (Codex) / Operador Principal T3.
- **Pronto quando** — a via é conferida na Epson, a reimpressão é identificada e a sequência passa na concorrência e na virada das 06:00.
- **Quem usa** — caixa ao emitir ou reimprimir a via e operação ao localizar o pedido pelo número.

## G04 — PDV e cobertura de entrega

- **O que o destino pede** — lançamento e ajuste de pedidos no PDV com as regras de clientes, pagamento e entrega da Monavi.
- **O que aproveita** — catálogo, Clientes, Fiados, Folha, Despacho e repasse por distância.
- **O que cria ou altera** — carrinho, montagem, retirada rápida, ações de pagamento e item, botão de lanche e consulta de cobertura, taxa e prazo por polígono.
- **Quem faz / quem confere** — Subagente GPT (Codex) / Operador Principal T3.
- **Pronto quando** — os casos de balcão, fiado, lanche, alterações e cobertura passam, com repasse por km preservado.
- **Quem usa** — atendente e caixa no lançamento e ajuste do pedido, despacho ao receber entregas válidas.

## G05 — Caixa Operacional do Dia

- **O que o destino pede** — abertura, movimentações e fechamento do dia com informação clara sobre onde está o dinheiro.
- **O que aproveita** — Conferência de Caixa, Conferência de Entregas, Trava Vermelha e pagamentos dos pedidos.
- **O que cria ou altera** — visão do Caixa do Dia com abertura, sangria, suprimento, recebimentos, resumo por forma e fechamento.
- **Quem faz / quem confere** — Subagente GPT (Codex) / Operador Principal T3.
- **Pronto quando** — o dia de referência bate em centavos e o recebimento do entregador transfere o valor uma única vez para a gaveta.
- **Quem usa** — caixa durante o turno, entregadores e despacho na prestação de contas e Leonardo ao conferir o fechamento.

## G06 — Site próprio, cupons e fidelidade

- **O que o destino pede** — cliente consegue comprar diretamente em `pizzariamonavi.com.br`, usar cupons e acumular ou resgatar pontos.
- **O que aproveita** — catálogo, Clientes, preços de entrega e fluxo nativo de pedidos do ERP.
- **O que cria ou altera** — vitrine, carrinho, checkout, regras de cupom e fidelidade, e entrada direta dos pedidos do site.
- **Quem faz / quem confere** — Subagente GPT (Codex) / Operador Principal T3.
- **Pronto quando** — entrega e retirada do site entram no ERP, cupom e pontos batem com a regra aprovada e os marketplaces continuam pela ponte.
- **Quem usa** — clientes na compra e atendimento e cozinha ao receber pedidos do site.

## Decisões fechadas

1. **Retorno à ponte nas Etapas 1–5.** Enviar retorno autorizado de status ao CardápioWeb para Site, iFood e 99Food. Mapear `pending_online_payment` para `aguardando_pagamento` e segurar o pedido até o pagamento ser confirmado antes de encaminhá-lo à cozinha. Exibir aviso para tratar cancelamentos de iFood e 99Food no portal externo.
2. **Cobertura no mapa.** Os 15 polígonos controlam apenas cobertura (verde entrega, vermelho bloqueia), taxa do cliente e prazo. O repasse dos motoboys permanece por km em `despacho_taxas_distancia`.
3. **Dinheiro do Caixa do Dia.** Mostrar dinheiro já na gaveta e dinheiro em rota com entregadores. Integrar a transferência à Conferência de Entregas e à Trava Vermelha, com um único efeito financeiro por recebimento.
4. **Fiado, lanche e retirada.** O fiado do PDV usa `debt_book` no formato aceito por `fiados_service` e Folha, em nome do colaborador quando couber, como venda com desconto na Folha. O botão Lanche da Equipe usa o cliente Pizzaria Monavi, `eh_lanche_equipe=1` e `cmv_status='equipe'` para consumo interno com baixa de CMV, sem venda ou desconto individual. A Retirada Rápida permite finalizar sem cadastro de cliente.
5. **Ajustes no pedido.** O PDV permite troca e divisão de forma de pagamento e edição ou cancelamento de item, com totais recalculados e histórico preservado.
6. **Itens de marketplace.** `catalogo_depara_marketplace` associa canal e código ou nome externo a item e opção internos. Para iFood e 99Food sem `item_id`, preservar nome e valores originais e permitir revisão quando faltar vínculo.
7. **Número e impressão.** `pedidos_sequencia_diaria` atribui o número do pedido de forma atômica no PostgreSQL, com virada às 06:00 em `America/Sao_Paulo`. O ERP aciona a emissão no PC do caixa, onde a Epson TM-T20 efetivamente imprime.

## Pontos soltos

- **Operador Principal T3, antes do aceite do T02** — conferir quais transições e canais a API autoriza no ambiente usado para validação.
- **Operador Principal T3, no T03** — observar `/configuracoes/impressao` em leitura e conferir o teste físico no PC do caixa.
- **Subagente GPT (Codex), no T04** — localizar a fonte das coordenadas dos 15 polígonos e conferir prioridades e estados ativos com o Operador Principal T3.
- **Operador Principal T3, no T05** — observar o fechamento no CardápioWeb com a loja aberta após as 18h, em leitura.
- **Operador Principal T3, no T06** — confirmar com Leonardo as regras de cupom e pontos para a virada e a janela de publicação.
