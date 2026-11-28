---
tags: arquitetura, sistema
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-27
---

SE criando ou reorganizando qualquer componente do sistema:
  consultar este documento antes de criar
SENAO:
  seguir

> Escopo: como o workspace se organiza (pastas, gavetas e fronteiras) | nao guarda estado nem historico

# Arquitetura

## Pastas principais

- `01 - Sistema/`: governanca, estado, diario, usuario, constituicao e mapa.
- `02 - Recursos/`: ativos reutilizaveis.
- `03 - Crescimento/`: os cinco documentos da empresa (as cinco perguntas).
- `04 - Projetos/`: projetos, cada um com fundacao propria.
- `05 - Trabalho/`: trabalhos, cada um com uma ancora.
- `06 - Arquivados/`: material encerrado.

## As cinco perguntas

Tudo, em todo nivel, se resume a cinco perguntas: o que eu quero; onde estamos; o que falta; qual caminho; em que ordem.

- A empresa responde com cinco documentos numerados em `03 - Crescimento/`.
- O projeto responde com os mesmos cinco documentos em `A - Fundacao/`.
- O trabalho nao ganha cinco arquivos: a `Ancora - <Nome>.md` responde as cinco perguntas como secoes.

## Anatomia de projeto

```text
Projeto - Nome/
|-- README.md
|-- A - Fundacao/     os cinco documentos e o Estado.json (prateleira)
|-- B - Base/         consulta que alimenta a producao (prateleira)
|-- C - Em Producao/  trabalhos em execucao (esteira)
|-- D - Pronto/       peca finalizada (esteira)
`-- E - Arquivo/      saiu de uso (esteira)
```

## Anatomia de trabalho

```text
05 - Trabalho/Nome/
|-- Ancora - Nome.md
|-- A - Insumos/      material que entra
|-- B - Em Produção/  pecas em construcao
`-- C - Pronto/       pecas conferidas
```

Trabalho de um projeto existente nasce em `C - Em Producao/` do proprio projeto, com as mesmas tres gavetas.

## Regra de promocao

SE trabalho ganha duracao, dependencia, varias entregas ou precisa dos cinco documentos proprios:
  propor promocao a projeto ao humano; duracao sozinha nao promove
  na promocao, `A - Insumos` vira `B - Base`, `B - Em Produção` vira `C - Em Producao`, `C - Pronto` vira `D - Pronto`, e a ancora alimenta `A - Fundacao`
SENAO:
  manter como trabalho
