# Auditoria de Consolidação e Cálculos — Etapa 2 (Financeiro)
**Data da auditoria:** 27/11/2026  
**Fonte oficial (somente leitura):** banco de produção pós-`v2.35` (`/var/lib/gestaocerta/db/monavi_novo.db`, snapshot `/tmp/audit_prod_v235_20261127.db`, `4.460` pedidos, `2.826` linhas de conciliação iFood/99Food, `198` conferências de caixa, `42` vendas Rede, `14` caixas diários fechados).

---

## 1. Resumo das 7 Semanas e 2 Meses Auditados (`v2.35` já aplicada)

| Período | Pedidos (Conc./Total) | Receita Líquida | CMV (Conc.) | Taxas Canal | Taxas Maq. | Entregas (DRE) | Margem Contrib. | Lanche Equipe (Pessoal) | Lucro Líquido DRE | Folha Cozinha/Atend. (Fora da DRE hoje) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **28/09 a 04/10** | 493 / 493 | R$ 24.455,86 | R$ 11.488,45 | R$ 1.197,09 | R$ 0,00 | R$ 314,00 | R$ 13.286,61 | R$ 0,00 | R$ 13.286,61 | R$ 0,00 |
| **12/10 a 18/10** | 456 / 456 | R$ 23.986,76 | R$ 11.024,64 | R$ 1.143,67 | R$ 0,00 | R$ 3.142,00 | R$ 10.324,78 | R$ 84,05 | R$ 10.240,73 | R$ 0,00 |
| **19/10 a 25/10** | 315 / 315 *(314 c/ CMV)* | R$ 17.373,57 | R$ 7.620,75 | R$ 891,20 | R$ 0,00 | R$ 2.102,00 | R$ 7.802,15 ⚠️ | R$ 208,31 | R$ 7.593,84 | R$ 0,00 |
| **26/10 a 01/11** | 277 / 277 | R$ 15.170,56 | R$ 6.547,83 | R$ 1.393,15 | R$ 0,00 | R$ 2.132,00 | R$ 5.956,08 | R$ 231,60 | R$ 5.724,48 | R$ 0,00 |
| **09/11 a 15/11** | 289 / 290 ⚠️ | R$ 15.799,07 | R$ 6.825,55 | R$ 1.536,64 | R$ 109,65 | R$ 2.052,00 | R$ 6.159,61 | R$ 183,28 | R$ 5.976,33 | R$ 0,00 |
| **16/11 a 22/11** | 271 / 330 | R$ 15.345,67 | R$ 6.718,79 | R$ 1.406,58 | R$ 87,70 | R$ 2.574,00 | R$ 5.439,93 | R$ 104,15 | R$ 5.335,78 | **R$ 1.180,00** |
| **23/11 a 26/11** | 83 / 98 | R$ 4.615,59 | R$ 2.010,32 | R$ 315,39 | R$ 21,63 | R$ 879,00 | R$ 1.579,35 | R$ 135,75 | R$ 1.443,60 | **R$ 785,00** |
| **Mês 10/2026** | 1.810 / 1.810 | R$ 95.836,10 | R$ 43.714,84 | R$ 5.227,86 | R$ 0,00 | R$ 9.023,00 | R$ 44.371,47 ⚠️ | R$ 490,26 | R$ 43.881,21 | R$ 0,00 |
| **Mês 11/2026** *(parcial)* | 1.112 / 1.187 | R$ 61.959,38 | R$ 26.576,45 | R$ 5.956,75 | R$ 270,54 | R$ 8.642,00 | R$ 24.037,51 | R$ 698,06 | R$ 23.339,45 | **R$ 2.610,00** |

---

## 2. O que Bateu 100% ao Centavo (`R$ 0,00` de erro)
1. **Soma dos 3 Canais (`CardápioWeb` + `99Food` + `iFood`) × `Consolidado` × `Série Diária` × `Totais de Pedidos`:** `R$ 0,00` de divergência em todas as 7 semanas para pedidos válidos, receita bruta, valor pago pelo cliente, CMV, taxas de canal, taxas de maquininha e líquido na conta.
2. **Casamento 1-para-1 das planilhas de iFood e 99Food:** `0` pedidos duplicados em `2.826` registros de `canal_pedidos_financeiro` e `0` divergências entre o subtotal de itens do CardápioWeb e o preço original dos itens nas planilhas do iFood e da 99Food.
3. **Decomposição de pagamentos no Caixa Diário:** nos `4.460` pedidos do banco, 100% dos pedidos diretos válidos têm `soma das fatias ativas de pagamento == total do pedido` (`0` divergências, inclusive após o reparo de itens cancelados da `v2.35` e ignorando tentativas estornadas/abandonadas). As `taxas_maquininha_rs` batem ao centavo entre Caixa Diário, Resumo de Caixa por Período, Resumo & Canais e DRE (`R$ 109,65`, `R$ 87,70`, `R$ 21,63` e `R$ 270,54` no mês).
4. **Lanche da Equipe (`33 pedidos`, `R$ 2.854,00` preço cheio / `R$ 1.188,32` CMV):** 100% fora da Receita e do CMV de vendas e somados automaticamente pelo CMV real em `Despesas de Pessoal` na DRE.

---

## 3. Os 6 Erros Reais de Código/Cálculo Encontrados na Etapa 2

### Erro 1 (Crítico — DRE / Pessoal): Folha de Colaboradores (`equipe_presenca_dia`) não entra na DRE
- **Onde:** `backend/dre_service.py` (`obter_dre`, linhas 1512–1566).
- **Causa e prova no banco:** a DRE puxa automaticamente a folha dos entregadores (`entregadores_folha_dia`, `R$ 8.642,00` em `11/2026`) e o Lanche da Equipe (`R$ 698,06` em `11/2026`), mas **ignora a tabela `equipe_presenca_dia` / `equipe_lancamentos`** (criada na `v2.20` para cozinha e atendimento: Alekssandra, Kauã, Douglas e Jamerson). Em `11/2026` já existem **36 diárias = `R$ 2.610,00`** registradas (`R$ 1.180,00` em `16–22/11` e `R$ 785,00` em `23–26/11`), e como `fin_lancamentos` está com `0` contas lançadas, esse custo de pessoal fica `R$ 0,00` na DRE, inflando o Resultado Operacional e o Lucro Líquido em **`+R$ 2.610,00`**.
- **Correção recomendada:** integrar automaticamente o custo bruto de `equipe_presenca_dia` (+ bônus de `equipe_lancamentos`, sem duplicar se houver lançamento manual na categoria `folha_cozinha_atendimento`) em `Despesas de Pessoal` na DRE, respeitando o filtro de período (`dia_operacional`).

### Erro 2 (Alto — Escada da DRE): Quebra aritmética na linha `Margem de Contribuição` quando há pedido liquidado sem CMV ou mês sem vendas
- **Onde:** `backend/canal_financeiro_service.py` (`_acumular_pedido`, linhas 1756–1781) e `backend/dre_service.py` (`obter_dre`, linhas 1569–1592).
- **Causa e prova no banco:**
  1. Na semana `19/10 a 25/10` (e no mês `10/2026`), o pedido `#8` de `21/10` (`id=2228`, 99Food, líquido `R$ 51,78`) está liquidado, mas tem `cmv_status = 'pendente_vinculo'`. A DRE inclui esse pedido em `Receita Bruta`, `Desconto Loja`, `Receita Líquida`, `Lucro Bruto`, `Taxas Entrega Repassadas` e `Taxas de Canal`, mas **pula os `R$ 51,78` ao somar `margem_contribuicao_centavos`**. Resultado: na tabela da DRE, `Lucro Bruto (R$ 9.752,82) + Repasse/Ajustes (R$ 1.094,31) − Despesas Variáveis (R$ 2.993,20) = R$ 7.853,93`, mas a linha mostra **`R$ 7.802,15`** (**erro de `R$ 51,78`** na soma vertical!).
  2. Em `09/2026` (`0` pedidos no CW, mas `R$ 5.356,00` de folha de entregadores em `entregadores_folha_dia`), a DRE exibe `Despesas Variáveis: R$ 5.356,00` e trava `Margem de Contribuição` e `Lucro Líquido` em `—` (`null`).

### Erro 3 (Alto — Conciliação iFood): `CANCELAMENTO PARCIAL` e reembolsos pagos pelo iFood descartados como cancelados
- **Onde:** `backend/canal_financeiro_service.py` (`_status_ifood`, linhas 285–291, e `_acumular_pedido`, linha 1785).
- **Causa e prova no banco:** `_status_ifood` faz `if "cancel" in texto: return "cancelado"`.
  - Nos pedidos **`#74` de `15/11/2026`** (`cw_id=448`, líquido pago **`R$ 18,08`**) e **`#3` de `02/01/2026`** (`cw_id=3140`, líquido **`R$ 21,11`**), o status no iFood é **`CANCELAMENTO PARCIAL`** — o pedido foi entregue (`closed` no CardápioWeb) e houve repasse positivo, mas o sistema marcou como `cancelado`, escondeu **`R$ 39,19`** de receita líquida e deixou a semana `09/11–15/11` travada em `289/290` ("1 aguardando planilha") mesmo com a planilha já importada!
  - No pedido **`#34` de `06/01/2026`** (`cw_id=3344`, cancelado pela logística do iFood), o iFood indenizou a loja com **`R$ 42,80` líquidos**, que ficam invisíveis na DRE e no Resumo por o pedido estar `canceled` no CardápioWeb. Também há `1` pedido liquidado da 99Food em `30/09/2026` (`R$ 51,88`) sem par no CW (anterior ao início do histórico 99Food no CW em `01/10/2026`).

### Erro 4 (Alto — Maquininha Rede & Voucher Pluxee): Pedido Pluxee com líquido `R$ 0,00` no Caixa e taxa `R$ 0,00` na DRE + 23 pedidos Sodexo/Pluxee via iFood sem taxa de operadora
- **Onde:** `backend/maquininha_import_service.py` (`_gravar_conferencia_rede_con`, linhas 1304–1338, e Passo 0, linhas 1657–1667) e `caixa_pedido_conferencia` (`id=207`).
- **Causa e prova no banco:**
  1. Na Rede, vendas de vale-refeição **Pluxee** têm `prazo_recebimento = "recebimento pela bandeira"` e nunca trazem `valor_liquido` nem MDR na planilha D+1 (`valor_liquido_centavos = NULL` permanente). No pedido **`#20` de `25/11/2026`** (`cw_pedido_id=5358`, `R$ 55,00` Pluxee, `mv_id=70`), o registro `caixa_pedido_conferencia.id=207` ficou com `conferido = 1`, **`taxa_centavos = 0`** (em vez de `11,50%` = **`R$ 6,33`** cadastrados na Rede) e **`valor_liquido_centavos = 0`**! Isso faz sumir `R$ 55,00` do líquido da Rede em `resumo_caixa_periodo` e subestima `R$ 6,33` de taxa na DRE. Além disso, para qualquer novo voucher na Rede, `_gravar_conferencia_rede_con` deixa `conferido = 0` ("aguardando taxa real D+1") eternamente em vez de aplicar a taxa da bandeira Pluxee (`11,50%`) cadastrada na maquininha.
  2. Nos **23 pedidos de iFood pagos via Vale-Refeição Sodexo/Pluxee** (`repasse_externo = True`, sendo `2` em `11/2026`: `#18` de `08/11` e `#28` de `15/11`, somando `R$ 110,65` recebidos via Pluxee), o sistema recompõe o valor bruto pago pelo cliente no líquido e marca `taxa_maquininha_pendente = True`, mas não desconta os `11,50%` da Pluxee nem lista no Caixa para conferência (~`R$ 12,72` de taxa em `11/2026`).

### Erro 5 (Médio — Resumo de Caixa por Período): Dinheiro em espécie zerado ou menor quando há caixas diários abertos
- **Onde:** `backend/caixa_service.py` (`resumo_caixa_periodo`, linhas 1894–1934).
- **Causa e prova no banco:** `resumo_caixa_periodo` soma `dinheiro_esperado_rs` apenas das linhas salvas em `caixa_diario` (dias fechados), ignorando os pedidos em dinheiro dos dias ainda abertos. Nas 4 semanas de Outubro, o dinheiro real no CardápioWeb foi **`R$ 1.800,30`**, **`R$ 1.609,00`**, **`R$ 1.134,40`** e **`R$ 705,00`**, mas o endpoint retorna **`R$ 0,00`**; em `23/11–26/11`, o dinheiro real foi **`R$ 446,00`**, mas retorna **`R$ 416,00`** (faltando os `R$ 30,00` do dia aberto `26/11`).

### Erro 6 (Médio — Conciliação Rede × Caixa): Pix na Rede exibe taxa `R$ 0,00` no extrato da Rede vs `1,10%` no Caixa + 2 vendas manuais não amarradas ao extrato
- **Onde:** `backend/maquininha_import_service.py` (`_parse_linha_rede` linha 502 e `conciliar_vendas_con` linhas 1592–1605 / 1852–1878).
- **Causa e prova no banco:**
  1. Na venda Pix `mv_id=67` (`25/11`, `R$ 30,00`, pedido `#47`), o extrato da Rede mostra taxa `R$ 0,00` / líquido `R$ 30,00`, enquanto o Caixa aplica `1,10%` (`R$ 0,33` / líquido `R$ 29,67`), gerando diferença visual entre os dois blocos da mesma tela.
  2. Os pedidos `#58` (`22/11`, `R$ 27,00`) e `#11` (`24/11`, `R$ 48,00`) foram conferidos manualmente na Rede (`origem='manual'`), o que bloqueou a fatia sem preencher `maquininha_venda_id`, deixando as 2 transações da Rede como `pendente` no painel da maquininha.
  3. Outras `5` vendas aprovadas na Rede (`R$ 2,50` em `20/11`, `R$ 64,00` em `20/11`, `R$ 2,50` em `21/11`, `R$ 5,00` em `22/11` e `R$ 60,00` débito em `24/11`) estão `sem_pedido` (sendo as de `R$ 2,50` e `R$ 5,00` cobranças avulsas de taxa de entrega passadas direto na maquininha fora do CardápioWeb, que não entram em lugar nenhum da receita/taxa).

---

## 4. Pendências Operacionais / Cadastros Encontradas no Banco (Não são bugs de código)
1. **`Tuna Pagamentos` (`padrao_pix_online = 0`):** ainda não está marcada como padrão de Pix online, deixando **53 pagamentos `pix_online` em `11/2026` (`R$ 2.871,90`, equivalentes a `R$ 26,50` de taxas de `R$ 0,50`)** + 38 cartões/vales de `01–09/11` e `26/11` sem conferência (e `10/2026` inteiro sem conferência de maquininhas).
2. **Despesas Fixas e Contas (`fin_despesas_recorrentes = 0`, `fin_lancamentos = 0`):** as 11 categorias DRE existem, mas aluguel, energia, gás, sistemas e o rateio quinzenal da faxina (Janaine `R$ 175,00` empresa / `R$ 175,00` pessoal) ainda não foram cadastrados em Recorrências/Contas.
3. **Planilhas de apps e extratos bancários:** `74` pedidos de `16/11` a `26/11` aguardam planilhas iFood/99Food (além do `#74` de `15/11` que é o Erro 3), e as `6` contas bancárias cadastradas ainda estão com `0` extratos OFX/CSV importados.
