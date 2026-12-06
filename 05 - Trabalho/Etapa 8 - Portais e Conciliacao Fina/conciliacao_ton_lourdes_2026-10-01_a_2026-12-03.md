# Conciliação Ton Lourdes (`2026-10-01` a `2026-12-03`)

**Gerado em:** `2026-12-03 09:46`  
**Fontes cruzadas:**
- App Ton (captura ADB): `ton_lourdes_vendas_2026-10-01_a_2026-12-03.json` (`93` vendas · Bruto `R$ 4.715,74` · Taxas `-R$ 188,90` · Líquido `R$ 4.526,84`)
- Extrato OFX importado (`fin_extrato_movimentos`, conta `#6 Maria de Lourdes dos Santos Silva - Ton`): `90` créditos maquininha (`R$ 4.526,86`)
- Banco Gestão Certa (`caixa_pedido_conferencia` + `cw_pedidos` + `maquininha_vendas`)

---

## 1. Batimento Bancário: App Ton (93 vendas) × Extrato OFX Conta #6 (90 créditos)

**Resultado: 100% recebido na conta bancária (`93/93` vendas · `0` pendentes de repasse Ton).**

- **87 vendas** casaram **1-para-1** no centavo exato com créditos do OFX.
- **6 vendas** foram liquidadas em **3 lotes de 2 vendas** na antecipação:
  1. `2026-11-29` (`OFX #4772` = `R$ 92,15`) ← TON `#3` (`R$ 45,59`) + TON `#4` (`R$ 46,56`) = `R$ 92,15` (**diferença `R$ 0,00`**)
  2. `2026-11-16` (`OFX #4808` = `R$ 76,15`) ← TON `#23` (`R$ 47,00`) + TON `#24` (`R$ 29,14`) = `R$ 76,14` (**`+R$ 0,01` arredondamento Ton**)
  3. `2026-10-05` (`OFX #4895` = `R$ 96,49`) ← TON `#89` (`R$ 49,48`) + TON `#90` (`R$ 47,00`) = `R$ 96,48` (**`+R$ 0,01` arredondamento Ton**)
- **Diferença líquida total:** `+R$ 0,02` (arredondamento de antecipação em lote).

---

## 2. Batimento Operacional: App Ton (93 vendas) × Caixa / Pedidos Gestão Certa

> Nota: `maquininha_vendas` ainda não possui nenhuma importação da operadora **Ton** (`0` linhas Ton; apenas `315` Rede e `322` Tuna).

| Grupo | Qtd | Bruto | Situação |
|---|---:|---:|---|
| **1. Já conferidas como Ton - Lourdes no Caixa** (`10/11` a `25/11`) | `22` | `R$ 1.139,50` | Conciliado (`maquininha_id = 2`, `conferido = 1`) |
| **2a. Pendentes — Casamento EXATO com pedido CW** (dia op + valor + modalidade) | `49` | `R$ 2.696,14` | Prontas para conciliar no Caixa como `Ton - Lourdes` |
| **2b. Pendentes — Valor/dia batem, modalidade divergente no CW** | `9` | `R$ 477,00` | Cliente pediu uma forma no CW e pagou outra na Ton (inclui 2 marcados como Fiado `debt_book`) |
| **2c. Pendentes — Sem pedido CW pendente de valor exato** | `13` | `R$ 403,10` | Avulsos/balcão, testes (`R$ 2–9`), troco/taxa ou pedido já conferido em outra conta |
| **TOTAL** | **`93`** | **`R$ 4.715,74`** | **`71` pendentes no Caixa (`R$ 3.576,24`)**: `45` em Out (`R$ 2.280,00`) + `26` em Nov (`R$ 1.296,24`) |

### Alerta de conferência manual divergente (1 registro no Caixa)
- `caixa_pedido_conferencia.id = 277` (`2026-11-24`, Pedido `#30`, `R$ 7,00`, `erisson Soares`, `mod=pix_online`) está marcado como **`Ton - Lourdes` (`maquininha_id = 2`)**, mas **não consta** nas 93 vendas da Ton Lourdes.

---

## 3. Detalhe — Grupo 2b (9 vendas com modalidade divergente no CW)

| Ton # | Data/Hora | Dia Op | Forma Ton | Bruto | Pedido CW | Cliente CW | Forma no CW |
|---:|---|---|---|---:|---|---|---|
| `#2` | `2026-11-29 00:10` | `2026-11-28` | Pix | `R$ 74,00` | `#70` (`id=6531`) | Wilkson | `debit_card` |
| `#36` | `2026-11-07 22:22` | `2026-11-07` | Pix | `R$ 49,00` | `#56` (`id=56`) | Cátia Regis | `debit_card` |
| `#56` | `2026-10-25 23:25` | `2026-10-25` | Pix | `R$ 62,00` | `#82` (`id=2506`) | Edimilson silva | `credit_card` |
| `#62` | `2026-10-23 23:35` | `2026-10-23` | Crédito 1x | `R$ 46,00` | `#58` (`id=2351`) | Matheus | `debt_book` (Fiado) |
| `#73` | `2026-10-17 21:57` | `2026-10-17` | Crédito 1x | `R$ 45,00` | `#55` (`id=2056`) | Djailson Calheiros | `debit_card` |
| `#82` | `2026-10-10 19:53` | `2026-10-10` | Pix | `R$ 49,00` | `#25` (`id=1542`) | Ronny ou Silvânia | `credit_card` |
| `#84` | `2026-10-07 21:06` | `2026-10-07` | Débito | `R$ 45,00` | `#17` (`id=1388`) | Djailson Calheiros | `credit_card` |
| `#88` | `2026-10-05 00:14` | `2026-10-04` | Pix | `R$ 51,00` | `#141` (`id=1308`) | 🐆 | `credit_card` |
| `#93` | `2026-10-03 21:40` | `2026-10-03` | Débito | `R$ 56,00` | `#27` (`id=1081`) | Thales Dimitri | `debt_book` (Fiado) |

---

## 4. Detalhe — Grupo 2c (13 vendas sem pedido CW pendente de valor exato)

| Ton # | Data/Hora | Dia Op | Forma | Bruto | Origem / Pagador |
|---:|---|---|---|---:|---|
| `#7` | `2026-11-27 22:40` | `2026-11-27` | Pix | `R$ 5,00` | Aleksandra Bueno de Oliveira |
| `#30` | `2026-11-09 00:09` | `2026-11-08` | Débito | `R$ 80,00` | Maquininha |
| `#31` | `2026-11-08 21:00` | `2026-11-08` | Pix | `R$ 2,00` | HUMBERTO DOUGLAS DA SILVA |
| `#32` | `2026-11-08 20:59` | `2026-11-08` | Pix | `R$ 2,00` | Aleksandra Bueno de Oliveira |
| `#40` | `2026-11-06 23:21` | `2026-11-06` | Débito | `R$ 31,00` | Maquininha |
| `#55` | `2026-10-25 23:59` | `2026-10-25` | Pix | `R$ 43,00` | MACKELLY VICTORIA OLIVEIRA PEREIRA |
| `#58` | `2026-10-25 00:07` | `2026-10-24` | Pix | `R$ 3,00` | CARLOS HENRIQUE AURINO DA SILVA |
| `#63` | `2026-10-22 23:17` | `2026-10-22` | Pix | `R$ 61,00` | Lucas Pereira da Silva |
| `#67` | `2026-10-21 23:17` | `2026-10-21` | Crédito 1x | `R$ 49,10` | Maquininha |
| `#69` | `2026-10-20 22:47` | `2026-10-20` | Débito | `R$ 64,00` | Maquininha |
| `#74` | `2026-10-15 20:53` | `2026-10-15` | Pix | `R$ 9,00` | LUCAS PEREIRA DA SILVA |
| `#85` | `2026-10-07 19:52` | `2026-10-07` | Pix | `R$ 3,00` | HUMBERTO DOUGLAS DA SILVA |
| `#89` | `2026-10-05 00:00` | `2026-10-04` | Débito | `R$ 51,00` | Maquininha |

---

## 5. Detalhe — Grupo 2a (49 vendas com casamento EXATO no CW, pendentes de conciliar no Caixa)

- **Novembro (`18` vendas):** TON `#1` (`#69` Alex de Lima `R$ 55,00`), `#3` (`#68` joel costa `R$ 47,00`), `#4` (`#76` `R$ 48,00`), `#5` (`#47` Gabriel Everton `R$ 28,00`), `#6` (`#41` jair silva `R$ 57,24`), `#33` (`#22` Lorena `R$ 30,00`), `#34` (`#24` elainevidanova23 `R$ 72,90`), `#35` (`#21` diego `R$ 34,00`), `#37` (`#18` Francielle `R$ 47,00`), `#38` (`#17` Jaise Carla `R$ 51,00`), `#39` (`#7` Júlia Ramos `R$ 144,00`), `#41` (`#19` flavio `R$ 48,00`), `#42` (`#11` Lorena `R$ 26,10`), `#43` (`#31` Rodolfo `R$ 57,00`), `#44` (`#60` César Henrique `R$ 55,00`), `#45` (`#49` Carla Bianca `R$ 43,00`), `#46` (`#41` Ronny ou Silvânia `R$ 81,00`), `#47` (`#43` Raynara! `R$ 51,00`), `#48` (`#18` Miriam Aquino `R$ 78,00`) — *(19 vendas em Nov)*.
- **Outubro (`30` vendas):** TON `#49` (`#22` ANALICE `R$ 44,20`), `#50` (`#8` Adilson `R$ 48,00`), `#51` (`#4` Grazi Lins `R$ 156,00`), `#52` (`#22` Dhonata `R$ 51,00`), `#53` (`#5` Matheus Felipe `R$ 44,20`), `#54` (`#11` Walysson Luís `R$ 47,40`), `#57` (`#41` Jane Kelly `R$ 83,60`), `#59` (`#62` Albaniza Silva `R$ 15,00`), `#60` (`#33` Lucas Nascimento `R$ 61,00`), `#61` (`#9` José Henrique `R$ 113,00`), `#64` (`#25` Emylly Gonçalves Pix `R$ 24,00`), `#65` (`#25` Emylly Gonçalves Crédito `R$ 24,00`), `#66` (`#5` Maria Gardenia `R$ 53,00`), `#68` (`#7` Bruna Tainara `R$ 49,00`), `#70` (`#37` Thais Cristiane `R$ 42,40`), `#71` (`#24` Leidiane Queiroz `R$ 59,00`), `#72` (`#1` Elvis Teles `R$ 42,60`), `#75` (`#7` Izabela Buarque `R$ 51,60`), `#76` (`#117` Letícia `R$ 47,00`), `#77` (`#20` JUNIOR BEZZERA `R$ 37,00`), `#78` (`#1` Tereza Viglioni `R$ 54,20`), `#79` (`#55` Bruno Rodrigues `R$ 113,20`), `#80` (`#66` André Duarte `R$ 47,60`), `#81` (`#49` Vitor `R$ 27,90`), `#83` (`#7` Edson Da Silva `R$ 47,00`), `#86` (`#7` Sônia Maria `R$ 100,00`), `#87` (`#35` Gizely Vieira `R$ 6,00`), `#90` (`#145` Emilly Thainá `R$ 50,00`), `#91` (`#68` Keli Mendes `R$ 40,00`), `#92` (`#12` Carolynna `R$ 64,00`).
