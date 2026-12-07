---
name: criar-projeto
description: Ative quando o humano pedir "novo projeto", "cria projeto", "abre um projeto para X", "vamos montar X" ou quando uma frente de trabalho exigir varias sessoes, fundacao propria, varias entregas ou rastreio em `06 - Projetos/`. Tambem ativa quando um trabalho curto em `08 - Trabalho/` precisa virar projeto.
---

# Criar Projeto

## Por que existe

Projeto nasce quando o trabalho ja nao cabe como conversa solta nem trabalho curto. Ele precisa de casa, fundacao, estado, entregas e fechamento.

Esta skill cria a casca sem inventar a fundacao. A fundacao vem de `iniciar-sessao`, ancorada na Visao, Estrategia, Ciclo e Tatica.

## Processo

### Passo 1 - Verificar se ja existe

SE criando projeto:
  procurar em `06 - Projetos/` e `08 - Trabalho/`
  SE projeto equivalente ja existe:
    retomar projeto existente
  SENAO SE trabalho curto equivalente existe:
    promover de forma aditiva
  SENAO:
    seguir

### Passo 2 - Confirmar ancora

SE projeto nasce de Tatica, Ciclo, Estrategia ou demanda externa:
  registrar qual e a ancora
  SE ancora estiver confusa:
    usar `alinhar-expectativa`
SENAO:
  perguntar ao humano por que este projeto existe

### Passo 3 - Criar casca

SE nome e ancora estao claros:
  criar `06 - Projetos/Projeto - Nome/`
  criar gavetas:
    - `A - Fundacao/`
    - `B - Base/`
    - `C - Em Producao/`
    - `D - Pronto/`
    - `E - Arquivo/`
  criar `README.md`
  criar `Estado.json`
SENAO:
  nao criar pasta ainda

### Passo 4 - Abrir fundacao

SE casca foi criada:
  acionar `iniciar-sessao` com contexto do projeto
  preencher em `A - Fundacao/`:
    - `Visao.md`
    - `Estrategia.md`
    - `Tatica.md`
SENAO:
  seguir

### Passo 5 - Registrar

SE projeto nasceu:
  atualizar `01 - Sistema/Estado.json` como indice
  atualizar `01 - Sistema/Mapa Fisico.md` se o projeto virou destino estrutural
  responder com caminho do projeto e proximo passo
SENAO:
  explicar bloqueio

## Promocao de trabalho curto

SE `08 - Trabalho/Nome/` virou projeto:
  mover para `06 - Projetos/Projeto - Nome/`
  preservar `C - Em Producao/` e `D - Pronto/`
  adicionar `A - Fundacao/`, `B - Base/` e `E - Arquivo/`
  transformar `Ancora - Nome.md` em insumo da fundacao
  rodar `iniciar-sessao` para completar V/E/T
SENAO:
  seguir fluxo normal

## Backstops

SE nao ha nome claro:
  perguntar antes de criar

SE nao ha ancora:
  nao criar projeto solto; alinhar primeiro

SE pasta ja existe:
  nao sobrescrever

## Limites

Nao cria skill, nao fecha projeto e nao resolve crise estrutural sozinho. Use `criar-skill`, `concluir-projeto` ou `resolver-definitivo` nesses casos.

## Politica de revisao

Revisar quando a anatomia de projeto, ciclo ou Estado mudar.
