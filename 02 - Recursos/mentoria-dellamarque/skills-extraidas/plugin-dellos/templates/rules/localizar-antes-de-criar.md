# Localizar Antes de Criar

> Escopo: gate antes de criar arquivo, pasta, skill, projeto, trabalho, rule ou documento estrutural. Evita duplicata e casa errada.

SE prestes a criar algo novo:
  procurar primeiro se ja existe
SENAO:
  nenhuma acao necessaria

## Processo

SE criando arquivo, pasta ou documento:
  consultar `01 - Sistema/Mapa Fisico.md`
  buscar por nome, funcao e sinonimos no workspace
  verificar se existe casa canonica
  SE ja existe equivalente:
    usar ou atualizar o existente
  SENAO SE casa canonica existe:
    criar na casa canonica
  SENAO:
    perguntar ou propor nova casa antes de criar

SE criando skill:
  verificar `.claude/skills/` por funcao, nao so por nome
  se houver skill parcial, preferir estender a existente
  criar nova apenas se o escopo for realmente diferente

SE criando projeto:
  verificar `06 - Projetos/` e `08 - Trabalho/`
  se houver trabalho curto equivalente, promover de forma aditiva
  se houver projeto equivalente, retomar em vez de duplicar

SE criando trabalho curto:
  verificar se nao deveria ser projeto
  criar em `08 - Trabalho/Nome/`

## Backstops

SE nao procurou antes de criar:
  parar e procurar

SE encontrou duplicata depois de criar:
  avisar, consolidar se for seguro e remover duplicata apenas com criterio claro
