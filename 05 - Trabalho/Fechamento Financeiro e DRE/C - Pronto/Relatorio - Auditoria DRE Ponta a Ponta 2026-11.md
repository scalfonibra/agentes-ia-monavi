# Auditoria da 1ª DRE Mensal Ponta a Ponta — Novembro/2026 (`Livro VII 3:3`)

- **Data da auditoria:** `2026-12-07`
- **Fonte:** `dre_service.obter_dre({"mes": ["2026-11"]})` e consulta direta somente leitura (`?mode=ro`) em `/var/lib/gestaocerta/db/monavi_novo.db` (VPS após deploy `a742c61`, já contemplando a correção `ff9434d` que separou `4.4 Taxas de Entrega` das diárias em `6.4`).
- **Integridade das vendas de Novembro/2026:** **`1.426` pedidos válidos**, **`0` pedidos sem planilha de apps**, **`0` pedidos sem CMV teórico** (`100%` das fichas técnicas vinculadas).

---

## 1. DRE Gerencial Oficial — Novembro/2026 (`2026-11`)

| Degrau / Conta | Valor (R$) | % s/ Bruta | % s/ Líquida | Observação Auditada |
|---|---:|---:|---:|---|
| **1. (+) Receita Operacional Bruta** | **119.045,94** | **100,0%** | — | `1.426` pedidos · Pago pelo cliente: `R$ 83.228,87` |
| &nbsp;&nbsp;• CardápioWeb (`490` ped.) | 29.103,00 | 24,4% | — | Canal próprio |
| &nbsp;&nbsp;• 99Food (`631` ped.) | 65.682,70 | 55,2% | — | Maior volume bruto |
| &nbsp;&nbsp;• iFood (`305` ped.) | 19.850,00 | 16,7% | — | Canal marketplace |
| &nbsp;&nbsp;• `1.4` Taxas de Entrega Cobradas do Cliente | 4.410,24 | 3,7% | — | Repassado no pedido |
| **2. (−) Deduções da Receita Bruta** | **43.746,07** | **36,7%** | **58,1%** | Subsídios pagos pelos apps (`R$ 11.677,22`) não deduzem |
| &nbsp;&nbsp;• `2.1` Descontos / Cupons Loja e Cancelamentos | 35.312,17 | 29,7% | — | Principal compressor de margem (99Food + CW) |
| &nbsp;&nbsp;• `2.2` Impostos sobre Vendas (DAS — Simples Nacional) | 0,00 | 0,0% | — | **Sem lançamento em Nov/26** |
| &nbsp;&nbsp;• `2.3` Comissões e Taxas Marketplaces (iFood / 99Food) | 8.022,62 | 6,7% | — | Apurado pelas planilhas oficiais |
| &nbsp;&nbsp;• `2.4` Taxas de Meios de Pagamento (Rede / Tuna) | 411,28 | 0,3% | — | Taxas de adquirentes |
| **3. (=) Receita Operacional Líquida** | **75.299,87** | **63,3%** | **100,0%** | Base real líquida da operação |
| **4. (−) Custos Variáveis Diretos** | **37.697,11** | **31,7%** | **50,1%** | CMV Teórico + Logística Variável + GLP |
| &nbsp;&nbsp;• `4.1–4.3` CMV Teórico (Fichas Técnicas) | 34.171,11 | 28,7% | — | **Saudável** (benchmark `28%–35%`) |
| &nbsp;&nbsp;• `4.4` Taxas de Entrega Pagas aos Entregadores | 3.526,00 | 3,0% | — | `1.305` entregas (tempo médio rua `21,6 min`) |
| &nbsp;&nbsp;• `4.5` Gás de Cozinha (GLP) | 0,00 | 0,0% | — | **Sem lançamento em Nov/26** |
| **5. (=) Margem de Contribuição** | **37.602,76** | **31,6%** | **49,9%** | **ATENÇÃO** (benchmark `55%–70%`) — puxada pelos cupons `2.1` |
| **6. (−) Despesas com Pessoal (CMO)** | **14.858,00** | **12,5%** | **19,7%** | Saudável (benchmark `20%–30%`) |
| &nbsp;&nbsp;• `6.1` Salários e Diárias (`49` lanç.) | 7.397,00 | 6,2% | — | Cozinha, Atendimento e Limpeza |
| &nbsp;&nbsp;• `6.4` Entregadores Fixos — Diárias Líquidas (`38` lanç.) | 5.212,81 | 4,4% | — | Total folha `R$ 8.738,81` menos `R$ 3.526,00` já contados em `4.4` |
| &nbsp;&nbsp;• `6.5` Pró-labore dos Sócios (`18` lanç.) | 1.428,41 | 1,2% | — | Retiradas classificadas |
| &nbsp;&nbsp;• Lanche da Equipe — CMV Automático (`23` ped.) | 819,78 | 0,7% | — | Consumo interno separado sem duplicar venda |
| &nbsp;&nbsp;• `6.2` Encargos + Provisões `1/12` / `6.3` Benefícios | 0,00 | 0,0% | — | **Sem lançamento em Nov/26** |
| **7. (−) Despesas Fixas e Administrativas** | **2.653,77** | **2,2%** | **3,5%** | Apenas Energia/Água/Internet e pequena manutenção |
| &nbsp;&nbsp;• `7.2` Utilidades (Energia, Água, Internet — `9` lanç.) | 2.503,77 | 2,1% | — | Lançado e pago |
| &nbsp;&nbsp;• `7.6` Manutenção, Limpeza e Utensílios (`4` lanç.) | 150,00 | 0,1% | — | Total `R$ 300,00` (`50%` pessoal ficou fora da DRE) |
| &nbsp;&nbsp;• `7.1` Ocupação/Aluguel, `7.3` Sistemas, `7.4` Contab., `7.5` Mkt, `7.7` `1/12` | 0,00 | 0,0% | — | **Sem lançamento em Nov/26** |
| **8. (=) Resultado Operacional (EBITDA)** | **20.090,99** | **16,9%** | **26,7%** | Benchmark `10%–20%` |
| **9. (+/−) Resultado Financeiro** | **−344,18** | **−0,3%** | **−0,5%** | `15` lançamentos de tarifas/juros/multas |
| **10. (=) Resultado Líquido do Exercício** | **19.746,81** | **16,6%** | **26,2%** | **Antes de DAS, Aluguel/Fixas faltantes e Provisões `1/12`** |

---

## 2. Cruzamento Crítico: `CMV Teórico` × `Compras Reais de Estoque`

| Indicador em Novembro/2026 | Qtd Lanç. / Ped. | Valor (R$) | Observação |
|---|---:|---:|---|
| **CMV Teórico pelas Fichas Técnicas (Vendas)** | `1.426` pedidos | **34.171,11** | `28,7%` da Receita Bruta |
| **(+) Consumo Lanche da Equipe (CMV)** | `23` pedidos | **819,78** | Lançado em Pessoal `6` |
| **(=) Consumo Teórico Total de Estoque** | **`1.449` pedidos** | **34.990,89** | Referência máxima de saída de insumos |
| `49` Compra de Insumos e Alimentos | `95` lanç. pagos | 24.952,96 | Excluído da DRE para não duplicar CMV |
| `50` Compra de Bebidas e Sobremesas | `11` lanç. pagos | 3.667,00 | Excluído da DRE para não duplicar CMV |
| `51` Compra de Embalagens e Descartáveis | `3` lanç. pagos | 2.302,00 | Excluído da DRE para não duplicar CMV |
| **(=) Total de Compras Reais Conciliadas no Mês** | **`109` lançamentos** | **30.921,96** | Saída real de caixa em estoque |
| **Diferença (`Compras Reais − CMV Vendas`)** | — | **−3.249,15** | **`−9,5%`** (ou `−R$ 4.068,93` / `−11,6%` vs consumo total) |

**Principais fornecedores conciliados em Novembro (`49` / `50` / `51`):**
- `PENA DIST IM` (`4` boletos): **R$ 6.915,79**
- `ANDERSON DE` (`2` pix): **R$ 4.898,02**
- `SANTA MARIA` (`3` boletos): **R$ 2.624,54**
- `ANDRADE FRIOS` (`9` pix): **R$ 2.613,03**
- `APS LOCACAO LTDA` (`3` pix — embalagens): **R$ 2.302,00**
- `GB CASA DE CARNES` (`8` pix): **R$ 2.159,53**
- `DJAIR CAVALCANTI DA SILVA` (`6` pix — bebidas): **R$ 1.930,00**
- `FERREIRA & SARAIVA LTDA` (`3` pix): **R$ 1.816,00**
- `JOSE CARLOS` (`2` pix — bebidas): **R$ 1.322,00**
- `DEPOSITO JOPINO LTDA` (`3` pix — bebidas): **R$ 415,00**

**Conclusão do cruzamento:**
1. Como as compras pagas no banco ficaram **9,5% abaixo do CMV teórico** (`-R$ 3.249,15`), **não há evidência de desperdício oculto ou desvio inflando compras** no mês — o sistema de fichas técnicas está aderente à realidade operacional.
2. A diferença a menor em compras no caixa de Novembro é explicada por giro de estoque vindo de Outubro, compras no cartão de crédito pagas na fatura de `01/12` (`FATURA Itau Empresas VS Int`: **R$ 1.005,47**, além da fatura aberta de **R$ 1.809,05** do Visa `8288`) e eventuais pequenas compras em espécie/pendentes (`Aleplast R$ 89,73`, `L. C. dos Santos R$ 75,61` ainda nos 15 débitos pendentes de Novembro).

### Geração Líquida de Caixa (`fora_dre`) em Novembro/2026
- **Lucro Líquido DRE (competência):** `+R$ 19.746,81`
- **(-) Compras de Estoque (`49/50/51`):** `−R$ 30.921,96`
- **(-) Amortização de Empréstimos (`Parcela Giro 08/12` + `Renegociação Itaú`):** `−R$ 2.625,19`
- **(-) CAPEX / Equipamentos (`Blips` R$ 1.372,56 + `To Aqui` R$ 120,00):** `−R$ 1.492,56`
- **(-) Distribuição de Lucros (`Dr Atende` + `MetLife`):** `−R$ 374,69`
- **(-) Troco Pix (`R$ 15,00`) + Parcela Pessoal do rateio (`R$ 150,00`):** `−R$ 165,00`
- **(=) Geração Líquida de Caixa apurada:** **`−R$ 15.832,59`** *(nota: além de estoque/empréstimo/CAPEX pagos no mês, parte dos `R$ 1.005,47` da fatura paga em `01/12` e repasses de fim de mês cruzam a virada do calendário).*

---

## 3. Verificação das Provisões `1/12` e Despesas Zeradas em Novembro/2026

A tabela `fin_despesas_recorrentes` está com **`0` registros configurados**, e **10 categorias da DRE não possuem nenhum lançamento em `2026-11`**:
- `2.2` Impostos sobre Vendas (`DAS` — Simples Nacional): **R$ 0,00**
- `4.5` Gás de Cozinha (`GLP`): **R$ 0,00**
- `6.2` Encargos (`FGTS/INSS`) + **Provisão `1/12` (`13º/Férias`)**: **R$ 0,00**
- `6.3` Benefícios e Alimentação da Equipe: **R$ 0,00**
- `7.1` Ocupação (`Aluguel / IPTU`): **R$ 0,00**
- `7.3` Sistemas e Tecnologia (`CardápioWeb / PDV / ERP`): **R$ 0,00**
- `7.4` Serviços Profissionais (`Contabilidade / Jurídico`): **R$ 0,00**
- `7.5` Marketing e Aquisição (`Ads / iFood / 99Food`): **R$ 0,00** *(obs.: nos pendentes de Novembro aparecem 2 cobranças Google Brasil de R$ 84,95 e R$ 9,99)*
- `7.7` **Despesas Anuais Rateadas (`1/12` Alvarás/Seguros)**: **R$ 0,00** *(obs.: nos pendentes de Novembro aparece `DEBITO SEGURO 09/12` de R$ 43,63)*
- `9.1` Rendimentos de Aplicações: **R$ 0,00**

**Ação gerencial:** O lucro de **R$ 19.746,81 (`16,6%`)** deve ser lido como **resultado antes de DAS, Aluguel/Fixas faltantes e Provisões `1/12` de 13º/Férias/Alvarás**. Cadastrar as recorrências mensais e os rateios `1/12` em **Financeiro → Despesas Recorrentes** torna a última linha da DRE 100% realista já a partir de Dezembro.

---

## 4. Impacto Residual dos Extratos Pendentes (`Livro VII 2:4`)

Total geral pendente de conciliação entre Outubro e Dezembro/2026: **`108` movimentos (`R$ 6.968,44`)**.

| Mês | Qtd Conciliados | Conciliados (R$) | Qtd Pendentes | Pendentes Crédito | Pendentes Débito | Impacto Máx. na DRE (Débitos) |
|---|---:|---:|---:|---:|---:|---:|
| **2026-10 (Out)** | 505 | 140.553,34 | **58** | 26 (`R$ 958,90`) | 32 (`R$ 2.702,35`) | Inclui faturas Itaú (`R$ 904,63` e `R$ 481,50`), `Lucas Pereira` (`R$ 291,00`), `Cobre Fácil` (`R$ 197,99`) |
| **2026-11 (Nov)** | 532 | 128.168,93 | **42** | 27 (`R$ 1.922,00`) | 15 (`R$ 753,88`) | **`R$ 753,88`** (`1,0%` da Receita Líquida) — não altera o diagnóstico macro de Novembro |
| **2026-12 (Dez)** | 94 | 24.236,77 | **8** | 5 (`R$ 486,61`) | 3 (`R$ 144,70`) | Apenas últimos dias (`03/12`–`07/12`) |

**Detalhe dos `15` débitos pendentes de Novembro/2026 (`R$ 753,88` no total):**
- `Matcon Materiais de Construção` (`29/11`, conta pessoal): **R$ 300,00**
- `Aleplast Comércio de Descartáveis` (`25/11`, Itaú PJ): **R$ 89,73**
- `Google Brasil Pagamentos` (`18/11` e `21/11`, pessoal): **R$ 84,95** + **R$ 9,99**
- `Débito Seguro 09/12` (`17/11`, Itaú PJ): **R$ 43,63**
- `L. C. dos Santos Junior` (`05/11`, `04/11`, `25/11`, Itaú PJ): **R$ 75,61** (`R$ 37,94` + `R$ 23,28` + `R$ 14,39`)
- `Grazielle Caroline` (`09/11`), `Lucas Pereira` (`04/11`), `Allisson Silva` (`09/11`): **R$ 33,00**, **R$ 33,00**, **R$ 27,00**
- `Raia Drogasil` (`05/11`), `J R Comércio Veículos` (`27/11`), `E C da Silva Farmácia` (`07/11` e `21/11`): **R$ 17,99**, **R$ 17,98**, **R$ 15,00**, **R$ 6,00**

---

## 5. Diagnóstico de Caixas Retroativos (`Livro VI 2:3`), Fiados (`Livro V 2:4`) e Cartão `8288` (`Livro VII 1:3`)

1. **Caixas Retroativos (pedidos diretos sem `conferido = 1`):**
   - **Outubro/2026:** `28/28` dias com pendência (`364` de `587` pedidos conferidos → faltam **`223`**).
   - **Novembro/2026:** `15/25` dias com pendência (`424` de `490` pedidos conferidos → faltam **`66`**: `29` dinheiro, `10` débito, `10` fiado, `7` crédito, `6` Pix, `4` vales; desses, **`22`** são apontados no painel de pendências da DRE).
   - **Dezembro/2026 (`01` a `06/12`):** `2/6` dias com pendência (`123` de `134` pedidos conferidos → faltam **`11`**: `2` em `03/12` + `9` em `06/12`).
2. **Fiados no CardápioWeb (`Livro V 2:4`):**
   - A tabela `fiados_baixas` possui **`0` registros** com `status_cw = 'pendente'` no momento.
3. **Cartão Itaú Empresas Visa `8288` (`Livro VII 1:3` — pronto para desenvolvimento no próximo ciclo):**
   - Já existe em `fin_pluggy_contas` (`id = 4`, `tipo = 'CREDIT'`, `subtipo = 'CREDIT_CARD'`, `numero = '8288'`, saldo atual **`R$ 1.809,05`**, `conta_bancaria_id = None`, `ultimo_sync_em = None`).
   - Hoje `pluggy_service.py` só cria conta local automaticamente quando `acc_type == "BANK"`. Para fechar `Livro VII 1:3`, o próximo ciclo de código deverá habilitar sincronização de transações `CREDIT` do Pluggy para a conta `8288` **e/ou** rateio multi-categoria no movimento de pagamento de fatura (`FATURA Itau Empresas VS Int`: `R$ 1.005,47` em `01/12` e `R$ 904,63` em `28/10`) sem duplicar saída de caixa.
