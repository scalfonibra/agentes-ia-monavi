# Gates de Transicao

SE uma camada esta prestes a avancar para outra:
  rodar estes gates
SENAO:
  nenhuma acao necessaria

> Escopo: protecao contra pular fundamento, contaminar camada e deixar artefato pronto no lugar errado.

## Gate 1 - Olhar para cima

SE apareceu algo que muda a camada acima:
  parar
  subir para a camada acima
  atualizar ou pedir decisao humana
SENAO:
  seguir

## Gate 2 - Ancoragem

SE o que foi produzido nao se conecta com a fonte que deveria governar:
  corrigir antes de apresentar como pronto
SENAO:
  seguir

## Gate 3 - Reconciliacao

SE a mudanca afeta outras camadas, projetos, memoria ou rules:
  listar impactos
  resolver os obvios
  pedir decisao humana nos ambiguos
SENAO:
  seguir

## Gate 4 - Promocao

SE artefato ficou pronto:
  mover para a casa certa:
    - projeto formal: `06 - Projetos/Projeto - Nome/`
    - trabalho curto: `08 - Trabalho/Nome/`
    - entrega pronta: `D - Pronto/`
    - ativo reutilizavel: `02 - Recursos/`
    - descarte/legado: `04 - Arquivados/`
SENAO:
  seguir

## Bloqueios

SE gate bloquear:
  nao avancar fingindo pronto
  explicar o motivo em linguagem simples
  resolver ou pedir decisao
