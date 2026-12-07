# API Integradores — Criar Pedido

> **Fonte:** documentação oficial "API Pública Cardápio Web – Documentação para Integradores", recebida do CW e recuperada do e-mail do Dell em 2026-06-01.
> Esta é a **fonte primária** do `POST /api/partner/v1/orders`. Endpoints que exigem dupla autenticação (`X-API-KEY` + `X-PARTNER-KEY`).
> Status dos endpoints validados em campo: ver [Mapa de Endpoints.md](Mapa%20de%20Endpoints.md).

---

## Autenticação (dupla)

Todos os endpoints abaixo exigem **os dois headers**:

| Header | O que é |
|---|---|
| `X-API-KEY` | Token do **estabelecimento** (único por loja; vem do Portal do estabelecimento) |
| `X-PARTNER-KEY` | Token do **integrador** (único por integradora; obtido após cadastro) |

⚠️ **Tokens são por ambiente.** Token de sandbox NÃO funciona em produção e vice-versa.
Se faltar ou for inválido qualquer header → `401 Unauthorized`.

---

## GET /api/partner/v1/merchant/payment_methods

Retorna os métodos de pagamento **ativos** do estabelecimento autenticado. **Pré-requisito do criar pedido** — é daqui que saem `payment_method_id` e `brand_id`.

Sem parâmetros (a resposta é baseada na empresa das chaves).

**Resposta (200):** array de objetos:

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | integer | ID do método de pagamento |
| `name` | string | Nome (ex: "Cartão de Crédito") |
| `kind` | string | `money`, `credit_card`, `debit_card`, `food_voucher`, `meal_voucher`, `pix` |
| `brands` | array | Bandeiras aceitas: `{id, name}` cada. Pode ser vazio. |

```json
[
  { "id": 101, "name": "Dinheiro", "kind": "money", "brands": [] },
  { "id": 102, "name": "Cartão de Crédito", "kind": "credit_card",
    "brands": [ { "id": 1, "name": "Visa" }, { "id": 2, "name": "Mastercard" } ] },
  { "id": 103, "name": "Pix", "kind": "pix", "brands": [] }
]
```

---

## POST /api/partner/v1/orders

Cria um pedido associado à empresa autenticada.

### Campos top-level

**Obrigatórios:**

| Campo | Tipo | Descrição |
|---|---|---|
| `order_id` | string | ID único do pedido na plataforma integradora (**deve ser único**) |
| `display_id` | string | ID visível pro cliente (ex: número sequencial) |
| `order_type` | string | `delivery`, `takeout` ou `onsite` |
| `customer` | object | Dados do cliente (**obrigatório só em `delivery`**; em takeout/onsite pode omitir ou `null`) |
| `totals` | object | Valores totais |
| `items` | array | Itens (mín. 1, máx. 50) |
| `payments` | array | Formas de pagamento (máx. 5) |
| `delivery_address` | object | Endereço (**só em `delivery`**) |

**Opcionais:**

| Campo | Tipo | Descrição |
|---|---|---|
| `created_at` | string (ISO8601) | Data/hora de criação (**não pode ser futura**) |
| `observation` | string | Observações gerais do pedido |

### Objeto `customer`

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `phone` | string | Sim | Só números, **exatamente 11 dígitos** |
| `name` | string | Não | Nome completo |
| `email` | string | Não | E-mail válido se presente |
| `document_number` | string | Não | CPF/CNPJ (11 ou 14 dígitos se presente) |

- Obrigatório só em `delivery`. Cliente é identificado **exclusivamente pelo `phone`**.
- **Cliente novo:** cria com todos os dados. **Cliente existente:** só preenche campos vazios; não sobrescreve o que já existe.

### Objeto `totals`

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `order_amount` | float | Sim | Total do pedido — **validado** contra cálculo (ver abaixo) |
| `delivery_fee` | float | Sim* | Taxa de entrega (*obrigatória em `delivery`; **deve ser 0** nos outros) |
| `additional_fee` | float | Não | Taxas adicionais (mín. 0) |
| `discounts` | float | Não | Descontos (mín. 0) |

### Objeto `delivery_address` (obrigatório em `delivery`)

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `state` | string | Sim | UF |
| `city` | string | Sim | Cidade conforme cadastro do IBGE |
| `neighborhood` | string | Sim | Bairro |
| `street` | string | Sim | Logradouro |
| `number` | string | Não | Número |
| `complement` | string | Não | Apto, bloco, etc. |
| `reference` | string | Não | Ponto de referência |
| `postal_code` | string | Sim | CEP, **exatamente 8 dígitos** |
| `coordinates` | object | Sim | `{ latitude: float, longitude: float }` — ambos obrigatórios |

### Array `items` (mín. 1, máx. 50)

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `name` | string | Sim | Nome do produto |
| `quantity` | integer | Sim | Quantidade (mín. 1) |
| `unit_price` | float | Sim | Preço unitário **sem** complementos (mín. 0) |
| `total_price` | float | Sim | Total do item — **validado** contra cálculo (ver abaixo) |
| `item_id` | string | Não | ID do produto no sistema CW |
| `external_code` | string | Não | Código externo (SKU, código PDV) |
| `observation` | string | Não | Observação do item |
| `options` | array | Não | Opções (máx. 20) |

**Identificação do produto** (ordem): 1º `item_id` → 2º `external_code` → 3º cria sem vínculo (vinculável depois pelo portal). IDs disponíveis via `GET /api/partner/v1/catalog`.

### Array `options` (dentro de cada item, máx. 20)

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `name` | string | Sim | Nome da opção |
| `quantity` | integer | Sim | Quantidade (mín. 1) |
| `unit_price` | float | Sim | Preço unitário (mín. 0) |
| `option_id` | string | Não | ID da opção no sistema CW |
| `external_code` | string | Não | Código externo da opção |

**Identificação da opção** (ordem): 1º `option_id` → 2º `external_code` → 3º cria sem vínculo.

### Array `payments` (máx. 5)

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `total` | float | Sim | Valor pago neste método (**> 0**) |
| `payment_method_id` | integer | Sim | ID do método (do `payment_methods`) |
| `brand_id` | integer | Não | ID da bandeira (do array `brands`) |
| `change_for` | float | Não | Troco (só dinheiro; **deve ser > `total`**) |

- **Soma de todos os `payments.total` deve ser EXATAMENTE igual a `order_amount`.**
- `payment_method_id` e `brand_id` devem estar **ativos** no estabelecimento no momento da criação.

---

## Regras de validação e cálculo (causam 422 se não baterem)

**`totals.order_amount`:**
```
order_amount = sum(items.total_price) + delivery_fee + additional_fee - discounts
```

**`items[].total_price`:**
```
total_price = (unit_price + sum(options.quantity × options.unit_price)) × quantity
```
Exemplo: Pizza R$25, +2× queijo R$5, +1× borda R$3, qty 2 →
`(25 + 2×5 + 1×3) × 2 = 38 × 2 = 76.00`

**Soma de pagamentos:** `sum(payments.total) == order_amount` (exato).

Demais: `customer.phone` 11 dígitos · `postal_code` 8 dígitos · `created_at` não-futura · `order_type` ∈ {delivery, takeout, onsite}.

---

## Resposta 201 (Created)

| Campo | Tipo | Valor |
|---|---|---|
| `id` | integer | ID único do pedido no sistema CW (usado em detalhes e mudança de status) |
| `status` | string | sempre `waiting_confirmation` |
| `order_type` | string | `delivery` / `takeout` / `onsite` |
| `order_timing` | string | sempre `immediate` (API **não** aceita agendado) |
| `sales_channel` | string | sempre `integration` |
| `created_at` / `updated_at` | string | ISO8601 |

```json
{
  "id": 1001,
  "status": "waiting_confirmation",
  "order_type": "delivery",
  "order_timing": "immediate",
  "sales_channel": "integration",
  "created_at": "2025-01-15T14:30:00-03:00",
  "updated_at": "2025-01-15T14:30:00-03:00"
}
```

> Pedido nasce em `waiting_confirmation` → precisa de `POST /orders/{id}/confirm` depois (endpoint nativo, só `X-API-KEY` — ver Mapa de Endpoints).

## Resposta 422 (Unprocessable Entity)

`{ "errors": [ ...strings... ] }` — ex: "Order already exists", "Customer phone must have a valid format", "Totals order_amount (87.0) does not match calculation...", "Payments[0] payment_method not found or inactive", "Delivery address state CW does not exist".

| Código | Significado |
|---|---|
| 201 | Pedido criado |
| 401 | Falha de autenticação |
| 422 | Dados inválidos / falha de processamento |

---

## Exemplo de requisição completa (referência)

```json
{
  "order_id": "PEDIDO_12345",
  "display_id": "001",
  "created_at": "2025-01-15T14:30:00-03:00",
  "observation": "Observação geral sobre o pedido",
  "order_type": "delivery",
  "customer": {
    "phone": "11998989898",
    "name": "João Silva",
    "email": "joao@email.com",
    "document_number": "12345678909"
  },
  "totals": { "order_amount": 106.0, "delivery_fee": 10.0, "additional_fee": 2.0, "discounts": 5.0 },
  "delivery_address": {
    "state": "CE", "city": "Fortaleza", "neighborhood": "Meireles",
    "street": "Av. da Abolição", "number": "2456", "complement": "Apto 000",
    "reference": "Casa de portão verde", "postal_code": "60125160",
    "coordinates": { "latitude": -3.7263942, "longitude": -38.4981303 }
  },
  "items": [
    {
      "item_id": "PIZZA_001", "external_code": "SKU_PIZZA_001", "name": "Pizza Margherita",
      "quantity": 2, "unit_price": 35.0, "total_price": 90.0, "observation": "Sem cebola",
      "options": [
        { "option_id": "OPT_001", "external_code": "SKU_EXTRA_QUEIJO", "name": "Extra queijo", "quantity": 2, "unit_price": 5.0 }
      ]
    },
    { "item_id": "BEBIDA_001", "name": "Coca-Cola 350ml", "quantity": 2, "unit_price": 4.5, "total_price": 9.0 }
  ],
  "payments": [
    { "total": 56.0, "payment_method_id": 102, "change_for": 100.0 },
    { "total": 50.0, "payment_method_id": 103 }
  ]
}
```

> ✅ Conferência do exemplo oficial (tudo fecha):
> - Item 1: `(35 + 2×5) × 2 = 90` = `total_price` ✓
> - Item 2: `4.5 × 2 = 9` = `total_price` ✓
> - `order_amount`: `(90 + 9) + 10 + 2 − 5 = 106` ✓
> - `payments`: `56 + 50 = 106` = `order_amount` ✓
> A `87.0` que aparece na resposta 422 é só ilustração de **mensagem de erro**, não do request. A ferramenta `criar_pedido.py` recalcula e valida tudo localmente antes de enviar.
