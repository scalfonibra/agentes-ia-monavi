---
tags: dellos, trabalho, monitoramento, cmv, dre, insumos, g07
Data de Criacao: 2026-12-07
Ultima Atualizacao: 2026-12-07
connects_to:
  - {doc: '03 - Crescimento/3 - Gaps.md', why: 'Endereca o gap G07 (controles e alertas proativos)'}
  - {doc: '03 - Crescimento/5 - Sequencia.md', why: 'Trabalho 7 da Fase 3 (Etapa 7)'}
  - {doc: '04 - Projetos/Projeto - Biblia Monavi e Gestao Certa/B - Base/Pagina 3 - Livros VII a IX.md', why: 'Cobre Livro IX Capitulos 1 e 2'}
---

SE retomando ou consultando o monitoramento proativo da Pizzaria Monavi:
  ler esta ancora e o ultimo relatorio em `C - Pronto/` antes de propor ajustes
SENAO:
  nenhuma acao necessaria

> Escopo: motor determinístico de leitura financeira/insumos (`02 - Recursos/scripts/alerta_proativo_monavi.py`), skills `.claude/skills/alerta-proativo-monavi/` e `.claude/skills/atualizar-insumos-monavi/`, e relatórios em `C - Pronto/` | estritamente somente leitura.

# Ancora — Inteligencia Proativa Monavi

## Objetivo

Manter leitura semanal e sob demanda de margem por canal (`CardápioWeb`, `iFood`, `99Food`), pedidos no vermelho, benchmarks da DRE, cotações de insumos e pagamentos a fornecedores sem desperdiçar tokens nem tocar na produção antes da aprovação do Leonardo (fecha `G07`).

- **Para quem:** Leonardo (dono da Pizzaria Monavi) e Operador principal T3.
- **Pronto quando:** motor validado em 1º ciclo real contra o banco da VPS (`mode=ro`) batendo a Prova dos Nove da DRE, 2 skills no núcleo único ativas, agendamentos Windows + T3 Code configurados e parecer aprovado por auditor independente.

## Contexto e fontes

- **Motor:** `02 - Recursos/scripts/alerta_proativo_monavi.py` (usa diretamente `canal_financeiro_service.py`, `dre_service.py` e `fichas_service.py` do ERP Gestão Certa em `E:\Banco de Dados Monavi\app\backend`).
- **Skills:** `.claude/skills/alerta-proativo-monavi/SKILL.md` e `.claude/skills/atualizar-insumos-monavi/SKILL.md`.
- **Caderno de apoio (NotebookLM):** [`Mentoria Dellamarque - FoodGrowth (Monavi)`](https://notebook.google.com/notebook/9971f657-601c-458a-856e-6c7ad45e414f) (interface web oficial na conta `pizzariamonavi@gmail.com`).

## O que falta / Caminho

| Frente | Entrega | Critério binário |
|---|---|---|
| Motor proativo | Script único `alerta_proativo_monavi.py` (semanal + insumos + fornecedores) | Roda com exit 0 em cópia isolada sem sobrar pasta em `%TEMP%` |
| Skills no núcleo | `alerta-proativo-monavi` e `atualizar-insumos-monavi` | Presentes em `.claude/skills/` com travas de leitura pura |
| 1º ciclo real | `C - Pronto/Relatorio - Alerta Proativo 2026-12-07.md` | DRE Nov/26 bate exatamente (`CMV R$ 34.171,11`, `4.4 R$ 3.526,00`, `Lucro Líquido R$ 19.746,81` após importação Rede/iFood de 07/12 13:00) |
| Rotinas autorizadas | Backup off-site diário `07:00` + T3 semanal + régua `7/15/30d` | Todas ativas e verificadas via `Get-ScheduledTask` / `list_scheduled_tasks` |

## Tamanho combinado

- **Janela:** 1 dia (`2026-12-07`).
- **Pronto quando:** todas as 4 linhas acima verificadas e aprovadas pelo auditor independente (`flash`).
