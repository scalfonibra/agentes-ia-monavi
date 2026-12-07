# Como Usar

Tutorial passo-a-passo para usar as Ferramentas do projeto.

---

## Primeira vez no projeto (setup)

> Esses passos só precisam ser feitos **uma vez**, ao começar a trabalhar no projeto.

### 1. Abrir o terminal na pasta do projeto

```bash
cd "1. Projetos/Projeto - Conexão Cardápio Web"
```

### 2. Criar o ambiente Python isolado (`.venv`)

```bash
python3 -m venv .venv
```

### 3. Instalar as dependências

```bash
.venv/bin/pip install -r "Configurações/requirements.txt"
```

Pronto.

---

## Uso no dia a dia

### Estrutura das ferramentas

A pasta `Ferramentas/` está dividida em duas subpastas:

- **`Validadas/`** — Ferramentas já rodaram em produção e estão consolidadas. Hoje tem **35 ferramentas**: 6 da Fase 1 (consulta) + 3 da Fase 2 (criar pedido + geocoding) + 26 da Fase 4 (gestão de catálogo).
- **`Testes/`** — Ferramentas em desenvolvimento e scripts de investigação. Inclui `escutar_pedidos.py` (Fase 3, polling funcional, aguardando URL pública pra virar webhook).

### Formato dos comandos

```bash
.venv/bin/python "Ferramentas/Validadas/<nome>.py" [argumentos]
.venv/bin/python "Ferramentas/Testes/<nome>.py"    [argumentos]
```

- `ambiente` é opcional em todas: `sandbox` (teste) ou `producao` (real). Se omitir, usa o padrão do `Configurações/.env`.

---

## Ferramentas Validadas (Fase 1 — consulta)

### 1. `consultar_loja.py` — dados da loja
Endereço, horários, formas de pagamento, status.

```bash
.venv/bin/python "Ferramentas/Validadas/consultar_loja.py"
.venv/bin/python "Ferramentas/Validadas/consultar_loja.py" producao
```

### 2. `consultar_historico_pedidos.py` — lista de pedidos do período
Recebe número de dias e devolve a lista resumida (ID, status, tipo, canal, data).

```bash
.venv/bin/python "Ferramentas/Validadas/consultar_historico_pedidos.py" 7
.venv/bin/python "Ferramentas/Validadas/consultar_historico_pedidos.py" 30 producao
```

> Não traz itens nem valor. Pra detalhes de UM pedido, use o `consultar_pedido.py` com o ID retornado aqui.

### 3. `consultar_pedido.py` — detalhes de UM pedido
Tudo sobre 1 pedido: itens, valor, cliente, endereço, pagamento, motivo de cancelamento.

```bash
.venv/bin/python "Ferramentas/Validadas/consultar_pedido.py" 217284257 producao
```

### 4. `consultar_catalogo.py` — cardápio completo
Categorias, itens, preços, opcionais.

```bash
.venv/bin/python "Ferramentas/Validadas/consultar_catalogo.py" producao
```

### 5. `consultar_pessoa.py` — perfil de um cliente
Recebe telefone ou parte do nome e devolve perfil consolidado: total de compras, ticket médio, primeiro/último pedido, tempo entre compras, tipos de pedido, canais, formas de pagamento, produtos favoritos e endereços usados.

**Argumentos:**
- `busca` (obrigatório): telefone (só dígitos, com DDI+DDD) OU parte do nome
- `ambiente` (opcional)
- `--dias N` (opcional, padrão 90)
- `--produtos N` (opcional, padrão 10)

**Exemplos:**

```bash
# Por telefone (mais preciso e rápido)
.venv/bin/python "Ferramentas/Validadas/consultar_pessoa.py" 5555991775017 producao --dias 30

# Por nome (busca aproximada — se achar várias pessoas, lista pra você escolher)
.venv/bin/python "Ferramentas/Validadas/consultar_pessoa.py" "erica" producao

# Buscando 180 dias atrás com top 20 produtos
.venv/bin/python "Ferramentas/Validadas/consultar_pessoa.py" "erica" producao --dias 180 --produtos 20
```

> ⚠️ Períodos longos demoram (cada pedido do período precisa ser consultado individualmente pra filtrar). 30 dias = ~30 segundos. 90 dias = ~70 segundos.

### 6. `analisar_vendas.py` ⭐ — análise consolidada por período
Recebe quantos dias pra trás e retorna relatório com vendas, cancelamentos, atrasos, produtos mais vendidos e top clientes.

**Argumentos:**
- `dias` (obrigatório): quantos dias pra trás
- `ambiente` (opcional): `sandbox` ou `producao`
- `--clientes N` (opcional): quantos clientes mostrar nos rankings (padrão: 5)
- `--produtos N` (opcional): quantos produtos mostrar no ranking (padrão: 10)
- `--limite-atraso N` (opcional): atrasos acima desse valor em minutos são marcados como "suspeitos" e mostrados em bloco separado, porque provavelmente são casos de status fechado tardiamente no sistema, não atraso real de entrega (padrão: 90)

**Exemplos:**

```bash
# Padrão: top 5 clientes e top 10 produtos, atrasos > 90min ficam como suspeitos
.venv/bin/python "Ferramentas/Validadas/analisar_vendas.py" 7 producao

# Quero ver os 20 melhores clientes nos últimos 30 dias
.venv/bin/python "Ferramentas/Validadas/analisar_vendas.py" 30 producao --clientes 20

# Top 50 produtos e top 15 clientes nos últimos 14 dias
.venv/bin/python "Ferramentas/Validadas/analisar_vendas.py" 14 producao --clientes 15 --produtos 50

# Cliente com prazo de entrega maior — afrouxa o limite de atraso pra 180min
.venv/bin/python "Ferramentas/Validadas/analisar_vendas.py" 30 producao --limite-atraso 180

# Tudo configurável de uma vez
.venv/bin/python "Ferramentas/Validadas/analisar_vendas.py" 7 sandbox --clientes 3 --produtos 5
```

> Os atrasos aparecem em dois blocos distintos no relatório: **REAIS** (até o limite) e **SUSPEITOS** (acima). A intenção é manter o dado podre visível mas separado da estatística confiável.

---

## Ferramentas Validadas (Fase 2 — criar pedido)

3 ferramentas validadas em produção (2026-06-01). Exigem `X-PARTNER-KEY` configurada no `.env` e, para o geocoding, `GOOGLE_MAPS_API_KEY`.

> ⚠️ **A chave atual é de PRODUÇÃO.** Criar pedido aqui é real — cai no painel do estabelecimento. Use `--dry-run` (padrão sem `--confirmar`) para montar e validar sem enviar.

### 7. `consultar_metodos_pagamento.py` — formas de pagamento ativas

Lista os métodos de pagamento do estabelecimento com seus IDs. Serve de ping seguro (read-only) pra confirmar que a `X-PARTNER-KEY` está operacional.

**Argumentos:**
- `ambiente` (opcional): `sandbox` ou `producao`
- `--cliente` (opcional): nome do cliente em `clientes.json`
- `--json` (opcional): imprime o JSON cru

```bash
.venv/bin/python "Ferramentas/Validadas/consultar_metodos_pagamento.py" producao
.venv/bin/python "Ferramentas/Validadas/consultar_metodos_pagamento.py" producao --cliente delicato
.venv/bin/python "Ferramentas/Validadas/consultar_metodos_pagamento.py" producao --json
```

> IDs reais do Delicato: Pix=185801, Cartão de crédito=186270, Dinheiro=185667, Cartão de débito=186271.

### 8. `criar_pedido.py` — criar pedido de retirada ou entrega

Pensada para um agente de atendimento: recebe os itens e o pagamento (e no delivery, o endereço já geocodado), calcula os totais, valida localmente e só envia com `--confirmar`. Sem a flag, opera em dry-run (monta o payload e valida sem enviar).

**Argumentos:**
- `pedido.json` (posicional): arquivo JSON com os dados do pedido — ou use `--exemplo takeout` / `--exemplo delivery` pra gerar um modelo
- `--confirmar`: envia o pedido de verdade (sem esta flag, dry-run)
- `--dry-run`: explicitamente não envia (comportamento padrão)
- `--cliente` (opcional): nome do cliente em `clientes.json`
- `--exemplo takeout|delivery`: imprime JSON de exemplo e sai

**Formato do JSON de entrada (takeout mínimo):**
```json
{
  "order_type": "takeout",
  "items": [
    {"name": "Cookie de Pistache", "quantity": 2, "unit_price": 12.00}
  ],
  "payments": [
    {"payment_method_id": 185801}
  ]
}
```

**Formato adicional para delivery:**
```json
{
  "order_type": "delivery",
  "items": [...],
  "payments": [...],
  "delivery_fee": 8.00,
  "customer": {"phone": "55991234567", "name": "Maria Silva"},
  "delivery_address": {
    "street": "Rua Mariz e Barros", "number": "1201",
    "neighborhood": "Centro", "city": "Cruz Alta", "state": "RS",
    "postal_code": "98005020",
    "latitude": -28.6389, "longitude": -53.6062
  }
}
```

```bash
# Ver exemplos
.venv/bin/python "Ferramentas/Validadas/criar_pedido.py" --exemplo takeout
.venv/bin/python "Ferramentas/Validadas/criar_pedido.py" --exemplo delivery

# Dry-run (valida sem enviar)
.venv/bin/python "Ferramentas/Validadas/criar_pedido.py" pedido.json

# Envio real (PRODUÇÃO)
.venv/bin/python "Ferramentas/Validadas/criar_pedido.py" pedido.json --confirmar
```

> **Fluxo de delivery recomendado:** rodar `endereco_para_coordenada.py` primeiro → confirmar o endereço normalizado com o cliente → incluir lat/long no JSON do pedido.

### 9. `endereco_para_coordenada.py` — geocoding ancorado na loja

Converte um endereço em texto para latitude/longitude + CEP + endereço normalizado. Ancorando a busca na PRÓPRIA LOJA (via GET /merchant), desambigua ruas homônimas sem hardcode de cidade — funciona pra qualquer estabelecimento no `clientes.json`.

**Argumentos:**
- `endereco` (posicional): endereço em texto
- `--ambiente` (opcional, default `producao`)
- `--raio-km` (opcional, default 12): raio da âncora em km
- `--cliente` (opcional): nome do cliente em `clientes.json`
- `--json` (opcional): só o JSON cru (útil pra integração programática)

```bash
# Geocodificar um endereço (modo legível)
.venv/bin/python "Ferramentas/Validadas/endereco_para_coordenada.py" "Rua Mariz e Barros, 1201"

# Saída JSON cru (pra usar num script)
.venv/bin/python "Ferramentas/Validadas/endereco_para_coordenada.py" "Rua Mariz e Barros, 1201" --json

# Ampliar o raio de busca (ex: cidade grande com loja no centro)
.venv/bin/python "Ferramentas/Validadas/endereco_para_coordenada.py" "Av. Paulista, 1578" --raio-km 20
```

**O que retorna:**
- `latitude`, `longitude` — coordenadas para passar no `delivery_address` de `criar_pedido.py`
- `postal_code` — CEP (8 dígitos, sem traço)
- `formatted_address` — endereço normalizado pelo Google pra confirmar com o cliente
- `street`, `number`, `neighborhood`, `city`, `state` — componentes desmembrados
- `confianca` — `ROOFTOP` = exato; outros valores indicam aproximação

> ⚠️ `GOOGLE_MAPS_API_KEY` deve estar no `.env`. A chave usada nos testes de 2026-06-01 foi compartilhada em chat — rotacionar.

---

## Multi-cliente

O projeto suporta múltiplos estabelecimentos via `Configurações/clientes.json`. As 35 ferramentas funcionam pra qualquer cliente registrado sem alteração de código.

### Como funciona

`Configurações/clientes.json` registra cada estabelecimento:

```json
{
  "_default": "delicato",
  "_doc": "...",
  "delicato": {
    "nome": "Delicato Cookies",
    "loja_id": 31321,
    "cidade": "Cruz Alta",
    "uf": "RS",
    "token_env": "TOKEN_PRODUCAO"
  }
}
```

- **`_default`**: qual cliente usar quando nenhum é especificado
- **`token_env`**: nome da variável no `.env` onde fica o X-API-KEY (alternativa: `"token": "valor-direto"`)
- **X-PARTNER-KEY**: é do integrador — fica global no `.env`, a mesma para todos os clientes

### Seleção de cliente (precedência)

1. Parâmetro `--cliente <nome>` na linha de comando
2. Variável de ambiente `CLIENTE_PADRAO`
3. Campo `_default` do `clientes.json`

Em sandbox, usa o estabelecimento público de teste do CW (sem cliente).

### Adicionar um novo cliente

Adicionar um bloco em `clientes.json` com o X-API-KEY do estabelecimento (campo `"token"` inline ou `"token_env"` apontando uma variável do `.env`). Pronto — todas as 35 ferramentas passam a funcionar para ele, com o geocoding ancorando automaticamente na cidade da loja.

### Erro de cliente inexistente

Se `--cliente` não existir no `clientes.json`, a ferramenta retorna erro listando os clientes disponíveis.

---

## Ferramentas Validadas (Fase 4 — gestão de catálogo)

26 ferramentas validadas em produção do Delicato (2026-05-25). Todas usam `X-PARTNER-KEY` que já está configurada no `.env`. Os comandos abaixo presumem que a pasta corrente é a raiz do projeto.

> ⚠️ **Sobre sandbox vs produção:** a chave atual destrava Catálogo APENAS em produção. Em sandbox, todos esses endpoints retornam 401. Por isso os exemplos usam `producao`. Se precisar testar sem mexer no Delicato real, sugiro criar uma categoria `_TESTE - APAGAR` e trabalhar dentro dela.

### Visualização

#### `mostrar_arvore_cardapio.py` — árvore visual do cardápio
Exibe categorias → itens → grupos → opções em formato hierárquico legível. Útil pra obter IDs.

```bash
# Árvore resumida (só categorias e itens — recomendado)
.venv/bin/python "Ferramentas/Validadas/mostrar_arvore_cardapio.py" producao --resumido

# Árvore completa (com grupos de complementos e opções)
.venv/bin/python "Ferramentas/Validadas/mostrar_arvore_cardapio.py" producao
```

### Listagem (JSON cru)

#### `listar_categorias.py` · `listar_itens.py` · `listar_grupos.py` · `listar_complementos.py`
Retornam o JSON completo de cada recurso. Útil pra integração programática.

```bash
.venv/bin/python "Ferramentas/Validadas/listar_categorias.py" producao
.venv/bin/python "Ferramentas/Validadas/listar_itens.py" producao
.venv/bin/python "Ferramentas/Validadas/listar_grupos.py" producao
.venv/bin/python "Ferramentas/Validadas/listar_complementos.py" producao
```

### Consulta individual

#### `consultar_item.py` · `consultar_grupo_complementos.py` · `consultar_complemento.py`
Detalhes COMPLETOS de 1 objeto específico (mais campos que a listagem).

```bash
.venv/bin/python "Ferramentas/Validadas/consultar_item.py" 3156311 producao
.venv/bin/python "Ferramentas/Validadas/consultar_grupo_complementos.py" 1049054 producao
.venv/bin/python "Ferramentas/Validadas/consultar_complemento.py" 4342406 producao
```

### CRUD de Categorias

#### `criar_categoria.py`
```bash
.venv/bin/python "Ferramentas/Validadas/criar_categoria.py" "Sobremesas" producao
```

#### `editar_categoria.py`
Edita nome e/ou status. Use `--status INACTIVE` pra pausar a categoria inteira.
```bash
.venv/bin/python "Ferramentas/Validadas/editar_categoria.py" 370957 --nome "Cookies Premium" producao
.venv/bin/python "Ferramentas/Validadas/editar_categoria.py" 370957 --status INACTIVE producao
```

#### `deletar_categoria.py`
> ⚠️ Provavelmente exige a categoria estar vazia (sem itens).
```bash
.venv/bin/python "Ferramentas/Validadas/deletar_categoria.py" 499532 producao
```

### CRUD de Itens

#### `criar_item.py`
Cria item dentro de uma categoria existente.
```bash
.venv/bin/python "Ferramentas/Validadas/criar_item.py" "Brigadeiro" 5.50 --categoria-id 370957 --descricao "Doce artesanal" producao
```

#### `editar_item.py`
PATCH genérico — cobre tudo: nome, descrição, preço, status (pausar), mover de categoria. Só envia os campos passados.
```bash
# Trocar só o preço
.venv/bin/python "Ferramentas/Validadas/editar_item.py" 3156311 --preco 22.50 producao

# Pausar item esgotado
.venv/bin/python "Ferramentas/Validadas/editar_item.py" 3156311 --status INACTIVE producao

# Várias mudanças de uma vez
.venv/bin/python "Ferramentas/Validadas/editar_item.py" 3156311 --nome "Cookie Pistache Premium" --descricao "..." --preco 22.50 producao
```

> ⚠️ Para o campo `--status`, valores observados: `ACTIVE`, `INACTIVE`, `MISSING` (item esgotado mas não desativado). Outros valores podem existir — confirmar conforme uso.

#### `deletar_item.py`
```bash
.venv/bin/python "Ferramentas/Validadas/deletar_item.py" 4248206 producao
```

#### `trocar_foto_item.py` — upload de imagem
Sobe foto local pro item (multipart binário, substitui a anterior se houver). Aceita `.jpg`, `.jpeg`, `.png`, `.webp`. O CW sanitiza caracteres especiais do nome do arquivo ao salvar.

```bash
.venv/bin/python "Ferramentas/Validadas/trocar_foto_item.py" 3156311 ~/Desktop/cookie.jpeg producao
```

#### `reordenar_categorias.py`
Recebe lista de IDs na ordem desejada. Aplica `index` sequencial (0, 1, 2, ...) em cada categoria. Não existe endpoint `/reorder` — a ferramenta faz PATCH em cada categoria individualmente.

```bash
# Reordenar: categoria 499559 vai pra última posição
.venv/bin/python "Ferramentas/Validadas/reordenar_categorias.py" "370959,370957,406012,370955,370958,370961,484941,384939,445263,370956,370960,499559" producao
```

> ⚠️ **Cuidado:** essa ferramenta mexe na ordem **de todo o cardápio**. Recomendo capturar a ordem atual antes via `listar_categorias.py` pra ter referência.

#### `remover_foto_item.py`
Tira a foto do item (volta a ficar sem imagem).

```bash
.venv/bin/python "Ferramentas/Validadas/remover_foto_item.py" 3156311 producao
```

#### `reordenar_itens.py`
Mesma lógica de `reordenar_categorias.py` — PATCH individual com `index`. Reordena itens (geralmente dentro de uma categoria).

```bash
# Reordenar 3 itens na ordem dada
.venv/bin/python "Ferramentas/Validadas/reordenar_itens.py" "4248696,4248694,4248695" producao
```

#### `reordenar_grupos.py`
Mesma lógica. Reordena grupos de complementos (dentro de um item).

```bash
.venv/bin/python "Ferramentas/Validadas/reordenar_grupos.py" "1133356,1133354,1133355" producao
```

### CRUD de Grupos de Complementos

> **Schema descoberto empiricamente:** `name`, `minimum_quantity` (int), `maximum_quantity` (int), `choice_type` (`SINGLE` ou `MULTIPLE`), `price_calculation_type` (`SUM` é o default).

#### `criar_grupo.py`
Cria grupo vinculado a um item existente. Se `--min 1+`, o grupo é obrigatório.
```bash
# Grupo opcional com até 3 escolhas
.venv/bin/python "Ferramentas/Validadas/criar_grupo.py" "Adicionais" --item-id 3156311 --min 0 --max 3 --tipo MULTIPLE producao

# Grupo obrigatório de escolha única (tipo "Escolha o sabor")
.venv/bin/python "Ferramentas/Validadas/criar_grupo.py" "Escolha o sabor" --item-id 3156311 --min 1 --max 1 --tipo SINGLE producao
```

#### `editar_grupo.py`
```bash
.venv/bin/python "Ferramentas/Validadas/editar_grupo.py" 1049054 --max 5 producao
.venv/bin/python "Ferramentas/Validadas/editar_grupo.py" 1049054 --status INACTIVE producao
```

#### `deletar_grupo.py`
```bash
.venv/bin/python "Ferramentas/Validadas/deletar_grupo.py" 1049054 producao
```

### CRUD de Complementos (opções dentro dos grupos)

> ⚠️ **Quirk importante:** o preço de um complemento NÃO é uma propriedade da opção em si — é uma propriedade da RELAÇÃO opção↔grupo. Por isso a vinculação a um grupo é separada da criação da opção. A ferramenta `criar_complemento` faz os 2 passos automaticamente quando `--grupo-id` é passado.

#### `criar_complemento.py`
```bash
# Cria opção isolada (sem vincular)
.venv/bin/python "Ferramentas/Validadas/criar_complemento.py" "Bacon" producao

# Cria opção e vincula a um grupo já existente, com preço R$ 5,00
.venv/bin/python "Ferramentas/Validadas/criar_complemento.py" "Bacon" --grupo-id 1049054 --preco 5.00 producao
```

#### `editar_complemento.py`
Edita nome, descrição, status. **Não troca preço** — pra preço use `vincular_complemento.py`.
```bash
.venv/bin/python "Ferramentas/Validadas/editar_complemento.py" 4349372 --nome "Bacon Defumado" producao
.venv/bin/python "Ferramentas/Validadas/editar_complemento.py" 4349372 --status INACTIVE producao
```

#### `vincular_complemento.py` — vincular ou trocar preço
Vincula uma opção a um grupo com preço. **Também serve pra trocar o preço** (basta passar o mesmo grupo/opção com preço novo). Faz merge defensivo com as opções já existentes no grupo.

```bash
# Vincular opção 4349372 ao grupo 1049054 com preço R$ 5,00
.venv/bin/python "Ferramentas/Validadas/vincular_complemento.py" 4349372 1049054 5.00 producao

# Trocar preço de uma opção JÁ vinculada (mesmo comando, preço diferente)
.venv/bin/python "Ferramentas/Validadas/vincular_complemento.py" 4349372 1049054 6.50 producao
```

#### `deletar_complemento.py`
```bash
.venv/bin/python "Ferramentas/Validadas/deletar_complemento.py" 4349372 producao
```

---

## Ferramentas em Testes (ainda em validação)

### Fase 3 — escutar eventos de pedido

#### `Testes/escutar_pedidos.py` — polling local
Faz polling do Open Delivery do Delicato e captura eventos (CONFIRMED, DISPATCHED, DELIVERED) no terminal e em arquivo `Ferramentas/Testes/_eventos_capturados.jsonl`. Roda em loop até Ctrl+C.

```bash
# Polling padrão (30s, produção)
.venv/bin/python "Ferramentas/Testes/escutar_pedidos.py"

# Polling mais agressivo (10s)
.venv/bin/python "Ferramentas/Testes/escutar_pedidos.py" --intervalo 10
```

### Fase 4 — completa, sem pendências

Todas as 26 ferramentas da Fase 4 foram validadas em produção do Delicato e estão em `Validadas/`. Veja a seção anterior pra exemplos de uso.

---

## Trocar de ambiente (sandbox ↔ produção)

Editar `Configurações/.env` e mudar a linha:

```
AMBIENTE=sandbox
```

Para:

```
AMBIENTE=producao
```

Recomendação: deixar `AMBIENTE=sandbox` como padrão. Quando quiser produção, passar `producao` na linha de comando.

---

## Trocar os tokens

Se um token vazar, expirar ou for rotacionado:

1. Abrir `Configurações/.env`
2. Substituir o valor de `TOKEN_SANDBOX` ou `TOKEN_PRODUCAO`
3. Salvar

---

## Erros comuns

| Erro | Causa provável | O que fazer |
|---|---|---|
| `Token inválido ou ausente (HTTP 401)` | Token errado, expirado ou não setado | Conferir `.env` |
| `Endpoint não encontrado (HTTP 404)` | URL errada | Conferir o path |
| `Limite de requisições atingido (HTTP 429)` | Mais de 5 req/min em loja, catálogo ou histórico | Aguardar 1 minuto |
| `start_date e end_date são obrigatórios` | Chamada manual ao `/orders/history` sem filtros de data | Usar a ferramenta `consultar_historico_pedidos.py` |
| `ModuleNotFoundError` | `.venv` não criado ou deps não instaladas | Refazer setup |

---

## Estrutura das pastas

```
Projeto - Conexão Cardápio Web/
├── README.md
├── Documentação/
├── Configurações/
│   ├── .env
│   ├── requirements.txt
│   └── conexao.py
├── Ferramentas/
│   ├── Validadas/                   ← em produção (Fases 1, 2 e 4 — 35 ferramentas)
│   │   ├── (Fase 1 — consulta — 6 ferramentas)
│   │   │   ├── consultar_loja.py
│   │   │   ├── consultar_historico_pedidos.py
│   │   │   ├── consultar_pedido.py
│   │   │   ├── consultar_catalogo.py
│   │   │   ├── consultar_pessoa.py
│   │   │   └── analisar_vendas.py
│   │   ├── (Fase 2 — criar pedido — 3 ferramentas)
│   │   │   ├── consultar_metodos_pagamento.py
│   │   │   ├── criar_pedido.py
│   │   │   └── endereco_para_coordenada.py
│   │   └── (Fase 4 — gestão de catálogo — 26 ferramentas)
│   │       ├── mostrar_arvore_cardapio.py
│   │       ├── listar_categorias.py · listar_itens.py · listar_grupos.py · listar_complementos.py
│   │       ├── consultar_item.py · consultar_grupo_complementos.py · consultar_complemento.py
│   │       ├── criar_categoria.py · editar_categoria.py · deletar_categoria.py · reordenar_categorias.py
│   │       ├── criar_item.py · editar_item.py · deletar_item.py · trocar_foto_item.py · remover_foto_item.py · reordenar_itens.py
│   │       ├── criar_grupo.py · editar_grupo.py · deletar_grupo.py · reordenar_grupos.py
│   │       └── criar_complemento.py · editar_complemento.py · deletar_complemento.py · vincular_complemento.py
│   └── Testes/                      ← em desenvolvimento e scripts de investigação
│       └── escutar_pedidos.py       ← Fase 3, polling funcional
└── .venv/
```
