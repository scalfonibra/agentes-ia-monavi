---
name: registrar-usuario
description: Ative quando o humano declarar preferencia persistente, forma de trabalho, tom, limite, nao negociavel, padrao de decisao, ou quando a primeira sessao precisar criar/atualizar `01 - Sistema/Usuario.md`.
---

# Registrar Usuario

## Por que existe

Sistema bom aprende como trabalhar com o humano. Mas memoria ruim vira contaminacao. Esta skill registra preferencias persistentes sem transformar ruido de conversa em regra.

## Processo

### Passo 1 - Classificar

SE o humano declarou explicitamente uma preferencia persistente:
  registrar como fato
SENAO SE voce inferiu um padrao:
  registrar como candidato, nao como verdade
SENAO:
  nao registrar

### Passo 2 - Garantir arquivo

SE `01 - Sistema/Usuario.md` nao existir:
  criar com secoes:
    - Identidade
    - Como prefere conversar
    - Como prefere decidir
    - Como quer que a IA execute
    - Nao negociaveis
    - Candidatos a memoria
SENAO:
  ler antes de editar

### Passo 3 - Escrever

SE for fato explicito:
  inserir na secao adequada com origem `[usuario]`
SENAO SE for inferencia:
  inserir em `Candidatos a memoria` com origem e motivo
SENAO:
  nenhuma escrita

### Passo 4 - Responder

SE registrou:
  dizer o que entrou e onde
SENAO:
  dizer que nao registrou por nao ser persistente

## Backstops

SE o conteudo for segredo, dado sensivel ou informacao delicada:
  pedir confirmacao explicita antes de salvar
SENAO:
  seguir

