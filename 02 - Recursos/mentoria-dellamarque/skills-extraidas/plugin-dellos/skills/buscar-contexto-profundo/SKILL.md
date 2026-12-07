---
name: buscar-contexto-profundo
description: Ative quando o trabalho exigir investigacao ampla em varios arquivos, historico, documentos conectados ou comparacao de fontes internas. Nao use para busca pontual que cabe em 1-3 arquivos.
---

# Buscar Contexto Profundo

## Por que existe

Responder sobre sistema sem ler o sistema gera chute. Esta skill organiza busca ampla quando o contexto esta espalhado.

## Processo

### Passo 1 - Formular pergunta de busca

SE o pedido estiver amplo:
  reescrever em uma pergunta investigavel
  listar palavras-chave, caminhos provaveis e criterio de resposta
SENAO:
  fazer busca pontual fora desta skill

### Passo 2 - Mapear fontes

SE ha caminhos provaveis:
  usar `rg --files`, `find` ou lista de diretorios para mapear candidatos
SENAO:
  buscar por palavras-chave com `rg`

### Passo 3 - Ler fontes principais

SE encontrou documentos relevantes:
  ler os arquivos principais antes de concluir
  seguir referencias ou caminhos citados quando forem essenciais
SENAO:
  declarar lacuna

### Passo 4 - Montar resposta

SE ha evidencia suficiente:
  responder com:
    - conclusao
    - evidencias por arquivo
    - incertezas
    - proximo passo recomendado
SENAO:
  explicar o que foi buscado e o que faltou

## Backstops

SE a busca retornar resultado demais:
  estreitar por caminho, extensao ou data
SENAO:
  seguir

SE encontrar conflito entre fontes:
  apontar conflito e priorizar a fonte mais canonica ou mais recente
SENAO:
  seguir

