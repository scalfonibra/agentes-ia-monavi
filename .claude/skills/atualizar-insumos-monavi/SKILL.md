---
name: atualizar-insumos-monavi
description: "Ative quando o Leonardo disser 'revisar preços de insumos', 'insumo subiu', 'atualizar ficha técnica' ou 'reajuste fornecedor'. Cruza cotações antigas do Gestão Certa com pagamentos recentes no extrato e simula impacto no CMV antes de pedir aprovação para salvar."
---

# Atualizar Insumos e Fichas Técnicas — Monavi

> Escopo: identificar insumos com preço desatualizado (`>= 20–30` dias) e pagamentos recentes a fornecedores no extrato Pluggy, simular o impacto nas fichas técnicas afetadas e só aplicar após aprovação explícita do Leonardo.

## Trava de segurança

- Leitura inicial sempre via `alerta_proativo_monavi.py --modo insumos` (cópia temporária isolada, zero escrita em produção).
- **Nunca** alterar preço de insumo no banco de produção ou via API sem mostrar antes o impacto em R$ e % de CMV nas fichas afetadas e receber um **"sim"** explícito do Leonardo.

## Processo

1. Rodar o script determinístico em modo insumos:

```powershell
python "E:\Agentes IA Monavi\02 - Recursos\scripts\alerta_proativo_monavi.py" --modo insumos --fonte vps
```

2. Cruzar a tabela **Top 15 Insumos Mais Usados** (especialmente itens com idade `>= 20–30` dias) com a tabela **Pagamentos Recentes de Insumos / Estoque no Extrato** e com a lista de **Fichas com Maior Pressão de CMV**.
3. Perguntar ao Leonardo (ou conferir na nota fiscal que ele enviar) os novos valores unitários/de compra dos insumos que sofreram reajuste de fornecedor.
4. Calcular e apresentar antes de gravar:
   - Preço antigo vs. novo de cada insumo.
   - Fichas afetadas (`custo_total_rs` antigo vs. novo, `cmv_pct` antigo vs. novo e impacto na margem frente ao preço de venda atual).
5. Somente após confirmação explícita do Leonardo, atualizar os insumos pelo painel do Gestão Certa (`app.gestaocerta.io` / `fichas_service`) e validar que o CMV recalculou corretamente.
