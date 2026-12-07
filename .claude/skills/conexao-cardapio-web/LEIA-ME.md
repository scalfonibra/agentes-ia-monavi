# LEIA-ME — Conexão Cardápio Web

> 🤖 **Este é um roteiro de instalação.** Se você é um **agente de IA**, leia e execute os passos abaixo, pedindo ao usuário só o que for necessário. Se você é humano, peça ao seu agente pra ler este arquivo — ou siga você mesmo.

## O que é este pacote

Uma capacidade pronta de **operar lojas no Cardápio Web** via API — criar pedidos (retirada e entrega), consultar vendas/pedidos/clientes, gerenciar o cardápio e geocodificar endereços. Funciona com **qualquer** estabelecimento que use o Cardápio Web (multi-cliente).

Dentro deste pacote está a pasta **`conexao-cardapio-web/`** — que é a **skill** propriamente dita. Os outros arquivos (este LEIA-ME, o INSTALL, o modelo de e-mail) são **apoio à instalação**, não fazem parte da skill.

---

## 🤖 Roteiro para o agente (passo a passo)

### Passo 1 — Instalar a skill
Mova/copie a pasta **`conexao-cardapio-web/`** (que está aqui neste pacote) para a pasta de skills do sistema:
- skills globais: `~/.claude/skills/`
- ou skills de um projeto: `<projeto>/.claude/skills/`

### Passo 2 — Preparar o ambiente Python (dentro da skill)
```bash
cd ~/.claude/skills/conexao-cardapio-web
python3 -m venv .venv
.venv/bin/pip install -r "Configurações/requirements.txt"
```

### Passo 3 — Configurar as credenciais (pergunte ao usuário)
```bash
python configurar.py
```
O assistente pede cada chave, com dica de onde achar:
- **`X-PARTNER-KEY`** (chave de integradora) — **obrigatória** para criar pedido e mexer no cardápio
- **`GOOGLE_MAPS_API_KEY`** (Geocoding) — necessária para entregas (converter endereço em coordenada)
- **dados + `X-API-KEY`** de cada loja
> Os dados ficam em `~/.conexao-cardapio-web/` (no computador do usuário, **fora** da skill).

### Passo 4 — SE o usuário NÃO tem a `X-PARTNER-KEY`
Ela é exigida para **criar pedido** e **gerenciar catálogo** (consultar funciona sem). Então:
1. Colete os dados do usuário (nome, empresa/CNPJ, lojas).
2. Gere o e-mail a partir de **`Modelo de Email - Solicitar Integradora.md`** (neste pacote), já preenchido.
3. Peça para o usuário enviar para **`integracao@cardapioweb.com`**.
> Enquanto a chave não chega, as ferramentas de **consulta** (vendas, pedidos, loja) já funcionam só com a `X-API-KEY`.

### Passo 5 — Validar
```bash
python configurar.py --status                                          # confere as chaves
.venv/bin/python "Ferramentas/Validadas/consultar_loja.py" producao    # testa a conexão
```

---

## Pronto
Depois disso, a skill **ativa sozinha** quando o usuário pedir algo do Cardápio Web (ex: *"cria um pedido de entrega"*, *"analisa as vendas do mês"*, *"muda o preço do item X"*).

📄 Detalhes de instalação e segurança: **`INSTALL.md`** (neste pacote).
🧭 Como a skill funciona por dentro: **`conexao-cardapio-web/SKILL.md`**.
