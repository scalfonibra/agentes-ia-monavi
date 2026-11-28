SE prestes a criar arquivo, pasta, skill, rule, projeto, trabalho, documento ou qualquer peca que nao existia antes:
  aplicar este gate antes de criar
SENAO (editando arquivo existente, lendo sem criar):
  nenhuma acao necessaria

> Escopo: gate de organizacao antes de criar peca nova (procurar, achar a casa, declarar o tamanho) | nao cobre como criar cada tipo (cada skill criadora tem o proprio processo)

# Localizar Antes de Criar

Depender de lembrar de procurar antes de criar e apostar contra o tempo: memoria falha e a bagunca vence. Por isso o gate vive numa rule, que o agente le sempre.

## Processo

```
SE prestes a criar peca nova:
  Passo 0 - e Direcao ou Producao?
    SE e so pensar, decidir ou alinhar -> nao abre pasta; vive na conversa e no diario; o gate acaba aqui
    SE vai produzir artefato que dura -> seguir
    SE o humano nomeou `trabalho` ou `projeto` -> respeitar a natureza nomeada
  Passo 1 - classificar o tipo: arquivo, pasta, skill, rule, projeto, trabalho, documento, memoria
  Passo 2 - consultar `01 - Sistema/Mapa Fisico.md`, tabela "Destinos por tipo de coisa"
    SE o tipo existe na tabela -> usar o destino e a skill criadora indicados
    SE o tipo nao existe -> PARAR; perguntar ao humano onde deve morar; acrescentar a linha no Mapa antes de criar
  Passo 3 - procurar equivalente por nome, funcao e sinonimos
    SE existe -> usar ou atualizar o existente
    SE nao -> seguir
  Passo 4 - acionar a skill criadora quando houver:
    skill -> `criar-skill`; projeto -> `criar-projeto`; trabalho -> `criar-trabalho`
SENAO:
  nenhuma acao necessaria
```

## Gate de tamanho na entrada

Construcao aberta sem tamanho declarado incha ate engolir o tempo disponivel. A trava age na entrada, nao na saida.

```
SE a peca nova consome dias (projeto, trabalho, skill, automacao):
  o contrato de tamanho existe? (1: cabe em quantos dias; 2: qual o criterio de pronto, de sim ou nao)
    SE nao -> perguntar as duas coisas ao humano ANTES de criar
    SE sim -> registrar o contrato na ancora, README ou Estado da peca ao nascer
SENAO (nota, documento pontual, edicao pequena):
  seguir sem contrato de tamanho

SE executando uma construcao E aparece trabalho fora do contrato de tamanho:
  mover o excedente para a lista de construcao futura (`05 - Trabalho/Fila de Construcao.md`, criada na primeira vez que for preciso), como peca propria, com contrato proprio
  nao esticar a janela nem o criterio de pronto da peca atual
  SE o excedente envolve dinheiro, algo sem volta ou muda o que foi prometido a um cliente:
    levar ao humano com recomendacao
SENAO:
  seguir dentro do contrato
```

## Backstops

```
SE criou sem procurar antes:
  parar e procurar agora
SE achou duplicata depois de criar:
  avisar o humano; consolidar so se for seguro; remover a duplicata so com criterio claro
SENAO:
  nenhuma acao necessaria
```
