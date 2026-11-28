---
name: curar-memoria
description: Ative quando precisar criar, limpar, atualizar ou consolidar memoria estatica do agente em `.claude/memory/`; quando aprendizado reutilizavel nao pertence ao diario; ou quando um topico virou rule, skill ou documento estrutural.
---

# Curar Memoria

## Por que existe

Memoria estatica e indice, nao deposito. O que aconteceu vai para diario. O que fazer agora vai para Estado. O que o agente precisa lembrar em sessoes futuras vai para `.claude/memory/`.

## Processo

### Passo 1 - Decidir se e memoria estatica

SE a informacao e historico:
  mandar para diario
SENAO SE e tarefa ou proximo passo:
  mandar para Estado
SENAO SE e preferencia do humano:
  usar `registrar-usuario`
SENAO SE e aprendizado reutilizavel do agente:
  seguir
SENAO:
  nao salvar

### Passo 2 - Garantir estrutura

SE `.claude/memory/MEMORY.md` nao existir:
  criar indice curto
SE `.claude/memory/Topicos/` nao existir:
  criar pasta
SENAO:
  seguir

### Passo 3 - Escolher destino

SE o aprendizado cabe em 1-3 linhas:
  atualizar `MEMORY.md`
SENAO:
  criar ou atualizar topico em `.claude/memory/Topicos/<tema>.md`
  deixar ponteiro curto em `MEMORY.md`

### Passo 4 - Limpar duplicatas

SE conteudo ja virou rule, skill, CLAUDE.md ou documento estrutural:
  remover da memoria ativa e apontar para o novo dono
SENAO:
  manter

## Backstops

SE nao houver origem clara:
  nao gravar como verdade
SENAO:
  registrar origem curta

