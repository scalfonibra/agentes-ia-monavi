# Alerta Proativo Monavi — 2026-12-14

- **Gerado em:** `2026-12-14 10:00:32`
- **Fonte de dados:** VPS em tempo real (`root@189.24.7.6:/var/lib/gestaocerta/db/monavi_novo.db`, copia `sqlite3.backup` em `mode=ro`) *(leitura pura, zero alteracao em producao)*
- **Modo:** `completo` | **Janela principal:** `2026-12-04` a `2026-12-10` (7 dias operacionais) vs semana anterior (`2026-11-27` a `2026-12-03`)

---

## 1. Resumo Semanal por Canal & Margem

- **Pedidos validos:** `461` (`431` liquidados; `30` aguardando planilha; `0` em fechamento)
- **Faturamento pago pelo cliente:** **R$ 25.186,70** (+15,7% vs semana anterior) · Ticket medio: **R$ 54,63**
- **CMV teorico (461 pedidos):** **R$ 10.804,03** | Nos liquidados: **R$ 10.086,71**
- **Taxas de entrega pagas aos entregadores (4.4):** **R$ 1.209,00** (`426` entregas vinculadas)
- **Margem apos CMV e taxas de entrega:** **R$ 10.345,70** (`47,8%` sobre liquido concil.) — semana anterior: R$ 9.671,41

| Canal | Pedidos | Liquidados | Pago Cliente | Liquido Canal (% fica) | CMV Teorico (todos) | Taxas Entrega | Margem apos Entregas | Var. Bruto vs Sem. Ant. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **CardápioWeb** | 134 | 134 | R$ 7.771,90 | R$ 7.674,99 (98,8%) | R$ 3.298,66 | R$ 178,00 | R$ 4.198,33 | +15,7% |
| **99Food** | 173 | 158 | R$ 10.538,10 | R$ 7.891,32 (82,2%) | R$ 4.160,53 | R$ 527,00 | R$ 3.591,29 | +8,5% |
| **iFood** | 154 | 139 | R$ 6.876,70 | R$ 6.075,10 (97,3%) | R$ 3.344,84 | R$ 491,00 | R$ 2.569,08 | +28,7% |
| **TOTAL** | **461** | **431** | **R$ 25.186,70** | **R$ 21.641,41 (91,6%)** | **R$ 10.804,03** | **R$ 1.209,00** | **R$ 10.345,70** | **+15,7%** |

### 1.1 Cupons, Subsidios e Sobra Real nos Marketplaces (pedidos conciliados na janela)

| Canal | Conciliados | Valor Itens | Incentivo Loja (% itens) | Subsidio App | Taxas App | Liquido Canal | CMV | Taxa Entregador | Sobra Final |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **food99** | 158 | R$ 16.584,90 | R$ 7.852,56 (47,3%) | R$ 2.229,63 | R$ 1.289,02 | R$ 7.891,32 | R$ 3.773,03 | R$ 483,00 | **R$ 3.635,29** |
| **ifood** | 139 | R$ 8.264,80 | R$ 1.637,01 (19,8%) | R$ 1.101,26 | R$ 1.087,35 | R$ 6.075,10 | R$ 3.015,02 | R$ 441,00 | **R$ 2.619,08** |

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
- **Lanche da equipe na semana (separado de vendas):** `2` pedido(s) · CMV `R$ 77,25`
- **Dias com pedidos ainda sem planilha na semana:** iFood `['2026-12-10']` · 99Food `['2026-12-10']`
- **Ultima sincronizacao off-site registrada no PC:** `2026-12-14`
- **Alerta preventivo de disco:** Disco temporario (C:) em 92.3% usado (17.2 GB livres) — acima da faixa preventiva de 80%

---

## 2. Revisao de Insumos, Fornecedores & Fichas Tecnicas

- **Insumos ativos:** `67` | **Vigencia mais antiga:** `2026-11-18` | **Mais recente:** `2026-11-18`
- **Cotacoes com `>= 20` dias desde a ultima atualizacao:** `67` (`0` com `>= 30` dias)

### 2.1 Top 15 Insumos Mais Usados nas Fichas Ativas

| Codigo | Insumo | Uso (Fichas) | Preco Vigente | Qtd Compra | Vigente Desde | Idade (dias) |
|---|---|---:|---:|---|---|---:|
| `M0016` | Queijo | 65 | R$ 38,00 | 1000.0 g | 2026-11-18 | 26 |
| `E0008` | Mesinhas | 63 | R$ 45,00 | 500.0 un | 2026-11-18 | 26 |
| `E0004` | Papel Acoplado | 63 | R$ 37,80 | 400.0 un | 2026-11-18 | 26 |
| `E0006` | Saquinho de 300ml | 54 | R$ 12,00 | 1000.0 un | 2026-11-18 | 26 |
| `E0005` | Saquinho de Flau | 54 | R$ 10,70 | 1000.0 un | 2026-11-18 | 26 |
| `M0031` | Molho de Tomate - Bonare | 53 | R$ 13,90 | 1700.0 g | 2026-11-18 | 26 |
| `M0039` | Orégano | 53 | R$ 37,00 | 1000.0 g | 2026-11-18 | 26 |
| `M0052` | Catchup | 44 | R$ 14,39 | 3000.0 g | 2026-11-18 | 26 |
| `E0003` | Caixa (P) | 32 | R$ 1,70 | 1.0 un | 2026-11-18 | 26 |
| `E0001` | Caixa (G) | 31 | R$ 2,00 | 1.0 un | 2026-11-18 | 26 |
| `M0029` | Cebola | 23 | R$ 115,00 | 20000.0 g | 2026-11-18 | 26 |
| `M0012` | Frango | 19 | R$ 16,99 | 1000.0 g | 2026-11-18 | 26 |
| `M0011` | Calabresa | 15 | R$ 41,80 | 2000.0 g | 2026-11-18 | 26 |
| `M0056` | Requeijão - Premium | 9 | R$ 46,30 | 1500.0 g | 2026-11-18 | 26 |
| `M0019` | Chocolate - Harold | 8 | R$ 49,41 | 1000.0 g | 2026-11-18 | 26 |

### 2.2 Pagamentos Recentes de Insumos / Estoque no Extrato (ultimos 30 dias desde `2026-11-14`)

| Fornecedor / Descricao | Categoria | Lancamentos | Total Pago | Ultima Compra |
|---|---|---:|---:|---|
| CPF 061.059.284-08 | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 2 | R$ 4.888,05 | 2026-12-02 |
| PENA DISTRIBUIDORA, IMPORTACAO E EXPORTACAO LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 3 | R$ 4.088,44 | 2026-12-07 |
| Pix enviado, Andersson De Andrade Justino | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 1 | R$ 3.792,65 | 2026-12-09 |
| José Carlos Santos De Oliveira Filho | Compra de Bebidas e Sobremesas (Estoque — CMV via Ficha) | 3 | R$ 2.434,00 | 2026-12-09 |
| ANDRADE FRIOS LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 8 | R$ 2.335,19 | 2026-12-08 |
| CPF 710.252.194-49 | Compra de Bebidas e Sobremesas (Estoque — CMV via Ficha) | 6 | R$ 1.963,00 | 2026-12-09 |
| SANTA MARIA LATICINIOS LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 3 | R$ 1.827,66 | 2026-12-10 |
| GB Comercio de Carnes & Frangos Ltda | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 7 | R$ 1.734,36 | 2026-12-08 |
| FERREIRA & SARAIVA LTDA | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 2 | R$ 1.080,00 | 2026-12-09 |
| Pix enviado, Aps Locacao Ltda | Compra de Embalagens e Descartáveis (Estoque — CMV via Ficha) | 1 | R$ 1.029,00 | 2026-12-09 |
| ITAU UNIBANCO HOLDING S.A. | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 1 | R$ 1.005,47 | 2026-12-01 |
| APS LOCACAO LTDA | Compra de Embalagens e Descartáveis (Estoque — CMV via Ficha) | 2 | R$ 972,00 | 2026-12-02 |
| SENDAS DISTRIBUIDORA S/A - Transferência | Pix | Sem categoria | 2 | R$ 678,78 | 2026-11-21 |
| SENDAS DISTRIBUIDORA S/A | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 4 | R$ 609,89 | 2026-11-29 |
| CPF 011.102.664-48 | Compra de Insumos e Alimentos (Estoque — CMV via Ficha) | 2 | R$ 600,00 | 2026-11-30 |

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

1. **Revisar descontos financiados pela loja na 99Food:** na semana `2026-12-04`–`2026-12-10`, os incentivos da loja na 99Food consumiram **R$ 7.852,56** (47,3% do valor de tabela dos itens nos pedidos conciliados). Avaliar teto de cupom/combo em cima do CMV real para aumentar a sobra por pedido.
2. **Fechar conciliacao dos portais na semana:** ha pedidos sem planilha em 99Food (`2026-12-10`) e/ou iFood (`2026-12-10`).
3. **Rever precificacao / ficha de cozinha com maior CMV (P30 — Ouro Branco (G)):** CMV teorico esta em **56,4%** (custo R$ 29,33 vs venda R$ 52,00).

> **Trava operacional:** este relatorio e estritamente somente leitura. Nenhuma alteracao de preco, promocao, cardapio ou Pix e executada sem sua aprovacao explicita.
