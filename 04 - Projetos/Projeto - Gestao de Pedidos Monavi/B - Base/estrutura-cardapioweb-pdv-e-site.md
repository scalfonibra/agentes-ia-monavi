# Mapa técnico — CardápioWeb (API/modelo de dados) + site pizzariamonavi.com.br

Levantamento feito em 12/12/2026 (~10:40, horário de Brasília), **100% somente leitura**: só chamadas GET/list/get do conector CardápioWeb e GET públicos no site. Nada foi alterado no CardápioWeb.
Objetivo do Leonardo: copiar a estrutura do CardápioWeb para a última etapa do GestãoCerta (site próprio de pedidos + PDV + gestão de pedidos), deixando o CardápioWeb só como ponte com iFood e 99Food. Este documento é para a outra IA que vai construir isso.

Arquivos brutos (JSON) em \`/workspace/cw-map/raw/\`: merchant, payment_methods, neighborhoods, areas, coupons, catalog, categories, items, option_groups, order_history, orders_recent, order_* (8 pedidos detalhados), site.html, site.js, manifest.json, pub_* (endpoints públicos do site).
Obs.: os arquivos brutos de pedido contêm dados pessoais de clientes (nome, telefone, endereço). No documento abaixo eles foram omitidos/mascarados.

---

## 0. Visão geral do fluxo

\`\`\`
Cliente ──> pizzariamonavi.com.br  (site público = vitrine CardápioWeb, domínio próprio)
                 │  SPA React (Vite/CRA) servida por Google Frontend; manifest diz "Cardápio Web"
                 │  chama API pública https://integracao.cardapioweb.com/api/menu/... (header Company-ID: 14642)
                 ▼
          CardápioWeb (backend)  ── pedidos sales_channel = "catalog"
Atendente no portal.cardapioweb.com (PDV)  ── pedidos sales_channel = "portal"
Extensão WhatsApp do CardápioWeb          ── pedidos sales_channel = "whatsapp_extension"
iFood   ──(integração)──> CardápioWeb      ── pedidos sales_channel = "ifood"
99Food  ──(integração)──> CardápioWeb      ── pedidos sales_channel = "food99"
                 │
                 ▼
   Gestor de pedidos (/latest-orders) + KDS  ──> entrega via Foody Delivery (delivered_by = "foody_delivery")
                 │
                 ▼
   API aberta de parceiros (/api/partner/v1) ──> usada pelo GestãoCerta hoje
\`\`\`

Identificação da loja: id **14642**, uuid **26b94efb-f812-40eb-9a82-db3051c7bf48**, slug **pizzaria_monavi**, domínio próprio **pizzariamonavi.com.br**.

---

## 1. Loja (get_merchant + perfil público do site)

| Campo | Valor |
|---|---|
| Nome | Pizzaria Monavi |
| Status | ACTIVE |
| Cor principal | #01565d |
| Endereço | Av. Monte Castelo, 140, Chã da Jaqueira, Maceió/AL, CEP 57018-570 (lat -9.6132094, lng -35.745897) |
| WhatsApp / telefone | (82) 98712-0784 |
| Instagram | pizzariamonavi |
| Modalidades (operation_modes) | delivery: **sim**; takeout (retirada): **sim**; onsite (consumo no local): **não**; immediate: sim; scheduled (agendado): **não** |
| Horário | ter–dom 18:00–23:59; **segunda fechado**; fuso America/Sao_Paulo; datas especiais (ex.: 2026-10-12 18:00–23:59) |
| Tempo de preparo (perfil público) | 50 min |
| Pedido mínimo | R$ 0,00; frete grátis a partir de: não configurado |
| Benefício ativo (benefit_mode) | **loyalty** (programa de pontos) |
| Flags do site | hide_order_status_from_client=true (cliente não vê status do pedido no site); hide_company_address=true; hide_shipping_calculation_at_beginning_catalog=true; verify_client_phone=false; show_categories_first=false; send_order_by_whatsapp=false; work_with_delivery/pick_up_store=true |
| Agendamento (desligado) | 3 h de antecedência, até 15 dias, intervalos de 30 min, bloqueia agendar no mesmo dia |
| Pixels | Facebook Pixel 3413082178825864, GA4 G-60KJ8VD7WW / G-5NL81G4SRP, GTM-T7TCXK88 |

Observação: \`temporary_state: "closed"\` com \`temporary_state_end_at\` 2026-11-03 (data já passada) — parece estado antigo, não afeta hoje.

### 1.1 Formas de pagamento

Configuradas na loja (merchant.payment_methods):

| kind | Ativo | Aparece no site | Obs. |
|---|---|---|---|
| money (Dinheiro) | sim | sim | pede troco (change_for) |
| pix (Pix chave/estático) | sim | sim | chave celular da loja |
| pix_auto (Pix automático/online) | sim | sim | pagamento online, aparece como payment_type "online" |
| credit_card (maquininha na entrega) | sim | sim | taxa percentual 0 |
| debit_card (maquininha na entrega) | sim | sim | |
| food_voucher (Vale alimentação) | sim | sim | Pluxee |
| meal_voucher (Vale refeição) | sim | sim | Pluxee |
| debt_book (Fiado) | sim | **não** | usado só no PDV/portal |
| ifood / ifood_voucher | sim | não | pagamentos vindos do iFood |
| food99 / food99_voucher | sim | não | pagamentos vindos da 99Food |
| picpay, digital_wallet, online_credit_card | não | — | desativados |

\`list_payment_methods\` devolve só os 6 do site: 83203 Dinheiro, 83300 Pix, 83298 Crédito, 83299 Débito, 83302 Vale alimentação, 83301 Vale refeição. O perfil público ainda lista 202115 "Pix automático".

Uso real por canal (5.754 pedidos de 01/01 a 04/12/2026, arquivos locais \`/workspace/cwapi/o\`):
- catalog (site): pix_auto 531, crédito 288, dinheiro 208, débito 203, pix 85, vale refeição 31, vale alimentação 27, fiado 4
- portal (PDV): fiado 95, dinheiro 82, pix 68, débito 32, crédito 29, pix_auto 3, vales 3
- whatsapp_extension: pix 65, dinheiro 51, débito 26, crédito 21, fiado 17
- ifood: ifood (online)
- food99: food99 (online) + food99_voucher (online) — normalmente **2 linhas de pagamento** no mesmo pedido (parte paga + parte cupom/voucher da 99)

### 1.2 Entrega (áreas)

- \`list_delivery_neighborhoods\`: **0 bairros** → a loja usa **áreas desenhadas no mapa (polígonos)**, não bairros.
- \`list_delivery_areas\`: 15 polígonos. Campos de cada área: id, name, active, delivers (se entrega ou é zona de bloqueio), delivery_fee (taxa cobrada do cliente), driver_fee (valor pago ao entregador), estimated_delivery_time (minutos somados), shape ("polygon"), position (ordem de avaliação), points[{latitude, longitude}], dynamic_price, unavailable_period, observation.
- Regra informada pela API: áreas "sem entrega" são avaliadas primeiro; depois pela menor \`position\`.

| position | id | nome | ativa | entrega? | taxa cliente | taxa entregador | tempo extra | pontos |
|---|---|---|---|---|---|---|---|---|
| 0 | 145386 | Região de entrega | sim | **não (bloqueio)** | 0 | — | 5 | 8 |
| 1 | 133312 | Região de entrega | sim | **não (bloqueio)** | 6 | — | 20 | 35 |
| 2 | 95349 | Area 4 | sim | **não (bloqueio)** | 2 | 3 | 5 | 43 |
| 3 | 128315 | Região de entrega | não | sim | 4 | 4 | 5 | 4 |
| 4 | 118744 | Santo Amaro | não | sim | 4 | 4 | 5 | 12 (tem unavailable_period 21:00–23:00 todos os dias) |
| 5 | 114644 | Paraíso do Horto | sim | sim | 1 | 1 | 5 | 22 |
| 6 | 77123 | Petrópolis | sim | sim | 2 | 2 | 5 | 88 |
| 7 | 104184 | Chã de Bebedouro | sim | sim | 2 | 2 | 5 | 16 |
| 8 | 95330 | Santa Lúcia | sim | sim | 5 | 3 | 60 | 33 |
| 9 | 118702 | Cleto | sim | sim | 5 | 4 | 5 | 13 |
| 10 | 118713 | Tabuleiro dos Martins | sim | sim | 3 | 3 | 5 | 15 |
| 11 | 118717 | Colina | sim | sim | 5 | 4 | 5 | 5 |
| 12 | 95338 | Santa Amélia | sim | sim | 2 | 2 | 5 | 13 |
| 13 | 118736 | Santa Amélia 2 | sim | sim | 5 | 5 | 5 | 51 |
| 14 | 118741 | Santa Amélia 3 | sim | sim | 3 | 3 | 5 | 28 |

Dados reais dos pedidos do site/portal/WhatsApp (2026): taxas cobradas R$1 (maioria), R$2, R$3, R$4, R$5. Tempo estimado do pedido quase sempre **55 min** (= preparo 50 + 5 da área); aparecem também 75, 110, 125 (Santa Lúcia etc.).
Os polígonos completos (coordenadas) estão em \`raw/areas.json\`.

### 1.3 Cupons e fidelidade

Cupons (list_coupons, 10):

| id | código | nome | tipo | valor | só cliente novo | mínimo | validade |
|---|---|---|---|---|---|---|---|
| 68308 | (automático, sem código) | Entrega Grátis | free_shipping | — | sim | — | — |
| 143938 | (automático) | Primeiro Pedido | percent_discount | 10% | sim | — | — |
| 162354 | (automático) | Desconto 10,00 | flat_discount | R$10 | sim | R$45 | — |
| 111433 | VOLTE15 | VOLTE15 | percent_discount | 25% (!) | não | — | — |
| 115956 | VOLTEI | 12OFF | flat_discount | R$12 | não | — | — |
| 115957 | VOLTEI20 | 20% de desconto | percent_discount | 20% | não | — | — |
| 116876 | ENTREGA5 | Atraso na Entrega | flat_discount | R$5 | não | — | — |
| 160970 | 3COMPRA | 3º Compra | percent_discount | 10% | não | — | 06/04/2026–31/12/2026 |
| 160972 | INCENTIVOD1 | D+1 | percent_discount | 10% | não | — | 06/04/2026–31/12/2026 |
| 222703 | XAO5F | E2E aleatorio CW | flat_discount | R$20 | não | — | inativo (teste) |

O perfil público mostra os 3 cupons automáticos com mais detalhes: \`apply_automatically\` (Entrega Grátis e Primeiro Pedido = true; Desconto 10,00 = false), \`apply_discount_to_promotional_items\` (Primeiro Pedido = true), \`only_for_new_clients\`.

Programa de pontos (loyalty) — endpoint público \`/api/menu/company/loyalty_program_rewards\`:
- Regra: 1 ponto por R$ 1 gasto; bônus de cadastro desligado.
- Recompensas: Desconto R$5 = 130 pontos; Desconto R$10 = 260 pontos; Entrega grátis (points_per_currency_unit 30); bebidas (Coca 2l, Guaraná 1l, Kuat 2l, Coca 1l) 25; Pizza Pequena sabor único 13. (Para recompensas do tipo "item", o campo points_per_currency_unit parece guardar o custo em pontos — confirmar no portal.)
- Nos pedidos, resgates aparecem em \`discounts[]\` com \`category: "loyalty"\` e \`total_points\`.

---

## 2. Catálogo (get_catalog / list_categories / list_items / list_option_groups)

Hierarquia: **Categoria → Item (produto) → Grupo de complementos → Opção**. Grupos e opções são **reutilizáveis** (o mesmo grupo aparece em vários itens; a mesma opção aparece em vários grupos, às vezes com preço diferente por grupo — ver abaixo).

### 2.1 Categorias (4, todas ativas)

| ordem (index) | id | nome | itens |
|---|---|---|---|
| 0 | 241374 | 🏆 Pizzas Campeãs Monavi | 6 |
| 1 | 186308 | Grandes Promoções | 5 |
| 2 | 186310 | Bom & Barato | 1 |
| 3 | 186311 | Bebidas | 5 |

Campos da categoria: id, name, description, index, status (ACTIVE/INACTIVE), image, allowed_times (horários em que aparece), items[].

### 2.2 Itens (17 no total)

Campos do item: id, name, description, image{image_url, thumbnail_url}, extra_images[], highlighted (destaque), badge, external_code (**código PDV**), price (preço base), cost_price, auto_calculate_cost_price, stock, active_stock_control, index, available_for [delivery, service_desk, table, internal_table, view_only], hide_observation_field, adults_only, promotional_price_active, promotional_price, promotional_price_schedules (dias da semana), status (**ACTIVE** | **INACTIVE** = oculto | **MISSING** = em falta), unit_type (UN), kind (regular_item; existe também combo com combo_steps), allowed_times[], option_groups[], combo_steps[].

Padrão de preço dos "monte sua pizza": o item tem **preço base baixo (R$1 a R$15, geralmente R$3)** e o preço real vem das opções escolhidas.

**🏆 Pizzas Campeãs Monavi**
| id | item | status | preço base | promo | grupos |
|---|---|---|---|---|---|
| 3600813 | Monte sua Pizza (8 Fatias) - 2 Sabores | ACTIVE | 3 | — | 445918 (destaque highlighted=true) |
| 5722586 | Pizza Grande (8 fatias): 1/2 Calabresa + 1/2 Frango c/ Requeijão | ACTIVE | 85,60 | **47** (todos os dias) | — |
| 5723216 | Xodó da Casa: 1/2 Calabresa + 1/2 Mista | ACTIVE | 47 | — | — |
| 5723376 | Dupla Arretada: 1/2 Calabresa + 1/2 Muçarela | ACTIVE | 47 | — | — |
| 2778251 | Combo Pizza (G): 1/2 Frango c/ Requeijão & 1/2 Calabresa + Refri 1l | ACTIVE | 45 | 41 | 422833, 787607 |
| 1697774 | Pizza Pequena (4 fatias): Frango c/ Requeijão & Calabresa | ACTIVE | 30 | 29 | — |

**Grandes Promoções**
| id | item | status | preço base | promo | grupos |
|---|---|---|---|---|---|
| 1556753 | Monte seu Combo: Pizza G + Refri 1l | ACTIVE | 8 | **3** (todos os dias) | 422836, 422833 (highlighted) |
| 1556756 | Dupla dos Sonhos: Salgada G + Doce P! | **MISSING** | 11 | 5 | 422844, 1608102 (highlighted) |
| 5723930 | Pizza Grande (8 Fatias) + 1x Doce Pequena (4 Fatias) + Refri 2l | ACTIVE | 1 | — | 422844, 1608102, 422851 |
| 1556757 | Duas Pizza Grande (8 Fatias) - Super Desconto! | ACTIVE | 15 | 5 | 467449 |
| 1556758 | Duas Pizzas Grande (8 fatias) + Refri 2l | ACTIVE | 15 | 5 | 467449, 422851 |

**Bom & Barato**
| 1556768 | Pizza Pequena (4 Fatias) - Sabor Único | ACTIVE | 3 | — | 425433 |

**Bebidas** (sem grupos)
| 1556773 | Guaraná Antarctica 1l | 12 |
| 1570855 | Coca-Cola Original 1L | 14 |
| 1733368 | Coca-Cola sem Açúcar 1l | 14 |
| 1556774 | Kuat 2l | 16 |
| 1556771 | Coca Cola Original 2l | 16 |

### 2.3 Grupos de complementos (13 no total; 4 não aparecem no cardápio atual)

Campos: id, name, status, **choice_type** (SUMMABLE = pode repetir/somar quantidades; SINGLE = escolha única), **price_calculation_type** (SUM = soma os preços; MEAN = média), **minimum_quantity**, **maximum_quantity**, index, options[].

| id | grupo | status | choice | cálculo | min | max | opções |
|---|---|---|---|---|---|---|---|
| 445918 | Escolha 2 Sabores! (1 Pizza = 2 Sabores) - Pizza (G) | ACTIVE | SUMMABLE | SUM | 2 | 2 | 30 metades |
| 422836 | Escolha 2 Sabores! (1 Pizza = 2 Sabores) | ACTIVE | SUMMABLE | SUM | 2 | 2 | 30 metades |
| 1608102 | Escolha 2 Sabores! (...) - Combo Doce | ACTIVE | SUMMABLE | SUM | 2 | 2 | 25 metades salgadas |
| 467449 | Escolha 4 Sabores! (1 Pizza = 2 Sabores) - 2x Pizza (G) | ACTIVE | SUMMABLE | SUM | 4 | 4 | 30 metades |
| 425433 | Escolha um Sabor - Pizza Pequena | ACTIVE | SUMMABLE | **MEAN** | 1 | 1 | 30 sabores inteiros |
| 422844 | Escolha o sabor Doce | ACTIVE | SINGLE | SUM | 1 | 1 | 5 doces |
| 422833 | Refrigerante - Combo G | ACTIVE | SINGLE | SUM | 1 | 1 | 5 |
| 422851 | Refrigerante Supremo | ACTIVE | SINGLE | SUM | 1 | 1 | 2 (Coca 2l, Kuat 2l, R$14) |
| 787607 | Turbine sua Pizza! Até 2 Opções. | ACTIVE | SUMMABLE | SUM | 0 | 2 | 3 adicionais |
| 433695 | Deseja Adicionar Mais Molho? | ACTIVE (não ligado a item ativo) | SUMMABLE | SUM | 0 | 5 | 1 (Pacote com Molho Extra R$2) |
| 425086 | Refrigerante - Combo P | ACTIVE (não ligado) | SINGLE | SUM | 0 | 1 | 4 |
| 467452 | Escolha até 2 Bordas! (1 Borda = 1 Pizza) (Opcional) | **INACTIVE** | SUMMABLE | SUM | 0 | 2 | 4 bordas |
| 422857 | Escolha uma Borda! (Opcional) | **INACTIVE** | SINGLE | SUM | 0 | 1 | 4 bordas |

**Regra de preço da pizza meio a meio (como está montado hoje):**
- Não usa "maior valor" nem "média" para a grande. Cada sabor é cadastrado como **"1/2 - Sabor"** valendo **metade do preço da pizza inteira**, e o grupo exige **exatamente 2 escolhas** (min=2, max=2) com cálculo **SUM**. Resultado: preço = preço base do item + ½ sabor A + ½ sabor B. Ex. real (pedido do site 320574921): base 3 + ½ Calabresa c/ Barbecue 22 + ½ 2 Queijos 27 = **R$52**.
- Para 1 sabor só, o cliente escolhe a mesma metade duas vezes (SUMMABLE permite repetir).
- Combo de 2 pizzas grandes: grupo 467449 pede **4 metades** (min=4, max=4), SUM.
- Pizza pequena sabor único: grupo 425433 com cálculo **MEAN**, min=1, max=1 → preço = base + preço do sabor. Ex.: base 3 + Calabresa 27 = R$30.
- Promoção: se \`promotional_price_active\`, o preço base cobrado é o \`promotional_price\` (nos dias de \`promotional_price_schedules\`). Ex.: combo 1556753 base promo 3 + ½ 19 + ½ 19 + Guaraná 12 = **R$53**.

Preços das metades (grupo 445918, pizza G avulsa): Mista 22, Milho 22, Portuguesa 22, Calabresa 22, Calabresa c/ Barbecue 22, Doce de Leite c/ Paçoca 22, Muçarela 23, Frango 23, Frango Acebolado 23, Margherita 23, Catupirela Clássica 23, Baiana 23, Frango c/ Requeijão Clássico 23, Frango c/ Milho 24, Frango c/ Cheddar 27, 2 Queijos 27, Calabresa c/ Cheddar Premium 27, Frango c/ Requeijão Premium 28, Frango c/ Cream Cheese 28, Catupirela Premium 28, Carne de Sol 29, Costela Defumada c/ Barbecue 29, Lombo c/ Requeijão Premium 30, Frango c/ Bacon e Cream Cheese 30, Carne de Sol c/ Cream Cheese 36; em falta (MISSING): Dois Amores 24, Brigadeiro 22, Atum 29, Ninho c/ Chocolate Avelã 24, Ouro Branco 28.
No combo 422836 as mesmas metades custam menos (ex.: Calabresa 19, Carne de Sol 27) → **o preço da opção pode variar conforme o grupo** (a opção é reutilizada, o preço é por vínculo grupo-opção).

Adicionais (787607 "Turbine sua Pizza"): Requeijão Premium (Meia Pizza) R$5, + Queijo Muçarela 90g R$6, + Queijo Muçarela 180g R$9.
Bordas (grupos inativos): Borda de Requeijão Clássico R$5, Requeijão Premium R$15, Cream Cheese R$15, Cheddar R$15.
Refrigerante Combo G (422833): Guaraná Antarctica 1l 12, Coca-Cola 1l 14, Coca-Cola sem Açúcar 1l 14, Coca-Cola Original 2l 16, Kuat Guaraná 2l 16.
Sabor doce (422844): Brigadeiro 27, Doce de Leite c/ Paçoca 27, Ouro Branco 32, Dois Amores 30, Ninho c/ Chocolate Avelã 30.

Campos da opção: id, name, description, external_code (**código PDV**), status (ACTIVE/INACTIVE/MISSING), image, cost_price, stock, active_stock_control, index, max_quantity, badge (best_seller, recommended, new_item), price.

### 2.4 Códigos PDV (external_code)

- **Todos os itens e opções estão com \`external_code\` vazio ("")** no catálogo, e nos pedidos o \`external_code\` vem **null** (conferido em 5.754 pedidos de 2026 e nos 8 pedidos recentes).
- Mesmo assim os pedidos do iFood e da 99Food chegam **já casados** com o \`item_id\`/\`option_id\` do CardápioWeb (ex.: item 1556753 "Monte seu Combo"). Ou seja, o vínculo com iFood/99 é feito dentro da integração do CardápioWeb (portal: Configurações > Integração iFood > "Ver código dos produtos"), e não depende de external_code preenchido.
- Pedidos de marketplace às vezes trazem \`item_id: null\` com o nome do produto do marketplace (visto no histórico: "Dupla Arretada…", "1x Pizza Grande + Coca 1l") → produto do iFood/99 sem vínculo.
- **Para o GestãoCerta:** guardar uma tabela de mapeamento (canal, código/nome no marketplace) → item/opção internos, e tratar item não mapeado sem quebrar o pedido.

### 2.5 Combos, destaques e promoções
- Nenhum item usa \`kind\` de combo com \`combo_steps\` hoje; os "combos" são itens comuns com vários grupos (sabores + refrigerante + doce).
- Destaques: \`highlighted: true\` em 3600813, 1556753, 1556756.
- Badges nas opções: best_seller ("MAIS PEDIDO"), recommended, new_item ("Novidade").
- Selos no site: "EM FALTA"/"Esgotado" para status MISSING.

---

## 3. Pedidos (estrutura real)

### 3.1 Listagens
- \`list_orders\`: pedidos atualizados nas últimas 8 h (até 24 h). Devolve só: id, status, order_type, order_timing, sales_channel, created_at, updated_at.
- \`list_order_history\`: só fechados/cancelados, por período (até 6 meses), paginado (100 por página). Mesmos campos resumidos. 01–12/12/2026: 675 pedidos.
- Canais em 01–03/12 (100 primeiros do histórico): ifood 42, food99 26, catalog 23, portal 6, whatsapp_extension 3. Tipos: delivery 93, takeout 7.

### 3.2 Campos do pedido completo (get_order) — iguais em todos os canais
\`\`\`
id                      id interno CardápioWeb (ex. 320574921)
display_id              número sequencial do dia mostrado no gestor (ex. 61)
public_id               código público curto (ex. "wd45zos7d")
external_display_id     número do pedido no marketplace (iFood "2746", 99Food "700025"); null nos canais próprios
external_order_id       id do pedido no marketplace (uuid iFood / número 99); null nos próprios
external_merchant_id    id da loja no marketplace
external_merchant_name  nome da loja no marketplace
merchant_id             14642
status                  waiting_confirmation → confirmed → (ready) → released → delivered → closed | canceled
                        (outros possíveis: scheduled_confirmed, waiting_to_catch, pending_payment,
                         pending_online_payment, canceling, waiting_cancellation_approval, waiting_waiter_confirmation)
order_type              delivery | takeout (| onsite/mesa)
order_timing            immediate | scheduled
sales_channel           catalog (site) | portal (PDV) | whatsapp_extension | ifood | food99
customer_origin         null nos exemplos
delivered_by            "foody_delivery" (delivery) | null (retirada); no histórico também "merchant" e "ifood"
table_number            null
estimated_time          minutos (55 típico; iFood 79; 99 null)
cancellation_reason     null nos exemplos
fiscal_document         null
observation             observação do cliente
internal_observation    observação interna (nos marketplaces traz nº do pedido, telefone mascarado/0800, código de coleta/localizador)
delivery_fee            taxa de entrega cobrada
driver_id               entregador (null nos exemplos; Foody cuida)
driver_fee              valor do entregador
service_fee             taxa de serviço
additional_fee          taxa adicional (iFood 1,22 / 99 2,16 nos exemplos)
total                   total do pedido
created_at / updated_at ISO com -03:00
schedule                null (agendamento desligado)
user                    usuário que lançou (null)
customer                {id, name, phone, ddi}  (pode ser null em retirada no PDV; iFood vem com phone null)
delivery_address        {street, number, address_block, address_lot, neighborhood, complement, reference,
                         postal_code, city, state, latitude, longitude}  (null em retirada)
items[]                 ver abaixo
discounts[]             ver abaixo
payments[]              ver abaixo
\`\`\`

Item do pedido:
\`\`\`
item_id, order_item_id, external_code, name, quantity, unit_price, total_price,
kind ("regular_item"), status ("ok" | "canceled" = item removido/cancelado, continua listado),
observation, user (quem adicionou, no PDV), options[], items[] (subitens de combo, vazio hoje)
\`\`\`
Opção do item:
\`\`\`
option_id, external_code, name, quantity, unit_price, option_group_id, option_group_name,
option_group_total_selected_options
\`\`\`
Desconto:
\`\`\`
kind (discount | free_delivery | item), category (coupon | loyalty | other),
sponsorship (merchant | ifood | ...), total, total_points, coupon_id, coupon_name, coupon_code, item_id, item_name
\`\`\`
Pagamento:
\`\`\`
total, payment_type (online | offline), change_for (troco para), status (paid | ...),
payment_method (pix_auto, pix, money, credit_card, debit_card, food_voucher, meal_voucher, debt_book, ifood, food99, food99_voucher),
card_number, card_brand, observation, payment_fee
\`\`\`

Conta do total (canais próprios): soma dos \`total_price\` dos itens com status "ok" + delivery_fee (0 se houver desconto free_delivery) + service_fee + additional_fee − descontos. Itens com status "canceled" não entram.

### 3.3 Exemplos reais (11/12/2026, dados pessoais omitidos)

**Site próprio (catalog) — pedido 320574921, delivery**
- display_id 61, status closed, estimated_time 55, delivered_by foody_delivery
- Item "Monte seu Combo: Pizza G + Refri 1l": unit_price 3 (promo), opções ½ Calabresa 19, ½ Frango c/ Requeijão 19, Guaraná 1l 12 → total_price 53
- Item "Monte sua Pizza (8 Fatias) - 2 Sabores": unit_price 3, ½ Calabresa c/ Barbecue 22, ½ 2 Queijos 27 → total_price 52
- delivery_fee 3, driver_fee 3, descontos [], total **108**
- pagamento: pix_auto, online, paid, 108

**iFood — pedido 320575821, delivery**
- display_id 63, external_display_id "2746", external_order_id uuid, estimated_time 79
- internal_observation: "Pedido iFood Nº 2746 / Telefone do cliente: 0800… ID … / Código de coleta parceira: …"
- Item "Monte seu Combo: Pizza G + Refri 1l": **unit_price 57** (preço do iFood, diferente do site), opções ½ Calabresa 0, ½ Carne de Sol 9, Guaraná 0 → total_price 66
- delivery_fee 1,99, driver_fee 5, additional_fee 1,22
- descontos: merchant 15, ifood 2,10, merchant 1,99 (todos category "other")
- total **50,12**; pagamento ifood, online, paid, card_brand "NUBANK"
- customer.phone = null (iFood mascara)

**99Food — pedido 320570503, delivery**
- display_id 58, external_display_id "700025", external_order_id numérico, estimated_time null
- internal_observation: "Pedido 99Food Nº 700025 / ID … / Localizador do pedido … / Telefone …"
- Item "Monte seu Combo…": **unit_price 103,90** (preço cheio da 99), opções ½ Calabresa 1, ½ Frango c/ Requeijão 3, Guaraná 0 → total_price 107,90
- desconto merchant **53,95** (desconto/promoção da 99 lançado como desconto da loja)
- delivery_fee 2, driver_fee 1, additional_fee 2,16, total **58,11**
- pagamentos: food99_voucher 20 + food99 38,11 (ambos online)

**PDV / portal — pedido 320572939, retirada (takeout)**
- display_id 59, customer null, delivery_address null, delivery_fee 0
- "Monte sua Pizza (8 Fatias) - 2 Sabores": 3 + ½ Calabresa 22 + ½ Portuguesa 22 = 47; item.user = atendente
- pagamento credit_card offline; total 47

**PDV / portal — pedido 320384507, delivery**: "Monte sua Pizza" 3+22+23 = 48 + taxa 1 = 49; dinheiro, troco para 50.

**WhatsApp extension — pedido 320149825, delivery**: combo 3 + 19 + 25 + 12 = 59 + taxa 2 = 61; dinheiro.

**Site — retirada 320454242**: combo 53, débito.

**99Food cancelado 314927453**: status canceled; item com status "canceled"; cancellation_reason null.

### 3.4 Diferenças importantes entre canais
- **Preços**: no site/PDV/WhatsApp os preços são os do catálogo CardápioWeb. No iFood e na 99Food os preços vêm do marketplace (mais altos) e a diferença aparece como **desconto** em \`discounts[]\`. Para relatórios financeiros, o valor que importa é \`total\` + composição de descontos por \`sponsorship\`.
- **Nomes**: o marketplace pode mandar nome diferente para o mesmo item_id (ex.: "Monte Seu Combo: Pizza + Refri de 1l", "1x Pizza Grande (8 Fatias) + Refrigerante 1l").
- **Taxas**: additional_fee aparece nos marketplaces.

---

## 4. Site público pizzariamonavi.com.br

- **Plataforma**: é a vitrine (storefront) do próprio CardápioWeb com domínio próprio. HTML inicial de 4,7 KB, app React montado em \`<div id="root">\`, JS \`/assets/index-Df2uYWqN.js\` (~1,4 MB), CSS \`/assets/index-CzLtnIGJ.css\`, fonte Rubik, \`manifest.json\` com nome "Cardápio Web". Hospedado em Google Frontend.
- Variáveis injetadas no HTML: \`window.companyId = 14642\`, \`window.companyUuid\`, \`window.companySlug = "pizzaria_monavi"\`.
- **API pública usada pelo site**: base \`https://integracao.cardapioweb.com\`, header \`Company-ID: 14642\`.
  - \`GET /api/menu/company/profile\` → dados da loja, horários, pagamentos, flags, cupons automáticos, fidelidade (funcionou, 200).
  - \`GET /api/menu/company/categories?only_available_for=delivery&origin=catalogo\` → cardápio (respondeu 404 "Recurso não encontrado" via curl; provavelmente exige algum cabeçalho/condição do navegador. O catálogo completo foi obtido pela API de parceiros).
  - \`GET /api/menu/company/loyalty_program_rewards\` → recompensas (200).
  - \`POST /api/menu/company/orders/calculate_tax\` → cálculo de taxa de entrega (não chamado).
  - \`POST /api/menu/company/coupons/verify\` → validar cupom (não chamado).
  - Login do cliente: \`/api/menu/authentication/client_session/login\`, verificação por SMS, \`/api/menu/company/clients\`, \`/:companyName/minha-conta\`.
  - Mesa/comanda: \`/api/menu/company/table_sessions\`, \`/api/menu/company/order_session/...\` (não usado pela Monavi).
  - Cashback: \`/api/v2/company/cashback/menu/settings\` (respondeu 500; loja usa loyalty, não cashback).
  - CEP: viacep / opencep; mapas: Google Maps / OpenStreetMap+Carto.
- Rotas do app: \`/\`, \`/:companyName/conta\`, \`/:companyName/minha-conta\`, \`/e/:deliveryManId\` (área do entregador dentro do app do cardápio), \`/erro-404\`. Carrinho, checkout e acompanhamento são telas dentro da mesma página (modais/etapas), sem URL própria.

### 4.1 Seções e fluxo do cliente (pelos textos do app + perfil)
1. **Cabeçalho**: logo, banner (foto "lombo com catupiry"), nome, status aberto/fechado ("Aberto até…", "Fechado • Abrimos…", "Estabelecimento fechado"), Instagram/WhatsApp, "Entrar/Cadastrar".
2. **Escolha "Como você quer receber o pedido?"**: Entrega ou Retirada. (Cálculo de frete no início está oculto pela flag.)
3. **Cardápio**: categorias na ordem 🏆 Pizzas Campeãs Monavi → Grandes Promoções → Bom & Barato → Bebidas; busca; destaques; selos "MAIS PEDIDO", "Novidade", "EM FALTA"; "Promoções"; "Peça também" (sugestões).
4. **Produto/pizza**: foto, descrição, preço "A partir de", grupos de complementos com "OBRIGATÓRIO" quando min ≥ 1, contador de escolhas (ex.: 2 sabores), campo "Alguma observação?".
5. **Sacola**: itens, subtotal, cupom ("Tem um cupom?"), pontos/fidelidade ("Troque pontos por recompensas"), taxa de entrega.
6. **Checkout**: nome e telefone (sem verificação por SMS), endereço (busca endereço e número, CEP, "USAR MINHA LOCALIZAÇÃO", ponto de referência, endereços salvos, mapa para conferir), aviso "Não entregamos nesse bairro"/"Ainda não entregamos na sua região", forma de pagamento (Dinheiro com troco, Pix, Pix automático, crédito, débito, vales Pluxee), CPF na nota desligado.
7. **Confirmação**: "Pedido enviado!" / "Já vamos preparar o seu pedido!". Status do pedido para o cliente está oculto (flag hide_order_status_from_client).
8. **Minha conta**: perfil, endereços, histórico, saldo de pontos, prêmios.

Avisos configuráveis: \`observation_before_complete_order\` = null (sem aviso antes de concluir).

---

## 5. O que replicar no GestãoCerta (resumo para a IA executora)

1. **Loja**: modalidades delivery/retirada, horários por dia + datas especiais + pausa temporária, tempo de preparo, pedido mínimo, flags de exibição.
2. **Cardápio**: Categoria (ordem, status, horários) → Item (preço base, preço promocional por dia da semana, status ACTIVE/INACTIVE/MISSING, destaque, badge, canais disponíveis, observação) → Grupo (min/max, obrigatório, SUM/MEAN, SINGLE/SUMMABLE, reutilizável) → Opção (preço por grupo, status, badge, código externo).
3. **Pizza meio a meio**: modelo "metades" com grupo min=2/max=2 e soma (grande); pequena com 1 sabor (MEAN). Bordas existem mas estão desativadas.
4. **Entrega**: áreas em polígono com taxa do cliente, taxa do entregador, tempo extra, zonas de bloqueio, prioridade por posição, período indisponível.
5. **Pagamentos**: dinheiro (troco), Pix estático, Pix automático online, crédito/débito na entrega, vales, fiado (interno), e pagamentos de marketplace.
6. **Cupons e pontos**: cupons automáticos para cliente novo, cupons com código, programa de pontos com recompensas.
7. **Pedido**: modelo único com canal de venda, ids externos do marketplace, display_id diário, status, itens + opções, descontos (com patrocinador), pagamentos (pode ter mais de um), endereço com lat/lng, entregador/taxa, observações interna e do cliente.
8. **Integração**: manter CardápioWeb só recebendo iFood/99Food e repassando ao GestãoCerta (webhook/polling da API aberta), com tabela de mapeamento de produtos.
9. **PDV** (portal): lançamento manual de pedido (retirada/delivery), cliente opcional na retirada, fiado, atendente registrado no item. A especificação visual e de fluxos do PDV, Gestor de Pedidos, KDS, Caixa, Áreas de Entrega, Integrações e Site Público está detalhada na Parte II abaixo.
---

# PARTE II — Mapeamento Visual e de UX das Telas (Portal CardápioWeb + Site Público)

Mapeamento realizado em 12/12/2026 (~10:58, horário de Brasília) diretamente no navegador logado em `portal.cardapioweb.com` e na vitrine `pizzariamonavi.com.br`, **100% em modo somente leitura**. Dados pessoais de clientes foram omitidos.

---

## 6. Gestor de Pedidos (`/latest-orders`)

### 6.1 Estrutura geral e navegação
- **Topo da barra lateral:** nome da loja (`Pizzaria Monavi, Chã da Jaqueira, Maceió`), botão de status da loja (`Abre às 18h00`), cartão de status da integração iFood (`Integração iFood – Loja fechada`).
- **Menu lateral completo:** Gestão de pedidos (com contador), Mesas/Comandas (plano pago), KDS, Caixa, Desempenho, Histórico de pedidos, Minha empresa, Catálogo, CW App Store, Financeiro (cadeado), Estoque (cadeado), Delivery, Cupons e descontos, Fidelidade, Clientes, Avaliações, Food marketing, Gerenciar WhatsApp, Fiado, Administrativo, Configurações; rodapé com Dúvidas, Suporte e Ver meus links.
- **Cabeçalho superior:** título `Últimos pedidos`, atalho de apps, ícone de som (mudo/ativo), sino de notificações com contador, menu do usuário.
- **Alertas flutuantes:** barra inferior `O som não está ativo – ATIVAR SOM` e widget flutuante do iFood no canto inferior direito.

### 6.2 Barra de ferramentas do Gestor
- Campo de busca: `"Pesquise por cliente ou número do pedido"`.
- Botão principal roxo: `+ NOVO PEDIDO` (abre o PDV em modal de tela cheia).
- Botão `GESTÃO DE ENTREGAS` (módulo pago no CardápioWeb; no GestãoCerta já é nativo!).
- Botão `AJUSTAR LAYOUT` (configuração de colunas do Kanban).
- Chips de tempo médio em destaque: preparo (`50 min`) e entrega (`55–110 min`).
- Chips de contagem rápida por status (ex.: `1 Entregue`).

### 6.3 Kanban configurável (`AJUSTAR LAYOUT`)
- O Gestor usa **2 colunas configuráveis** à esquerda + **painel fixo de detalhe do pedido** à direita.
- No painel `AJUSTAR LAYOUT`, há **13 status**, cada um configurável para **Coluna 1**, **Coluna 2** ou **Oculto**:
  - **Coluna 1 (padrão atual):** `Pendente`, `Pagamento pendente`, `Aguardando pagamento`, `Em preparação`, `Pronto`.
  - **Coluna 2 (padrão atual):** `Saiu para entrega`, `Entregue`, `Esperando retirada`, `Cancelando` (e os demais configuráveis).
  - **Ocultos por padrão:** `Agendado`, `Concluído`, `Cancelamento solicitado`, `Cancelado`.
- Cada card na coluna mostra: ícone do canal/modalidade, nome do cliente, `#display_id`, valor total, tempo decorrido e badge colorido de status.

### 6.4 Painel de Detalhe do Pedido (coluna direita fixa)
Ao clicar em um pedido, abre à direita com todas estas seções:
1. **Cabeçalho:** `Pedido Nº <display_id>`, data/hora, ID interno (`#<id>`), e botões rápidos no topo: compartilhar, entregador/moto, imprimir, preparo/talheres.
2. **Faixa de status:** barra colorida com status atual e tempo decorrido.
3. **Chips de classificação:** Modalidade (`Delivery` / `Retirada` / `No local`) e Canal (`Site` / `PDV` / `iFood` / `99Food` / `WhatsApp`).
4. **Bloco Cliente:** nome, telefone com botão direto de WhatsApp, badges (`Novo Cliente`, contagem de pedidos), atalhos para abrir ficha ou editar cliente.
5. **Bloco Endereço e Entrega:** botões de mapa e edição, cartão de integração logística (ex.: `Entrega via Foody Delivery – Status`), endereço completo + referência/complemento, janela de entrega prevista (`Entrega prevista para ...`).
6. **Bloco Itens do pedido:** contador de itens, ícones de expandir/adicionar item, lista de itens com sabores/adicionais/observações e valores unitários.
7. **Resumo financeiro:** `Subtotal`, `Taxa de entrega (+)`, `Descontos (−)` e `Total`.
8. **Fidelidade e Cupom:** pontos ganhos no pedido + nome do cupom aplicado (quando houver).
9. **Pagamento:** forma(s) de pagamento, status (`Pago` / `Pendente`), valor e troco (quando dinheiro).
10. **Histórico de modificações:** linha do tempo `"Status alterado para X em data/hora por Y"` (Sistema, Loja, KDS, Foody/Entregador) + link `"Ver histórico completo de modificações"`.
11. **Rodapé fixo:** botão principal de avançar status (ex.: `CONCLUÍDO`) + seta `^` para mais ações (cancelar/reabrir conforme estado).

---

## 7. PDV — Criar Pedido Manual (`/latest-orders/fazer-pedido`)

### 7.1 Layout e atalhos
- Abre como **modal em tela cheia** sobre o Gestor de Pedidos (rápido para o atendente não perder o contexto da fila).
- **Atalhos de teclado nativos:** `Ctrl + B` (foca na busca de produto) e `Ctrl + P` (abre tela/ação de pagamento).
- **3 colunas:**
  1. **Esquerda (Categorias):** lista clicável (`🏆 Pizzas Campeãs Monavi`, `Grandes Promoções`, `Bom & Barato`, `Bebidas`).
  2. **Centro (Catálogo + Busca):** campo `"Encontre produtos por nome ou código PDV (Ctrl + b)"` + grade de **4 colunas** com cards contendo foto, nome, preço atual e preço anterior riscado (quando promocional) ou `"a partir de"`.
  3. **Direita (Painel `Novo pedido` / Carrinho):**
     - Botões de minimizar (`_`) e fechar (`X`).
     - Busca/cadastro rápido de cliente (`"Pesquisar cliente…"`).
     - Seletor de modalidade: `Retirada` (padrão no PDV), `Consumo no local` ou `Entrega` (que pede endereço e calcula taxa automaticamente pelas áreas).
     - Seção expansível `Observação do pedido`.
     - Lista de itens no `Carrinho` (com seta `^` para expandir resumo de subtotal/taxas/descontos).
     - Botão fixo `PAGAR (Ctrl + p)` com o valor total atualizado em tempo real.

### 7.2 Montador de Pizza no PDV (ex.: "Monte sua Pizza – 8 fatias – 2 sabores")
- Abre modal `Detalhes do produto` com foto, nome e descrição.
- **Grupo obrigatório de sabores:** título (`Escolha 2 Sabores! (1 Pizza = 2 Sabores) – Pizza (G)`), subtítulo (`Escolha 2 opções`), contador dinâmico (`0 / 2`), selo `OBRIGATÓRIO` e busca interna `"Procure por uma opção"`.
- **Lista de opções (~30 sabores):** cada item exibe `"1/2 – Nome"`, descrição, valor adicional (`+ R$ 22,00` a `+ R$ 36,00`), botão `+` e selos visuais (`MAIS PEDIDO`, `NOVIDADE` e `EM FALTA` — opções em falta ficam sem botão `+`).
- **Observação por item:** campo `"Alguma observação?"` com limite de **140 caracteres**.
- **Rodapé fixo do modal:** seletor de quantidade (`− 1 +`) e botão `ADICIONAR R$ <total dinâmico>` (inicia na base R$ 3,00 e soma automaticamente o valor de cada metade e adicional escolhido).

---

## 8. KDS (`/kds`) e Caixa (`/caixa`)

### 8.1 KDS (Cozinha)
- **Barra superior:** botão Home, busca por `Número do pedido`, contadores em tempo real (`pendentes` e `iniciados`), botão `CONFIGURAÇÕES`.
- **Navegação por teclado:** setas navegam entre cards e `Enter` avança o pedido selecionado.
- **Configurações do KDS:**
  - **Modo de operação:** `Modo de preparo` (produção) ou `Modo de despacho` (pós-produção/saída, permite voltar pedido para produção).
  - **Layout:** `Compacto` ou `Alinhado` (cards lado a lado com mesma altura).
  - **Filtros:** tipos de pedido (`Delivery`, `Retirada`, `No local`) e áreas de produção (`Cozinha`).

### 8.2 Caixa (`/caixa`)
- **Barra superior:** busca por descrição, filtros por `Formas de pagamento` e `Tipo de operação`, e botões `FECHAR CAIXA`, `SANGRIA`, `SUPRIMENTO`, `CAIXAS ANTERIORES`.
- **Tabela de lançamentos:** `Data/Hora`, `Descrição` (nº do pedido, modalidade e canal), `Valor`, `Forma de pagamento`, `Tipo` (`Venda` / `Abertura` / `Sangria` / `Suprimento`) e `Usuário`.
- **Painel `RESUMO` (com botão de imprimir):**
  - **Resumo do caixa físico:** Saldo inicial, Suprimentos, Sangrias, Vendas em dinheiro, Vendas em dinheiro iFood, Recebimentos de fiado em dinheiro e Valor em caixa.
  - **Resumo das vendas:** separado por forma de pagamento (`Pix automático`, `Vale alimentação`, `Cartão de crédito`, `99Food`, `99Food Voucher`, etc.) + Total.
  - **Vendas iFood (bloco isolado):** pagamentos online por bandeira, valor dos produtos, taxas de entrega, taxas adicionais, descontos separados (`loja` vs `iFood`) e Total.
  - **Vendas Delivery vs Vendas Retirada:** quebra individual por forma de pagamento, produtos, taxas, descontos e total.

---

## 9. Áreas de Entrega (`/entrega-taxas`) e Ponte com iFood / 99Food

### 9.1 Áreas de Entrega (`/entrega-taxas`)
- **Esquerda:** mapa interativo (Leaflet) com o pin da loja e **polígonos desenhados**: verde = área atendida; vermelho = `"Não entregamos aqui"`.
- **Direita (3 abas):**
  - **Regiões:** busca, botão `NOVA REGIÃO`, lista ordenada por prioridade com ícone ativo/inativo, nome, taxa do cliente, tempo estimado, pedido mínimo e menu `⋮`.
  - **Bairros:** opção alternativa (hoje não utilizada pela Monavi).
  - **Geral:** toggle `"Entrega grátis a partir de determinado valor"`, campo `"Tempo de preparo"` (50 min) e ações em massa `"Alterar todas as taxas de entrega"` / `"Alterar todos os tempos de entrega"`.

### 9.2 Papel futuro do CardápioWeb: apenas ponte com iFood e 99Food
- **iFood (`/configuracoes/integracao/ifood`):**
  - Loja conectada com Merchant ID do iFood.
  - Toggles ativos: `Widget do iFood na gestão de pedidos` (chat, notificações, tracking) e `Conclusão automática de pedidos iFood`.
  - Associação de catálogo via `Códigos PDV` (`VER CÓDIGO DOS PRODUTOS`).
- **99Food (`/configuracoes/integracao/food99`):**
  - Loja conectada (cadastrada como `"Pizzaria Tarantela"` na 99Food — confirmado pelo Leonardo que é a própria Pizzaria Monavi).
  - Mesma associação via `Códigos PDV`.
- **Arquitetura recomendada para o GestãoCerta (última etapa):**
  - **Site próprio (`pizzariamonavi.com.br`)**, **PDV manual**, **WhatsApp**, **Gestor de Pedidos**, **KDS**, **Rotas/Entregadores** e **Caixa** passam a rodar **100% nativos no GestãoCerta**.
  - O **CardápioWeb** permanece **exclusivamente como integrador/ponte** recebendo pedidos do **iFood** e da **99Food** e encaminhando ao GestãoCerta via webhook/API (`/api/partner/v1`), usando uma tabela de de-para interna no GestãoCerta para mapear os itens dos marketplaces sem depender de `external_code`.

---

## 10. Site Público do Cliente (`pizzariamonavi.com.br`)

### 10.1 Estrutura visual e UX observada
- **Barra superior** (cor da marca `#01565d`): `Início`, `Promoções`, `Pedidos`, `Entrar/Cadastrar`.
- **Cabeçalho da loja:** banner grande com foto, logo redondo, nome `Pizzaria Monavi`, selo de status ao vivo (`Aberto` ou `Fechado • Abrimos às 18h00`), cidade (`Maceió - AL`), link `Mais informações` e cartão de fidelidade (`Troque pontos por recompensas — 1 ponto a cada R$ 1,00`).
- **Barra de navegação (sticky ao rolar):** dropdown `Lista de categorias` + busca `Busque por um produto`.
- **Seção `Destaques`:** cards com foto, título, descrição curta, `"A partir de"`, preço riscado com selo de desconto (`−9%`, `−7%`, `−45%`) e faixa diagonal `Esgotado` quando indisponível.
- **Montador do cliente (modal):** layout praticamente idêntico ao PDV (foto grande à esquerda; detalhes, busca de sabor, contador `0 / 2`, selo `OBRIGATÓRIO`, selos `MAIS PEDIDO` / `NOVIDADE` / `EM FALTA`, observação de 140 caracteres, quantidade e botão `Adicionar R$ ...` à direita).
- **Sacola fixa (coluna direita no desktop / barra inferior no mobile):**
  - Link `Calcular taxa e tempo de entrega` (por endereço/CEP no polígono).
  - Lista de itens adicionados.
  - Chamada de cupom (`"Que tal usar um cupom? 3 disponíveis"`).
  - Botão de avançar para checkout (desabilitado automaticamente com `"Estabelecimento fechado"` fora do horário 18h–23h59).

---

## 11. Limites observados neste levantamento (para a outra IA considerar)
- Como a investigação foi feita fora do horário de funcionamento (manhã, loja fechada), o botão de finalizar sacola no site público estava bloqueado (`Estabelecimento fechado`), então a tela final de checkout do cliente foi reconstruída a partir dos campos reais de pedidos `sales_channel = "catalog"` da API e das flags públicas da loja.
- No PDV, os subcampos de agendamento/cupom/taxa extra dentro do carrinho com itens e a tela de impressão automática (`/configuracoes/impressao`) não foram abertos para evitar qualquer risco de criar rascunho ou disparar ação.
- Todo o restante (API completa, 8 pedidos reais de todos os 5 canais, 15 áreas de entrega, catálogo completo, regras de preço, Gestor de Pedidos, PDV, Montador de Pizza, KDS, Caixa, Integrações e Vitrine Pública) está 100% verificado em produção.
