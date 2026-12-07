# Organizar

O prefixo das ferramentas depende do agente (no Claude Code, `mcp__gemini-notebook-mcp__<ferramenta>`). Esta pagina escreve so o nome da ferramenta. Os exemplos vem de uma conta real testada em outubro de 2026, com nomes e ids trocados por exemplos.

## Por que existe

Este grupo guarda e organiza o que ja esta no caderno: notas, etiquetas de fonte, colecoes de cadernos e marcas locais. Quase tudo e escrita na conta, e algumas acoes apagam ou substituem coisas. O risco principal e confundir tres coisas parecidas: etiqueta (`label`, fica na conta Google), colecao (`collection_*`, fica na conta Google) e `tag` (arquivo local do conector, nao fica na conta).

## Ferramentas do grupo

| Ferramenta | O que faz | Efeito na conta | Marca de teste |
| --- | --- | --- | --- |
| `note` | Notas dentro do caderno: criar, listar, alterar, apagar. | list: leitura. create e update: escrita. delete: apaga | create, update, list testados; delete NAO testado |
| `label` | Etiquetas de fonte dentro do caderno. Oito acoes. | create, rename, set_emoji, move_source, auto, reorganize: escrita. list: leitura, mas escrita se o caderno ainda nao tem etiquetas. delete: apaga | create, move_source, rename, set_emoji, list, auto testados; reorganize e delete NAO testados |
| `tag` | Marcas locais em cadernos. Fica em arquivo do conector, nao na conta. | add e remove: escrita local. list e select: leitura local | add, list, select testados; remove NAO testado |
| `collection_list` | Lista as colecoes do NotebookLM. | leitura | testado |
| `collection_create` | Cria colecao, com ou sem cadernos. | escrita | testado |
| `collection_edit` | Troca o nome e/ou a lista INTEIRA de cadernos. | escrita | testado |
| `collection_set_emoji` | Poe ou tira o emoji da colecao. | escrita | testado |
| `collection_delete` | Apaga a colecao (os cadernos ficam). | apaga, irreversivel | NAO testado |
| `chat_save_to_note` | Salva a conversa (ou um turno) como nota. | escrita | falhou no teste |

## Antes de chamar

```
SE o login nao foi conferido nesta sessao:
  conferir antes (SKILL.md, Passo 1); invalido: parar e pedir ao aluno rodar `nlm login`
SENAO:
  seguir

SE a chamada e leitura (note list, label list em caderno que ja tem etiquetas, tag list, tag select, collection_list):
  pode chamar
SENAO SE a chamada e escrita (create, update, rename, set_emoji, move_source, auto, collection_*):
  so a pedido do aluno e no alcance dele
  SE e so para experimentar → usar um caderno de teste que o aluno criou
SENAO:
  nenhuma acao necessaria

SE vai chamar label action list em caderno sem etiquetas:
  tratar como escrita (o conector cria etiquetas com inteligencia artificial)
SENAO:
  seguir

SE a acao apaga ou substitui (note delete, label delete, label reorganize, collection_delete):
  mostrar ao aluno exatamente o que sera apagado ou substituido, e onde
  esperar o "sim" dele nesta conversa; so entao chamar com `confirm` true
SENAO:
  seguir

SE login ou cookie apareceria na saida:
  nunca imprimir
SENAO:
  seguir
```

## Como chamar cada ferramenta

### note

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id ou apelido |
| action | texto | nenhum | sim | `create`, `list`, `update`, `delete` |
| note_id | texto | nenhum | sim em update e delete | id da nota |
| content | texto | nenhum | sim em create | nao vazio |
| title | texto | `New Note` em create | nao | texto |
| confirm | booleano | false | so em delete | true depois do "sim" do aluno |

Exemplo create: `action` create, titulo "Nota de teste" e conteudo "Nota criada para testar a ferramenta note.". Devolveu o id da nota.

Exemplo update: `action` update, `note_id` da nota criada, titulo e conteudo novos. Devolveu `updated` true.

Exemplo list: `action` list. Devolveu 1 nota com titulo e conteudo atualizados. Num caderno sem notas devolveu 0.

Salvar resposta de pergunta: `action` create com a pergunta e a resposta escritas a mao. Devolveu o id da nota. E o unico jeito que funcionou.

`action` delete: NAO testado. Forma de chamada: `action` delete, `note_id`, `confirm` true.

Regras: `update` exige `content` ou `title`, e texto vazio conta como informado e pode zerar a nota. `create` devolve so os 100 primeiros caracteres em `content_preview`.

### label

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id ou apelido |
| action | texto | nenhum | sim | `auto`, `list`, `reorganize`, `create`, `rename`, `set_emoji`, `move_source`, `delete` |
| label_id | texto | nenhum | sim em rename, set_emoji, move_source e delete | id da etiqueta |
| label_ids | lista | nenhum | alternativa em delete | varios ids |
| name | texto | nenhum | sim em create e rename | nome |
| emoji | texto | nenhum | sim em set_emoji | emoji; `""` limpa |
| source_id | texto | nenhum | sim em move_source | id da fonte |
| unlabeled_only | booleano | false | nao | em reorganize: true so etiqueta fontes sem etiqueta |
| confirm | booleano | false | em delete e em reorganize completo | true depois do "sim" do aluno |

Exemplos testados, todos no caderno de teste:
- `create`, `name` "Etiqueta de teste": devolveu o id da etiqueta. O conector avisa que o `label_id` pode voltar vazio se nao achar a etiqueta pelo nome.
- `move_source` com o id da fonte e o id da etiqueta: `success`.
- `rename`, `name` "Etiqueta de teste (renomeada)": `success`.
- `set_emoji` com um emoji: `success`.
- `list`: `success`, 2 etiquetas. A segunda NAO foi criada pelo teste. Ela apareceu ligada a fonte da Wikipedia; a causa nao foi demonstrada (pode ser etiquetagem automatica do NotebookLM).
- `auto` com 2 fontes: `success`, devolveu as 2 etiquetas existentes, sem erro.

Divergencia: a descricao da ferramenta diz que `auto` exige 5 ou mais fontes, mas o conector nao confere isso. Com 2 fontes o teste deu sucesso. Vale o teste. O teste nao prova que `auto` cria etiquetas do zero com poucas fontes: ja existiam etiquetas e o conector diz que, nesse caso, devolve as existentes sem rodar a inteligencia artificial.

`reorganize` e `delete`: NAO testados. Forma da chamada: `reorganize` com `unlabeled_only` true nao pede `confirm`; completo SUBSTITUI todas as etiquetas e exige `confirm` true. `delete` com `label_id` ou `label_ids` e `confirm` true apaga etiquetas e as fontes ficam.

`move_source` ACRESCENTA a fonte a etiqueta sem tirar das outras.

### tag

Marcas guardadas em arquivo local do conector (`tags.json`). Nao tocam a conta Google e nao sao etiquetas (`label`). Trocar de computador nao as leva.

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| action | texto | nenhum | sim | `add`, `remove`, `list`, `select` |
| notebook_id | texto | nenhum | sim em add e remove | id do caderno (nao troca apelido) |
| tags | texto | nenhum | sim em add e remove | marcas separadas por virgula; vira minuscula |
| notebook_title | texto | vazio | nao | titulo para exibir em add |
| query | texto | nenhum | sim em select | palavras ou marcas separadas por virgula |

Exemplo add: `action` add, `notebook_id` do caderno de teste, `tags` teste, taxas, entrega. `success`.

Exemplo select: `action` select, `query` "taxas entrega". Achou o caderno de teste.

Exemplo list: `action` list, antes de qualquer `add`. `success`, nenhum caderno com marca.

`remove`: NAO testado. O `add` nao confere se o caderno existe.

### collection_list, collection_create, collection_edit, collection_set_emoji

| Ferramenta | Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- | --- |
| collection_list | (nenhum) | | | | |
| collection_create | name | texto | nenhum | sim | nao vazio |
| collection_create | notebook_ids | lista de texto | nenhum | nao | ids de cadernos |
| collection_edit | collection_id | texto | nenhum | sim | id da colecao |
| collection_edit | name | texto | nenhum | nao | novo nome, nao vazio |
| collection_edit | notebook_ids | lista de texto | nenhum | nao | NOVA lista completa; substitui a atual |
| collection_set_emoji | collection_id, emoji | texto | nenhum | sim | `""` limpa |

Exemplos testados:
- `collection_create`, `name` "Colecao de teste", `notebook_ids` com o caderno de teste: devolveu o id da colecao.
- `collection_edit` com o id da colecao e `name` "Colecao de teste (renomeada)": `success`.
- `collection_set_emoji` com um emoji: `success`.
- `collection_list`: 1 colecao, com nome e emoji novos e o caderno de teste dentro. Antes da criacao devolveu 0 colecoes.

`collection_delete`: NAO testado. Forma da chamada: `collection_id` e `confirm` true; sem `confirm` nao apaga. Apaga a colecao, nao os cadernos.

### chat_save_to_note

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id, apelido ou parte do titulo |
| conversation_id | texto | nenhum | sim | id vindo de `chat_list` |
| turn | inteiro | 0 | nao | 0 salva o chat todo; N salva o turno N (comeca em 1) |
| title | texto | vazio | nao | padrao `Chat Note - <titulo do caderno>` |

Exemplo: com o `conversation_id` devolvido por um `notebook_query`. FALHOU com `Cannot save empty chat session to Note.` Motivo provavel: a conversa do `notebook_query` testado (com `new_conversation` true) nao entrou no historico, entao a conversa esta vazia. Para guardar a resposta, usar `note` action create.

## Erros conhecidos

| Mensagem | Causa | O que fazer |
| --- | --- | --- |
| `Cannot save empty chat session to Note.` | `chat_save_to_note` numa conversa sem historico. Aconteceu no teste. | Escrever a nota a mao com `note` action create. |
| `Turn N not found in conversation.` | `chat_save_to_note` com turno que nao existe. | Usar `turn` dentro do que `chat_get` mostra. |
| `Note content cannot be empty.` | `note` create sem conteudo. | Enviar `content`. |
| `Provide at least --content or --title to update.` | `note` update sem nada a alterar. | Enviar `content` ou `title`. |
| `note_id is required for action='update'` (e `'delete'`) | Faltou o id da nota. | Enviar `note_id`. |
| `Reorganizing all sources replaces existing labels. Set confirm=True after user approval, or use unlabeled_only=True ...` | `label` reorganize completo sem `confirm`. | So repetir depois do "sim" do aluno. |
| `name is required for action='create'` / `label_id is required for action='rename'` / `emoji is required for action='set_emoji' (use "" to clear)` | Faltou parametro de `label`. | Enviar o parametro. |
| `Failed to auto-label: <detalhe>` e variantes (`Failed to create label`, `Failed to rename label`, `Failed to move source to label`) | Falha do Google. | Conferir com `label` list antes de repetir. |
| `Notebook <id> has no tags.` | `tag` remove em caderno sem marcas. | Conferir com `tag` list. |
| `Collection name cannot be empty.` | Colecao sem nome. | Enviar `name`. |
| `Failed to edit collection: <detalhe>` | Falha do Google ou erro interno de validacao. | Conferir com `collection_list`. |
| `Deletion not confirmed. You must ask the user to confirm before deleting. Set confirm=True only after user approval.` | `collection_delete` sem `confirm`. | So repetir depois do "sim" do aluno. |

## Armadilhas

- Etiqueta (`label`) e marca (`tag`) NAO sao a mesma coisa. `label` fica na conta Google; `tag` e arquivo local do conector.
- `label` list pode mostrar etiqueta que o agente nao criou: o NotebookLM etiquetou sozinho uma fonte sem etiqueta.
- `label` auto funcionou com 2 fontes apesar do texto da ferramenta dizer 5.
- `chat_save_to_note` falhou com a conversa do `notebook_query` testado, que o historico nao guardou (so testado com `new_conversation` true).
- `collection_edit` com `notebook_ids` troca a lista INTEIRA; passar so os novos tira os antigos.
- Apelido so vale em `notebook_id`. Nota, etiqueta, fonte e colecao pedem id real, e `tag` pede o id do caderno.
- `label` delete e `note` delete apagam. Sem o "sim" do aluno, nao chamar.
- Escrever em caderno real do aluno so com o pedido dele.

## Marca de teste da pagina

- `note` create, update, list: testado. `note` delete: NAO testado.
- `label` create, move_source, rename, set_emoji, list: testado. `label` auto: testado (2 fontes, devolveu as etiquetas existentes).
- `label` reorganize e delete: NAO testado.
- `tag` add, list, select: testado. `tag` remove: NAO testado.
- `collection_list`, `collection_create`, `collection_edit`, `collection_set_emoji`: testado.
- `collection_delete`: NAO testado.
- `chat_save_to_note`: falhou: `Cannot save empty chat session to Note.`
