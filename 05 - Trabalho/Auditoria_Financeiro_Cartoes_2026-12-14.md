---
tags: auditoria, financeiro, cartoes, conciliacao
Data de Criacao: 2026-12-14
Ultima Atualizacao: 2026-12-14
connects_to:
  - {doc: '01 - Sistema/Diario/Diario - 2026-12-13.md', why: 'Registra as pendências herdadas do fechamento das 13h45'}
  - {doc: '05 - Trabalho/Fechamento Financeiro e DRE/C - Pronto/Relatorio - Auditoria DRE Ponta a Ponta 2026-11.md', why: 'Documenta a contagem original de 108 movimentos'}
---

SE revisando as pendências financeiras herdadas de 13/12/2026:
  consultar os itens A–E e seus comprovantes antes de classificar ou conciliar
SENAO:
  nenhuma ação necessária

> Escopo: fotografia forense de `emp_1` na madrugada de 14/12/2026 e cruzamento com arquivos locais. As recomendações são para conferência posterior. O relatório é a única gravação desta auditoria.

# Auditoria financeira e de cartões — 14/12/2026

## A. 99Food #91 — R$ 60,21 em 12/12

- **Pedido confirmado no ERP.** `cw_pedidos.id=30078`, CW `321327919`, ID externo 99Food `5764709476103949087`, Nicollas Alvim, canal `food99`, `closed`, criado em **12/12 às 23h59min22s**. O JSON registra dois pagamentos online como `paid`, **R$ 21,67** em `food99_voucher` e **R$ 38,54** em `food99`. A entrega **#85444**, parada **#1194**, foi concluída por Tales Dimitri **#3** às **00h18min48s de 13/12**, vinculada ao **dia operacional 12/12**.
- **Financeiro aguarda arquivo.** A busca pelo ID interno, ID externo, número curto e valores de controle não encontrou linha correspondente em `canal_pedidos_financeiro`. Também não há linha em `caixa_pedido_conferencia`, substituição em `caixa_pedido_pagamentos_override` ou venda vinculada em `maquininha_vendas`. O catálogo de `emp_1` não possui tabelas com prefixo `conciliacao_`. Os vínculos relevantes estão nas tabelas acima.
- A importação 99Food mais recente, **#86**, `Dados_do_pedido_11-12-2026_12-12-2026_.xlsx`, ocorreu em **13/12 às 12h08min42s**. São 68 linhas no lote e 61 vinculadas ao CW. Para 12/12, a tabela financeira guarda 38 linhas desse lote, 33 vinculadas, com último horário **22h46min18s**. Entre os pedidos CW do canal e da data, o **#91** é o único sem vínculo. O status `paid` no pedido prova o registro do pagamento online, enquanto taxas, líquido e repasse dependem do relatório financeiro.
- **Próxima ação.** Obter exportação 99Food em CSV/XLSX que inclua o ID externo e a última hora de 12/12. Buscar o pedido pelo ID completo, conferir o desdobramento de R$ 60,21 e o líquido do canal, então vincular a mesma venda ao CW #30078. A cobertura deve alcançar também a virada de data se a plataforma usar data civil distinta.

## B. Cartões #12 Itaú 8288 e #16 iFood Pago

Contas empresariais ativas em `fin_contas_bancarias`, ambas `cartao_credito`. A #12, **MeuPluggy — Itau Empresas Visa Internacional 8288**, foi criada em **08/12 às 10h59**. A #16, **Cartão de Crédito - iFood Pago**, foi criada em **13/12 às 13h24min49s**. A #14 **Pizzaria Monavi - Ifood** é a conta corrente de origem do extrato mobile.

### Todos os movimentos de cartão em dezembro de 2026

| Conta | ID | Data | Descrição | Valor com sinal | Status e vínculo ERP |
| --- | --- | --- | --- | --- | --- |
| #12 | 8314 | 06/12/2026 | ASAAS  *CardapioWeb | −R$ 177,32 | `conciliado`, destino `lancamento` #810, categoria #25 Sistemas e Tecnologia |
| #12 | 8315 | 06/12/2026 | MP*MELIMAIS | −R$ 119,80 | `conciliado`, destino `lancamento` #811, categoria #22 Pró-labore dos Sócios |
| #16 | — | Dez/2026 | Zero movimentos e zero importações | R$ 0,00 | Conta sem histórico de transações na fotografia |

| Conta | Total de compras carregado | Valor da fatura aberta no diário de 13/12 | Diferença em relação ao diário | Datas registradas no diário |
| --- | --- | --- | --- | --- |
| #12 Itaú 8288 | R$ 297,12 em 2 débitos, 0 créditos | R$ 605,00 | **R$ 307,88** | Vencimento 28/12 |
| #16 iFood Pago | R$ 0,00 | R$ 4.254,03 | **R$ 4.254,03** | Fechamento 14/12, vencimento 20/12 |

Os dois itens do Itaú vieram da importação Pluggy **#182** em **12/12 às 11h42min12s** e foram conciliados às **13h14min32s** e **13h14min39s** de 13/12. As importações **#184** e **#191** repetiram os dois itens com zero novos. As importações **#200** e **#202** em 13/12 retornaram zero linhas para #12. O último sync registrado para a conta Pluggy **#4**, conexão **#2** (`UPDATED/SUCCESS`), ocorreu em **13/12 às 13h13min26s**. A #16 não tem mapeamento em `fin_pluggy_contas`. Desde **13/12 às 13h45**, a base não registra nova importação financeira nem inserção ou atualização de movimento. Os **R$ 1.809,05** do campo de saldo Pluggy e de saldo inicial de #12 são valores de cadastro/sincronização e não servem como total de dezembro.

O pagamento bancário **Mov#195**, **01/12**, **−R$ 1.005,47**, conta corrente Itaú #10, está `conciliado/transferencia`, sem lançamento ou categoria. A observação identifica pagamento de fatura Itaú 8288. Esse desembolso é um evento separado da carteira de compras de #12. O antigo `Lanc#526` citado no diário não figura na consulta atual. Outro exemplo é **Mov#1254**, **28/10**, **−R$ 904,63**, também classificado como transferência por pagamento de fatura.

**Próxima ação de Leonardo.** Baixar a fatura fechada e detalhada da #16 no iFood Pago após confirmar o fechamento de 14/12. No Itaú Empresas, baixar o demonstrativo do Visa final 8288 e confirmar o valor fechado e vencimento de 28/12. Conferir o ciclo, inclusive compras anteriores a 01/12, parcelas, estornos, juros e encargos. Preferir arquivo estruturado (CSV/OFX ou XLSX) e usar PDF detalhado como comprovante quando for o único formato. Bater a fatura linha a linha com #8314 e #8315 antes de importar itens ausentes. Aplicar a regra registrada em 13/12 de individualizar compras no cartão e tratar o pagamento de fatura na corrente como transferência para evitar duplicação na DRE. Os deltas acima são contra a fatura **aberta** registrada no diário e podem variar no fechamento.

## C. Mov#7407 — Pix para Dock de R$ 1.782,51 em 27/11

**Linha integral de `fin_extrato_movimentos`**

| Campo | Valor |
| --- | --- |
| id | 7407 |
| empresa_id | 1 |
| conta_id | 14 — Pizzaria Monavi - Ifood, conta corrente |
| importacao_id | 161 |
| data_movimento | 2026-11-27 |
| tipo | debito |
| valor_centavos | 178251 (−R$ 1.782,51 pelo tipo) |
| descricao | Pix enviado, Dock Instituicao De Pagamento S.a. |
| documento | NULL |
| hash_dedup | `db97f40f27c52ef56136f5d54b77b51a87c6cae427599c7309890b533ad69c9f` |
| status_conciliacao | pendente |
| destino_tipo | NULL |
| lancamento_id | NULL |
| categoria_id | NULL |
| observacao | NULL |
| eh_teste | 0 |
| criado_em | 2026-12-09T14:05:48-03:00 |
| atualizado_em | 2026-12-09T14:05:48-03:00 |

| Data | Evidência no ERP | Valor | Tratamento registrado |
| --- | --- | --- | --- |
| 25/11 | #7410 antecipação semanal iFood | +R$ 3.349,16 | `repasse_canal` |
| 25/11 | #7409 taxa de antecipação | −R$ 66,65 | `lancamento` #743, categoria #29 |
| 25/11 | #7408 Pix a Jaciara Dos Santos Scalfoni Ltda | −R$ 1.500,00 | `transferencia` |
| 27/11 | #7407 Pix enviado à Dock | −R$ 1.782,51 | `pendente` |
| 02/12 | #7404 retenção com descrição explícita “Pagamento fatura cartão” | −R$ 1.704,95 | `transferencia` |
| 02/12 | #7405 taxa de antecipação | −R$ 61,47 | `lancamento` #744, categoria #29 |
| 02/12 | #7406 antecipação semanal iFood | +R$ 3.088,92 | `repasse_canal` |

O [CSV histórico do iFood Pago](<Extratos e Vendas Mobile - iFood Pago e Ton/B - Em Produção/extrato_ifood_pago_2026-10-01_a_2026-12-09.csv>) usado na importação #161 e o [JSON da captura](<Extratos e Vendas Mobile - iFood Pago e Ton/B - Em Produção/extrato_ifood_pago_raw_pages.json>) confirmam o beneficiário e valor, sem número de fatura. O JSON também mostra outro Pix Dock em **30/09** de **−R$ 2.669,20**, fora da janela do CSV importado. Em **28/10**, a retenção **#7428**, **−R$ 3.285,23**, já está como transferência por ter descrição explícita de fatura. A retenção de 02/12 difere **R$ 77,56** do Pix Dock e tem outra data e descrição. O valor de R$ 1.782,51 aparece apenas em #7407 no extrato consultado, sem contrapartida na #16 ou lançamento DRE correspondente. A recorrência do beneficiário torna pagamento de fatura uma hipótese, mas a origem exata segue indeterminada.

**Próxima ação de Leonardo.** Localizar no iFood Pago o histórico da fatura que abrange 27/11 e o recibo Pix. Bater data, valor e referência do pagamento ou identificador Pix, inclusive a possibilidade de quitação parcial. Com prova positiva, tratar #7407 como `transferencia` e manter as compras na conta #16. Se o recibo provar um serviço, tarifa ou outra despesa, classificar a natureza demonstrada uma única vez. Até lá, preservar `pendente`.

## D. Pendências com conferência humana

### D1. Pedido #11 de 09/12 — R$ 63,00, entrega de Pedro Bueno

- **Pedido #28306**, CW **319100507**, cliente **Ronny ou Silvânia**, criado **19h42min37s**, `closed`. Pagamento **offline** de R$ 63,00 informado como `credit_card` e `paid` no CW. Pedro Bueno é o **entregador #68**. Entrega **#85227**, parada **#977**, despacho **19h48min12s**, entregue **20h14min40s**. A parada e o ajuste **#1962** têm `forma_pagamento_cobrada=NULL`. Há cadastro ativo **#10** e outro registro de entregador **#7** inativo com o mesmo nome.
- Não há pagamento substituído, conferência de caixa ou venda vinculada. A busca por R$ 63,00 em `maquininha_vendas` no dia operacional 09/12 e por crédito bancário do mesmo valor na janela de 09–14/12 retornou zero. O extrato Ton Lourdes consultado contém repasses sem identificação individual da transação de R$ 63,00.
- A folha **#6600** do dia tem 9 entregas, R$ 100,00 **A pagar**, sem adiantamento ou desconto; a taxa do pedido ao entregador é R$ 3,00. O Pix **Mov#7640**, **−R$ 739,00** em 09/12 no Itaú #10, está conciliado em **Lanc#776** para Pedro Bueno, categoria #21. Não há vínculo desse pagamento com a folha da janela ou com a cobrança de R$ 63,00. Consultas aos lançamentos da equipe e entregadores e aos fiados relacionados não retornaram vínculo.
- **Próxima ação.** Perguntar a Pedro qual meio foi efetivamente cobrado na entrega e obter comprovante da venda na maquininha (NSU, terminal e horário), Pix ou outra evidência. Manter o pedido em conferência até identificar o recebimento. Qualquer ajuste em folha exige evidência própria.

### D2. Mov#7893 de 10/12 — Pix de −R$ 15,00 a Eder Felipe

- **#7893**, conta **#10 Itaú Empresa**, **10/12**, débito de **R$ 15,00**, descrição **SISPAG PIX QR-CODE — Para: Eder Felipe De Souza Moura** (CPF omitido). Veio da importação Pluggy **#174** de **11/12 às 11h41min11s**. Está `pendente`, com destino, categoria, lançamento e observação nulos.
- A busca por nome no extrato encontra esse movimento. No período e nos vínculos por ID consultados, não aparece pedido do beneficiário, ficha correspondente em `entregadores`, `entregadores_cadastro` ou `equipe_colaboradores`, nem folha, adiantamento, baixa de fiado, lançamento de equipe ou vínculo de extrato que sustente reclassificação. Nenhum lançamento de adiantamento de R$ 15,00 coincide na janela pesquisada. O que se comprova é um Pix QR Code identificado no extrato empresarial. O motivo do pagamento segue desconhecido.
- **Próxima ação.** Leonardo deve abrir o comprovante no Itaú e identificar compra, reembolso, adiantamento ou gasto pessoal. Se confirmar um acerto de equipe, identificar também a pessoa e a competência antes de vincular. Preservar `pendente` até haver comprovante.

### D3. Vouchers Pluxee de 11/12 — #22 e #53

| Pedido | Operação | Venda Rede comprovada | Conferência de caixa |
| --- | --- | --- | --- |
| #22 Mickaelle, R$ 61,00 | CW interno #29019, CW 320227896, retirada, `closed`, voucher offline `paid` | Venda #4401 aprovada em 11/12 às 20h24min44s, NSU 44971840, terminal SN728638, `conciliado/auto_exato` | #3527, fatia 0, `conferido=0`, estimativa de R$ 7,02 de taxa e R$ 53,98 líquido |
| #53 Emerson Nóbrega, R$ 63,00 | CW interno #29290, CW 320551745, entrega #85346 por Tales #3, parada #1096, entregue 12/12 às 00h06, dia operacional 11/12 | Venda #4393 aprovada em 12/12 às 00h05min11s, NSU 166446052, terminal SN888967, `conciliado/auto_exato` | #3634, fatia 0, `conferido=0`, estimativa de R$ 7,24 de taxa e R$ 55,76 líquido |

Ambas constam no arquivo Rede da importação **#113** de **13/12 às 12h10min32s**. O campo de taxa da venda importada está zerado e o líquido está nulo nos dois casos. Os **11,5%** em cada fatia de caixa são estimativas configuradas. O import direto de Pluxee mais recente, lotes **#98** e **#99** de 08/12, cobre vendas até 06/12. Os últimos créditos bancários identificados como Pluxee são de 10/12 na Stone #11 (#7603 **+R$ 35,42**, #7604 **+R$ 33,31**, #7605 **+R$ 37,43**), anteriores às vendas analisadas. A consulta desde 11/12 não encontrou descrição Pluxee/Sodexo ou pelos dois NSUs, nem crédito exato pelos valores brutos ou líquidos previstos na janela. Um repasse agrupado exige o demonstrativo para individualizar as transações. Não há override de pagamento, fiado ou lançamento de equipe vinculado. A folha de Tales **#7268** em 11/12 é de **R$ 117,00**, `A pagar`, sem adiantamento/desconto na data.

**Próxima ação.** Obter o demonstrativo efetivo Rede/Pluxee com taxa, líquido, data ou lote de liquidação de cada NSU. Usar as vendas já vinculadas, conciliar o repasse correspondente e só confirmar os valores definitivos em caixa com o demonstrativo. O vínculo da venda já está comprovado, enquanto a liquidação e a taxa permanecem abertas.

## E. Radiografia dos 108 históricos e dos 51 atuais

O diário de **07/12** e o relatório da DRE registram **108 pendentes**. O backup local `backups-vps-offsite/app_2026-12-07_125634.db.gz` contém os mesmos **58 de outubro, 42 de novembro e 8 de dezembro**, total bruto de **R$ 6.968,44**. A consulta foi feita na cópia descompactada em memória. Todos os **108 IDs** ainda existem em `emp_1`, com os mesmos conta, data, tipo e valor. **70** passaram a `conciliado` (31 repasse de canal, 26 lançamento, 7 transferência, 6 maquininha) e **38** continuam `pendente`. Somam-se **13** de importações posteriores ainda pendentes. Os IDs e o estado atual estão nos anexos.

A tabela atual tem **1.552** movimentos. Estados observados em `status_conciliacao`: **1.489 conciliado, 12 ignorado e 51 pendente**. Os 51 não são de teste e estão sem categoria, destino ou lançamento. São **19 créditos de R$ 1.192,40** e **32 débitos de R$ 14.510,61**, com saldo algébrico **−R$ 13.318,21**. Os valores representam movimentação bancária. Os débitos pendentes incluem candidatos a transferência e retenções, portanto o saldo da fila não mede o impacto da DRE.

| Mês civil do extrato | Pendentes no backup | Pendentes atuais | Créditos atuais | Débitos atuais |
| --- | --- | --- | --- | --- |
| 2026-10 (pré-novembro) | 58 | 34 | 10, +R$ 504,90 | 24, −R$ 5.418,79 |
| 2026-11 | 42 | 12 | 8, +R$ 681,50 | 4, −R$ 8.998,32 |
| 2026-12 | 8 | 5 | 1, +R$ 6,00 | 4, −R$ 93,50 |

### Ponte por conta

| Conta | Pendentes nos 108 | Continuam pendentes | Conciliados desde a foto | Outros pendentes atuais | Fila atual |
| --- | --- | --- | --- | --- | --- |
| #5 Francisco José da Silva (Ton Galego) | 0 | 0 | 0 | 2 | 2 |
| #6 Maria de Lourdes dos Santos Silva (Ton Lourdes) | 0 | 0 | 0 | 0 | 0 |
| #9 03. Leonardo - Itau | 30 | 16 | 14 | 1 | 17 |
| #10 01. Pizzaria Monavi - Itau | 68 | 15 | 53 | 2 | 17 |
| #11 02. Pizzaria Monavi - Stone | 10 | 7 | 3 | 0 | 7 |
| #12 MeuPluggy — Itau Empresas Visa Internacional 8288 | 0 | 0 | 0 | 0 | 0 |
| #14 Pizzaria Monavi - Ifood | 0 | 0 | 0 | 8 | 8 |
| #16 Cartão de Crédito - iFood Pago | 0 | 0 | 0 | 0 | 0 |

### Fila atual por conta, mês e sinal

| Conta | Mês | Tipo | Qtd. | Total com sinal |
| --- | --- | --- | --- | --- |
| #5 Francisco José da Silva (Ton Galego) | 2026-11 | Débito | 1 | −R$ 339,39 |
| #5 Francisco José da Silva (Ton Galego) | 2026-12 | Débito | 1 | −R$ 50,00 |
| #9 03. Leonardo - Itau | 2026-10 | Crédito | 5 | +R$ 304,90 |
| #9 03. Leonardo - Itau | 2026-10 | Débito | 5 | −R$ 134,80 |
| #9 03. Leonardo - Itau | 2026-11 | Crédito | 6 | +R$ 264,00 |
| #9 03. Leonardo - Itau | 2026-12 | Crédito | 1 | +R$ 6,00 |
| #10 01. Pizzaria Monavi - Itau | 2026-10 | Débito | 14 | −R$ 1.236,18 |
| #10 01. Pizzaria Monavi - Itau | 2026-12 | Débito | 3 | −R$ 43,50 |
| #11 02. Pizzaria Monavi - Stone | 2026-10 | Crédito | 5 | +R$ 200,00 |
| #11 02. Pizzaria Monavi - Stone | 2026-11 | Crédito | 2 | +R$ 417,50 |
| #14 Pizzaria Monavi - Ifood | 2026-10 | Débito | 5 | −R$ 4.047,81 |
| #14 Pizzaria Monavi - Ifood | 2026-11 | Débito | 3 | −R$ 8.658,93 |

### Padrões nos movimentos atuais

| Padrão observado | Qtd. | Valor com sinal | IDs |
| --- | --- | --- | --- |
| Compra Ton — estorno já separado | 1 | −R$ 339,39 | 7512 |
| Débito — compra ou pagamento a identificar | 25 | −R$ 2.139,37 | 7474, 1216, 1218, 1193, 1061, 1040, 1474, 1461, 1442, 1443, 1444, 1403, 1385, 1353, 1334, 1317, 1305, 1262, 1224, 5098, 6500, 7453, 7451, 7440, 7444 |
| Pix recebido — identificar origem | 19 | +R$ 1.192,40 | 1211, 1171, 1112, 1094, 1053, 149, 101, 61, 47, 44, 40, 7526, 1524, 1509, 1506, 1502, 1499, 514, 480 |
| Boleto bancário a identificar | 1 | −R$ 481,50 | 1296 |
| Pix a Eder — origem a comprovar | 1 | −R$ 15,00 | 7893 |
| Retenção de crédito | 2 | −R$ 5.752,84 | 7433, 7412 |
| Transferência com contraparte | 1 | −R$ 4.000,00 | 7416 |
| Dock — fatura a comprovar | 1 | −R$ 1.782,51 | 7407 |

### Tratamento proposto por evidência

1. **Transferências próprias.** Priorizar #7416, **11/11**, **−R$ 4.000,00** na #14 para Leonardo. Na mesma data a #9 recebeu **+R$ 4.000,00** da empresa, **#138**, já `conciliado/transferencia`. Bater os recibos das duas pontas e classificar #7416 como `transferencia` com referência cruzada. Para #7407 usar a prova de fatura do item C. #1296, boleto Itaú de **−R$ 481,50** em **21/10**, exige boleto e título identificado. O beneficiário é o mesmo de uma fatura confirmada e o texto é genérico. Os cartões #12 e #16 têm **zero** pendentes próprios.
2. **Retenções.** #7433 (**21/10**) e #7412 (**18/11**) são débitos distintos de **−R$ 2.876,42** cada, descritos como “Retenção de crédito, Crédito”. Conferir cronograma de dívida, principal versus juros/taxa e identificador de cada retenção. Identidade de valor em meses diferentes é insuficiente para declarar duplicidade ou pagamento de cartão.
3. **Critério para `ignorado`.** Reservar para a cópia duplicada já representada ou para o estorno neutro comprovado. Na #9, os duplicados #7586, #7590 e #7593 já estão `ignorado` e apontam respectivamente para #40, #44 e #47, que continuam em aberto como registros principais. Na Ton #5, #7514 (débito) e #7513 (crédito) já estão ignorados como par estornado de **R$ 339,39**. O movimento #7512 de mesmo valor é a compra efetiva conforme as observações gravadas. Buscar nota da Sendas para #7512 antes de contabilizar. O cruzamento por conta, data, valor e sentido não apontou outro candidato direto seguro para ignorar dentre os 51. Pares com o mesmo valor e descrições distintas continuam em revisão.
4. **Créditos antigos.** Bater os 19 Pix por dia, pagador, comprovante e pedido/fatia, inclusive complementos. Se comprovado depósito entre contas próprias, usar `transferencia`. Se comprovado recebimento de venda, vincular ao caixa/recebível correspondente, evitando duplicar receita. Incluir os créditos pequenos da Stone e o **#7526 (+R$ 6,00 em 09/12)**. Preservar em conferência os Pix sem origem demonstrada.
5. **Compras, fornecedores e possíveis despesas pessoais.** Começar pelos 34 movimentos com data de outubro em lotes por conta e fonte. Confrontar comprovantes e lançamentos já existentes. Exemplos: #7444 **−R$ 279,97** para CardápioWeb em **07/10** exige nota e competência, distinta do #8314 de dezembro; #7474 **−R$ 50,00** em **06/12** na Ton exige comprovante de Vieira & Omena. Nenhum movimento da fila tem descrição explícita de compra individual do cartão #12 ou #16. Confirmar faturas e possíveis compras históricas antes de associar débito da conta corrente a cartão. Categorizar ou ratear somente a natureza sustentada, aplicar o item D ao #7893 e manter o restante em revisão. Registrar comprovante e IDs antes de cada mudança futura, sem exclusão de movimentos.

## Fontes e limites

- **VPS** consultada via SSH e Python executado como `gestaocerta`, com `app.env` carregado, diretório `/opt/gestaocerta/app/backend` no caminho de importação, `psycopg.connect`, `SET LOCAL search_path TO emp_1` e transações `REPEATABLE READ, READ ONLY`. A sessão de verificação confirmou esquema `emp_1`, usuário `gestaocerta` e `transaction_read_only=on` em **14/12 às 02h26min15s BRT**. Foram executadas consultas de leitura. Referência do bootstrap e do padrão de escopo PostgreSQL. [exportar_espelho_sqlite.py](<E:/Banco de Dados Monavi/app/deploy/exportar_espelho_sqlite.py:182>)
- **Pasta manual no PC.** `relatorio_manual/99food` tem 9 arquivos, os mais recentes de 21/11, com período até 20/11. `cardapioweb` tem 2 arquivos, o mais recente de 20/11. `Ifood` tem 9 arquivos, mais recente de 20/11 para pedidos até 19/11. `ifoodpago`, `itau empresa`, `itau leonardo`, `ton galego`, `ton lourdes` e `pluxe` estavam vazios, sem pasta Rede dedicada ali. [relatorio_manual](<E:/Banco de Dados Monavi/relatorio_manual>)
- **Mobile.** O [CSV iFood Pago até 13/12](<Extratos e Vendas Mobile - iFood Pago e Ton/B - Em Produção/extrato_ifood_pago_2026-12-09_a_2026-12-13.csv>), gravado em 13/12 às 12h26, tem cinco movimentos de conta corrente, todos em 09/12. Inclui antecipação de **R$ 5.837,86** e taxa de **R$ 116,18**. O [Ton Lourdes até 13/12](<Extratos e Vendas Mobile - iFood Pago e Ton/B - Em Produção/extrato_ton_lourdes_2026-12-09_a_2026-12-13.csv>), gravado às 12h29, contém repasses, Pix e retenções da Ton. O [Ton Galego até 12/12](<Extratos e Vendas Mobile - iFood Pago e Ton/B - Em Produção/extrato_ton_galego_2026-12-08_a_2026-12-12.csv>) contém Pix de **−R$ 129,14** em 08/12. A pasta mobile não continha PDF, OFX ou XLSX de fatura.
- **Downloads**, listagem rápida do período 12–14/12. Consta `Rede_Rel_Vendas_05_12_2026-12_12_2026-df8f6ac2-a1ea-4be6-924d-d8556d049625.xlsx`, gravado em 12/12 às 15h46, e uma planilha de pedidos iFood gravada em 12/12 às 15h46, com intervalo até 11/12. A listagem não encontrou fatura CSV/OFX/PDF Itaú ou iFood Pago, nem exportação 99Food ou Ton recente. As confirmações de taxa, faturas e comprovantes dependem de Leonardo ou de arquivos que ele disponibilizar.
- **Registro de passagem e integridade.** [Diário de 13/12](<../01 - Sistema/Diario/Diario - 2026-12-13.md:30>), [auditoria_11_12.json](auditoria_11_12.json), [auditoria DRE 2026-11](<Fechamento Financeiro e DRE/C - Pronto/Relatorio - Auditoria DRE Ponta a Ponta 2026-11.md:103>) e [backup local dos 108](<../backups-vps-offsite/app_2026-12-07_125634.db.gz>). SHA-256 do backup `175422D3753B2E7036243C17A6A2243A959A2119D0FEC018377514D7EF5392F3`. SHA-256 do JSON `746DC6684771E2AA809BBB075154129E62A10E6B7CCD7501B1938E2E61904E40`.

## Anexo 1 — Os 51 pendentes atuais

A coluna “Histórico” identifica a presença no conjunto dos 108 do backup. Todos os registros abaixo têm status `pendente`. A descrição conserva o texto útil e omite CPFs.

| ID | Conta | Data | Valor | Descrição | Importação | Histórico |
| --- | --- | --- | --- | --- | --- | --- |
| 7512 | #5 | 2026-11-21 | −R$ 339,39 | SENDAS DISTRIBUIDORA S/A - Transferência \| Pix | #163 | Posterior |
| 7474 | #5 | 2026-12-06 | −R$ 50,00 | VIEIRA & OMENA LTDA - Transferência \| Pix | #163 | Posterior |
| 1216 | #9 | 2026-10-01 | −R$ 15,00 | Pix enviado Maria Auto Bispo | #17 | 07/12 |
| 1218 | #9 | 2026-10-01 | −R$ 63,80 | Pix enviado CLAUDENILDA DOS SANTOS | #17 | 07/12 |
| 1211 | #9 | 2026-10-02 | +R$ 20,90 | Pix recebido MARCIA CRISTINA GUEDES DE ARAUJO BARBOZA — De: CPF [CPF suprimido] | #17 | 07/12 |
| 1193 | #9 | 2026-10-03 | −R$ 12,00 | Pagamento de Pix QR Code VIVIANE LIMA DE OLIVEIRA [CPF suprimido] — Para: CNPJ 31.111.174/0001-55 | #17 | 07/12 |
| 1171 | #9 | 2026-10-08 | +R$ 27,00 | Pix recebido HEVILA DE OLIVEIRA SILVA SANTOS — De: CPF [CPF suprimido] | #17 | 07/12 |
| 1112 | #9 | 2026-10-15 | +R$ 128,00 | Pix recebido MARIA DO CARMO DA SILVA — De: CPF [CPF suprimido] | #17 | 07/12 |
| 1094 | #9 | 2026-10-19 | +R$ 66,00 | Pix recebido Henrique Pedro de Oliveira — De: CPF [CPF suprimido] | #17 | 07/12 |
| 1061 | #9 | 2026-10-24 | −R$ 24,00 | Pagamento de Pix QR Code 33.760.148 WALMIR PEDRO LIMA DE OLIVEIRA — Para: CNPJ 33.760.148/0001-83 | #17 | 07/12 |
| 1053 | #9 | 2026-10-27 | +R$ 63,00 | Pix recebido MARIA DO CARMO DA SILVA — De: CPF [CPF suprimido] | #17 | 07/12 |
| 1040 | #9 | 2026-10-30 | −R$ 20,00 | Pagamento de boleto CLARO-NE DDD 81 A 89 PRE PAGO- — Para: CLARO S.A. (CNPJ 40.432.544/0001-47) | #17 | 07/12 |
| 149 | #9 | 2026-11-09 | +R$ 45,00 | Pix recebido Diego Leandro Urubá Leitão — De: Diego Leandro Uruba Leitao (CPF [CPF suprimido]) | #9 | 07/12 |
| 101 | #9 | 2026-11-16 | +R$ 25,00 | Pix recebido Ronielle Oliveira de Souza — De: CPF [CPF suprimido] | #9 | 07/12 |
| 61 | #9 | 2026-11-25 | +R$ 65,00 | Pix recebido HUDSON RAFFAEL DE SOUZA MELO — De: CPF [CPF suprimido] | #9 | 07/12 |
| 47 | #9 | 2026-11-27 | +R$ 60,00 | Pix recebido Mariana da Conceição Silva — De: CPF [CPF suprimido] | #9 | 07/12 |
| 44 | #9 | 2026-11-28 | +R$ 49,00 | Pix recebido MATHEUS DA SILVA BARROS RODRIGUES CORREIA — De: CPF [CPF suprimido] | #9 | 07/12 |
| 40 | #9 | 2026-11-29 | +R$ 20,00 | Pix recebido Ronielle Oliveira de Souza — De: CPF [CPF suprimido] | #9 | 07/12 |
| 7526 | #9 | 2026-12-09 | +R$ 6,00 | Pix recebido 65.748.130 JOAO PAULO SOARES DO NASCIMENTO — De: CNPJ 65.748.130/0001-52 | #164 | Posterior |
| 1474 | #10 | 2026-10-02 | −R$ 13,99 | SISPAG PIX QR-CODE — Para: E L DE ARAUJO FARMACIA (CNPJ 13.651.985/0005-90) | #19 | 07/12 |
| 1461 | #10 | 2026-10-04 | −R$ 0,20 | PIX ENVIADO ARTHUR AUGUS — Para: De ARTHUR AUGUSTO CRUZ SILVA COSTA (CPF [CPF suprimido]) | #19 | 07/12 |
| 1442 | #10 | 2026-10-06 | −R$ 7,00 | SISPAG PIX QR-CODE — Para: ANDRE DE ALMEIDA SANTOS (CPF [CPF suprimido]) | #19 | 07/12 |
| 1443 | #10 | 2026-10-06 | −R$ 25,78 | SISPAG PIX QR-CODE — Para: S. VIEIRA DA SILVA LTDA (CNPJ 12.303.616/0001-10) | #19 | 07/12 |
| 1444 | #10 | 2026-10-06 | −R$ 79,90 | PIX ENVIADO PECA RARA MA — Para: PECA RARA MACEIO COMERCIO VAREJISTA LTDA (CNPJ 46.142.523/0001-73) | #19 | 07/12 |
| 1403 | #10 | 2026-10-09 | −R$ 10,00 | SISPAG PIX QR-CODE — Para: Romario Ferreira De Souza (CPF [CPF suprimido]) | #19 | 07/12 |
| 1385 | #10 | 2026-10-13 | −R$ 59,90 | PIX ENVIADO PECA RARA MA — Para: PECA RARA MACEIO COMERCIO VAREJISTA LTDA (CNPJ 46.142.523/0001-73) | #19 | 07/12 |
| 1353 | #10 | 2026-10-14 | −R$ 6,00 | SISPAG PIX QR-CODE — Para: 33.760.148 WALMIR PEDRO LIMA DE OLIVEIRA (CNPJ 33.760.148/0001-83) | #19 | 07/12 |
| 1334 | #10 | 2026-10-17 | −R$ 29,92 | SISPAG PIX QR-CODE — Para: BARROS COMERCIO LTDA (CNPJ 10.840.716/0001-50) | #19 | 07/12 |
| 1317 | #10 | 2026-10-20 | −R$ 197,99 | SISPAG PIX QR-CODE — Para: COBRE FACIL ONLINE LTDA (CNPJ 55.843.577/0001-57) | #19 | 07/12 |
| 1296 | #10 | 2026-10-21 | −R$ 481,50 | BOLETO PAGO BANCO ITAU U — Para: ITAU UNIBANCO HOLDING S.A. (CNPJ 60.872.504/0001-23) | #19 | 07/12 |
| 1305 | #10 | 2026-10-21 | −R$ 3,00 | SISPAG PIX QR-CODE — Para: DON MAGALHAES LTDA (CNPJ 40.002.009/0001-56) | #19 | 07/12 |
| 1262 | #10 | 2026-10-27 | −R$ 291,00 | PIX ENVIADO LUCAS PEREIR — Para: Lucas Pereira da Silva (CPF [CPF suprimido]) | #19 | 07/12 |
| 1224 | #10 | 2026-10-30 | −R$ 30,00 | SISPAG PIX QR-CODE — Para: GABRIEL COMERCIO DE CALCADOS LTDA (CNPJ 53.277.870/0001-79) | #19 | 07/12 |
| 5098 | #10 | 2026-12-03 | −R$ 7,50 | SISPAG PIX QR-CODE — Para: VIVIANE LIMA DE OLIVEIRA [CPF suprimido] (CNPJ 31.111.174/0001-55) | #81 | 07/12 |
| 6500 | #10 | 2026-12-08 | −R$ 21,00 | SISPAG PIX QR-CODE — Para: MARIA VERONICA DA SILVA (CNPJ 19.573.353/0001-09) | #132 | Posterior |
| 7893 | #10 | 2026-12-10 | −R$ 15,00 | SISPAG PIX QR-CODE — Para: Eder Felipe De Souza Moura (CPF [CPF suprimido]) | #174 | Posterior |
| 1524 | #11 | 2026-10-07 | +R$ 3,00 | Transferência \| Pix \| Aleksandra Bueno de Oliveira — De: CPF [CPF suprimido] | #20 | 07/12 |
| 1509 | #11 | 2026-10-17 | +R$ 3,00 | Transferência \| Pix \| Aleksandra Bueno de Oliveira — De: CPF [CPF suprimido] | #20 | 07/12 |
| 1506 | #11 | 2026-10-23 | +R$ 2,00 | Transferência \| Pix \| Aleksandra Bueno de Oliveira — De: CPF [CPF suprimido] | #20 | 07/12 |
| 1502 | #11 | 2026-10-25 | +R$ 110,00 | Transferência \| Pix \| HUDSON RAFFAEL DE SOUZA MELO — De: CPF [CPF suprimido] | #20 | 07/12 |
| 1499 | #11 | 2026-10-27 | +R$ 82,00 | Transferência \| Pix \| JOHN VICTOR DE LIMA FERREIRA — De: CPF [CPF suprimido] | #20 | 07/12 |
| 514 | #11 | 2026-11-05 | +R$ 2,50 | Transferência \| Pix \| Aleksandra Bueno de Oliveira — De: CPF [CPF suprimido] | #12 | 07/12 |
| 480 | #11 | 2026-11-27 | +R$ 415,00 | Transferência \| Pix \| GIANE DOS SANTOS MELO — De: CPF [CPF suprimido] | #12 | 07/12 |
| 7453 | #14 | 2026-10-01 | −R$ 245,42 | Pix enviado, S Vieira Da Silva Eireli | #161 | Posterior |
| 7451 | #14 | 2026-10-05 | −R$ 271,00 | Pix enviado, João Everton Albuquerque Feitoza | #161 | Posterior |
| 7440 | #14 | 2026-10-07 | −R$ 375,00 | Pix enviado, Jonas Jose Da Silva | #161 | Posterior |
| 7444 | #14 | 2026-10-07 | −R$ 279,97 | Pix enviado, Cardapio Web Servicos De Tecnologia Ltda | #161 | Posterior |
| 7433 | #14 | 2026-10-21 | −R$ 2.876,42 | Retenção de crédito, Crédito | #161 | Posterior |
| 7416 | #14 | 2026-11-11 | −R$ 4.000,00 | Pix enviado, Leonardo Evangelista Scalfoni | #161 | Posterior |
| 7412 | #14 | 2026-11-18 | −R$ 2.876,42 | Retenção de crédito, Crédito | #161 | Posterior |
| 7407 | #14 | 2026-11-27 | −R$ 1.782,51 | Pix enviado, Dock Instituicao De Pagamento S.a. | #161 | Posterior |

## Anexo 2 — Os 70 IDs históricos atualmente conciliados

Estes IDs, somados aos 38 marcados como “07/12” no Anexo 1, reconstituem os 108 IDs da fotografia original.

| ID | Conta | Data | Valor | Destino atual | Lançamento |
| --- | --- | --- | --- | --- | --- |
| 1219 | #9 | 2026-10-01 | +R$ 2,00 | `repasse_canal` | — |
| 1208 | #9 | 2026-10-02 | −R$ 26,94 | `lancamento` | 612 |
| 1209 | #9 | 2026-10-02 | −R$ 23,93 | `lancamento` | 611 |
| 1173 | #9 | 2026-10-07 | +R$ 3,00 | `repasse_canal` | — |
| 1143 | #9 | 2026-10-12 | +R$ 7,00 | `repasse_canal` | — |
| 1151 | #9 | 2026-10-12 | +R$ 56,00 | `repasse_canal` | — |
| 1074 | #9 | 2026-10-22 | +R$ 3,00 | `repasse_canal` | — |
| 154 | #9 | 2026-11-08 | +R$ 790,00 | `transferencia` | — |
| 125 | #9 | 2026-11-12 | +R$ 40,00 | `repasse_canal` | — |
| 126 | #9 | 2026-11-12 | +R$ 16,00 | `repasse_canal` | — |
| 87 | #9 | 2026-11-18 | −R$ 84,95 | `lancamento` | 593 |
| 79 | #9 | 2026-11-21 | −R$ 9,99 | `lancamento` | 594 |
| 68 | #9 | 2026-11-22 | +R$ 6,00 | `repasse_canal` | — |
| 34 | #9 | 2026-11-29 | −R$ 300,00 | `lancamento` | 598 |
| 1492 | #10 | 2026-10-01 | +R$ 19,00 | `repasse_canal` | — |
| 1493 | #10 | 2026-10-01 | +R$ 55,00 | `repasse_canal` | — |
| 1472 | #10 | 2026-10-02 | +R$ 20,00 | `repasse_canal` | — |
| 1473 | #10 | 2026-10-02 | −R$ 23,98 | `lancamento` | 613 |
| 1464 | #10 | 2026-10-04 | +R$ 80,00 | `repasse_canal` | — |
| 1397 | #10 | 2026-10-10 | −R$ 20,98 | `lancamento` | 602 |
| 1394 | #10 | 2026-10-13 | +R$ 46,00 | `repasse_canal` | — |
| 1355 | #10 | 2026-10-14 | −R$ 80,94 | `lancamento` | 603 |
| 1382 | #10 | 2026-10-14 | +R$ 3,00 | `maquininha` | — |
| 1345 | #10 | 2026-10-16 | −R$ 43,63 | `lancamento` | 610 |
| 1331 | #10 | 2026-10-17 | +R$ 3,00 | `maquininha` | — |
| 1328 | #10 | 2026-10-18 | +R$ 15,00 | `maquininha` | — |
| 1330 | #10 | 2026-10-18 | +R$ 50,00 | `repasse_canal` | — |
| 1289 | #10 | 2026-10-22 | −R$ 30,00 | `lancamento` | 636 |
| 1285 | #10 | 2026-10-23 | −R$ 50,00 | `lancamento` | 637 |
| 1273 | #10 | 2026-10-25 | −R$ 29,06 | `lancamento` | 604 |
| 1274 | #10 | 2026-10-25 | −R$ 40,00 | `lancamento` | 638 |
| 1270 | #10 | 2026-10-26 | +R$ 60,00 | `maquininha` | — |
| 1260 | #10 | 2026-10-27 | −R$ 40,00 | `lancamento` | 639 |
| 1254 | #10 | 2026-10-28 | −R$ 904,63 | `transferencia` | — |
| 1222 | #10 | 2026-10-30 | −R$ 17,28 | `lancamento` | 605 |
| 1230 | #10 | 2026-10-30 | +R$ 32,00 | `repasse_canal` | — |
| 476 | #10 | 2026-11-01 | +R$ 38,00 | `repasse_canal` | — |
| 416 | #10 | 2026-11-04 | −R$ 23,28 | `lancamento` | 606 |
| 434 | #10 | 2026-11-04 | −R$ 33,00 | `transferencia` | — |
| 404 | #10 | 2026-11-05 | −R$ 14,39 | `lancamento` | 607 |
| 406 | #10 | 2026-11-05 | −R$ 17,99 | `lancamento` | 595 |
| 381 | #10 | 2026-11-09 | −R$ 33,00 | `transferencia` | — |
| 383 | #10 | 2026-11-09 | −R$ 27,00 | `transferencia` | — |
| 338 | #10 | 2026-11-12 | +R$ 15,00 | `repasse_canal` | — |
| 326 | #10 | 2026-11-13 | +R$ 2,00 | `repasse_canal` | — |
| 327 | #10 | 2026-11-13 | +R$ 48,00 | `repasse_canal` | — |
| 322 | #10 | 2026-11-15 | +R$ 2,00 | `repasse_canal` | — |
| 312 | #10 | 2026-11-17 | −R$ 43,63 | `lancamento` | 609 |
| 276 | #10 | 2026-11-20 | +R$ 64,00 | `repasse_canal` | — |
| 277 | #10 | 2026-11-20 | +R$ 59,00 | `repasse_canal` | — |
| 278 | #10 | 2026-11-20 | +R$ 2,50 | `maquininha` | — |
| 266 | #10 | 2026-11-21 | −R$ 6,00 | `lancamento` | 597 |
| 267 | #10 | 2026-11-21 | +R$ 2,50 | `maquininha` | — |
| 275 | #10 | 2026-11-21 | +R$ 51,00 | `repasse_canal` | — |
| 262 | #10 | 2026-11-22 | +R$ 5,00 | `repasse_canal` | — |
| 245 | #10 | 2026-11-24 | +R$ 48,00 | `repasse_canal` | — |
| 219 | #10 | 2026-11-25 | −R$ 37,94 | `lancamento` | 601 |
| 235 | #10 | 2026-11-25 | −R$ 89,73 | `lancamento` | 600 |
| 218 | #10 | 2026-11-26 | +R$ 30,00 | `repasse_canal` | — |
| 212 | #10 | 2026-11-27 | −R$ 17,98 | `lancamento` | 599 |
| 5325 | #10 | 2026-12-04 | +R$ 32,00 | `repasse_canal` | — |
| 5324 | #10 | 2026-12-05 | +R$ 225,71 | `transferencia` | — |
| 5760 | #10 | 2026-12-05 | −R$ 15,00 | `lancamento` | 592 |
| 5761 | #10 | 2026-12-05 | −R$ 122,20 | `lancamento` | 608 |
| 5758 | #10 | 2026-12-06 | +R$ 164,90 | `transferencia` | — |
| 6162 | #10 | 2026-12-07 | +R$ 55,00 | `repasse_canal` | — |
| 6163 | #10 | 2026-12-07 | +R$ 9,00 | `repasse_canal` | — |
| 525 | #11 | 2026-11-01 | +R$ 20,00 | `repasse_canal` | — |
| 508 | #11 | 2026-11-07 | −R$ 15,00 | `lancamento` | 596 |
| 495 | #11 | 2026-11-11 | +R$ 1,50 | `repasse_canal` | — |
