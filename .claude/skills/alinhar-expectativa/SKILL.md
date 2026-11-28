---
name: alinhar-expectativa
description: Ative quando o humano chega com pedido embolado, direcao ainda pouco clara, entrega mal definida, projeto sem contorno ou execucao por IA que precisa ser clareada antes de agir. Use para separar confirmado, inferido e aberto com poucas perguntas.
---

# Alinhar Expectativa

## Por que existe

Muita execucao erra porque comeca antes da pergunta certa. Esta skill clareia o pedido sem transformar tudo em burocracia.

O objetivo e sair com direcao suficiente para executar, criar projeto/trabalho ou decidir que falta fundamento.

## Processo

### Passo 1 - Separar camadas

SE ativada:
  escrever internamente tres blocos:
    - confirmado: o que o humano disse claramente
    - inferido: o que parece verdade, mas nao foi confirmado
    - aberto: o que bloqueia decisao ou execucao
SENAO:
  seguir

### Passo 2 - Checar o lugar no sistema

SE o pedido parece direcao macro:
  relacionar com as cinco perguntas (`03 - Crescimento/`): qual documento a decisao toca
SENAO SE parece frente com varias entregas:
  preparar para `criar-projeto`
SENAO SE parece entrega curta:
  preparar para `criar-trabalho`
SENAO:
  manter como conversa/execucao inline

### Passo 3 - Perguntar pouco

SE ha bloqueios:
  fazer no maximo 3 perguntas
  priorizar perguntas que mudam a acao
SENAO:
  devolver entendimento e proximo passo

### Passo 4 - Fechar alinhamento

SE humano respondeu:
  atualizar confirmado/inferido/aberto
  recomendar uma rota:
    - executar agora
    - criar trabalho
    - criar projeto
    - tensionar decisao
    - levantar contexto
SENAO:
  nao fingir clareza

## Backstops

SE a pergunta nao muda a acao:
  nao perguntar

SE ha risco alto de executar errado:
  bloquear execucao ate clarear

SE o humano quer velocidade:
  propor caminho minimo seguro

## Limites

Nao substitui decisao de direcao profunda. Use `tensionar-decisao` quando o problema for escolher entre caminhos importantes.

## Politica de revisao

Revisar quando os tipos de entrada recorrentes mudarem.
