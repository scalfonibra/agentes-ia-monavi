---
tags: mapa-fisico, sistema
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-27
---

SE precisando decidir onde criar, mover ou procurar algo:
  consultar este mapa antes de criar
SENAO:
  seguir

> Escopo: indice fisico do workspace e destino de cada tipo de coisa | nao lista arquivo por arquivo

# Mapa Fisico

## Destinos por tipo de coisa

| Tipo | Destino | Skill que cria |
|---|---|---|
| Governanca viva (estado, diario, usuario) | `01 - Sistema/` | `iniciar-sessao`, `fechar-sessao` |
| Cinco documentos da empresa | `03 - Crescimento/` | `iniciar-sessao` |
| Projeto | `04 - Projetos/Projeto - Nome/` | `criar-projeto` |
| Trabalho | `05 - Trabalho/Nome/` | `criar-trabalho` |
| Ativo reutilizavel | `02 - Recursos/` | `concluir-projeto`, `concluir-trabalho` |
| Projeto concluido | `06 - Arquivados/Projetos Concluidos/` | `concluir-projeto` |
| Descarte (nada se apaga) | `06 - Arquivados/Lixeira/` | `concluir-trabalho` |
| Skill | `.claude/skills/` | `criar-skill` |
| Memoria do agente | `.claude/memory/` | `curar-memoria` |

## Antes de criar

SE existe lugar canonico na tabela:
  usar o lugar canonico
SENAO:
  perguntar ao humano onde deve morar, e so depois acrescentar uma linha nesta tabela

## Nomes de pasta da versao 3

Projeto que veio da versao 3 pode ter `04 - Arquivados`, `05 - Crescimento`, `06 - Projetos` e `08 - Trabalho`. Os nomes reais estao em `01 - Sistema/Estado.json`, campo `estrutura.pastas`. Nao renomear sem pedido do humano.
