# Estado.json

SE lendo ou atualizando `01 - Sistema/Estado.json` ou o Estado de um projeto:
  tratar o Estado como indice vivo, nao como copia do conteudo
SENAO:
  nenhuma acao necessaria

> Escopo: papel do `01 - Sistema/Estado.json` e do Estado de projeto | nao guarda historico (isso e do diario) nem conteudo dos documentos

## Principios

- O Estado responde onde paramos, o que esta ativo, o que esta aberto e qual o proximo passo.
- O Estado aponta status e metadados; o conteudo real vive nos documentos `.md`.
- O diario guarda o historico; o Estado guarda a foto do agora.
- Se o Estado e o disco divergirem, ler os documentos reais e reconciliar.

## Campos do Estado macro

- `estrutura.versao` e `estrutura.pastas`: os nomes reais das pastas (importante em projeto que veio da versao 3)
- `personalizacao.status`: `pendente` ou `concluida`
- `sessao_corrente.ultima_acao` e `sessao_corrente.proximo_passo`
- `fundacao.destino_desejado`, `situacao_atual`, `gaps`, `caminho`, `sequencia`: status de cada documento (`rascunho` ou `vigente`)
- `marco`: descricao, criterio binario e se foi atingido
- `projetos.ativo_agora` e `projetos.em_andamento[]`
- `trabalhos.em_andamento[]`
- `compromissos_avulsos[]`

Estado antigo (versao 3) tem `visao`, `estrategia`, `ciclos[]`, `ciclo_ativo_agora` e `tatica`. Pode ser lido como esta. Nao apagar esses campos; acrescentar `fundacao` quando a migracao acontecer.

## Regra

SE concluiu uma transicao (documento fechado, projeto ou trabalho criado ou encerrado, Marco atingido):
  atualizar o Estado como indice
SENAO:
  nao poluir o Estado com detalhe operacional pequeno
