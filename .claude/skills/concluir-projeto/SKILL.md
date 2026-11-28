---
name: concluir-projeto
description: Ative quando o humano disser "projeto concluido", "finaliza o projeto", "fecha o projeto", "arquiva o projeto", "encerra o projeto", ou quando os Gaps de um projeto ficarem vazios e houver decisao de encerramento formal. Roda o checklist, emancipa ativos reutilizaveis, arquiva em `06 - Arquivados/Projetos Concluidos/` e atualiza o indice. Nao use para pausa temporaria, nem para fechar um trabalho (use concluir-trabalho).
---

# Concluir Projeto

## Por que existe

Projeto sem fechamento fica aberto para sempre. Concluir e verificar, tirar da pasta de producao o que serve alem do projeto, arquivar o resto e atualizar o indice do sistema.

O projeto acaba quando os Gaps ficam vazios, pelo criterio de fim escrito no Destino Desejado dele (documento 1).

## Processo

### Passo 1 - Localizar o projeto

```
SE concluindo projeto:
  localizar em `04 - Projetos/` (projeto da versao 3: `06 - Projetos/`)
  confirmar o nome se houver ambiguidade
SENAO:
  nenhuma acao necessaria
```

### Passo 2 - Conferir o fim pelos Gaps

```
SE o projeto foi encontrado:
  ler `A - Fundacao/1 - Destino Desejado do <Nome>.md`: tem criterio de fim escrito?
    SE nao -> PARAR; escrever o criterio com o humano antes de seguir
  ler `3 - Gaps do <Nome>.md`: para cada gap, a medida de hoje (com fonte) mostra que ele fechou?
    SE algum gap nao fechou -> listar o que falta; perguntar se corrige antes ou arquiva com pendencia declarada
  a declaracao de que os Gaps ficaram vazios e conferida por quem nao conduziu o projeto
    SE quem confere e quem conduziu -> trocar o conferente (outra pessoa ou subagente)
SENAO:
  listar os projetos disponiveis
```

### Passo 3 - Checklist de verificacao

```
SE os Gaps fecharam:
  checar:
    - `README.md` esta com status "concluido"
    - `A - Fundacao/Estado.json`: nenhuma entrega aberta
    - `C - Em Producao/`: nenhum trabalho em andamento (cada um fechado por `concluir-trabalho` ou movido)
    - `D - Pronto/`: o que ficou pronto esta conferido
    - pendencias declaradas
  SE algum item reprova:
    PARAR; listar o que falta
SENAO:
  seguir o Passo 2
```

### Passo 4 - Emancipar ativos

```
SE `B - Base/` ou `D - Pronto/` contem ativo reutilizavel alem deste projeto:
  propor mover ou copiar para `02 - Recursos/`
  pedir confirmacao nos casos ambiguos
SENAO:
  arquivar junto
```

### Passo 5 - Arquivar

```
SE o humano confirmou o fechamento e o checklist passou:
  mover o projeto para `06 - Arquivados/Projetos Concluidos/` (projeto da versao 3: `04 - Arquivados/Projetos Concluidos/`)
  atualizar `01 - Sistema/Estado.json` (tirar de `projetos.em_andamento`)
  atualizar `01 - Sistema/Mapa Fisico.md` se o projeto estava listado como destino estrutural
SENAO:
  listar o que falta
```

### Passo 6 - Fechar a memoria

```
SE o projeto deixou aprendizado reutilizavel:
  usar `curar-memoria` ou registrar no destino correto
SENAO:
  responder com o resumo do arquivamento
```

## Backstops

```
SE ha entregas abertas:
  perguntar se corrige antes ou arquiva com pendencia declarada
SE o destino de um ativo e ambiguo:
  nao mover sem perguntar
SE o projeto nao esta em `04 - Projetos/`:
  nao inventar caminho
```

## Limites

Nao encerra trabalho: trabalho se fecha com `concluir-trabalho`. Nao e para pausar projeto: pausa so muda o status no README.

## Politica de revisao

Revisar quando a anatomia de projeto ou de arquivo mudar.
