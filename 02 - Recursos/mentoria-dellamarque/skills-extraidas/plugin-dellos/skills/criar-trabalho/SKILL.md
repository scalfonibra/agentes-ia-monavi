---
name: criar-trabalho
description: Ative quando o humano pedir uma entrega curta, tarefa temporaria, investigacao, pacote, auditoria ou producao que merece rastro em `08 - Trabalho/`, mas ainda nao justifica projeto formal. Use tambem quando o agente identificar que a tarefa passa de conversa inline, mas nao exige fundacao propria.
---

# Criar Trabalho

## Por que existe

Nem tudo merece virar projeto. Trabalho curto precisa de casa simples para nao se perder, mas nao deve carregar o peso de Visao/Estrategia/Tatica propria.

Esta skill cria uma estrutura leve e promocionavel: se crescer, vira projeto sem retrabalho.

## Processo

### Passo 1 - Decidir se e trabalho ou projeto

SE a tarefa exige varias sessoes, muitas dependencias, decisao de fundacao ou entrega permanente:
  usar `criar-projeto`
SENAO SE e curta, concreta e ligada ao ciclo/projeto atual:
  seguir como trabalho curto
SENAO:
  alinhar expectativa antes

### Passo 2 - Criar estrutura

SE trabalho curto confirmado:
  criar `08 - Trabalho/Nome/`
  criar:
    - `Ancora - Nome.md`
    - `C - Em Producao/`
    - `D - Pronto/`
SENAO:
  nao criar

### Passo 3 - Escrever ancora

SE criando `Ancora - Nome.md`:
  registrar:
    - objetivo
    - contexto
    - fonte/ancora no ciclo, projeto ou pedido humano
    - entregaveis esperados
    - criterio de pronto
    - o que esta fora
SENAO:
  seguir

### Passo 4 - Executar ou preparar execucao

SE o trabalho pode ser feito agora:
  executar em `C - Em Producao/`
  mover resultado final para `D - Pronto/`
SENAO:
  registrar proximo passo na ancora

## Backstops

SE o trabalho crescer para 3 sessoes ou mais:
  propor promocao para projeto

SE o trabalho gerar ativo reutilizavel:
  propor mover ou copiar para `02 - Recursos/`

SE ja existe trabalho equivalente:
  retomar em vez de duplicar

## Limites

Nao cria fundacao propria. Se precisar de fundacao, usar `criar-projeto`.

## Politica de revisao

Revisar quando a anatomia de trabalho curto mudar.
