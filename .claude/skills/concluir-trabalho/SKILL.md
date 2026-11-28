---
name: concluir-trabalho
description: Ative quando um trabalho que JA TEM casa em `05 - Trabalho/` chega ao fim e precisa ser fechado: "fecha o trabalho Y", "conclui o trabalho Y", "o trabalho Y esta pronto", "encerra o trabalho". Confere o "Pronto quando" da ancora palavra por palavra, exige conferente que nao fez nem conduziu, registra o estado final e as provas na ancora, move o pronto para `C - Pronto/` e devolve a quem pediu. Nao ative para continuar ou retomar (conduzir-trabalho), fechar projeto (concluir-projeto) ou criar trabalho novo (criar-trabalho).
---

# Concluir Trabalho

Fecha um trabalho de `05 - Trabalho/` que ja tem casa. Seis passos, nesta ordem. Nada se apaga: o que ficou pronto fica em `C - Pronto/`; o que sai de vez vai para `06 - Arquivados/Lixeira/`.

## Passo 1 - Conferir o "Pronto quando"

Por que: "pronto" so vale se bate com o criterio escrito na ancora, palavra por palavra.

```
SE a ancora do trabalho nao tem "Pronto quando":
  PARAR; escrever o criterio com o dono antes de fechar
SE o criterio existe:
  conferir cada ponto contra o que existe de fato, guardando na pasta do trabalho o comando e a saida
  SE algum ponto nao bate -> nao fecha; o estado fica o real (observando, ligado, provado ou pausado)
  SE todos batem -> seguir ao Passo 2
SENAO:
  nenhuma acao necessaria
```

## Passo 2 - Conferente que nao fez nem conduziu

Por que: quem fez nao confere, e quem conduziu tambem nao.

```
SE o conferente e quem executou ou quem conduziu o trabalho:
  PARAR; escolher outro conferente
SE a ancora nomeia o conferente (campo `Confere`):
  usar o nomeado
SE ninguem esta livre para conferir:
  despachar a conferencia a um subagente que nao participou da producao; nunca conferir a si mesmo
SE o veredito e reprovado:
  devolver ao executor com o motivo; voltar ao Passo 1 depois da correcao
SENAO:
  seguir ao Passo 3
```

## Passo 3 - Registrar o estado final e as provas na ancora

Por que: a proxima sessao acha o estado na ancora, sem reler a conversa.

```
SE vai escrever o estado final:
  usar so: observando, ligado, provado, fechado; construindo ou sem comecar para o que nao rodou; pausado para o que parou
SE vai escrever "provado":
  escrever junto quem consome a peca, o numero medido e o que ficou fora (regra `ponto-de-verificacao`)
SE vai escrever "fechado":
  conferir que o resultado bate o "Pronto quando" palavra por palavra
  registrar na ancora: data, quem conferiu e o veredito, quem aceitou e os caminhos das provas
SE o trabalho mexe em dinheiro, cliente, seguranca ou direcao do negocio:
  "fechado" espera o sim do humano; ate la o estado fica "provado"
SENAO:
  nenhuma acao necessaria
```

## Passo 4 - Mover o pronto para `C - Pronto/`

```
SE uma peca foi aprovada no Passo 2:
  mover para `C - Pronto/` dentro da casa do trabalho
SE uma peca nao foi aprovada, ou o trabalho nao fecha:
  nao mover
SE uma peca vai sair de vez:
  nao apagar; mover para `06 - Arquivados/Lixeira/` e escrever o motivo na ancora
SENAO:
  nenhuma acao necessaria
```

## Passo 5 - Devolver a quem pediu

```
SE a ancora tem "Devolver para":
  entregar a devolucao a quem esta escrito, com: Resultado (a peca entregue), Prova (caminhos que sustentam), Criterios (o que foi aprovado) e Limite (o que nao foi medido)
SE a ancora nao tem "Devolver para":
  parar; perguntar ao dono quem recebe
SE vai apagar qualquer coisa (inclusive rotina ou sessao):
  pedir o sim do humano antes, com a lista do que sera apagado
SENAO:
  nenhuma acao necessaria
```

## Passo 6 - Atualizar o indice

```
SE o trabalho fechou:
  atualizar `01 - Sistema/Estado.json` (tirar de `trabalhos.em_andamento`)
  SE o trabalho gerou ativo reutilizavel -> propor mover ou copiar para `02 - Recursos/`
SENAO:
  nenhuma acao necessaria
```

## Falha e fallback

```
SE nao e possivel conferir uma parte do criterio:
  escrever "provado ate aqui", com o caminho verificado e o que ficou fora
  nunca dizer "fechado" com ressalva implicita
SE o trabalho pertence a um projeto e nao a esta casa:
  parar; isso e do dono do projeto (`concluir-projeto` quando o projeto todo fechar)
SENAO:
  nenhuma acao necessaria
```
