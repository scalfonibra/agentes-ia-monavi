---
tags: fruta-baixa, engenheiro-de-cardapio, etapa-4-3, reavaliacao-7d, monavi
Data de Criacao: 2026-12-09
Ultima Atualizacao: 2026-12-09
---

# Relatório — Etapa 4.3: Reavaliação de 7 Dias do Cardápio (Marco 02/12/2026)

- **Data da apuração:** `09/12/2026 às 11:24` (antes da abertura das 18h; último dia operacional fechado: `08/12/2026`)
- **Janela comparada (espelho exato de 7 dias / 6 dias operacionais Qua→Ter):**
  - **Antes:** `25/11/2026` a `01/12/2026` (Qua, Qui, Sex, Sáb, Dom, [Seg fechada], Ter — `351` pedidos válidos)
  - **Depois:** `02/12/2026` a `08/12/2026` (Qua, Qui, Sex, Sáb, Dom, [Seg fechada], Ter — `474` pedidos válidos)
- **Snapshot capturado na VPS (`189.24.7.6`):** `snap_2026-12-09_2` (`27` itens ativos; **`0` adicionados, `0` removidos, `0` alterados** frente ao `snap_2026-12-02_inicial` — janela 100% limpa, sem contaminação do experimento).
- **Histórico / Observações Fruta Baixa (`02/12`–`09/12`):** apenas o registro do Marco Inicial (`reg_20261202_marco`) + `12` decisões antigas de `30/11` (`6` marcadas `fiz`, `5` `vou fazer`, `1` `nao fiz` sobremesa). Nenhum dos `6` testes propostos em `08/12` (`#13` a `#18`) foi marcado como `✓ Fiz` ainda.
- **Restrições respeitadas:** zero sobremesas, zero bordas recheadas, zero alterações em produção sem autorização, zero alteração de preço nos canais com semáforo `provisorio`.

---

## 1. Comparativo Geral (7 dias antes vs 7 dias depois)

### A) Vendas, Faturamento, Ticket Médio e CMV% (todos os canais de venda)

| Canal | Pedidos Antes (`25/11–01/12`) | Pedidos Depois (`02/12–08/12`) | Var. Pedidos | Canc. | Faturamento Bruto Antes | Faturamento Bruto Depois | Var. Bruto | Ticket Médio | CMV% (s/ Bruto) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Cardápio Web (Catálogo)** | 77 | 98 | **+27,3%** | 2 → 0 | R$ 4.715,00 | R$ 5.959,60 | **+26,4%** | R$ 61,23 → R$ 60,81 | 43,4% → 43,4% |
| **99Food** | 156 | 177 | **+13,5%** | 0 → 1 | R$ 9.304,14 | R$ 11.200,50 | **+20,4%** | R$ 59,64 → **R$ 63,28** | 41,0% → **39,5%** |
| **iFood** | 88 | 156 | **+77,3%** | 0 → 1 | R$ 4.283,85 | R$ 7.016,81 | **+63,8%** | R$ 48,68 → **R$ 44,98** | 43,1% → **46,9%** |
| **Portal / Balcão** | 16 | 30 | +87,5% | 0 → 0 | R$ 852,00 | R$ 1.490,00 | +74,9% | R$ 53,25 → R$ 49,67 | 41,6% → 39,9% |
| **WhatsApp** | 14 | 13 | -7,1% | 0 → 0 | R$ 628,00 | R$ 765,00 | +21,8% | R$ 44,86 → R$ 58,85 | 44,7% → 43,0% |
| **TOTAL GERAL** | **351** | **474** | **+35,0% (+123)** | **2 → 2** | **R$ 19.782,99** | **R$ 26.431,91** | **+33,6% (+R$ 6.648,92)** | **R$ 56,36 → R$ 55,76** | **42,2% → 42,5%** |

*Cobertura de CMV:* `100%` (`351/351` antes e `474/474` depois com `cmv_status = 'completo'`).

### B) Margem de Contribuição e Semáforo de Conciliação (Motor ECM — 3 Canais Oficiais)

| Canal (ECM) | Pedidos | Margem Total Produtos (Raio-X) | Var. Margem | Margem Unit. Média (Raio-X) | Margem Total Sabores (Matriz) | Semáforo (`02/12–08/12`) |
|---|---:|---:|---:|---:|---:|---|
| **Cardápio Web** *(catálogo+portal+whats)* | 107 → 141 (+31,8%) | R$ 3.266,99 → **R$ 4.420,77** | **+35,3% (+R$ 1.153,78)** | R$ 26,56 → **R$ 28,52** (+7,4%) | R$ 2.765,63 → R$ 3.935,16 (+42,3%) | **CONCILIADO** (`0` pendências) |
| **99Food** | 156 → 177 (+13,5%) | R$ 3.838,45 → **R$ 4.940,85** | **+28,7% (+R$ 1.102,40)** | R$ 23,99 → **R$ 26,42** (+10,1%) | R$ 3.468,33 → R$ 4.632,19 (+33,6%) | **PROVISÓRIO** (`27` pedidos sem planilha) |
| **iFood** | 88 → 156 (+77,3%) | R$ 2.320,64 → **R$ 3.389,73** | **+46,1% (+R$ 1.069,09)** | R$ 24,43 → **R$ 20,42** (-16,4%) | R$ 1.964,82 → R$ 2.855,88 (+45,4%) | **PROVISÓRIO** (`50` pedidos sem planilha) |
| **TOTAL 3 CANAIS** | **351 → 474 (+35,0%)** | **R$ 9.426,08 → R$ 12.751,35** | **+35,3% (+R$ 3.325,27)** | — | **R$ 8.198,78 → R$ 11.423,23 (+39,3%)** | **1 conciliado / 2 provisórios** |

---

## 2. Desempenho dos Itens Alterados em 02/12/2026

| Item / Frente Alterada em 02/12 | Antes (`25/11–01/12`) | Depois (`02/12–08/12`) | Leitura Objetiva |
|---|---:|---:|---|
| **Bom & Barato — Pizza Pequena 4 Fatias (99Food)** (`1697774` / `1556768`) | `1697774`: `5` un. (`R$ 199,50`) · `1556768`: `0` un. | `1697774`: `2` un. (`R$ 79,80`, m.u. `R$ 16,45`) · `1556768`: `0` un. | Na 99Food a nova categoria não canibalizou as pizzas G — pelo contrário, o mix migrou para G/Combos (`Duas Pizzas G` `0→7`, `Xodó` `14→27`, `Dupla Arretada` `7→11`), elevando ticket (`+6,1%`) e margem unitária (`+10,1%`). **Contraste no iFood:** lá `1697774` dobrou (`12→25` un., m.u. baixa de `R$ 12,15`), puxando o ticket médio do iFood para baixo. |
| **Calabresa c/ Cheddar (Premium)** (`1693454` P / `1615373` G) | P (`1693454`): `0` un. · G (`1615373`): `2` metades (`1,0` pizza, só CW) | P (`1693454`): `0` un. · G (`1615373`): **`7` metades (`3,5` pizzas, +250%)** (`3` CW, `1` Whats, `1` 99Food, `2` iFood) | Ganhou tração nos 3 canais na Pizza G após padronização. **Alerta técnico:** `1615373` não apareceu na matriz de sabores do ECM — verificar vínculo de ficha na próxima revisão. |
| **Calabresa c/ Barbecue** (`3629933` P / `2777348` G) | P (`3629933`): `0` un. · G (`2777348`): `33` metades (`16,5` pizzas) | P (`3629933`): `0` un. · G (`2777348`): **`41` metades (`20,5` pizzas, +24,2%)** | Cresceu nos 3 canais (`CW 6,5→8,0`, `99Food 5,5→6,5`, `iFood 4,5→6,0`). No CW subiu margem unitária (`R$ 21,41→R$ 23,16`). No iFood a margem unitária caiu (`R$ 21,59→R$ 14,19`, provisório/combos). |
| **Costela Defumada c/ Barbecue** (`3629932` P / `2471625` G) | P (`3629932`): `0` un. · G (`2471625`): `15` metades (`7,5` pizzas) | P (`3629932`): `0` un. · G (`2471625`): **`18` metades (`9,0` pizzas, +20,0%)** | **Triplicou no Cardápio Web** (`1,0→3,0` pizzas, m.u. `R$ 28,30`). Manteve `2,5→2,5` no iFood (m.u. `R$ 28,35`, `+R$ 6,88` acima da média do canal) e elevou margem na 99Food (`R$ 28,76→R$ 31,88`). |
| **Kuat 2l** (`1615364`) | 99Food: `13` un. (`+R$ 65,00` adic.) · iFood: `0` · CW: `0` | 99Food: **`0` un.** · iFood: **`7` un.** (`6` no grp `422833` c/ adic. `R$ 0,00` + `1` avulso) · CW: `0` | **Alerta duplo:** (1) Na 99Food zerou após migração para o grupo `422833` (conferir se ficou pausado ou sem preço no grupo); (2) No iFood saiu `6x` no combo G com adicional `R$ 0,00` (conferir se o adicional de 2L está ativo). |
| **Grupos / Bordas / Bebidas** (`422833`, `1556769`, bordas) | Coca 350ml: `4` un. · Bordas recheadas: `0` · Anexo bebida: CW `39,0%`, 99 `72,4%`, iFood `36,4%` | Coca 350ml: **`0` un.** · Bordas recheadas: **`0`** · Anexo bebida: CW **`34,7%`** (-4,3 p.p.), 99 **`65,5%`** (-6,9 p.p.), iFood **`40,4%`** (+4,0 p.p.) | Alinhamento limpo (`0` alertas P0; Coca 350ml zerada sem perder histórico; bordas recheadas zeradas; grupo `422833` consolidou `Guaraná 1l 38→154`, `Coca 1l 5→20`, `Coca Zero 1l 6→22`). Queda no anexo de bebida no CW é oportunidade imediata de upsell. |

---

## 3. Ganhos, Alertas e Próximas Recomendações Priorizadas (Fruta Baixa)

### Principais Ganhos
1. **+R$ 6.648,92 de faturamento bruto (+33,6%) e +R$ 3.325,27 de margem de contribuição (+35,3%)** em 7 dias espelhados (`+123` pedidos válidos), com cancelamentos em mínimo histórico (`2` pedidos em `474` = `0,42%`).
2. **Cardápio Web 100% conciliado** cresceu `+27,3%` em pedidos no catálogo e `+35,3%` em margem total, com margem unitária subindo de `R$ 26,56` para `R$ 28,52`.
3. **99Food melhorou volume, ticket e margem simultaneamente:** `+13,5%` pedidos, ticket `+6,1%` (`R$ 59,64→R$ 63,28`), CMV `-1,5 p.p.` (`41,0%→39,5%`) e margem unitária `+10,1%` (`R$ 23,99→R$ 26,42`).
4. **Higiene total do catálogo:** `0` alertas P0, `100%` dos pedidos com CMV completo e `0` divergências no snapshot de 7 dias.

### Alertas (o que vigiar antes da medição de 15 dias em 17/12)
1. **Queda de ticket e margem unitária no iFood:** volume disparou `+77,3%`, mas ticket caiu `R$ 48,68 → R$ 44,98` e CMV subiu `43,1% → 46,9%` puxado por `Pizza Pequena Frango/Calabresa` (`12→25` un., margem `R$ 12,15`) e `Combo Pizza G + Refri 1l` (`23→48` un., margem `R$ 18,52`).
2. **Kuat 2l (`1615364`) desalinhado entre iFood e 99Food:** zerou na 99Food (`13→0`) e saiu no iFood com adicional `R$ 0,00` no grupo `422833` (`6` un.).
3. **Conciliação pendente nos apps:** `50` pedidos no iFood e `27` na 99Food ainda sem planilha conciliada (mantém semáforo `provisorio` — **não alterar preços** até importar as planilhas).
4. **Anexo de bebida no Cardápio Web caiu para `34,7%`** (`-4,3 p.p.`), abaixo do potencial do canal próprio.
5. **Vínculo de ficha do sabor `1615373` (`1/2 - Calabresa c/ Cheddar Premium`):** teve `7` metades na semana, mas não apareceu na matriz de sabores do ECM.

### Próximas Recomendações Priorizadas (aguardando autorização do Leonardo — nenhuma aplicada)
1. **[P0 — Conferência operacional] Conferir `Kuat 2l (1615364)` nos grupos de combo da 99Food e iFood** (verificar por que sumiu na 99Food e se o adicional de `2L` no iFood está zerado por engano) + **importar planilhas pendentes de iFood (`50`) e 99Food (`27`)** para virar o semáforo para `conciliado` antes da marca de 15 dias (`17/12`).
2. **[P1 — iFood · Recuperar margem unitária sem mexer em preço]** Aprovar (`✓ Fiz`) os testes **`#13` (subir `Costela Defumada c/ Barbecue` para o Top 3)** e **`#14` (fixar `Carne de Sol` no topo)** em *Fruta Baixa → 🎯 O que Fazer* — ambos entregam `R$ 28–34` de margem unitária (vs `R$ 12,15` da Pizza P).
3. **[P1 — Cardápio Web · Aumentar anexo de bebidas e margem]** Ativar o teste **`#7` ("Peça Também: Bebidas 1L / 2L no Checkout")** para recuperar o anexo acima de `40%`, e aprovar **`#15` (`Frango c/ Cream Cheese` no Top 3)** + **`#16` (renomear `Pizza Pequena Sabor Único` para destacar Calabresa)**.
4. **[P1 — 99Food · Acelerar campeões de margem]** Aprovar **`#17` (`Carne de Sol c/ Cream Cheese` no Top 2 especiais, margem `R$ 32+`)** e **`#18` (`Dupla Arretada` nos Destaques do topo, margem `R$ 33,09`, já cresceu `7→11` un.)**.
5. **[P2 — Ajuste técnico leve]** Revisar o mapeamento da opção `1615373` (`Calabresa c/ Cheddar Premium`) na matriz de sabores do ECM para que ela passe a ser medida automaticamente nas revisões de 15d (`17/12`) e 30d (`01/01`).
