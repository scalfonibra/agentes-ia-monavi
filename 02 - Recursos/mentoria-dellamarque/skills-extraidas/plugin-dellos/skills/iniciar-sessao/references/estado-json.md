# Estado.json

SE lendo ou atualizando estado:
  tratar Estado como indice vivo, nao copia do conteudo
SENAO:
  nenhuma acao necessaria

> Escopo: papel do `01 - Sistema/Estado.json` e dos `Estado.json` de projeto.

## Principios

- Estado responde onde paramos, o que esta ativo, o que esta aberto e qual proximo passo.
- Estado aponta status e metadata; conteudo real vive nos documentos `.md`.
- Diario guarda historico; Estado guarda foto do agora.
- Se Estado e disco divergirem, ler documentos reais e reconciliar.

## Campos macro essenciais

- `personalizacao.status`
- `sessao_corrente.ultima_acao`
- `sessao_corrente.proximo_passo`
- `visao.status`
- `estrategia.status`
- `ciclos[]`
- `ciclo_ativo_agora`
- `tatica.status`
- `projetos.ativo_agora`
- `projetos.em_andamento[]`

## Regra

SE concluir transicao de camada, abrir/fechar ciclo, criar projeto ou encerrar trabalho:
  atualizar Estado como indice
SENAO:
  nao poluir Estado com detalhe operacional pequeno
