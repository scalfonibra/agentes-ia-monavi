---
name: conexao-cardapio-web
description: "Opera lojas no Cardápio Web via API, para qualquer estabelecimento que use a plataforma (multi-cliente). Cobre: criar pedido (retirada e entrega, com geocoding de endereço), consultar (loja, pedidos, histórico, cliente, catálogo, análise de vendas), gerenciar o cardápio (itens, categorias, complementos, preço, foto, reordenação) e receber eventos de pedido. Use quando o usuário quiser: criar/lançar um pedido, consultar vendas/pedidos/clientes de uma loja, analisar faturamento, mexer no cardápio (preço, item, categoria, complemento, foto), geocodificar um endereço de entrega, ou configurar/conectar um restaurante que usa Cardápio Web. Frases: 'criar pedido', 'lançar pedido no cardápio web', 'consultar vendas', 'analisar vendas da loja', 'mudar preço', 'adicionar item no cardápio', 'trocar foto', 'consultar pedido', 'conectar restaurante', 'configurar cardápio web', 'pedido de entrega', 'qual a coordenada desse endereço'. Na primeira execução, roda o setup guiado (configurar.py) que pede os tokens."
---

# Conexão Cardápio Web

> Camada de integração com a API do Cardápio Web. Cria pedidos, consulta dados, gerencia o cardápio e geocodifica endereços — para **qualquer** estabelecimento que use o Cardápio Web (multi-cliente).

## O Que É Esta Skill

35 ferramentas validadas em produção + um cliente HTTP multi-cliente + setup guiado. Dá pra operar uma loja inteira no Cardápio Web por linha de comando ou programaticamente (ex: um agente de atendimento que cria pedidos a partir de uma conversa de WhatsApp).

**Autenticação em duas camadas:** `X-API-KEY` (do estabelecimento, muda por cliente) + `X-PARTNER-KEY` (da integradora, a mesma pra todos os clientes).

---

## Quando Usar / NÃO Usar

**USE quando:**
- Criar / lançar um pedido (retirada ou entrega) numa loja Cardápio Web
- Consultar loja, pedidos, histórico, perfil de cliente, catálogo ou analisar vendas
- Mexer no cardápio: preço, item, categoria, complemento, foto, ordenação
- Geocodificar um endereço de entrega (texto → lat/long + CEP)
- Configurar / conectar um restaurante (cliente) que usa Cardápio Web

**NÃO use quando:**
- A loja não usa Cardápio Web (outra plataforma)
- Tarefa sem relação com operação de restaurante/pedido/cardápio

---

## Setup (PRIMEIRA execução — faça antes de qualquer ferramenta)

1. **Conferir credenciais:** `python configurar.py --status`
2. **Se faltar algo:** `python configurar.py` → o assistente pede, com dica de onde achar:
   - `X-PARTNER-KEY` (integradora — `integracao@cardapioweb.com`)
   - `GOOGLE_MAPS_API_KEY` (console.cloud.google.com → Geocoding API)
   - dados do estabelecimento + `X-API-KEY` (Portal da loja → Integrações → API)
3. **Ambiente Python (1ª vez no computador):**
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r "Configurações/requirements.txt"
   ```

> As credenciais ficam em `~/.conexao-cardapio-web/` (no seu computador, **fora** da skill) — criadas pelo `configurar.py`. Por isso a skill é compartilhável sem vazar nada.

---

## Estrutura da Skill (onde está o quê)

| Caminho | O que é |
|---|---|
| `configurar.py` | Setup guiado das credenciais (1ª execução) |
| `Configurações/conexao.py` | Cliente HTTP multi-cliente (auth, erros, ambientes) |
| `Configurações/clientes.json` | Registro de estabelecimentos (qual `X-API-KEY` usar) |
| `Ferramentas/Validadas/` | As **35 ferramentas** em produção |
| `Ferramentas/Testes/` | Em desenvolvimento (Fase 3 — eventos) |
| `Documentação/` | **Referências detalhadas — carregue sob demanda** (ver abaixo) |

**Referências (leia só a que precisar):**
- `Documentação/Como Usar.md` — manual de TODAS as ferramentas com exemplos
- `Documentação/API Integradores - Criar Pedido.md` — schema completo do `POST /orders`
- `Documentação/Mapa de Endpoints.md` — todos os endpoints, regras e quirks
- `Documentação/Estado.md` — estado atual, decisões e descobertas técnicas
- `Documentação/Sobre a API.md` · `Documentação/Visão.md` — contexto

---

## Como Rodar (padrão de comando)

```bash
.venv/bin/python "Ferramentas/Validadas/<ferramenta>.py" [args] [producao|sandbox] [--cliente <nome>]
```
- Ambiente: `producao` (real) ou `sandbox` (teste). **Criar pedido e catálogo só funcionam em produção** (a chave é de produção).
- `--cliente <nome>`: escolhe o estabelecimento (default = `_default` do `clientes.json`).

---

## Ferramentas por Categoria (Quick Reference)

### 🔎 Consulta (Fase 1)
`consultar_loja` · `consultar_historico_pedidos` · `consultar_pedido` · `consultar_catalogo` · `consultar_pessoa` · `analisar_vendas` ⭐

### 🧾 Criar Pedido (Fase 2)
- `consultar_metodos_pagamento` — IDs de pagamento ativos da loja (pro array `payments`)
- `endereco_para_coordenada` — endereço em texto → lat/long + CEP (geocoding **ancorado na loja**)
- `criar_pedido` — cria pedido de **retirada** ou **entrega**

### 🍽️ Cardápio (Fase 4)
Visual: `mostrar_arvore_cardapio` · Listagem: `listar_categorias/itens/grupos/complementos` · Consulta: `consultar_item/grupo_complementos/complemento`
Categorias: `criar/editar/deletar/reordenar_categorias` · Itens: `criar/editar/deletar_item` + `trocar/remover_foto_item` + `reordenar_itens`
Grupos: `criar/editar/deletar/reordenar_grupos` · Complementos: `criar/editar/deletar/vincular_complemento`

### 📡 Eventos (Fase 3 — em testes)
`Testes/escutar_pedidos` (polling Open Delivery)

---

## Fluxos Típicos

### Criar pedido de RETIRADA (takeout)
1. (se não souber os IDs de pagamento) `consultar_metodos_pagamento producao`
2. Montar um JSON com `items` (nome, quantidade, preço) e `payments` (`payment_method_id`). A ferramenta calcula os totais.
3. `criar_pedido pedido.json --confirmar` (sem `--confirmar` faz dry-run e só mostra)
   Ver schema e exemplos: `Documentação/API Integradores - Criar Pedido.md`

### Criar pedido de ENTREGA (delivery) — fluxo recomendado
1. `endereco_para_coordenada "Rua tal, 123" --json` → lat/long + CEP + endereço normalizado
2. **CONFIRMAR o endereço com o cliente** (mostrar o `formatted_address`)
3. `criar_pedido` com `order_type: delivery` + `customer.phone` + `delivery_address` já resolvido (lat/long/CEP)
   ⚠️ A API **exige** `coordinates` (lat/long) e `postal_code` de 8 dígitos no delivery — o geocoding resolve os dois.

### Analisar vendas de um período
`analisar_vendas 30 producao --clientes 10 --produtos 20`

### Mexer no cardápio (exemplos)
- Trocar preço: `editar_item <id> --preco 22.50 producao`
- Pausar item esgotado: `editar_item <id> --status INACTIVE producao`
- Trocar foto: `trocar_foto_item <id> ~/foto.jpg producao`

---

## Regras de Ouro / Quirks Críticos

- ⚠️ **A chave é de PRODUÇÃO.** Criar pedido é **real** (cai na cozinha como `waiting_confirmation`). `criar_pedido` só envia com `--confirmar`; sem ele, dry-run.
- **Não há sandbox funcional pra criar pedido** (retorna 4011). Catálogo e pedido = produção.
- `order_amount` = `sum(items.total_price) + delivery_fee + additional_fee − discounts` (a ferramenta calcula).
- A **soma dos `payments` deve ser igual ao `order_amount`** (a ferramenta valida).
- Telefone do cliente: 11 dígitos limpos (a ferramenta tira o `+55`).
- **Catálogo:** PATCH em `option_groups` com `options` **SOBRESCREVE** a lista inteira → use `vincular_complemento` (faz merge). Preço do complemento é da relação opção↔grupo, não da opção.
- **Reordenação** não tem endpoint próprio: é PATCH com `index` em cada recurso.

---

## Multi-cliente (adaptar a qualquer restaurante)

Cada estabelecimento entra como um bloco em `Configurações/clientes.json`:
```json
"apelido": { "nome": "Restaurante X", "loja_id": 99999, "cidade": "...", "uf": "RS", "token": "<X-API-KEY dele>" }
```
- A `X-PARTNER-KEY` (integradora) e a chave do Google são **globais** (no `.env`). Só o `X-API-KEY` muda por loja.
- Selecione com `--cliente apelido` ou mude o `_default`. O geocoding ancora na cidade da loja automaticamente.
- Cadastrar via assistente: `python configurar.py`.

---

## Troubleshooting

| Sintoma | Causa | Ação |
|---|---|---|
| `Token inválido (401)` | `X-API-KEY` errado/ausente | `python configurar.py --status` e confira o cliente |
| `Integrador não autorizado (4011)` | falta/erro de `X-PARTNER-KEY`, ou sandbox | use produção; confira a partner-key |
| `Limite atingido (429)` | >5 req/min em loja/catálogo/histórico | aguarde 1 min |
| `ModuleNotFoundError` | `.venv` não criado | refaça o setup (seção Setup) |
| `Cliente 'x' não está em clientes.json` | apelido errado | veja os disponíveis no erro / `--status` |
| geocoding `⚠️ confirme com atenção` | match parcial/aproximado | confirme o endereço com o cliente antes de criar |

---

**Versão:** 1.0 · **Autor:** Claude + Dellamarque · **Base:** Projeto - Conexão Cardápio Web (Fases 1, 2, 4 concluídas; Fase 3 em testes)
