# Instalação — Conexão Cardápio Web

Referência completa de instalação do pacote. Para o passo a passo rápido (inclusive para um agente executar), veja **`LEIA-ME.md`**.

> 🔐 **A skill não guarda segredos.** As credenciais ficam em `~/.conexao-cardapio-web/` (no computador do usuário, fora da pasta da skill). Por isso este pacote é seguro para compartilhar.

## Requisitos

- **Python 3.9+**
- **`X-API-KEY`** do estabelecimento (Portal da loja → Configurações → Integrações → API)
- **`X-PARTNER-KEY`** de integradora — solicite por e-mail (ver `Modelo de Email - Solicitar Integradora.md`)
- **`GOOGLE_MAPS_API_KEY`** (Geocoding API) — só se for usar geocoding de entregas

## Passos

1. **Instale a skill** — coloque a pasta `conexao-cardapio-web/` em `~/.claude/skills/` (skills globais) ou no `.claude/skills/` de um projeto.

2. **Crie o ambiente Python** (dentro da skill):
   ```bash
   cd ~/.claude/skills/conexao-cardapio-web
   python3 -m venv .venv
   .venv/bin/pip install -r "Configurações/requirements.txt"
   ```

3. **Rode o setup guiado:**
   ```bash
   python configurar.py
   ```
   Ele pede cada token (com dica), cadastra seu estabelecimento e testa a conexão. Confira com `python configurar.py --status`.

## Quais credenciais para quê

| Quer fazer... | Precisa de |
|---|---|
| Consultar (vendas, pedidos, loja, cliente) | só `X-API-KEY` |
| Criar pedido / gerenciar catálogo | `X-API-KEY` **+** `X-PARTNER-KEY` |
| Pedido de entrega (geocoding) | acima **+** `GOOGLE_MAPS_API_KEY` |

## Onde ficam seus dados (privado)

- `~/.conexao-cardapio-web/.env` — suas chaves (integradora, Google)
- `~/.conexao-cardapio-web/clientes.json` — seus estabelecimentos (cada `X-API-KEY`)

Nunca compartilhe esses dois. Se um token vazar, gere um novo e rode `python configurar.py` de novo.

## Multi-cliente

Cada loja entra em `~/.conexao-cardapio-web/clientes.json`. A `X-PARTNER-KEY` (integradora) e a chave do Google são as mesmas para todas; só o `X-API-KEY` muda por loja. Selecione com `--cliente <nome>`. Cadastre rodando `python configurar.py`.

**Versão:** 1.0
