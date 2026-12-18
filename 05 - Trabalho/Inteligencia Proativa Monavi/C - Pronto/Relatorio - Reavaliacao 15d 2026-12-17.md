# Alerta Proativo Monavi — 2026-12-17

- **Gerado em:** `2026-12-17 16:51:04`
- **Fonte de dados:** VPS em tempo real (`root@189.24.7.6:/var/lib/gestaocerta/db/monavi_novo.db`, copia `sqlite3.backup` em `mode=ro`) *(leitura pura, zero alteracao em producao)*
- **Modo:** `completo` | **Janela principal:** `2026-11-26` a `2026-12-10` (15 dias operacionais) vs semana anterior (`2026-11-11` a `2026-11-25`)

---

## 1. Resumo Semanal por Canal & Margem

- **Pedidos validos:** `882` (`852` liquidados; `30` aguardando planilha; `0` em fechamento)
- **Faturamento pago pelo cliente:** **R$ 49.114,66** (+31,2% vs semana anterior) · Ticket medio: **R$ 55,69**
- **CMV teorico (882 pedidos):** **R$ 20.921,67** | Nos liquidados: **R$ 20.204,35**
- **Taxas de entrega pagas aos entregadores (4.4):** **R$ 2.281,00** (`825` entregas vinculadas)
- **Margem apos CMV e taxas de entrega:** **R$ 20.966,20** (`48,3%` sobre liquido concil.) — semana anterior: R$ 16.917,78

| Canal | Pedidos | Liquidados | Pago Cliente | Liquido Canal (% fica) | CMV Teorico (todos) | Taxas Entrega | Margem apos Entregas | Var. Bruto vs Sem. Ant. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **CardápioWeb** | 263 | 263 | R$ 15.190,30 | R$ 14.998,56 (98,7%) | R$ 6.522,94 | R$ 397,00 | R$ 8.078,62 | +10,6% |
| **99Food** | 350 | 335 | R$ 21.535,29 | R$ 16.936,92 (82,2%) | R$ 8.645,88 | R$ 1.037,00 | R$ 7.641,54 | +23,5% |
| **iFood** | 269 | 254 | R$ 12.389,07 | R$ 11.516,07 (97,9%) | R$ 5.752,85 | R$ 836,00 | R$ 5.257,04 | +97,9% |
| **TOTAL** | **882** | **852** | **R$ 49.114,66** | **R$ 43.451,55 (91,4%)** | **R$ 20.921,67** | **R$ 2.281,00** | **R$ 20.966,20** | **+31,2%** |

### 1.1 Cupons, Subsidios e Sobra Real nos Marketplaces (pedidos conciliados na janela)

| Canal | Conciliados | Valor Itens | Incentivo Loja (% itens) | Subsidio App | Taxas App | Liquido Canal | CMV | Taxa Entregador | Sobra Final |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **food99** | 335 | R$ 35.293,90 | R$ 16.533,66 (46,8%) | R$ 4.718,64 | R$ 2.767,32 | R$ 16.936,92 | R$ 8.258,38 | R$ 993,00 | **R$ 7.685,54** |
| **ifood** | 254 | R$ 15.508,50 | R$ 2.956,18 (19,1%) | R$ 2.118,51 | R$ 2.062,76 | R$ 11.516,07 | R$ 5.423,03 | R$ 786,00 | **R$ 5.307,04** |

### 1.2 Pedidos no Vermelho ou com Margem Critica (< R$ 5,00 apos CMV e Entrega)

- **Prejuizo antes da entrega (`liquido <= 0` ou `liquido - CMV < 0`):** `0` pedido(s)
- **Prejuizo apos taxa de entrega (`liquido - CMV - entrega < 0`):** `0` pedido(s)
- **Margem critica positiva (`R$ 0,00` a `R$ 4,99` de sobra final):** `1` pedido(s)

| Dia | Canal | Pedido | Itens | Incentivo Loja | Taxas | Liquido Canal | CMV | Entrega | Sobra Final |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-09 | ifood | #39 | R$ 58,00 | R$ 21,99 | R$ 5,78 | R$ 32,22 | R$ 23,52 | R$ 4,00 | **R$ 4,70** |

### 1.3 DRE Gerencial Oficial (`2026-11` fechado + `2026-12` parcial)

| Indicador DRE | 2026-11 (Fechado) | 2026-12 (Parcial) |
|---|---:|---:|
| Pedidos validos / liquidados | 1426 / 1426 | 605 / 575 |
| 1. Receita Bruta (liquidados) | R$ 114.635,70 | R$ 43.466,30 |
| 3. Receita Operacional Liquida | R$ 75.293,94 | R$ 29.094,04 |
| 4.1-4.3 CMV Teorico (Fichas) | R$ 34.171,11 | R$ 13.462,05 |
| 4.4 Taxas de Entrega (Entregadores) | R$ 3.526,00 | R$ 1.582,00 |
| 5. Margem de Contribuicao | **R$ 37.596,83** (49,9%) | **R$ 14.049,99** (48,3%) |
| 6. Despesas com Pessoal (ja sem dupla contagem 4.4) | R$ 19.058,72 | R$ 7.692,50 |
| 8. Resultado Operacional (EBITDA) | R$ 15.789,40 | R$ 6.333,50 |
| **10. Lucro Liquido** | **R$ 15.144,09** (20,1%) | **R$ 5.888,36** (20,2%) |

**Benchmarks DRE (2026-11):**

- **[SAUDAVEL] CMV (s/ Rec. Bruta):** `28,7%` (meta `28% – 35%`) — Dentro da faixa saudável.
- **[ATENCAO] Margem de Contribuição (s/ Líq.):** `49,9%` (meta `55% – 70%`) — Abaixo de 55%: revisar cupons, taxas de marketplace ou CMV.
- **[SAUDAVEL] CMO — Pessoal + Pró-labore (s/ Bruta):** `16,0%` (meta `20% – 30%`) — Custo de pessoal dentro da faixa.
- **[SAUDAVEL] Resultado Operacional (s/ Bruta):** `13,3%` (meta `10% – 20%`) — Resultado operacional saudável.
- **[SAUDAVEL] Lucro Líquido (s/ Bruta):** `12,7%` (meta `8% – 15%`) — Lucro líquido dentro da meta.

### 1.4 Prova dos Nove & Saude da Base

- **Pedidos sem vinculo de ficha (`pendente_vinculo` na base inteira de `21438` pedidos):** `0`
- **Lanche da equipe na semana (separado de vendas):** `8` pedido(s) · CMV `R$ 354,64`
- **Dias com pedidos ainda sem planilha na semana:** iFood `['2026-12-10']` · 99Food `['2026-12-10']`
- **Ultima sincronizacao off-site registrada no PC:** `2026-12-17`
- **Alerta preventivo de disco:** Disco temporario (C:) em 92.9% usado (15.8 GB livres) — acima da faixa preventiva de 80%

---

## 2. Revisao de Insumos, Fornecedores & Fichas Tecnicas

- **Insumos ativos:** `67` | **Vigencia mais antiga:** `2026-11-18` | **Mais recente:** `2026-11-18`
- **Cotacoes com `>= 20` dias desde a ultima atualizacao:** `67` (`0` com `>= 30` dias)

### 2.1 Top 15 Insumos Mais Usados nas Fichas Ativas

| Codigo | Insumo | Uso (Fichas) | Preco Vigente | Qtd Compra | Vigente Desde | Idade (dias) |
|---|---|---:|---:|---|---|---:|
| `M0016` | Queijo | 65 | R$ 38,00 | 1000.0 g | 2026-11-18 | 29 |
| `E0008` | Mesinhas | 63 | R$ 45,00 | 500.0 un | 2026-11-18 | 29 |
| `E0004` | Papel Acoplado | 63 | R$ 37,80 | 400.0 un | 2026-11-18 | 29 |
| `E0006` | Saquinho de 300ml | 54 | R$ 12,00 | 1000.0 un | 2026-11-18 | 29 |
| `E0005` | Saquinho de Flau | 54 | R$ 10,70 | 1000.0 un | 2026-11-18 | 29 |
| `M0031` | Molho de Tomate - Bonare | 53 | R$ 13,90 | 1700.0 g | 2026-11-18 | 29 |
| `M0039` | Orégano | 53 | R$ 37,00 | 1000.0 g | 2026-11-18 | 29 |
| `M0052` | Catchup | 44 | R$ 14,39 | 3000.0 g | 2026-11-18 | 29 |
| `E0003` | Caixa (P) | 32 | R$ 1,70 | 1.0 un | 2026-11-18 | 29 |
| `E0001` | Caixa (G) | 31 | R$ 2,00 | 1.0 un | 2026-11-18 | 29 |
| `M0029` | Cebola | 23 | R$ 115,00 | 20000.0 g | 2026-11-18 | 29 |
| `M0012` | Frango | 19 | R$ 16,99 | 1000.0 g | 2026-11-18 | 29 |
| `M0011` | Calabresa | 15 | R$ 41,80 | 2000.0 g | 2026-11-18 | 29 |
| `M0056` | Requeijão - Premium | 9 | R$ 46,30 | 1500.0 g | 2026-11-18 | 29 |
| `M0019` | Chocolate - Harold | 8 | R$ 49,41 | 1000.0 g | 2026-11-18 | 29 |

### 2.2 Pagamentos Recentes de Insumos / Estoque no Extrato (ultimos 30 dias desde `2026-11-17`)

| Fornecedor / Descricao | Categoria | Lancamentos | Total Pago | Ultima Compra |
|---|---|---:|---:|---|
| CPF ***.059.284-** | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 2 | R$ 4.888,05 | 2026-12-02 |
| PENA DISTRIBUIDORA, IMPORTACAO E EXPORTACAO LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 3 | R$ 4.088,44 | 2026-12-07 |
| Pix enviado, Andersson De Andrade Justino | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 1 | R$ 3.792,65 | 2026-12-09 |
| José Carlos Santos De Oliveira Filho | Compra de Bebidas e Sobremesas (Estoque — CMV via Ficha) | 3 | R$ 2.434,00 | 2026-12-09 |
| ANDRADE FRIOS LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 8 | R$ 2.335,19 | 2026-12-08 |
| SANTA MARIA LATICINIOS LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 3 | R$ 1.827,66 | 2026-12-10 |
| GB Comercio de Carnes & Frangos Ltda | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 7 | R$ 1.734,36 | 2026-12-08 |
| CPF ***.252.194-** | Compra de Bebidas e Sobremesas (Estoque — CMV via Ficha) | 5 | R$ 1.663,00 | 2026-12-09 |
| FERREIRA & SARAIVA LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 2 | R$ 1.080,00 | 2026-12-09 |
| Pix enviado, Aps Locacao Ltda | Compra de Embalagens e Descartáveis (Estoque — CMV via Ficha) | 1 | R$ 1.029,00 | 2026-12-09 |
| ITAU UNIBANCO HOLDING S.A. | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 1 | R$ 1.005,47 | 2026-12-01 |
| APS LOCACAO LTDA | Compra de Embalagens e Descartáveis (Estoque — CMV via Ficha) | 2 | R$ 972,00 | 2026-12-02 |
| SENDAS DISTRIBUIDORA S/A - Transferência | Pix | Sem categoria | 2 | R$ 678,78 | 2026-11-21 |
| CPF ***.102.664-** | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 2 | R$ 600,00 | 2026-11-30 |
| SENDAS DISTRIBUIDORA S/A | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 2 | R$ 441,88 | 2026-11-29 |

### 2.3 Top 10 Fichas de Cozinha / Pizzas com Maior Pressao de CMV (> 35% ou abaixo da meta)

| Codigo | Ficha | Tamanho | Custo Total | Preco Venda | CMV % | Margem Real % | Alvo % |
|---|---|---|---:|---:|---:|---:|---:|
| `P30` | Ouro Branco (G) | G | R$ 29,33 | R$ 52,00 | **56,4%** | 43,6% | 50,0% |
| `P24` | Frango C/ Bacon (G) | G | R$ 29,47 | R$ 56,00 | **52,6%** | 47,4% | 50,0% |
| `P22` | Carne de Sol (G) | G | R$ 27,78 | R$ 54,00 | **51,5%** | 48,5% | 50,0% |
| `P25` | Carne de Sol C/Cream Cheese (G) | G | R$ 34,05 | R$ 68,00 | **50,1%** | 49,9% | 50,0% |
| `P18` | 2 Queijos (Mussarela e Catupiry) (G) | G | R$ 24,44 | R$ 50,00 | **48,9%** | 51,1% | 50,0% |
| `P36` | Costela Defumada c/ Barbecue (G) | G | R$ 26,01 | R$ 54,00 | **48,2%** | 51,8% | 50,0% |
| `P23` | Lombo C/ Catupiry (Premium) (G) | G | R$ 26,93 | R$ 56,00 | **48,1%** | 51,9% | 50,0% |
| `P09` | Margherita (G) | G | R$ 19,91 | R$ 42,00 | **47,4%** | 52,6% | 50,0% |
| `P07` | Portuguesa (G) | G | R$ 18,87 | R$ 40,00 | **47,2%** | 52,8% | 60,0% |
| `P20` | Atum (G) | G | R$ 25,19 | R$ 54,00 | **46,6%** | 53,4% | 50,0% |

### 2.4 Margem das Bebidas Revendidas (comparativo separado de cozinha)

| Codigo | Bebida | Custo Compra | Preco Venda | CMV % | Margem Real % | Alvo % |
|---|---|---:|---:|---:|---:|---:|
| `P95` | Guaraná Antarctica 2L | R$ 12,00 | R$ 14,00 | 85,7% | 14,3% | 50,0% |
| `P96` | Coca-Cola 2L | R$ 12,00 | R$ 14,00 | 85,7% | 14,3% | 50,0% |
| `P98` | Coca-Cola sem Açúcar | R$ 9,00 | R$ 12,00 | 75,0% | 25,0% | 50,0% |
| `P100` | Guaraná Antarctica 1L | R$ 6,00 | R$ 9,00 | 66,7% | 33,3% | 65,0% |
| `P97` | Guaraná Kuat 2L | R$ 9,00 | R$ 14,00 | 64,3% | 35,7% | 50,0% |
| `P99` | Coca-Cola 1L | R$ 7,00 | R$ 12,00 | 58,3% | 41,7% | 50,0% |
| `P93` | Coca-Cola Lata | R$ 4,00 | R$ 7,00 | 57,1% | 42,9% | 50,0% |
| `P94` | Guaraná Lata | R$ 4,00 | R$ 7,00 | 57,1% | 42,9% | 50,0% |

---

## 3. Top 3 Acoes Recomendadas (Conferencia antes das 18h)

1. **Revisar descontos financiados pela loja na 99Food:** na semana `2026-11-26`–`2026-12-10`, os incentivos da loja na 99Food consumiram **R$ 16.533,66** (46,8% do valor de tabela dos itens nos pedidos conciliados). Avaliar teto de cupom/combo em cima do CMV real para aumentar a sobra por pedido.
2. **Fechar conciliacao dos portais na semana:** ha pedidos sem planilha em 99Food (`2026-12-10`) e/ou iFood (`2026-12-10`).
3. **Rever precificacao / ficha de cozinha com maior CMV (P30 — Ouro Branco (G)):** CMV teorico esta em **56,4%** (custo R$ 29,33 vs venda R$ 52,00).

> **Trava operacional:** este relatorio e estritamente somente leitura. Nenhuma alteracao de preco, promocao, cardapio ou Pix e executada sem sua aprovacao explicita.


---

## 4. Reavaliacao de 15 Dias — Marco Inicial 02/12/2026 (Pacote Unificado & Fruta Baixa)

**Use esta seção para decidir.** De 17/11–01/12 para 02/12–16/12, entraram mais 216 pedidos (+30,3%) e R$ 10.610,51 pagos pelos clientes (+25,75%). O ticket caiu R$ 2,04. A venda direta somou mais R$ 2.021,72 de sobra. Os três canais seguem provisórios.

### 4.1 Qual base vale para a medição

O comando oficial saiu com código 0. As seções 1–3 foram preservadas integralmente. A descrição automática de “VPS em tempo real” induz a erro. Com PostgreSQL ativo, o motor ordena app_*.db.gz por nome em ordem inversa. O primeiro é app_atendimento_dc4628a_20261211_113515.db.gz (11/12, 11h35min16s), com máximo em 10/12. Por isso o texto acima cobre 26/11–10/12 contra 11/11–25/11. Seus alertas e recomendações não representam a janela de 15 dias do marco.

O espelho cronologicamente mais recente, app_2026-12-17_061501.db.gz (17/12 às 06h15min35s, Brasília), foi processado diretamente em cópia local com build_report e o Pacote Unificado. Conferência com dados de emp_1 extraídos em BEGIN TRANSACTION READ ONLY, processados localmente com o mesmo resumo_canais_con. Ambos chegam a 16/12, com 55 vendas válidas nesse dia e os mesmos valores e volumes abaixo. A cobertura de pedidos está completa em relação ao PG consultado. A liquidação financeira continua parcial. A conferência de caixa avançou entre cortes, de 17 para 16 pedidos pendentes no resumo financeiro e de 6 para 5 no filtro mais restrito de cartão/Pix do módulo de cardápio.

### 4.2 Comparação em reais

Antes = 17/11–01/12. Depois = 02/12–16/12. Cada intervalo tem 15 dias corridos e 13 com vendas válidas. Sem vendas válidas em 23 e 30/11, 07 e 14/12. Excluídos cancelados e lanches da equipe.

| Canal | Período | Válidos / liquidados | Pago cliente | Ticket | Líquido | CMV total | CMV % | CMV liquidado | Entregas 4.4 | Sobra |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CardápioWeb | Antes | 233 / 233 | 13.681,00 | 58,72 | 13.498,99 | 5.891,02 | 43,06 | 5.891,02 | 407,00 | 7.200,97 |
| CardápioWeb | Depois | 292 / 292 | 17.093,80 | 58,54 | 16.886,48 | 7.240,79 | 42,36 | 7.240,79 | 423,00 | 9.222,69 |
| iFood | Antes | 160 / 160 | 7.936,97 | 49,61 | 7.776,69 | 3.398,70 | 42,82 | 3.398,70 | 465,00 | 3.912,99 |
| iFood | Depois | 297 / 266 | 13.614,46 | 45,84 | 11.504,70 | 6.619,74 | 48,62 | 5.828,41 | 914,00 | 4.762,29 |
| 99Food | Antes | 319 / 319 | 19.595,15 | 61,43 | 16.089,98 | 8.011,28 | 40,88 | 8.011,28 | 935,00 | 7.143,70 |
| 99Food | Depois | 339 / 318 | 21.115,37 | 62,29 | 16.288,21 | 8.399,79 | 39,78 | 7.865,94 | 982,00 | 7.440,27 |
| **Total** | Antes | 712 / 712 | 41.213,12 | 57,88 | 37.365,66 | 17.301,00 | 41,98 | 17.301,00 | 1.805,00 | 18.259,66 |
| **Total** | Depois | 928 / 876 | 51.823,63 | 55,84 | 44.679,39 | 22.260,32 | 42,95 | 20.935,14 | 2.332,00 | 21.412,25 |

**Detalhamento já incluído em CardápioWeb.** O serviço reúne todas as origens diretas. PDV isolado teve zero pedidos. WhatsApp corresponde à extensão.

| Canal | Período | Válidos / liquidados | Pago cliente | Ticket | Líquido | CMV total | CMV % | CMV liquidado | Entregas 4.4 | Sobra |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Catálogo | Antes | 182 / 182 | 11.088,00 | 60,92 | 10.924,57 | 4.793,38 | 43,23 | 4.793,38 | 362,00 | 5.769,19 |
| Catálogo | Depois | 204 / 204 | 12.531,80 | 61,43 | 12.367,85 | 5.394,61 | 43,05 | 5.394,61 | 370,00 | 6.603,24 |
| Portal / balcão | Antes | 31 / 31 | 1.642,00 | 52,97 | 1.629,63 | 679,54 | 41,38 | 679,54 | 15,00 | 935,09 |
| Portal / balcão | Depois | 60 / 60 | 2.989,00 | 49,82 | 2.955,39 | 1.202,60 | 40,23 | 1.202,60 | 20,00 | 1.732,79 |
| WhatsApp | Antes | 20 / 20 | 951,00 | 47,55 | 944,79 | 418,10 | 43,96 | 418,10 | 30,00 | 496,69 |
| WhatsApp | Depois | 28 / 28 | 1.573,00 | 56,18 | 1.563,24 | 643,58 | 40,91 | 643,58 | 33,00 | 886,66 |

CMV % = CMV teórico de todos os válidos dividido pelo pagamento dos clientes. A sobra do serviço desconta do líquido apurado o CMV dos liquidados e as taxas de entrega do período. O consolidado usa a folha de taxas 4.4, sem diárias. As taxas vinculadas aos canais somam R$ 1.807,00 antes e R$ 2.319,00 depois. O ajuste do consolidado é de −R$ 2,00 e +R$ 13,00 em entregas, respectivamente. Por isso a soma das sobras dos canais difere do total. Nos apps, considerando apenas entregas ligadas aos liquidados, sobram R$ 4.861,29 no iFood e R$ 7.495,27 na 99Food. A sobra parcial consolidada cresceu R$ 3.152,59, sem equivaler a lucro líquido ou efeito comprovado de um teste.

**Evolução desde a prévia de 08/12.** O relatório semanal comparou 26/11–01/12 com 02–06/12, seis contra cinco dias corridos. Passou de 322 para 403 vendas e de R$ 18.170,09 para R$ 22.778,31. Nos 15 dias, a alta de pedidos passou de 25,2% para 30,3% e a de pagamentos de 25,4% para 25,75%. No iFood, o crescimento do pago passou de 42,8% para 71,53%, mas o ticket posterior caiu de R$ 46,02 para R$ 45,84 e o CMV subiu de 45,7% para 48,62%. Na 99Food a alta do pago passou de 11,2% para 7,76%. No catálogo direto, de 23,9% para 13,02%. O direto completo cresceu 24,95% na janela de 15 dias. As janelas se sobrepõem.

**Recuperação de 7 dias em 17/12.** De 25/11–01/12 para 02–08/12, 351 → 474 pedidos, todos liquidados, R$ 19.782,99 → R$ 26.431,91 pagos e R$ 8.699,56 → R$ 11.801,33 de sobra. Medição retrospectiva, sem publicação no ERP.

### 4.3 Prova dos Nove e riscos

- Zero pendente_vinculo nos 21.806 válidos do espelho e zero no PG. Nenhum pedido sem CMV na comparação. Lanches excluídos passaram de 11 (CMV R$ 423,18) para 8 (R$ 319,04).
- Antes, nenhuma planilha pendente. Depois, 31 pedidos iFood de 15–16/12 e 21 da 99Food de 16/12 aguardam planilha. Nenhum em fechamento. **Pendência não é prejuízo.**
- Entre os conciliados dos apps, nenhum negativo antes ou depois da entrega. Três críticos no iFood, todos com incentivo da loja de R$ 21,99. Sobras de R$ 4,21 (10/12 #6), R$ 4,70 (09/12 #39) e R$ 4,74 (13/12 #55). Incentivo da loja sobre itens conciliados de R$ 3.474,13 no iFood (21,7%) e R$ 16.006,02 na 99Food (47,0%).
- No espelho atualizado, 67 cotações de 18/11 com 29 dias e nenhuma com 30 dias. É idade do preço de compra, sem evidência de alimento vencido.
- Benchmarks da DRE de novembro recalculados no espelho atualizado, com denominadores próprios da DRE. CMV 28,7%, contribuição 49,9% sobre líquido (5,1 pontos abaixo do piso de 55%), pessoal 14,8%, resultado operacional 14,5% e lucro líquido 13,9% sobre bruto. Os três últimos substituem 16,0%, 13,3% e 12,7% da cópia antiga. O motor classifica pessoal como saudável apesar de abaixo da faixa indicada de 20–30%.

### 4.4 Histórico, decisões e testes

A pasta data/fruta_baixa da VPS contém dois registros e dois retratos de 27 itens. A pasta alternativa fruta_baixa contém apenas o marco e coleta de 28/11.

- **02/12** — alinhamento dos três canais, 16 produtos ativos sem código PDV pendente, cinco bebidas no grupo 422833, Coca-Cola 350 ml 1556769 oculta, 116 vendas históricas unificadas em 1556753 e revisão de combos, nomes e bordas.
- **08/12** — diagnósticos provisórios #7 iFood, #8 CardápioWeb e #9 99Food, base de 08/11–07/12. As propostas estão detalhadas abaixo.
- **09/12** — registro manual do adicional de R$ 4,00 no Kuat 2 L 1615364 no combo G do iFood e da troca de nome de À Moda da Casa para Calabresa c/ Cheddar nas fichas P13 e P13P. Nenhuma mudança posterior registrada até 17/12.
- As 12 decisões do dono são de 30/11, sem notas adicionais. Seis “fiz” (pizza pequena, atrasos, visitas, descrição de porções, pizza grande e destaques), cinco “vou fazer” (margem promocional, revisão para pedido, segunda-feira, recuperação de clientes e campanhas) e uma “não fiz” (sobremesa). Ações-base de 28/11. Sem confirmação nova para os testes de dezembro.
- Das quatro tabelas ecm_*, há nove diagnósticos, 18 testes (15 propostos, zero aprovados ou em medição, três rejeitados), zero medições e configuração sem linhas. #6 já resolvido por unificação PDV, #8 por retirada de bordas e #9 por revisão da 99Food. Nenhum teste após #18. Os seis abaixo seguem propostos, sem início nem observações. A leitura de vendas não comprova execução.

| Diagnóstico | Teste e intenção | Leitura atual em unidades e margem unitária provisória |
|---|---|---|
| #7 iFood | #13 destacar Costela Defumada P36 | Estrela, 8 a R$ 28,75 |
| #7 iFood | #14 destacar Carne de Sol P22 | Estrela, 16,5 a R$ 28,43 |
| #8 direto | #15 destacar Frango c/ Cream Cheese P19 | Estrela, 12 a R$ 29,78 |
| #8 direto | #16 esclarecer nome da pequena 1556768 | Burro de carga, 27 a R$ 18,44 |
| #9 99Food | #17 destacar Carne de Sol c/ Cream Cheese P25 | Quebra-cabeça, 3 a R$ 31,46 |
| #9 99Food | #18 destacar Dupla Arretada 5723376 | Quebra-cabeça, 22 a R$ 31,08 |

### 4.5 Pacote Unificado e vitrine

Matriz de sabores Pizza G do pacote e visão complementar de produtos comparáveis pelo mesmo serviço. Cada célula mostra a quantidade de itens e um exemplo. Zero alertas P0 nos três canais.

| Canal e visão | Estrelas | Burros de carga | Quebra-cabeças | Cães |
|---|---|---|---|---|
| iFood sabores | 4 · Frango c/ Requeijão comum | 2 · Calabresa | 13 · P19 | 8 · Frango P14 |
| iFood vitrine | 2 · G Calabresa/Frango | 2 · Combo G + 1 L | 2 · Combo Frango/Calabresa + 1 L | 7 · Dupla Arretada |
| Direto sabores | 5 · Frango c/ Requeijão premium | 5 · Calabresa | 10 · Frango P14 | 7 · Margherita |
| Direto vitrine | 2 · G dois sabores | 3 · Combo G + 1 L | 4 · Duas G + 2 L | 4 · Pequena Frango/Calabresa |
| 99Food sabores | 2 · Carne de Sol | 4 · Calabresa | 15 · Frango c/ Requeijão premium | 5 · Margherita |
| 99Food vitrine | 1 · G dois sabores | 3 · Combo G + 1 L | 3 · Dupla Arretada | 4 · Pequena Frango/Calabresa |

**Cruzamento das três camadas.** A versão 5.4 cruza 20 sabores e 928 pedidos com o portal iFood, o raio X direto e o mercado. Os três semáforos são provisórios. O resumo automático fala em 30 dias, mas os parâmetros e os 928 pedidos correspondem a 15. O funil iFood e o Top 10 regional são de 30/11 às 18h20 (mediana R$ 50,45). Nove dos dez líderes usavam pizza de um clique no topo. O Top 10 da 99Food é de 02/12 às 02h56 (mediana R$ 46,91), sem funil disponível. As coletas antigas limitam a comparação.

O cruzamento sinalizou dez oportunidades de destaque e gerou três sugestões locais, sem gravação ou aprovação. Destacar P19 no iFood, destacar P04 na 99Food e revisar Margherita no iFood. Os dois primeiros são quebra-cabeças nos respectivos canais. A restrição de sobremesa aparece no pacote. O indicador automático de borda veio falso, mas a retirada registrada e a orientação da loja continuam vigentes.

### 4.6 Três prioridades para aprovação

1. Conciliar os 52 pedidos e conferir caixa direto. Recalcular a sobra e os semáforos antes de decidir. Corrigir em tarefa separada a seleção do espelho pelo motor.
2. Atualizar cotações, começando por queijo, e auditar os três incentivos críticos do iFood e os 47,0% da 99Food. Não alterar cupons ou preços.
3. Renovar funil e concorrência, confirmar com Leonardo o que foi executado e testar um destaque por vez, começando por #14 no iFood. Registrar data e acompanhar ticket, unidades e sobra por pedido até 01/01/2027.

**Travas vigentes** — zero sobremesas, zero bordas recheadas e zero alterações de preço enquanto provisório. Esta reavaliação rodou integralmente em modo leitura pura (nenhuma publicação ou alteração na VPS decorrente desta execução; no workspace local, as demais pendências do Git e backups off-site sincronizados são preexistentes e foram preservados intactos).
