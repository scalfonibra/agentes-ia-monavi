---
name: priorizar-tarefas
description: Ative quando o humano quiser ordenar as atividades dele, decidir o que fazer primeiro dentro de tudo que esta na fila. Frases tipicas "prioriza", "prioriza minha lista", "me ajuda a ordenar", "o que faco primeiro", "por onde comeco", "coloca em ordem". Ative tambem quando o humano jogar uma lista ou um monte de tarefas e faltar ordem. Le a lista crua, ancora no Marco da `5 - Sequencia`, aplica cinco regras de priorizacao, decide a ordem junto com o humano e reescreve a lista ordenada. Nao ative para executar as tarefas, nem para decidir o Marco.
---

# Priorizar Tarefas

## Por que existe

Sob o peso de tudo junto, a pessoa trata as atividades como se fossem iguais, desce a lista na ordem em que aparecem e gasta o dia no que parece produtivo em vez do que move o resultado. Priorizar no impulso repete o erro. Priorizar por um filtro fixo, ancorado no Marco vigente, corrige.

A skill pega a lista crua, passa cada item pelas cinco regras e devolve a ordem. A decisao final e sempre do humano.

## Passo 1 - Carregar a lista e o foco

Priorizar sem saber o foco vigente e ordenar no vacuo: o que conta como prioridade muda com o Marco.

```
SE ativada:
  achar a lista: `05 - Trabalho/Lista de Atividades.md` se existir; senao, a lista que o humano colou na conversa
  ler `03 - Crescimento/5 - Sequencia.md`: o Marco (valor e prazo) e os trabalhos que "movem o numero" hoje
  ler `03 - Crescimento/1 - Destino Desejado.md`, secao Nao negociaveis: nada da lista pode feri-los
  SE a lista esta vazia ou nao existe -> avisar o humano e parar
  SE o Marco ainda e rascunho -> avisar que a ordem vai ser provisoria e seguir
SENAO:
  nenhuma acao necessaria
```

## Passo 2 - Classificar cada item pelas cinco regras

```
PARA cada item da lista, aplicar nesta hierarquia:
  Regra 1 - Move o Marco vigente? SE sim -> topo
  Regra 2 - Esta sangrando ou compondo agora (perda a cada hora)? SE sim -> antes de prazo fixo que nao piora esperando
  Regra 3 - Tem gente bloqueada esperando (cliente pagou, alguem depende)? SE sim -> antes do que o humano controla sozinho
  Regra 4 - E melhoria (nao sangra, ninguem espera)? SE sim -> por ultimo
  Regra 5 - Ja esta em andamento (venda ou conversa rolando)? SE sim -> nao e tarefa; vai para "Fora da lista"
  item de organizar, mapear ou preparar sem entrega hoje:
    SE alimenta uma decisao ou entrega concreta -> classificar pelo que destrava
    SE e organizar por organizar -> sinalizar e jogar para baixo
  SE nao deu para classificar um item -> fazer UMA pergunta curta sobre aquele item; nao chutar e nao perguntar item por item
```

## Passo 3 - Propor a ordem e decidir junto

```
montar a ordem a partir da classificacao
apresentar a ordem proposta; o porque de cada posicao vai na conversa, nunca na lista final
SE o humano reordena ou discorda:
  aceitar a ordem dele
  SE a mudanca revela um padrao que as cinco regras nao capturam -> anotar para ele decidir depois se vira regra nova
SENAO:
  seguir para o Passo 4
```

## Passo 4 - Reescrever a lista limpa

```
SE o humano aprovou a ordem:
  reescrever a lista (no arquivo, se ela vive em arquivo) assim:
    linha de topo: "FOCO: <Marco vigente> - <o que move o numero>"
    lista numerada 1..N, cada atividade na sua linha, com o detalhe do texto original preservado (nao aglutinar)
    secao "Fora da lista (em andamento, nao e tarefa):" com os itens da Regra 5
    sem etiqueta de porque e sem "quem faz"
  mostrar o mesmo conteudo no chat
SENAO:
  nao gravar; aguardar o aval
```

## Backstops

```
SE a ordem final poe uma melhoria (Regra 4) acima do que move o Marco (Regra 1) sem o humano ter pedido:
  sinalizar o conflito antes de gravar; pode ser fuga
SE a lista tem item ja em andamento tratado como tarefa:
  mover para "Fora da lista"
SENAO:
  nenhuma acao necessaria
```

## Limites

Cobre ordenar e reescrever a lista. Nao executa as atividades, nao agenda execucao automatica e nao define o Marco: so le o que esta em `5 - Sequencia`.

## Politica de revisao

Revisar quando o humano reordenar propostas de um jeito que as cinco regras nao explicam.
