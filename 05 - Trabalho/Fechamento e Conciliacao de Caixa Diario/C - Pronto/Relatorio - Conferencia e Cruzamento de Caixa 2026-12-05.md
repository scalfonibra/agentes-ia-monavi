# Relatório — Conferência e Cruzamento Fino de Caixa (`2026-12-05`)

- **Data de apuração:** `2026-12-06 14:32`
- **Dia operacional analisado:** `2026-12-05` (`18:00` de `05/12/2026` às `05:59:59` de `06/12/2026`)
- **Banco auditado (somente leitura):** `/var/lib/gestaocerta/db/monavi_novo.db` (`SHA-256: 3fe61a413117add1068da0f86c4ce4a549e0e9aa0b8d971aca05c00e325f05ee` — inalterado nesta auditoria)

---

## 1. Status de Mapeamento e Importação dos 5 Portais + Pluggy

| Fonte | URL Mapeada | Arquivo / Evidência (`05/12` + madrugada `06/12`) | Status no Gestão Certa |
|---|---|---|---|
| **1. iFood** | `https://portal.ifood.com.br/reports-for-merchant` | `relatorio-pedidos_ifood_2026-12-05_1335.xlsx` (`359` linhas, 06/11 a 05/12) | **Importado OK** — 19/19 pedidos de `05/12` casados (11 já com líquido; 8 pós-21h aguardando cálculo noturno do iFood) |
| **2. 99Food** | `https://merchant.99app.com/pt-BR/manager/report` | `99food_05_12_2026.zip` (`51` linhas) e `_Dados do pedido(04-12-2026-05-12-2026).zip` (`85` linhas) | **Importado OK** — 42/47 pedidos de `05/12` conciliados; 5 concluídos após `00:00` saem no arquivo de `06/12` (`D+1` da madrugada) |
| **3. Rede** | `https://meu.userede.com.br/i/relatorio/vendas/#/` | `Rede_Rel_Vendas_05_12_2026-05_12_2026-...xlsx` (`5` vendas em `05/12`; `0` vendas na madrugada de `06/12`) | **Importado OK** — 5/5 vendas vinculadas (`R$ 292,50` bruto: 4 cartões `R$ 239,50` + 1 voucher Pluxee `R$ 53,00`) |
| **4. Pluxee** | `https://estabelecimentos.pluxee.com.br/.../extratos/extrato-de-pagamentos` | `pluxee_alimentacao_antecipado_07_12_2026.xlsx` + `pluxee_refeicao_antecipado_07_12_2026.xlsx` (em `A - Insumos/`) | **Conferido no extrato** — vendas de `05/12` constam como `ANTECIPADO` p/ pagamento `07/12/2026` (sem taxa até virar `PAGO`) |
| **5. Tuna** | `https://console.tuna.uy/cardapio-web/cardapio-web/14642/settings/reports` | `tuna-merchant-transactions-13_34_31.xlsx` (`6` Pix Online finalizados) | **Importado OK** — 6/6 Pix Online casados e conferidos (`R$ 352,00` bruto / `R$ 349,00` líquido) |
| **Pluggy (3 conexões)** | `https://meu.pluggy.ai` → `Financeiro -> Extrato` | Conexão 2 (`Itaú BBA` + Cartão) sync `06/12 14:25Z`; Conexão 3 (`Stone`) sync `06/12 14:24Z`; Conexão 1 (`Itaú` R$ 323,99) em `02/12` | **Adiado p/ depois a pedido do Leonardo** (2 de 3 já atualizadas hoje; falta atualizar Conexão 1 quando desejar) |

> **Como consolidar sem gastar tokens:** salvar qualquer planilha baixada direto em `E:\Agentes IA Monavi\Planilhas Monavi Entrada\` e clicar em **Consolidar pasta do PC** no Gestão Certa (`#financeiro` → protocolo `monaviconsolidar://`) ou dar dois cliques em `Consolidar_Agora.bat`. O script `02 - Recursos/scripts/consolidar_planilhas.py` envia tudo direto para `POST /api/v1/canais/importar-universal` sem passar por IA.

---

## 2. Visão Geral dos 95 Pedidos de `05/12/2026` (+ 2 Reenvios Manuais)

- **Total no CardápioWeb (`dia_operacional = 2026-12-05`):** `95` pedidos + `2` reenvios manuais no Despacho (`#12-R` e `#21-R`, `R$ 0,00` — reposição de item faltante).
  - **Lanche gratuito da equipe (`eh_lanche_equipe = 1`):** `1` pedido (`#2`, `18:16:51`, cliente `Pizzaria Monavi`, `R$ 81,00`) — corretamente separado fora da receita do caixa.
  - **Vendas Diretas (`catalog` / `portal` / `whatsapp_extension`):** `28` pedidos (`29` fatias de pagamento) = **`R$ 1.529,80` bruto | `R$ 19,19` taxas | `R$ 1.510,61` líquido**.
  - **iFood:** `19` pedidos = **`R$ 880,66` bruto** (`11` já com líquido `R$ 475,61`; `8` pós-21h aguardando liquidação na planilha).
  - **99Food:** `47` pedidos = **`R$ 3.099,67` bruto** (`42` já com líquido `R$ 2.288,33`; `5` pós-meia-noite aguardando relatório de `06/12`).

---

## 3. Cruzamento Fino das 28 Vendas Diretas (Horário Entrega × Plataforma)

### 3.1. Pix Online — Tuna Pagamentos (6 pedidos · R$ 352,00 bruto · R$ 349,00 líquido) — **100% OK**

| Pedido | Cliente | Hora Pedido | Hora Pix Tuna | Hora Entrega (Entregador) | Bruto | Taxa | Líquido | Status |
|---|---|---|---|---|---:|---:|---:|---|
| `#16` | BRENDA | `19:05:48` | `19:05` | `19:44:03` (Tales Dimitri) | R$ 47,00 | R$ 0,50 | R$ 46,50 | Conferido (`316693579-337443330`) |
| `#20` | Joana Melo | `19:20:58` | `19:20` | `20:47:27` (John victor777) | R$ 101,00 | R$ 0,50 | R$ 100,50 | Conferido (`316722003-337474116`) |
| `#22` | Pedro Eumerio F. Carvalho | `19:28:55` | `19:28` | `20:22:51` (Pedro Bueno) | R$ 40,00 | R$ 0,50 | R$ 39,50 | Conferido (`316738596-337491823`) |
| `#51` | Daniella Pedrosa | `20:46:43` | `20:46` | `22:00:44` (Nixon Kaua) | R$ 56,00 | R$ 0,50 | R$ 55,50 | Conferido (`316924244-337693181`) |
| `#81` | Carla Matias | `22:39:52` | `22:39` | `23:06:38` (Tales Dimitri) | R$ 49,00 | R$ 0,50 | R$ 48,50 | Conferido (`317130145-337937112`) |
| `#90` | Anderson Sibaldo | `23:23:27` | `23:23` | `23:51:45` (Tales Dimitri) | R$ 59,00 | R$ 0,50 | R$ 58,50 | Conferido (`317169926-337991547`) |

---

### 3.2. Maquininhas Rede + Pluxee (5 pedidos · R$ 292,50 bruto) — **4 OK + 1 Aguardando Taxa D+2**

| Pedido | Cliente | Modalidade | Hora Pedido | Chegada / Entrega | Hora Rede | Bruto | Líquido | Cruzamento |
|---|---|---|---|---|---|---:|---:|---|
| `#1` | cebola | Crédito Master | `17:51:17` | Entregue `18:21:38` (Nixon) | `17:51:04` | R$ 49,00 | R$ 47,50 | **OK** — passado na abertura (`NSU 41570100`, `SV250315`) |
| `#39` | JAQUELINE ARAUJO | Voucher Pluxee Alim. | `20:07:22` | Retirada balcão | `20:13:52` | R$ 53,00 | *(est. 46,90)* | **Venda confirmada nos 2 portais** (`NSU 201025772`, `Aut 700721`, Pluxee status `ANTECIPADO` p/ `07/12`). Falta só taxa real quando virar `PAGO` em `07/12`. |
| `#64` | Pedro Lucas | Débito Master | `21:24:06` | Retirada balcão | `21:38:00` | R$ 53,00 | R$ 52,52 | **OK** — +14 min na retirada (`NSU 203267292`, `SN222408`) |
| `#71` | LUIZ HENRIQUE F. RIOS | Débito Master | `21:59:10` | Cheg `22:41` / Ent `22:44:55` (Nixon) | `22:44:16` | R$ 88,50 | R$ 87,70 | **OK** — passado na porta 39s antes da baixa (`NSU 205164452`) |
| `#88` | genalra | Débito Elo *(origem R$ 48 + R$ 1)* | `23:11:49` | Saída `23:43` / Ent `23:48:22` (Tales) | `23:12:07` | R$ 49,00 | R$ 48,17 | **OK (Parcelas somadas)** — CW registrava `R$ 48 + R$ 1`, cobrado em transação única de `R$ 49,00` (`NSU 48947452`, `SN222408`) |

---

### 3.3. Maquininhas Ton — Galego e Lourdes (8 pedidos / 9 transações · R$ 422,30 bruto · R$ 409,72 líquido) — **100% Cruzados na Porta (3 Trocas de Modalidade Detectadas)**

| Pedido | Cliente | Origem CW → App Motoboy → Real Maquininha | Janela de Entrega | Hora Comprovante Ton | Maquininha | Bruto | Líquido | Diagnóstico |
|---|---|---|---|---|---|---:|---:|---|
| `#4` | Leandro Firmino | Débito → Débito | Cheg `18:53` / Ent `18:59:55` (John) | `18:57` | Ton - Galego | R$ 61,00 | R$ 59,99 | **OK** na porta |
| `#14` | Paula Patrícia | Crédito → Crédito | Saída `19:40` / Ent `20:03:50` (Tales) | `19:53` | Ton - Lourdes | R$ 49,70 | R$ 46,72 | **OK** na rota |
| `#41` | Carlos Henrique S. Oliveira | **Dinheiro → Pix (dividido em 2 Pix)** | Saída `20:57` / Ent `21:05:45` (John) | `21:03` + `21:04` | Ton - Galego | R$ 48,70 + R$ 10,00 | R$ 48,22 + R$ 9,91 | **OK (Troca + Divisão)** — John alterou p/ Pix no app e cobrou `R$ 58,70` em 2 Pix seguidos |
| `#47` | Luzia Oliveira | Crédito → Crédito | Cheg `21:13` / Ent `21:17:11` (John) | `21:15` | Ton - Galego | R$ 48,70 | R$ 46,78 | **OK** na porta |
| `#54` | Sandyelle Gomes | Crédito → Crédito | Saída `21:24` / Ent `21:28:47` (Tales) | `21:27` | Ton - Lourdes | R$ 48,00 | R$ 45,12 | **OK** 1 min antes da baixa |
| `#57` | Allan Barros | Crédito → Crédito | Cheg `21:35` / Ent `21:36:13` (John) | `21:36` | Ton - Galego | R$ 44,20 | R$ 42,45 | **OK** 13s antes da baixa |
| `#56` | Carlos Emanuel | **Crédito R$ 43 + Pix R$ 14 → Pix único** | Saída `21:24` / Ent `21:38:32` (Tales) | `21:37` | Ton - Lourdes | R$ 57,00 | R$ 56,44 | **OK (Troca p/ Pix único)** — Tales alterou p/ Pix no app e recebeu `R$ 57,00` integral |
| `#55` | Kleber Belmiro | **Débito CW → Motoboy marcou Pix → Real Débito Master** | Cheg `21:36` / Ent `21:47:23` (John) | `21:42` | Ton - Galego | R$ 55,00 | R$ 54,09 | **OK (Erro de marcação no app resolvido)** — John marcou Pix por engano no app, mas passou Débito Mastercard na Ton Galego às `21:42` |

> **Atenção no repasse bancário das Ton (`Extrato Itaú 06/12`):**
> - **Ton - Galego (`05/12`):** soma **`R$ 261,44` líquidos** (`R$ 58,13` Pix + `R$ 114,08` Débito + `R$ 89,23` Crédito). No extrato de `06/12` já entrou `PIX TRANSF FRANCIS05/12 = R$ 164,90` (`diferença de R$ 96,54` — conferir com Francisco/Galego se parte dos cartões de sexta à noite cai na segunda `07/12` ou se houve abatimento).
> - **Ton - Lourdes (`05/12`):** soma **`R$ 148,28` líquidos** (`R$ 56,44` Pix + `R$ 91,84` Crédito) — conferir entrada de `PIX TRANSF MARIA D05/12` após atualizar o extrato.

---

### 3.4. Dinheiro em Espécie (9 pedidos · R$ 463,00 esperado no envelope)

- **5 Entregas Delivery (`R$ 290,00`) — 100% conferidas na prestação dos entregadores:**
  - `#10` Izabela Buarque (`R$ 55,00`, Pedro Bueno `19:44`), `#29` Adriano João (`R$ 49,00`, Pedro Bueno `20:19`), `#53` Júlia Ramos (`R$ 87,00`, John `22:22`), `#62` Camila Barros (`R$ 69,00`, John `22:27`), `#85` Fabi ia Silva (`R$ 30,00`, Pedro Bueno `23:43`).
- **4 Retiradas no Balcão (`R$ 173,00`) — conferir presença física no envelope do caixa (`status = aberto`):**
  - `#38` (`20:05`, `cicoc6198`, WhatsApp/Retirada, `R$ 48,00`)
  - `#65` (`21:26`, Balcão PDV, `R$ 29,00`)
  - `#75` (`22:05`, Balcão PDV, `R$ 48,00`)
  - `#95` (`23:51`, Balcão PDV, `R$ 48,00`, troco p/ R$ 50)

---

## 4. Diagnóstico dos 13 Pedidos de Apps Aguardando Fechamento Automático

### 4.1. iFood — 8 Pedidos Pós-21h (`R$ 402,05` pago pelos clientes)
Todos os **8 pedidos já constam na planilha do iFood (`linhas 250 a 257`) como `CONCLUIDO` e `Pgto via APP`**, apenas com a coluna `VALOR LIQUIDO (R$)` ainda vazia no momento da exportação (`13:35` de `06/12`):
- `#59` (`#8357`, `21:08`, entregue `22:31`, R$ 1,89 Carteira Mastercard)
- `#69` (`#8650`, `21:39`, entregue `22:36`, R$ 44,88 Crédito Elo)
- `#76` (`#6061`, `22:16`, entregue `23:10`, R$ 38,04 Pix App)
- `#77` (`#9460`, `22:18`, entregue `23:26`, R$ 57,30 Pix App)
- `#79` (`#8043`, `22:24`, entregue `23:36`, R$ 65,50 Carteira Mastercard)
- `#84` (`#5007`, `22:49`, entregue `23:37`, R$ 97,27 Carteira Mastercard)
- `#86` (`#4977`, `22:57`, entregue `23:41`, R$ 49,10 App do Banco)
- `#93` (`#6728`, `23:40`, entregue `00:20` de `06/12`, R$ 48,07 Carteira Mastercard)
- *Nota adicional:* O pedido `#7216` (`19:45`, pago via `Vale Refeição SODEXO` no app iFood) teve seu crédito bruto de **`R$ 44,95` localizado e confirmado no extrato Pluxee Refeição** (`Rede Captura = MPAL`, `Aut 700720`, agendado p/ `07/12`).

### 4.2. 99Food — 5 Pedidos Concluídos na Virada da Meia-Noite (`R$ 314,38` bruto)
A 99Food recorta o relatório `Baixar dados` pela **data civil de conclusão no portal** e só libera exportação até `D-1` (`05/12`):
- `#89` (`#700044`, Mariana Lima, R$ 61,64) — entregue às **`00:03:15` de `06/12`**
- `#91` (`#700045`, Amanda Maurício, R$ 65,83) — entregue às **`00:07:40` de `06/12`**
- `#94` (`#700047`, João Victor Leite, R$ 56,34) — entregue às **`00:10:04` de `06/12`**
- `#92` (`#700046`, Arthur Gonçalves, R$ 70,51) — entregue às **`00:12:16` de `06/12`**
- `#63` (`#700031`, Erivaldo Nascimento, R$ 60,06 = R$ 24,18 cupom 99 + **R$ 35,88 voucher**) — entregue às `23:16:35` pelo entregador próprio (baixa final no portal após `00:00`), e **o pagamento de `R$ 35,88` já foi localizado no extrato Pluxee Refeição (`MPAL`, `Aut 700722`, agendado p/ `07/12`)**!
- *Ação:* ao baixar a planilha da 99Food de `06/12` no próximo fechamento, os 5 casam automaticamente pelo `external_order_id`.

---

## 5. Decisões / Confirmações para o Leonardo

1. **Envelope de Dinheiro (`05/12`):** o valor físico contado no envelope de sexta-feira bateu os **R$ 463,00** (R$ 290,00 dos entregadores + R$ 173,00 das 4 retiradas `#38`, `#65`, `#75` e `#95`) para fecharmos o `caixa_diario`?
2. **Repasses Ton (`05/12`):** confirmar se a diferença de **R$ 96,54** no repasse do Galego (`R$ 164,90` transferidos em `06/12` vs. `R$ 261,44` líquidos apurados) corresponde às vendas de cartão que caem na segunda (`07/12`), e conferir o Pix da Lourdes (`R$ 148,28` líquidos) quando formos atualizar o Pluggy.
