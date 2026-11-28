# Auditoria de Consolidação e Cálculos por Setores — Gestão Certa (`v2.34`)

- **Fonte auditada:** cópia somente leitura do banco oficial de produção `/var/lib/gestaocerta/db/monavi_novo.db` (`45.486.080 bytes`, `PRAGMA integrity_check = ok`, `4.460` registros em `cw_pedidos` até `26/11/2026`), salva temporariamente em `/tmp/audit_prod_20261127.db` em `27/11/2026`.
- **Modo de execução:** 100% somente leitura na produção e no repositório `/var/lib/openbot/OpenBot/Shared/monavi-app-web`.

---

## Mapa dos 6 Setores (Etapas de Auditoria do Site)

| Etapa | Setor no Site (`app.gestaocerta.io`) | O que entra na conferência | Situação |
| --- | --- | --- | --- |
| **Etapa 1** | **Início & Pedidos** (`Início`, `Pedidos`, `Cardápio`, `Vínculos CMV`, `Raio-X por Produto`) | Contagem de pedidos válidos/cancelados/equipe, faturamento pago pelo cliente, receita bruta, descontos, CMV por item/opção, repasse por canal, matriz de produtos/sabores e sobra por pedido | **Auditada nesta entrega** |
| **Etapa 2** | **Financeiro** (`Resumo & Canais`, `Fechamento de Caixa`, `DRE Gerencial`, `Contas & Despesas`, `Extratos`) | Conciliação 1-para-1 iFood/99Food, taxas de maquininha (Rede/Ton/Pix online), caixa unificado, rateio pessoal/empresa (ex.: faxina) e fechamento completo da escada DRE | Pendente |
| **Etapa 3** | **Ficha Técnica** (`Produtos`, `Insumos`, `Compostos`) | Custo unitário de insumos, rendimento de massas/molhos compostos, fichas individuais da Pizza P e meia, embalagens e histórico datado de preços | Pendente |
| **Etapa 4** | **Equipe & Folha** (`Ranking`, `Folha & Pagamentos`, `Colaboradores`, `Entregadores & Regras`) | Diárias (R$ 70 / R$ 80 1º do ranking), taxas de entrega, adiantamentos, descontos/fiados (`debt_book`), adiar desconto p/ próxima semana, presença de colaboradores e lanche da equipe | Pendente |
| **Etapa 5** | **Entregas & Operação** (`Mapa/Despacho`, `Entregas`, `KDS Cozinha/Expedição`, `App Entregador`) | Viagens, faixas de km por rua, rotas agrupadas, pontuação GPS/coleta/porta (Foody vs próprio) e reflexo na folha | Pendente |
| **Etapa 6** | **Clientes & Empresas** (`Clientes`, `Empresas`) | Histórico de pedidos e gasto por cliente, unificação de duplicados sem somar em dobro, telefones/endereços e isolamento multiempresa | Pendente |

---

## Resultado da Etapa 1 — Teste em 5 Semanas Diferentes (`Início` & `Pedidos`)

### 1. Resumo Comparativo das Semanas Testadas (Fonte: `cw_pedidos`, `canal_pedidos_financeiro`, `inicio_service`, `cw_service`, `dre_service`)

| Semana Operacional (Seg–Dom) | Pedidos Válidos | Pago pelo Cliente | Receita Bruta (Itens) | CMV Teórico (Todos) | Líquido na Conta (Conciliados) | Margem Contrib. (Antes Entrega) | Custo Entregas | Conciliados / Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **28/09 a 04/10/2026** | 493 | R$ 26.163,67 | R$ 33.487,15 | R$ 11.533,53 | R$ 25.089,06 | R$ 13.555,53 | R$ 314,00 | 493 / 493 |
| **12/10 a 18/10/2026** | 456 | R$ 25.644,67 | R$ 30.854,40 | R$ 11.024,64 | R$ 24.491,42 | R$ 13.466,78 | R$ 3.142,00 | 456 / 456 |
| **26/10 a 01/11/2026** | 277 | R$ 16.044,79 | R$ 21.205,70 | R$ 6.390,48 | R$ 14.635,91 | R$ 8.245,43 | R$ 2.132,00 | 277 / 277 |
| **09/11 a 15/11/2026** | 290 | R$ 16.426,55 | R$ 22.815,20 | R$ 6.669,40 | R$ 15.037,16 | R$ 8.386,81 | R$ 2.052,00 | 289 / 290 |
| **16/11 a 22/11/2026** | 330 | R$ 19.519,34 | R$ 27.132,00 | R$ 7.804,79 | R$ 14.732,72 | R$ 8.364,33 | R$ 2.574,00 | 271 / 330 |
| **23/11 a 26/11/2026** *(parcial)* | 98 | R$ 5.678,85 | R$ 7.622,00 | R$ 2.348,66 | R$ 4.468,67 | R$ 2.493,39 | R$ 879,00 | 83 / 98 |

### 2. O que está 100% correto e batendo ao centavo
1. **Consistência entre módulos:** Contagem de pedidos válidos, cancelados e lanche da equipe, `Pago pelo Cliente`, `Receita Bruta`, `CMV Teórico`, `Receita Líquida na Conta` e `Margem de Contribuição (antes da entrega)` batem **exatamente ao centavo (`R$ 0,00` de diferença)** entre `Início`, `Pedidos`, `Resumo & Canais`, `DRE` e soma da `Série Diária` em todas as semanas testadas.
2. **Integridade do CMV gravado:** `cw_pedidos.cmv_teorico_centavos` bate 100% (`0` divergências em `4.364` pedidos) com a soma das linhas de `cw_pedido_desmembramento`.
3. **Casamento 1-para-1 e janela operacional (18h–06h):** `0` pedidos duplicados em `cw_pedidos`, `0` pedidos ligados a mais de uma linha em `canal_pedidos_financeiro` e `0` divergências de `dia_operacional` entre CardápioWeb e planilhas iFood/99Food.
4. **Soma de produtos na Matriz do Início:** a soma da receita líquida e margem de `inteligencia.produtos_margem` bate ao centavo com o KPI geral do período (`R$ 13.466,78`, `R$ 8.386,81`, `R$ 8.364,33`).

---

### 3. Os 5 Erros Reais Encontrados na Etapa 1 (Causa-Raiz e Impacto em R$)

#### Erro 1 (Crítico — Vínculo / Regra de CMV): Pizzas prontas caindo em "Agrupador" sem opções entram com CMV = R$ 0,00 sem gerar alerta
- **Onde ocorre:** `cw_service.py` (cálculo de desmembramento quando `papel_cmv = 'agrupador'` ou `'ignorar'` sem opções filhas) + cadastro em `cw_catalogo_itens`.
- **Evidência real no banco (`audit_prod_20261127.db`):**
  - O item do iFood **`1x Pizza Grande (8 fatias): 1/2 Calabresa + 1/2 Frango c/ Requeijão`** (`cw_id = 3600813`, `cat_id = 3`, `60 unidades` vendidas de `20/10/2026` a `25/11/2026`, somando **`R$ 3.414,00`** de receita bruta) está com `papel_cmv = 'agrupador'`, mas vem **sem opções filhas** por já ter sabor fixo no nome.
  - Como é `agrupador`, o sistema **não marca pendência** (`0` pendentes no menu) e grava o pedido como **`cmv_status = 'completo'` com `CMV = R$ 0,00`**!
  - Isso inflou a Margem de Contribuição em cerca de **`R$ 1.150,00 a R$ 1.200,00`** entre 20/10 e 25/11, fez o Raio-X exibir `cmv = None` e `sobra_real = R$ 42,87` numa pizza de R$ 44,14 líquidos, e causou a diferença na Matriz de Sabores do `Início` (`R$ 7.945,45` vs `R$ 8.386,81` na semana `09/11–15/11`; `R$ 7.530,53` vs `R$ 8.364,33` na semana `16/11–22/11`).
  - Também há opções/itens marcados como `ignorar` que zeraram CMV em sabores reais: `1/2 - Cartola` (`cat_id=131747`, 3 vendas G), `Pizza Doce de Cartola` (`cat_id=132265`, 1 venda P) e `Calzone` histórico (`cat_id=121368`, 77 unidades até `11/10/2026`, `R$ 2.283,70`).
- **Correção pela raiz:** (a) Regra de proteção no código: item pago (`total_price > 0`) com `papel_cmv = 'agrupador'` **sem nenhuma opção filha vinculada a ficha** nunca pode fechar como `completo` com `CMV = 0` — deve cair como `pendente_vinculo` e alertar no painel; (b) Vincular o item `3600813` (`0,5` Calabresa G + `0,5` Frango c/ Requeijão G + Caixa G) e as opções de Cartola/Calzone, recalculando os pedidos afetados.

#### Erro 2 (Alto — Ingestão de Pedidos): Itens cancelados dentro de um pedido válido inflaram Receita Bruta e CMV
- **Onde ocorre:** `cw_service.py` (gravação de `subtotal_centavos` e `cw_pedido_desmembramento` sem ignorar `items[].status == 'canceled'`), `inicio_service._top_produtos` (linha 303) e `cw_service.metricas` (linha 2691).
- **Evidência real no banco:** **15 itens cancelados dentro de 13 pedidos ativos** (todos venda direta quando a atendente trocou um item no pedido, ex.: `#167` em `02/10`, `#37` e `#135` em `04/10` e `#7` em `01/11/2026`).
  - Exemplo real — Pedido `#7` de `01/11/2026` (`id=2706`, `portal`): o cliente levou só `Monte Seu Combo` de **R$ 53,00** (`CMV R$ 23,85`), mas tinha uma `Pizza Grande` cancelada de **R$ 48,00** (`CMV R$ 17,85`). O banco gravou `subtotal = R$ 101,00` e `CMV = R$ 41,70` (derrubando a margem do pedido de **R$ 29,15** para **R$ 11,30**!).
  - Total acumulado nos 13 pedidos: **`+R$ 737,00`** de Receita Bruta fantasma e **`+R$ 324,22`** de CMV fantasma, além de contar esses 15 itens cancelados no *Top 5 Produtos* e no *Raio-X por Produto*.

#### Erro 3 (Médio — Cálculo no Painel `Início`): "Desconto Comercial Médio" errado no Raio-X por Canal em todas as semanas
- **Onde ocorre:** `backend/inicio_service.py` linha 820: `"desconto_comercial_medio_rs": round(max(0.0, cheio_m - pago_m), 2)`.
- **Causa-raiz:** Subtrai `pago_cliente_medio` (que inclui **taxa de entrega** e **taxa de serviço do app**) de `preco_cheio_medio` (que tem só os itens), comendo o valor do frete/taxa dentro do desconto!
- **Evidência real (`09/11 a 15/11` e `16/11 a 22/11`):**
  - iFood (`09/11–15/11`): tela mostra **R$ 15,41**, mas o desconto médio real foi **R$ 23,19** (diferença de **R$ 7,78 por pedido**).
  - 99Food (`09/11–15/11`): tela mostra **R$ 41,66**, mas o real foi **R$ 47,14**.
  - CardápioWeb (`09/11–15/11`): tela mostra **R$ 1,79**, mas o real foi **R$ 3,14**.

#### Erro 4 (Médio — Cálculo no Painel `Início`): Ordem invertida no custo de entrega por pedido e divergência na "Sobra média após entrega"
- **Onde ocorre:** `backend/inicio_service.py` linhas 719–726 e 1340–1344.
- **Causa-raiz:**
  1. O código faz `elif custo_entrega_ref_c > 0` **antes** de `elif ent_row is not None`, ignorando a taxa real paga ao entregador naquele pedido específico (ex.: R$ 3,00 ou R$ 6,00) e jogando a média da folha em todo pedido delivery (distorcendo a lista de *Piores pedidos / Vazamentos de margem*).
  2. Em semanas com planilhas pendentes (ex.: `16/11–22/11`, `271/330` conciliados), o card total *Margem após entregas* (`R$ 5.790,33`) desconta todas as `317` entregas da semana (`R$ 2.574,00`), o que dá **`R$ 21,37/pedido`**, enquanto o card ao lado *Sobra média após entrega* exibe **`R$ 23,13/pedido`** (porque só desconta entregas dos 271 pedidos conciliados).

#### Erro 5 (Médio — Consolidação Parcial entre `Início`/`Resumo` e `DRE`): Receita Bruta usa todos os pedidos enquanto Deduções e Receita Líquida usam só os conciliados
- **Onde ocorre:** `canal_financeiro_service.py` linhas 1789–1794 e `dre_service.py` linhas 1569–1630.
- **Evidência real:**
  - Nas semanas 100% conciliadas (`12/10–18/10` e `26/10–01/11`), a conta fecha ao centavo (`R$ 30.854,40 − R$ 6.867,64 = R$ 23.986,76`).
  - Na semana `16/11–22/11` (com 59 pedidos da 99Food aguardando planilha), a linha 1 mostra `Receita Bruta = R$ 27.132,00` (330 pedidos) e a linha 2 mostra `Desconto Loja = R$ 5.663,03` (271 pedidos), mas a linha 3 `(=) Receita Operacional Líquida` mostra **`R$ 15.345,67`** em vez de `R$ 21.468,97` (porque tira a receita bruta dos 59 pedidos pendentes sem avisar na soma aritmética das linhas).
