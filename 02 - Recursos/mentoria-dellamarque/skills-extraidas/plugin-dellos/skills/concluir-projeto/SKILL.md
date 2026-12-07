---
name: concluir-projeto
description: Ative quando o humano disser "projeto concluido", "finaliza o projeto", "fecha o projeto", "arquiva o projeto", "encerra o projeto" ou quando todas as entregas de um projeto estiverem prontas e houver decisao de encerramento formal. Nao use para pausa temporaria.
---

# Concluir Projeto

## Por que existe

Projeto sem fechamento vira coisa aberta para sempre. Concluir e verificar, emancipar ativos reutilizaveis, arquivar o que acabou e atualizar o indice do sistema.

## Processo

### Passo 1 - Localizar projeto

SE concluindo projeto:
  localizar em `06 - Projetos/`
  confirmar nome se houver ambiguidade
SENAO:
  seguir

### Passo 2 - Verificar pendencias

SE projeto encontrado:
  checar:
    - `README.md`
    - `Estado.json`
    - `A - Fundacao/`
    - `C - Em Producao/`
    - `D - Pronto/`
    - pendencias declaradas
SENAO:
  listar projetos disponiveis

### Passo 3 - Emancipar ativos

SE `B - Base/` ou `D - Pronto/` contem ativo reutilizavel alem do projeto:
  propor mover ou copiar para `02 - Recursos/`
  pedir confirmacao nos casos ambiguos
SENAO:
  arquivar junto

### Passo 4 - Arquivar

SE humano confirmou fechamento e checklist esta aceitavel:
  mover para `04 - Arquivados/Projetos Concluidos/`
  atualizar `01 - Sistema/Estado.json`
  atualizar `01 - Sistema/Mapa Fisico.md` se o projeto estava listado como ativo
SENAO:
  listar o que falta

### Passo 5 - Fechar memoria

SE projeto deixou aprendizados reutilizaveis:
  usar `curar-memoria` ou registrar no destino correto
SENAO:
  responder com resumo do arquivamento

## Backstops

SE ha entregas abertas:
  perguntar se corrige antes ou arquiva com pendencia declarada

SE destino de ativo e ambiguo:
  nao mover cegamente

SE projeto nao esta em `06 - Projetos/`:
  nao inventar caminho

## Limites

Nao encerra trabalho curto; trabalho curto pode ser movido para `D - Pronto/` ou arquivado conforme contexto.

## Politica de revisao

Revisar quando a anatomia de projeto ou arquivo mudar.
