---
name: retencao-comercial-monavi
description: Gera o radar semanal/quinzenal de retencao comercial da Pizzaria Monavi em 3 blocos (VIPs sumidos > 21 dias, recorrentes de marketplace com 0 pedidos no Cardapio Web e pos-venda 1a compra ~7 dias) a partir do backup off-site em modo estritamente somente leitura (`?mode=ro`), com textos prontos para envio manual assistido no WhatsApp.
---

# Retencao Comercial Monavi

> Escopo: geracao deterministica da esteira de reativacao, migracao de marketplace para canal proprio e pos-venda de 1a compra da Pizzaria Monavi (`Livro III 3:3`). Leitura 100% pura e envio 100% manual assistido por humano.

## Regras de seguranca (obrigatorias)

- **Somente leitura (`?mode=ro`):** nunca abrir banco de producao nem alterar arquivos em `E:\Banco de Dados Monavi\app` ou `backup-vps\gestaocerta`. O script le o backup mais recente em `backups-vps-offsite/` (ou `--db` informado) usando SQLite `uri=True` com `?mode=ro`.
- **Zero disparo automatico:** nunca enviar mensagens automaticamente pelo WhatsApp nem criar crons/tarefas agendadas de disparo.
- **Revisao humana antes de copiar:** antes de mandar qualquer mensagem gerada pelo relatorio, o operador (Joao/Leonardo) deve abrir a conversa no WhatsApp para confirmar que o cliente nao falou recentemente com a loja e ajustar o texto se houver contexto aberto.

## Como executar

1. Abrir o PowerShell em `E:\Agentes IA Monavi` e rodar o script (substituindo `AAAA-MM-DD` pela data do dia):

```powershell
python "E:\Agentes IA Monavi\02 - Recursos\scripts\radar_retencao_monavi.py" --out "E:\Agentes IA Monavi\05 - Trabalho\Retencao Comercial Monavi\C - Pronto\Relatorio - Radar Retencao Comercial AAAA-MM-DD.md"
```

2. Parametros opcionais disponiveis:
   - `--db <caminho>`: aponta explicitamente para um `.db` ou `.db.gz` especifico (padrao: `app_*.db.gz` ou `.db` mais recente de `backups-vps-offsite/`).
   - `--empresa-id 1`: filtra a empresa (padrao `1`).
   - `--data-ref YYYY-MM-DD`: fixa a data de referencia para o calculo de dias sem comprar (padrao: data de hoje).
   - `--limite-bloco N`: define quantos clientes aparecem por bloco (padrao `25`).

## Como interpretar os 3 blocos

1. **Bloco 1 — VIPs sumidos (> 21 dias sem comprar):**
   - Clientes com `>= 3` pedidos validos no Cardapio Web (`catalog`) cuja ultima compra em qualquer canal da pizzaria passou de `21` dias.
   - Priorizados por maior faturamento historico no Cardapio Web e recencia.
   - **Acao:** mensagem calorosa de reativacao para retomar o habito no canal proprio a partir das 18h.

2. **Bloco 2 — Recorrentes de Marketplace (0 pedidos no Cardapio Web):**
   - Clientes identificados no `99Food` (`food99`) e/ou `iFood` (`ifood`) com `>= 2` pedidos, telefone valido normalizado em `cliente_telefones` e `0` pedidos no Cardapio Web (`catalog`).
   - **Acao:** agradecer a preferencia no app e convidar para pedir direto no Cardapio Web oficial.

3. **Bloco 3 — Pos-venda 1a compra (janela ~7 dias):**
   - Clientes com exatamente `1` pedido no Cardapio Web realizado entre `5` e `10` dias antes da data de referencia.
   - **Acao:** check leve de satisfacao para transformar a 1a compra em recorrencia.

## Onde salvar e conferir

- Salvar sempre os relatorios gerados em `E:\Agentes IA Monavi\05 - Trabalho\Retencao Comercial Monavi\C - Pronto\Relatorio - Radar Retencao Comercial AAAA-MM-DD.md`.
- Conferir no topo do relatorio:
  - Qual arquivo `.db`/`.db.gz` foi lido e qual o `max(dia_operacional)` da base.
  - Os totais elegiveis vs. exibidos no Resumo Executivo.
  - Se todos os textos prontos estao legiveis (UTF-8) e com primeiro nome + telefone corretos.
