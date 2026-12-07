# Sobre a API do Cardápio Web

> Resumo do que aprendi lendo a documentação oficial.
> Fonte: https://cardapioweb.stoplight.io/docs/api/

## Visão geral

A API do Cardápio Web é **RESTful**, organizada em 3 módulos + Webhook:

- **API Loja** — informações do estabelecimento (dados, horários, formas de pagamento, avaliações, cupons)
- **API Catálogo** — gerenciamento do cardápio (categorias, itens, complementos, opções, imagens)
- **API Pedidos** — acompanhamento e mudança de status de pedidos
- **Webhook** — recebe notificações de eventos (alternativa ao polling)

## Ambientes

| Ambiente | URL base |
|---|---|
| Sandbox | `https://integracao.sandbox.cardapioweb.com` |
| Produção | `https://integracao.cardapioweb.com` |

⚠️ Toda requisição precisa ser **HTTPS**.

A própria Cardápio Web disponibiliza um estabelecimento de teste no Sandbox:
`https://app.sandbox.cardapioweb.com/teste_integracao`

## Autenticação

Header obrigatório em **toda requisição**:

```
X-API-KEY: <token-do-estabelecimento>
```

O token:

- É exclusivo de cada estabelecimento
- **Identifica também o estabelecimento** (não precisa passar código da loja em separado)
- É gerado no Portal → Configurações → Integrações → API
- Se ausente ou inválido → HTTP 401

### Token adicional (apenas alguns endpoints)

Para alguns endpoints (notadamente do módulo **Catálogo**), também é necessário um segundo token de **integradora**:

```
X-PARTNER-KEY: <token-da-integradora>
```

Esse token é fornecido após cadastro da integradora — precisa solicitar via e-mail: `integracao@cardapioweb.com`

## Formato de dados

- **Todas as requisições e respostas em JSON**
- `Content-Type: application/json` em tudo
- Datas no padrão **ISO 8601** (ex: `2023-06-27T11:24:39.404-03:00`)

## Códigos HTTP

| Código | Significado | Ação recomendada |
|---|---|---|
| 200 | Sucesso | Processar resposta |
| 400 | Parâmetro inválido | Revisar dados enviados |
| 401 | Token ausente/inválido | Verificar o `.env` |
| 404 | Endpoint ou objeto não existe | Confirmar URL ou ID |
| 429 | Rate limit atingido | Aguardar e tentar de novo |
| 500/503 | Erro do servidor | Retry após alguns minutos |

## Rate limits (importante)

| Escopo | Limite |
|---|---|
| Geral (qualquer endpoint) | 400 req/min por estabelecimento |
| **Consultar loja** | **5 req/min** ⚠️ |
| **Consultar catálogo completo** | **5 req/min** ⚠️ |
| **Histórico de pedidos** | **5 req/min** ⚠️ |
| Demais endpoints do Catálogo | 100 req/min |

⚠️ Os endpoints mais "pesados" têm limite agressivo. Scripts que fazem múltiplas consultas precisam respeitar isso (delay entre requisições).

## Webhook

Existe sistema de webhook que evita necessidade de polling. Detalhes ficam pra **Fase 3** do projeto.

Para testar webhook em Sandbox, é preciso solicitar via e-mail: `integracao@cardapioweb.com`
