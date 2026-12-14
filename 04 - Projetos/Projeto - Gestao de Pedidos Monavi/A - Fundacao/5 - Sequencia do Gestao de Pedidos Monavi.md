---
tags: fundacao, sequencia, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: 'README', why: 'Ordena as entregas do GPM e define o aceite de cada trabalho'}
---

SE escolhendo o trabalho seguinte ou conferindo uma entrega do GPM:
  consultar o andamento, as dependências e o pronto quando desta Sequência
SENAO:
  nenhuma ação necessária

> Escopo: ordem das seis etapas, dependências, responsáveis, aceite e riscos | as rotas e as decisões estão no Caminho.

# 5 - Sequência do Gestão de Pedidos Monavi

## 1. Onde paramos

Projeto aprovado em seis etapas em 13/12/2026. `T01` a `T05` estão `fechado` e unificados localmente com a versão de produção (`a151be0`) na branch `gpm/release-v1-unificado` (`a425923`), pronta para publicação na segunda-feira (loja fechada). Em 13/12/2026, Leonardo dispensou `T06` para manter o CardápioWeb apenas como vitrine/campanhas e ponte com iFood/99Food. [Estado do projeto](Estado.json) · [4 - Caminho](4%20-%20Caminho%20do%20Gestao%20de%20Pedidos%20Monavi.md)

## 2. O tamanho real

São seis trabalhos em ordem de dependência. O Subagente GPT (Codex) executa, o Operador Principal T3 confere e Leonardo decide mudanças de direção e recebe as entregas. A duração em dias segue pendente de estimativa após o primeiro ensaio do T01 nos dois bancos. As janelas de publicação devem proteger a operação das 18h.

## 3. As regras da Sequência

- Fechar cada trabalho pelo seu pronto quando. O Operador Principal T3 confere evidência no fluxo usado pela operação.
- Validar primeiro em SQLite e PostgreSQL com bases locais isoladas. Aplicar o corte de dia operacional das 06:00 onde houver numeração, entregas ou caixa.
- Usar o portal em leitura e a API autorizada para os retornos de status. Vincular os achados ao trabalho e atualizar o retrato e o estado quando houver uma entrega conferida.

## 4. A ordem

### T01 — Base Unificada & Correções do Catálogo

- **Id** `T01`.
- **Nome** Base Unificada & Correções do Catálogo.
- **Entrega** — entrada unificada e idempotente, correção de repetição e falta no espelho, preço “A partir de” e tratamento de itens sem `item_id` com de-para.
- **Gaps** `G01`.
- **Quem faz** Subagente GPT (Codex).
- **Quem confere** Operador Principal T3.
- **Depende de** — catálogo atual, integração CardápioWeb existente e registros da abertura.
- **Pronto quando** — os cinco grupos medidos, os exemplos de `MISSING`, o preço mínimo, a reentrada pelo polling e webhook e um caso sem vínculo por marketplace passam em SQLite e PostgreSQL.
- **Risco** — alterar preços, disponibilidade ou histórico ao reimportar dados já existentes.

### T02 — Gestor de Pedidos ao Vivo + Retirada Balcão + KDS

- **Id** `T02`.
- **Nome** Gestor de Pedidos ao Vivo + Retirada Balcão + KDS.
- **Entrega** — fila nativa ao vivo, transições de retirada, integração com o KDS, trava de pagamento e retornos de status autorizados.
- **Gaps** `G02`.
- **Quem faz** Subagente GPT (Codex).
- **Quem confere** Operador Principal T3.
- **Depende de** `T01`.
- **Pronto quando** — Site, iFood e 99Food aparecem uma vez na fila com retorno elegível à ponte, o pedido aguardando pagamento só entra no KDS após confirmação e retirada e avisos de cancelamento passam nos fluxos de balcão e marketplaces.
- **Risco** — liberar preparo antes de receber o pagamento ou enviar transições incompatíveis com o canal.

### T03 — Impressão Térmica Epson TM-T20

- **Id** `T03`.
- **Nome** Impressão Térmica Epson TM-T20.
- **Entrega** — número diário atômico e emissão e reimpressão térmica no PC do caixa.
- **Gaps** `G03`.
- **Quem faz** Subagente GPT (Codex).
- **Quem confere** Operador Principal T3.
- **Depende de** `T02`.
- **Pronto quando** — a Epson TM-T20 imprime uma via legível e uma reimpressão identificada no caixa, e pedidos concorrentes em PostgreSQL mantêm número único com virada às 06:00.
- **Risco** — fila de impressão indisponível no PC do caixa ou duplicação de emissão e número após nova tentativa.

### T04 — PDV Completo + Polígonos de Entrega

- **Id** `T04`.
- **Nome** PDV Completo + Polígonos de Entrega.
- **Entrega** — PDV com montagem de itens, retirada, entrega, ajustes de pagamento e item, Fiados, Lanche da Equipe e os 15 polígonos para cobertura, taxa e prazo.
- **Gaps** `G04`.
- **Quem faz** Subagente GPT (Codex).
- **Quem confere** Operador Principal T3.
- **Depende de** `T03`, com catálogo do `T01` e Gestor do `T02`.
- **Pronto quando** — o caixa conclui retirada sem cliente, fiado com reflexo em Folha, lanche com CMV e ajustes de pagamento e item. Cobertura, taxa e prazo batem nos 15 polígonos com repasse por km preservado.
- **Risco** — cobrar taxa indevida em áreas sobrepostas ou lançar lanche gratuito como venda ou desconto em Folha.

### T05 — Caixa Operacional do Dia

- **Id** `T05`.
- **Nome** Caixa Operacional do Dia.
- **Entrega** — abertura, suprimento, sangria e fechamento, com resumo por forma de pagamento e visão de gaveta e dinheiro em rota integrados à conferência existente.
- **Gaps** `G05`.
- **Quem faz** Subagente GPT (Codex).
- **Quem confere** Operador Principal T3.
- **Depende de** `T04`.
- **Pronto quando** — o dia de referência fecha em centavos e o dinheiro coletado passa de rota para gaveta uma vez, com Trava Vermelha e corte das 06:00 respeitados.
- **Risco** — contar duas vezes o dinheiro recebido na rota ou misturar datas operacionais no fechamento.

### T06 — Site Próprio + Cupons + Fidelidade *(Dispensado em 13/12/2026)*

- **Id** `T06`.
- **Nome** Site Próprio + Cupons + Fidelidade.
- **Status** **Dispensado pelo Leonardo em 13/12/2026** — o domínio `pizzariamonavi.com.br` permanece usando o CardápioWeb como vitrine online, cupons/campanhas e ponte para iFood e 99Food, enquanto todo o PDV e a operação rodam nativamente no ERP Gestão Certa (`T01`–`T05`).

## 5. Decisões sobre pontos soltos

No T02, o Operador Principal T3 confere as transições autorizadas na API. No T03, confere a tela externa em leitura e a Epson no caixa. No T04, o executor recupera as coordenadas e o operador confere os 15 polígonos. No T05, o operador observa o fechamento após as 18h. No T06, o operador confirma o checkout, as regras de benefícios e a janela de virada com Leonardo.

## 6. O que sobe ao humano

Subir a Leonardo somente decisões que mudem a direção, comprometam a abertura das 18h, alterem dinheiro ou regras de cliente, exijam ação externa ou tenham efeito irreversível. Isso inclui autorizar novos retornos pela API, aprovar mudanças de regras comerciais e decidir a virada do domínio.
