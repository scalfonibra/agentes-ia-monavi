---
name: escrever-prompt-goal
description: Ative quando o humano pedir "cria um goal", "monta o briefing", "transforma isso em prompt", "faz um contrato para agente", "prompt mestre", "goal para subagentes" ou quando o pedido exigir execucao autonoma com criterio binario de conclusao.
---

# Escrever Prompt Goal

## Por que existe

Pedido solto nao e contrato de execucao. Um agente autonomo precisa saber objetivo, fontes, restricoes, entregaveis e criterio binario de pronto.

Esta skill escreve o contrato. Ela nao executa o trabalho contratado.

## Processo

### Passo 1 - Capturar contexto

SE pedido veio de conversa, audio, notas ou briefing bruto:
  extrair:
    - contexto
    - objetivo
    - fontes obrigatorias
    - entregaveis
    - restricoes
    - riscos
    - criterio binario de pronto
    - resposta final esperada
SENAO:
  pedir o que falta

### Passo 2 - Mapear estado atual

SE ha arquivos ou trabalhos existentes:
  listar fontes da verdade
  declarar o que nao deve ser refeito
SENAO:
  declarar que e trabalho novo

### Passo 3 - Escrever contrato

SE contexto suficiente:
  escrever objetivo com verbo concreto
  declarar entregaveis com path, conteudo minimo e criterio de pronto
  declarar "fora de escopo"
  declarar verificacao final
SENAO:
  perguntar antes

### Passo 4 - Gerar prompt curto

SE contrato longo existe:
  entregar prompt curto que aponta para o contrato e resume objetivo
SENAO:
  entregar prompt completo em bloco unico

## Backstops

SE criterio nao e binario:
  reescrever ate virar verdadeiro/falso

SE briefing permite concluir com placeholder:
  adicionar proibicao explicita

SE subagentes forem usados:
  dividir por responsabilidades sem sobrepor escrita

## Limites

Nao cria skill, nao executa o goal e nao decide estrategia. Use `criar-skill`, execucao normal ou `tensionar-decisao`.

## Politica de revisao

Revisar quando o formato de goals ou subagentes mudar.
