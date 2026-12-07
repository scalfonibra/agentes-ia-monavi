# Mapa de Endpoints

> **Status:**
> - 🟢 Documentado e testado com sucesso
> - 🟡 Documentado, ainda não testado
> - 🔵 Inferido (precisa validar com doc ou teste)
> - ⚪ Sabido que existe (mostrado na barra lateral da doc), sem detalhes técnicos ainda
> - 🔒 Existe mas exige credencial que ainda não temos

## API Loja

> Rate limit do "consultar loja": 5 req/min

| Método | Endpoint | Função | Status |
|---|---|---|---|
| GET | `/api/partner/v1/merchant` | Dados completos da loja (endereço, horários, formas de pagamento). **O campo `address` contém `latitude` e `longitude` da loja** — usado como âncora de geocoding pelo `endereco_para_coordenada.py`. | 🟢 testado em sandbox + produção |
| ? | (Avaliações) | Listar avaliações | ⚪ |
| ? | (Cupons) | Listar/gerenciar cupons | ⚪ |

## API Catálogo

> **Padrão de autenticação descoberto:**
> - **Leitura agregada** (GET no catálogo inteiro) → funciona só com `X-API-KEY`
> - **Leitura individual** (GET item/categoria/opção específica) → exige `X-PARTNER-KEY`
> - **Escrita** (POST/PUT/PATCH/DELETE) → exige `X-PARTNER-KEY` em todos os recursos
>
> Todos os endpoints de escrita ficam sob o prefixo `/api/partner/v1/catalog/...` (não `/items`, `/categories` ou `/products` direto).

### Leitura agregada (Fase 1 — já operacional)

| Método | Endpoint | Função | Status |
|---|---|---|---|
| GET | `/api/partner/v1/catalog` | Catálogo completo (categorias, itens, preços, opcionais) — limite 5/min | 🟢 testado em sandbox + produção (só X-API-KEY) |

### Itens (Fase 4 — 🟢 validado em produção 2026-05-25)

| Método | Endpoint | Função | Status |
|---|---|---|---|
| GET | `/api/partner/v1/catalog/items` | Listar todos os itens | 🟢 testado em produção |
| GET | `/api/partner/v1/catalog/items/{id}` | Detalhes COMPLETOS de 1 item (mais campos que a listagem) | 🟢 testado em produção |
| POST | `/api/partner/v1/catalog/items` | Criar item novo. Campos obrigatórios: `name`, `category` (id). | 🟢 testado em produção |
| PATCH | `/api/partner/v1/catalog/items/{id}` | Atualizar campos específicos. Aceita: `name`, `description`, `price`, `status`, `category_id` (mover entre categorias) | 🟢 testado em produção (nome+descrição+preço; status=INACTIVE/ACTIVE/MISSING) |
| DELETE | `/api/partner/v1/catalog/items/{id}` | Deletar item definitivamente | 🟢 testado em produção |
| POST | `/api/partner/v1/catalog/items/{id}/image` | Adicionar/trocar imagem do item — **multipart/form-data** com campo `image` (NÃO json com URL). CW sanitiza caracteres especiais do filename ao salvar. | 🟢 testado em produção |
| DELETE | `/api/partner/v1/catalog/items/{id}/image` | Remover imagem do item (volta `image: null`) | 🟢 testado em produção |
| PATCH | `/api/partner/v1/catalog/items/{id}` (com `index`) | Reordenar itens — NÃO existe endpoint `/reorder`. Fazer PATCH individual com `index: N` em cada item. | 🟢 testado em produção |

**Campos do item observados em produção** (resposta de GET/POST):
`id`, `name`, `description`, `image`, `highlighted`, `external_code`, `price`, `cost_price`, `stock`, `active_stock_control`, `index`, `available_for` (array com `delivery`, `service_desk`, `table`, `internal_table`, `view_only`), `extra_images`, `promotional_price`, `promotional_price_active`, `combo_steps`.

### Categorias (Fase 4 — 🟢 validado em produção 2026-05-25)

| Método | Endpoint | Função | Status |
|---|---|---|---|
| GET | `/api/partner/v1/catalog/categories` | Listar todas as categorias | 🟢 testado em produção |
| GET | `/api/partner/v1/catalog/categories/{id}` | Detalhes de 1 categoria | 🟢 testado em produção |
| POST | `/api/partner/v1/catalog/categories` | Criar categoria. Único campo obrigatório: `name`. | 🟢 testado em produção |
| PATCH | `/api/partner/v1/catalog/categories/{id}` | Atualizar nome e/ou status (ACTIVE/INACTIVE) | 🟢 testado em produção |
| DELETE | `/api/partner/v1/catalog/categories/{id}` | Deletar categoria | 🟢 testado em produção |
| PATCH | `/api/partner/v1/catalog/categories/{id}` (com `index`) | Reordenar categorias — NÃO existe endpoint `/reorder`. PATCH individual com `index: N`. | 🟢 testado em produção |

**Campos observados:** `id`, `name`, `description`, `index`, `status` (ACTIVE/INACTIVE), `image`, `allowed_times`, `items`.

### Grupos de Complementos (Fase 4 — 🟢 validado em produção 2026-05-25)

| Método | Endpoint | Função | Status |
|---|---|---|---|
| GET | `/api/partner/v1/catalog/option_groups` | Listar todos os grupos | 🟢 testado em produção |
| GET | `/api/partner/v1/catalog/option_groups/{id}` | Detalhes de 1 grupo (com array `options` aninhado) | 🟢 testado em produção |
| POST | `/api/partner/v1/catalog/option_groups` | Criar grupo vinculado a item. Obrigatórios: `name`, `item_id`, `minimum_quantity`, `maximum_quantity`, `choice_type`, `price_calculation_type`. | 🟢 testado em produção |
| PATCH | `/api/partner/v1/catalog/option_groups/{id}` | Atualizar campos. **⚠️ Se passar `options:[]`, SUBSTITUI a lista inteira** — use `vincular_complemento.py` que faz merge defensivo. | 🟢 testado em produção |
| DELETE | `/api/partner/v1/catalog/option_groups/{id}` | Deletar grupo (junto com vínculos das opções) | 🟢 testado em produção |
| PATCH | `/api/partner/v1/catalog/option_groups/{id}` (com `index`) | Reordenar grupos — NÃO existe endpoint `/reorder`. PATCH individual com `index: N`. | 🟢 testado em produção |

**Campos do grupo:** `id`, `name`, `status`, `choice_type` (`SINGLE` ou `MULTIPLE`), `price_calculation_type` (`SUM` observado), `minimum_quantity`, `maximum_quantity`, `options` (array com `{id, name, price, status, index, max_quantity, badge, etc}`).

**Regra de obrigatoriedade:** se `minimum_quantity >= 1`, o grupo é obrigatório pro cliente final.

### Opções / Complementos (Fase 4 — 🟢 validado em produção 2026-05-25)

| Método | Endpoint | Função | Status |
|---|---|---|---|
| GET | `/api/partner/v1/catalog/options` | Listar todas as opções | 🟢 testado em produção |
| GET | `/api/partner/v1/catalog/options/{id}` | Detalhes de 1 opção | 🟢 testado em produção |
| POST | `/api/partner/v1/catalog/options` | Criar opção isolada. Obrigatório: `name`. **NÃO aceita `price` nem `option_group_id` aqui** — vinculação é feita separadamente. | 🟢 testado em produção |
| PATCH | `/api/partner/v1/catalog/options/{id}` | Atualizar dados gerais da opção (`name`, `description`, `status`). **Preço NÃO se troca aqui** — usar PATCH no grupo. | 🟢 testado em produção (status INACTIVE) |
| DELETE | `/api/partner/v1/catalog/options/{id}` | Deletar opção definitivamente | 🟢 testado em produção |

**Campos da opção (isolada):** `id`, `name`, `description`, `external_code`, `status`, `image`, `cost_price`, `active_stock_control`, `stock`.

**Campos da opção DENTRO de um grupo** (do array `options` em GET do grupo): mesmos campos acima MAIS `index`, `max_quantity`, `badge`, **`price`** (preço da opção naquele grupo específico).

### Quirk crítico: vinculação opção↔grupo + trocar preço

**Descoberta empírica 2026-05-25:** o preço de um complemento é uma propriedade da RELAÇÃO opção↔grupo, não da opção em si. Isso significa que a mesma opção pode estar em vários grupos com preços diferentes.

**Pra vincular uma opção a um grupo (ou trocar seu preço dentro do grupo):**
```
PATCH /api/partner/v1/catalog/option_groups/{grupo_id}
Body: {"options": [{"option_id": X, "price": Y}, ...]}
```

⚠️ **CUIDADO:** esse PATCH SUBSTITUI a lista inteira de opções do grupo. Se passar só 1 opção, todas as outras saem do grupo. A ferramenta `vincular_complemento.py` faz merge defensivo: lê o estado atual, faz merge da mudança, PATCH com lista completa.

### Endpoints testados e **NÃO existentes** (todos 404)

Estes não têm rota dedicada — comportamento equivalente é obtido via PATCH no recurso pai:
- `POST /catalog/items/{id}/pause`, `/unpause`, `/enable`, `/disable` → use `PATCH /items/{id}` com `status: "INACTIVE"`
- `PATCH /catalog/items/{id}/availability`, `/stock`, `/price` → use `PATCH /items/{id}` com o campo desejado
- `PATCH /catalog/categories/{id}/availability` → use `PATCH /categories/{id}` com `status`
- `POST /catalog/option_groups/{id}/options` → **NÃO existe**; vincular é via PATCH no grupo
- `POST /catalog/sync`, `/publish`, `/import` (operações em lote)

## API Pedidos

| Método | Endpoint | Função | Status |
|---|---|---|---|
| GET | `/api/partner/v1/orders/history` | **Histórico completo de pedidos** do período. Exige `start_date` + `end_date` (formato YYYY-MM-DD). Resposta paginada (100 por página). Limite 5/min. | 🟢 testado em sandbox + produção (151 pedidos/30d) |
| GET | `/api/partner/v1/orders/{id}` | Detalhes COMPLETOS de 1 pedido: itens, cliente, endereço, pagamento, taxas, motivo cancelamento, tempo estimado | 🟢 testado em sandbox + produção |
| GET | `/api/partner/v1/orders` | **Polling de pedidos pendentes** (NÃO é histórico). Retorna apenas pedidos abertos/recentes que precisam de ação. Em sandbox retornou 7 pedidos (todo o dataset de teste). Em produção retornou 1 (último pedido em curso). | 🟢 testado em sandbox + produção |
| GET | `/api/partner/v1/merchant/payment_methods` | Listar formas de pagamento ativas do estabelecimento. **Atenção:** retorna 200 no sandbox mesmo com chave de produção, pois NÃO valida a partner-key de verdade — serve como ping seguro da chave, mas não é prova de que o ambiente sandbox está autorizado. IDs reais do Delicato: Pix=185801, Cartão de crédito=186270, Dinheiro=185667, Cartão de débito=186271. | 🟢 testado em produção (Delicato) |
| POST | `/api/partner/v1/orders` | **Criar pedido novo.** Exige `X-PARTNER-KEY` (chave de produção). **FUNCIONA em produção** — ciclo end-to-end testado em 2026-06-01 (HTTP 201, id 225807094, takeout, `waiting_confirmation`, cancelado em ~32s, zero pegada). Em sandbox retorna `401 — código 4011 — Integrador não autorizado` (testado 9 vezes). | 🟢 testado em produção (2026-06-01) |
| POST | `/api/partner/v1/orders/{id}/confirm` | Confirmar/aceitar recebimento do pedido | 🟡 caminho existe (testado com ID fake retornou `4041 — Recurso não encontrado`, prova que o endpoint existe). Não exige `X-PARTNER-KEY`. |
| POST | `/api/partner/v1/orders/{id}/ready` | Marcar como pronto | 🟡 caminho existe (mesma prova). Não exige `X-PARTNER-KEY`. |
| POST | `/api/partner/v1/orders/{id}/delivered` | Marcar como entregue | 🟡 caminho existe (mesma prova). Não exige `X-PARTNER-KEY`. |
| POST | `/api/partner/v1/orders/{id}/cancel` | Cancelar pedido | 🟢 testado em produção (2026-06-01 — cancelou o pedido de teste id 225807094). Não exige `X-PARTNER-KEY`. |
| POST | (Iniciar preparação / agendamento) | Marcar como em preparo | ⚪ existe na barra lateral da doc; caminho exato ainda não validado |
| POST | (Finalizar pedido) | Encerrar pedido | ⚪ existe na barra lateral da doc; caminho exato ainda não validado |

> **Observação importante:** os caminhos `/accept` e `/aceitar` foram testados e **não existem** — retornaram `404 — Not Found` puro (sem código de erro do CW, indicando que o roteador não reconhece o path).

### `POST /api/partner/v1/orders` — payload mínimo e validações (descobertas em 2026-06-01)

**Pedido mínimo de RETIRADA (takeout):** `order_id`, `display_id`, `order_type`, `items[name, quantity, unit_price, total_price]`, `totals[order_amount, delivery_fee=0]`, `payments[total, payment_method_id]`. `customer` e `delivery_address` não são exigidos em takeout.

**Pedido mínimo de ENTREGA (delivery):** o de takeout mais `customer.phone` (11 dígitos, formato válido) + `delivery_address[state, city, neighborhood, street, postal_code (8 dígitos exatos), coordinates{latitude, longitude}]` + `totals.delivery_fee`. Coordenadas são obrigatórias e o ponto difícil para agente de WhatsApp (exige geocoding do endereço).

**Validações server-side confirmadas (retornam 422 se violadas):**
- `order_amount` = `sum(items.total_price)` + `delivery_fee` + `additional_fee` - `discounts`
- `total_price` por item = `(unit_price + sum(options.quantity × options.unit_price)) × quantity`
- `sum(payments.total)` deve ser igual a `order_amount`
- `customer.phone` com formato válido (11 dígitos)
- `postal_code` com exatamente 8 dígitos
- `coordinates` obrigatórias em delivery
- `created_at` não pode ser data futura
- `payment_method_id` deve existir e estar ativo

**`payment_method_id` reais do Delicato Cookies (produção):** Pix = `185801`, Cartão de crédito = `186270`, Dinheiro = `185667`, Cartão de débito = `186271` (nenhum com bandeiras cadastradas).

### `/api/partner/v1/orders/history` — formato

**Request (query params):**
- `start_date` (obrigatório): data inicial, formato `YYYY-MM-DD`
- `end_date` (obrigatório): data final, formato `YYYY-MM-DD`
- `page` (opcional): número da página (paginação de 100 por página)

**Response:**
```
{
  "orders": [ { id, status, order_type, order_timing, sales_channel, created_at, updated_at }, ... ],
  "pagination": { current_page, total_pages, total_orders }
}
```

**Sales channels observados em produção:** `catalog`, `portal`, `whatsapp_extension`, `ifood`.

## API Open Delivery (Cardápio Web)

> Descoberta em 2026-05-25 via investigação técnica empírica. Documentação pública dispersa — a maior parte foi mapeada via testes diretos.

**URL base:** `https://integracao.cardapioweb.com/api/open_delivery`

**Autenticação:** OAuth2 com `grant_type=client_credentials`. Credenciais (`client_id` + `client_secret`) geradas pelo dono da loja no painel em `Configurações → Integrações → API Open Delivery` (não precisa de email pro CW pra ativar). Token retornado tem validade de **24h (86400s)**.

| Método | Endpoint | Função | Status |
|---|---|---|---|
| POST | `/oauth/token` | Pegar bearer token (auth OAuth2 client credentials) | 🟢 testado em produção (Delicato) |
| GET | `/v1/events:polling` | Ler eventos pendentes da loja. Retorna `204` quando não há eventos novos. | 🟢 testado em produção (Delicato) |
| POST | `/v1/events/acknowledgment` | Confirmar processamento de eventos. Espera body com array de eventos. | 🟢 caminho validado (retornou `400 — body must be an array of events` com payload vazio) |

> **Demais paths testados retornam HTML genérico do app (fallback do servidor) — ou seja, NÃO existem como API.** Confirmado: essa API é unidirecional, papel de consumidor de eventos. Não permite criar pedido, alterar catálogo, criar cliente ou qualquer operação de escrita além de acknowledgment.

### Tipos de evento (spec Open Delivery / Abrasel)

8 tipos definidos pelo spec:

| Tipo | Significado | Escopo do projeto |
|---|---|---|
| `CREATED` | Pedido novo entrou no cardápio digital | Fora do escopo (por enquanto) |
| `CONFIRMED` | Restaurante aceitou o pedido | **Escopo Fase 3** |
| `DISPATCHED` | Pedido saiu pra entrega | **Escopo Fase 3** |
| `DELIVERED` | Cliente recebeu o pedido | **Escopo Fase 3** |
| `CONCLUDED` | Pedido finalizado no sistema | Fora do escopo (por enquanto) |
| `CANCELLATION_REQUESTED` | Cliente pediu pra cancelar | Fora do escopo (por enquanto) |
| `CANCELLATION_ACCEPTED` | Restaurante aceitou cancelamento | Fora do escopo (por enquanto) |
| `CANCELLATION_DENIED` | Restaurante negou cancelamento | Fora do escopo (por enquanto) |

### Webhooks

O painel da loja em `Configurações → Integrações → API Open Delivery` permite cadastrar **múltiplos webhooks** (não há slot único). A taximachine já está cadastrada como webhook no Delicato, consumindo eventos de "pedido pronto" pra orquestrar logística — **não conflita** com adicionar nosso próprio webhook em paralelo.

## Descobertas empíricas relevantes (gerais)

- **`/orders` é Polling, não Histórico.** Inicialmente confundi os dois e a ferramenta de análise retornou apenas 1 pedido em produção. O caminho correto é `/orders/history`.
- **Rate limit `/orders/{id}` é folgado** (400/min testado com 6 chamadas em 6 segundos — todas OK).
- **Pedidos podem ter `updated_at` muito posterior** ao tempo real de entrega. Em produção encontramos um pedido com aparente atraso de 1089min (18h), provavelmente um pedido cujo status foi finalizado tardiamente no sistema. Atrasos > 90min devem ser tratados como dado suspeito (já tratado no `analisar_vendas.py`).
- **Autenticação em duas camadas para escrita:** `X-API-KEY` (estabelecimento) passa a primeira camada; `X-PARTNER-KEY` (integradora) é exigida pra criar pedido. Endpoints de mudança de status pedem apenas a primeira.
- **A "Open Delivery" do Cardápio Web é unidirecional pra consumo de eventos**, apesar do nome sugerir interoperabilidade ampla. Pra criar pedido, o caminho é a API nativa com `X-PARTNER-KEY`.

## Observações importantes

- **`X-PARTNER-KEY` recebida em 2026-05-25 é uma chave de PRODUÇÃO.** Funciona em produção para `payment_methods` e `POST /orders` (este último provado em 2026-06-01 com ciclo end-to-end). Em sandbox, `POST /orders` retorna `401 — código 4011` (9 testes, todos falharam). `GET /merchant/payment_methods` retorna 200 no sandbox mas NÃO valida a partner-key — passou só com a chave do estabelecimento, o que gerou falsa confiança antes de 2026-06-01. Para Catálogo, a chave funciona APENAS em produção (sandbox retorna 401).
- **A rota "Open Delivery embutida" foi descartada como inviável** pra criar pedido (ela só consome eventos). Pra criar pedido, é `POST /api/partner/v1/orders` com dupla auth (X-API-KEY + X-PARTNER-KEY).
- **Quirk do PATCH em option_groups:** o campo `options` sobrescreve a lista inteira — sempre fazer merge antes (a ferramenta `vincular_complemento.py` faz isso).
- **Preço de complemento é da relação opção↔grupo**, não da opção. A mesma opção pode aparecer em vários grupos com preços distintos.
