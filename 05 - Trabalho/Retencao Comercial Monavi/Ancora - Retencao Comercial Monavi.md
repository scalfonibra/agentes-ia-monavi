---
tags: dellos, trabalho, tor, retencao, crm, whatsapp, livro-iii
Data de Criacao: 2026-12-07
Ultima Atualizacao: 2026-12-07
connects_to:
  - {doc: '01 - Sistema/Arquitetura.md', why: 'Define a anatomia deste trabalho'}
  - {doc: '04 - Projetos/Projeto - Biblia Monavi e Gestao Certa/B - Base/Pagina 1 - Livros I a III.md', why: 'Controla o versiculo Livro III 3:3 (Etapa 5 — Retencao Comercial)'}
---

SE retomando o trabalho Retencao Comercial Monavi:
  ler esta ancora, a skill `retencao-comercial-monavi` e o ultimo relatorio em `C - Pronto/` antes de agir
SENAO:
  nenhuma acao necessaria

> Escopo: esteira semanal/quinzenal de retencao comercial da Pizzaria Monavi em 3 blocos acionaveis (`VIPs sumidos`, `Migracao Marketplace -> Cardapio Web`, `Pos-venda 1a compra`), operada em modo estritamente somente leitura sobre backup off-site e com envio 100% manual assistido no WhatsApp (`Livro III 3:3`).

# Ancora — Retencao Comercial Monavi

## Objetivo

Transformar o historico real de clientes e pedidos do ERP Gestao Certa em listas semanais/quinzenais priorizadas para reativacao de VIPs, migracao de recorrentes de marketplace (`99Food` / `iFood`) para o canal proprio (`Cardapio Web`), e pos-venda de primeira compra — aumentando recorrencia e margem sem depender de disparo automatico.

- **Para quem:** Joao (operacao/atendimento WhatsApp) e Leonardo (dono da Pizzaria Monavi).
- **Pronto quando:** ancora criada, script read-only deterministico validado em dados reais, skill publicada no nucleo unico e 1o relatorio real gerado em `C - Pronto/`.

## Regras inviolaveis

1. **Banco 100% somente leitura:** ler apenas o backup off-site mais recente em `backups-vps-offsite/` (ou copia isolada via `--db`), abrindo SQLite exclusivamente com `uri=True` e `?mode=ro`. Nunca abrir em escrita nem tocar `E:\Banco de Dados Monavi\app` ou producao.
2. **Envio 100% assistido por humano:** zero integracao de disparo automatico e zero bot de envio em massa. O operador (Joao/Leonardo) revisa a lista, confere se ja nao houve conversa recente no WhatsApp, personaliza se necessario e envia manualmente um a um.
3. **Sem spam:** priorizar os blocos pelo limite configurado (padrao `25` por bloco), respeitar telefones validos normalizados e excluir pedidos cancelados, lanches de equipe (`eh_lanche_equipe = 1`), clientes inativos/unificados e nomes placeholder (`Balcao`, `Teste`, etc.).
4. **Sem agendamentos automaticos:** execucao sob demanda pelo operador via skill `retencao-comercial-monavi`.

## Contexto e fonte de dados

- **Fonte primaria:** `backups-vps-offsite/app_*.db.gz` (descompactado em diretorio temporario isolado e aberto com `?mode=ro`).
- **Modelagem real utilizada (`app_2026-12-07_061501.db.gz`):**
  - `cw_pedidos`: pedidos com `sales_channel` (`catalog` = Cardapio Web, `food99` = 99Food, `ifood` = iFood, `whatsapp_extension`, `portal`), `dia_operacional`, `status`, `eh_lanche_equipe`, `total_centavos`, `cliente_id`.
  - `clientes`: resolve unificacao via `unificado_em_cliente_id`, `empresa_id = 1` e `ativo = 1`.
  - `cliente_telefones`: fornece `telefone_norm` validado por `empresa_id = 1` (descartando numeros proxy de marketplace como `082229800XX` do 99Food e pedidos sem telefone real do iFood).
- **Script deterministico:** [radar_retencao_monavi.py](file:///E:/Agentes%20IA%20Monavi/02%20-%20Recursos/scripts/radar_retencao_monavi.py)
- **Skill operacional:** [SKILL.md](file:///E:/Agentes%20IA%20Monavi/.claude/skills/retencao-comercial-monavi/SKILL.md)

## Os 3 blocos da esteira semanal/quinzenal

| Bloco | Criterio na base | Objetivo comercial |
|---|---|---|
| **1. VIPs sumidos (> 21 dias)** | `>= 3` pedidos no Cardapio Web (`catalog`) e ultima compra na pizzaria (qualquer canal) ha mais de `21` dias | Reativacao afetiva dos melhores clientes diretos antes que esfriem de vez |
| **2. Migracao Marketplace -> Cardapio Web** | `>= 2` pedidos em `99Food`/`iFood` com telefone valido e `0` pedidos no Cardapio Web (`catalog`) cruzando por `telefone_norm` | Migrar compradores recorrentes de marketplace para o canal proprio sem comissao |
| **3. Pos-venda 1a compra (~7 dias)** | Exatamente `1` pedido no Cardapio Web (`catalog`) realizado ha `5` a `10` dias antes da data de referencia | Coletar feedback da 1a experiencia e consolidar o 2o pedido |

## Entregaveis

1. [x] Ancora do trabalho: [Ancora - Retencao Comercial Monavi.md](file:///E:/Agentes%20IA%20Monavi/05%20-%20Trabalho/Retencao%20Comercial%20Monavi/Ancora%20-%20Retencao%20Comercial%20Monavi.md)
2. [x] Script read-only: [radar_retencao_monavi.py](file:///E:/Agentes%20IA%20Monavi/02%20-%20Recursos/scripts/radar_retencao_monavi.py)
3. [x] Skill operacional: [retencao-comercial-monavi](file:///E:/Agentes%20IA%20Monavi/.claude/skills/retencao-comercial-monavi/SKILL.md)
4. [x] 1o relatorio real (`2026-12-07`): [Relatorio - Radar Retencao Comercial 2026-12-07.md](file:///E:/Agentes%20IA%20Monavi/05%20-%20Trabalho/Retencao%20Comercial%20Monavi/C%20-%20Pronto/Relatorio%20-%20Radar%20Retencao%20Comercial%202026-12-07.md)
