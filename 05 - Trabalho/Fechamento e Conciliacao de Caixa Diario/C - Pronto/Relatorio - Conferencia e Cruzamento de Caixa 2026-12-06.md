# Relatório de Conferência e Cruzamento de Caixa — 2026-12-06 (+ Pendências 2026-12-05)

**Emitido em:** 2026-12-07 13:08 (horário de Brasília)  
**Sistema auditado:** `https://app.gestaocerta.io` (`monavi_novo.db`, leitura estrita `?mode=ro`)

---

## 1. Placar dos 5 Portais e Gate Fail-Closed (`GET /api/v1/canais/faltantes`)

| Portal | Status | Importação / Volume | Gate API (`2026-12-06`) |
|---|---|---|---|
| **iFood** | **OK** | `381` registros (`36` novos de `06/12`, `345` atualizados) via link oficial enviado para `pizzariamonavi@gmail.com` | `dias_faltantes=[]` *(em fechamento `D+2`: `['2026-12-06']`)* |
| **Rede** | **OK** | `47` registros (`19` novos de `06/12`, `28` atualizados; `30/11` a `07/12/2026`) | `dias_faltantes=[]` |
| **Pluxee** | **OK** | Alimentação (`13` reg., `10` atualizados) + Refeição (`22` reg., `11` atualizados) — ambos `07/11` a `07/12/2026` | Sem pendência impeditiva (`EM PROCESSAMENTO` p/ `07/12`) |
| **Tuna** | **OK** | `44` registros (`44/44` casados com CardápioWeb; `11` de `06/12`) | OK |
| **99Food** | **Aguardando relogin** | Tarefa `7001_3747136519936042_69` (`05/12`–`06/12`, todas as colunas) criada às `12:55`; sessão expirou (`errno 990003`) durante o processamento | `dias_faltantes=['2026-12-05', '2026-12-06']` |

> [!IMPORTANT]
> **Bloqueio de encerramento completo:** falta apenas refazer o login na aba da **99Food** aberta no navegador (`page.didiglobal.com`, telefone `82987120784`) e baixar a tarefa já gerada `7001_3747136519936042_69` para zerar `dias_faltantes` da 99Food em `05/12` e `06/12`.

---

## 2. Fechamento de 2026-12-05 (`D-2`)

- **iFood:** `19/19` pedidos com linha financeira e líquido fechado (`R$ 880,66` bruto) — **100% liquidado**.
- **Maquininhas (Rede + Tuna):**
  - Rede: `5` vendas conciliadas (`R$ 292,50` bruto / `R$ 285,90` líquido).
  - Tuna: `6` vendas conciliadas (`R$ 352,00` bruto / `R$ 349,00` líquido).
- **Pedidos Diretos:** **`0` pendentes** em `caixa_pedido_conferencia` (o voucher `#39` Pluxee Alimentação de `R$ 53,00`, Auth `700721`, consta em `EM PROCESSAMENTO` para pagamento hoje `07/12/2026`).
- **99Food (`42/47` casados, `R$ 3.099,67` bruto):** permanecem `5` pedidos da madrugada sem linha financeira, que serão fechados automaticamente com o download da tarefa `7001_3747136519936042_69`:
  - `#63` (R$ 60,06 — erivaldo nascimento, `ext=5764706074628261661`)
  - `#89` (R$ 61,64 — Mariana Lima, `ext=5764706121688353894`)
  - `#91` (R$ 65,83 — Amanda Maurício, `ext=5764706115736636598`)
  - `#92` (R$ 70,51 — Arthur Gonçalves, `ext=5764706014494526745`)
  - `#94` (R$ 56,34 — João Victor Leite, `ext=5764705991962725775`)

---

## 3. Fechamento e Cruzamento de 2026-12-06 (`D-1`)

### 3.1 Apps (iFood e 99Food)
- **iFood (`36` pedidos, `R$ 1.566,20` bruto no CW):**
  - `36/36` casados na importação de hoje.
  - `17/36` já com valor líquido apurado.
  - `19/36` pedidos noturnos (`#45 R$ 19,44` a `#110 R$ 45,73`) ainda com `VALOR LIQUIDO` em branco no portal (`A Faturar`, normal até liquidação `D+2` — reimportar amanhã atualiza automaticamente).
- **99Food (`48` pedidos, `R$ 2.958,59` bruto no CW):**
  - Aguardando apenas relogin na 99Food e importação do `.zip` da tarefa `7001_3747136519936042_69`.

### 3.2 Adquirentes e Vouchers (Tuna, Rede, Pluxee)
- **Tuna:** `11` Pix conciliados (`R$ 682,30` bruto / `R$ 676,80` líquido).
- **Rede (`19` lançamentos importados de `06/12`):**
  - `13` conciliados (`R$ 893,40` bruto / `R$ 715,31` líquido já descontando os 3 vouchers Pluxee que aguardam taxa na operadora). Destaque automático confirmado: `#107` (`R$ 55,00` marcado `money` no CW, trocado para **Pix** na Rede às `23:47:23` e confirmado no extrato Itaú `PIX QRS CARLOS HENR06/12`).
  - `2` pendentes (`R$ 76,00` bruto): `id=4214` Pix `23:57:13` `R$ 38,00` (`expirado`) e `id=4213` Débito Mastercard `23:57:43` `R$ 38,00` (`em processamento`).
  - `4` marcados `sem_pedido` (`R$ 172,00` bruto / `R$ 170,90` líquido): `R$ 54,00` (`19:40:20`), `R$ 89,00` (`20:12:35`), `R$ 20,00` (`22:19:46`) e `R$ 9,00` (`23:01:33`).
- **Pluxee (extratos `07/11`–`07/12/2026`):**
  - **PLUXEE ALIMENTACAO:** lote `07/12/2026` **`EM PROCESSAMENTO`** de `R$ 215,50` bruto / `R$ 196,31` líquido prev. (`#39` `05/12 R$ 53,00` Auth `700721`; `#6` `06/12 R$ 64,00` Auth `700723`; `#31` `06/12 R$ 51,50` Auth `700724`; `#75` `06/12 R$ 47,00` Auth `700726`).
  - **PLUXEE REFEICAO:** pagamento `MPAL` (app iFood) de `06/12` `R$ 45,37` (Auth `700725`) em `EM PROCESSAMENTO` para `07/12/2026`.

### 3.3 Cruzamento Fino — 9 Pedidos Diretos Pendentes (`conferido != 1`) e Vendas Rede Soltas

| Item | Tipo / Motoboy / Horário Real | Valor | Diagnóstico do Cruzamento | Ação sugerida ao Leonardo |
|---|---|---:|---|---|
| **#29** (ANA LUCIA) | Delivery • Pedro Bueno • `cheg 19:39:12 → ent 19:40:36` | R$ 54,00 | CW=`food_voucher`, Despacho=`cartao_debito`. **Casamento exato** com Rede `id=4227` (`19:40:20`, Débito Mastercard, líq `R$ 53,51`, NSU `31121430`, hoje `sem_pedido`). | Vincular/baixar `#29` como Débito Rede (`19:40:20`). |
| **#119** (Balcão) | Takeout • criado `23:56:08` | R$ 38,00 | CW=`debit_card`. **Casamento exato** com Rede `id=4213` (`23:57:43`, Débito Mastercard `em processamento`, NSU `34223784`). A Rede `id=4214` (`23:57:13`, Pix `R$ 38,00`) consta **`expirado`**. | Vincular `#119` à venda Rede `id=4213` após liquidação; ignorar `id=4214` expirado. |
| **#6**, **#31**, **#75** | `#6` Walysson (`19:20`), `#31` Steffanya (`20:16`), `#75` Gabriel (`22:17`) | R$ 64,00 / R$ 51,50 / R$ 47,00 | Já vinculados à Rede (NSUs `31296628`, `32678258`, `34094946`); aguardando a Pluxee liquidar o status de `EM PROCESSAMENTO` para `PAGO` (previsão `07/12`). | Reimportar Pluxee Alimentação após constar `PAGO` para baixar taxa real automaticamente. |
| **#16** (Nal Albuquerque) | Delivery • Suan Caíque • `ent 19:30:22` | R$ 86,00 | CW=`credit_card`. **Ausente na Rede e na Tuna.** | Conferir se foi passado na maquininha **Ton** (`Galego`/`Lourdes`) ou outro meio. |
| **#43** (Balcão) | Takeout • criado `19:41:54` | R$ 49,00 | CW=`money`. Sem correspondência bancária/maquininha. | Confirmar dinheiro físico no envelope do caixa. |
| **#112** (Lukas) & **#113** (Hudson) | Takeout • `23:24:33` e `23:31:40` | R$ 58,00 / R$ 45,00 | Lançados como fiado (`debt_book`). | Conferir/manter no controle de fiados. |
| **Rede `id=4224`** | Pix `20:12:35` (`sem_pedido`) | R$ 89,00 | **Mesmo pagamento** do pedido `#55` (takeout `20:11:09`, já baixado pelo extrato Itaú `PIX QRS DEIVID ALVE06/12`). | Marcar/ignorar `id=4224` como já conciliado no `#55` (não duplicar). |
| **Rede `id=4218` & `4217`** | `22:19:46` Créd. Visa (`R$ 20,00`, NSU `190244738`) e `23:01:33` Pix (`R$ 9,00`, Itaú `Aleksandra`) | R$ 20,00 / R$ 9,00 | Vendas pagas na maquininha/Pix sem pedido correspondente no CardápioWeb (`sem_pedido`). | Confirmar se foram vendas avulsas de balcão (bebida/adicional) ou ajuste de pedido. |

---

## 4. Rotina Permanente Salva

A rotina automática e fail-closed para `"iniciar consolidação"` foi gravada em:
- Skill: `E:\Agentes IA Monavi\.claude\skills\conferir-caixa-diario\SKILL.md`
- Coletor: `E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_downloads_t3.py`
- Gate/Auditoria: `E:\Agentes IA Monavi\02 - Recursos\scripts\verificar_consolidacao_dia.py`
- Atalho 1 clique: `E:\Agentes IA Monavi\02 - Recursos\scripts\Verificar_Consolidacao_Hoje.bat`
