---
tags: club, skill, programacao, automacao, execucoes-agendadas
Data de Criacao: 2026-07-27
Ultima Atualizacao: 2026-07-27
connects_to:
  - {doc: 'SKILL.md', why: 'Define o processo que esta skill executa'}
---

SE instalar a skill Programar Execuções no agente:
  ler este guia antes de usar a skill
SENÃO:
  nenhuma ação necessária

> Escopo: instalação e uso da skill Programar Execuções para alunos do Club | não cobre a criação de automações internas da FoodGrowth nem configuração de APIs.

# Programar Execuções

Essa skill faz o seu agente programar uma tarefa para rodar sozinha no horário que você definir. Pode ser uma vez só ou uma rotina recorrente.

## Como instalar

1. Descompacte este arquivo.
2. Coloque a pasta `programar-execucoes/` dentro da pasta de skills do agente que você usa.
3. Abra o seu agente nesse computador ou VPS e peça: `quero programar uma execução`.

Se você não souber qual é a pasta de skills, não tente adivinhar. Peça ao próprio agente para instalar a pasta descompactada no lugar certo.

## Como usar

Diga o resultado e o momento. Por exemplo:

- `Quero programar uma execução para me lembrar de revisar os pedidos hoje às 19h.`
- `Todo dia às 7h, quero que você analise as mensagens novas e me traga o que precisa de resposta.`
- `Pausa a rotina de resumo diário.`
- `O que está agendado?`

A skill descobre sozinha o sistema operacional, a pasta de Recursos e qual agente está aberto. Você não precisa saber se é cron, Linux, Codex, Claude ou outro detalhe técnico.

## O que ela faz

- cria tarefas únicas ou recorrentes;
- guarda cada execução em `Recursos/Execuções Agendadas/` no seu ambiente;
- usa o agendador nativo do computador ou VPS;
- quando a tarefa precisa pensar, usa o agente já autenticado no seu ambiente, sem API nem chave nova;
- permite listar, pausar, reativar, editar e cancelar as rotinas criadas.

## O que você precisa

- um agente de terminal instalado e autenticado no computador ou VPS onde a tarefa vai rodar;
- o computador ou VPS ligado no horário programado.

> A skill não guarda senha, token ou chave no arquivo da execução. Também não executa tarefa atrasada sem uma regra explícita para isso.

---

*Construída ao vivo no Club. by Dellamarque.*
