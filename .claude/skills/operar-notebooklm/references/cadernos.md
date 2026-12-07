# Cadernos

Nesta pagina o nome da ferramenta aparece sem prefixo. Cada agente mostra o prefixo do seu jeito (no Claude Code, `mcp__gemini-notebook-mcp__<ferramenta>`). Os exemplos vem de uma conta real testada em outubro de 2026, com nomes e ids trocados por exemplos.

## Por que existe

O caderno e a unidade onde moram fontes, conversas, notas e materiais. Este grupo lista, abre, descreve, cria, renomeia e apaga cadernos, e guarda apelidos para os ids. O risco principal e escrever ou apagar no caderno errado: apagar nao tem volta, e apagar o caderno leva junto tudo que esta dentro dele.

## Ferramentas do grupo

| Ferramenta | O que faz | Efeito na conta | Marca de teste |
|---|---|---|---|
| notebook_list | Lista os cadernos da conta. | leitura | testado |
| notebook_get | Mostra um caderno e a lista de fontes (so id e titulo). | leitura | testado |
| notebook_describe | Pede ao Google um resumo do caderno e temas sugeridos. | leitura (nao se sabe se gasta cota) | testado |
| notebook_create | Cria um caderno novo. | escrita | testado |
| notebook_rename | Troca o titulo de um caderno. | escrita | testado |
| notebook_delete | Apaga o caderno e tudo dentro dele. | apaga, sem volta | NAO testado |
| alias | Guarda apelidos locais para ids de caderno. | leitura (list, get); escrita so no arquivo local do conector (set, delete) | testado list, set, get; delete NAO testado |

## Antes de chamar

```
SE vai chamar qualquer ferramenta deste grupo:
  conferir que o login esta valido (SKILL.md, Passo 1)
SE a chamada e leitura (notebook_list, notebook_get, notebook_describe, alias list/get):
  chamar sem pedir autorizacao
SE a chamada e escrita (notebook_create, notebook_rename, alias set/delete):
  ter pedido do aluno para aquela escrita e agir so no alcance dele
  SE e so para experimentar → usar um caderno de teste que o aluno criou
SE a chamada e notebook_delete:
  avisar o aluno que apagar nunca foi testado nesta skill
  mostrar ao aluno o caderno e o que vai junto (fontes, notas, materiais)
  esperar o "sim" dele nesta conversa; so entao chamar com `confirm` true
SE a chamada pode imprimir login ou cookie:
  nao imprimir
SENAO:
  nenhuma acao necessaria
```

## Como chamar cada ferramenta

### notebook_list

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| max_results | inteiro | 100 | nao | qualquer inteiro; so corta a lista depois de buscar tudo |

Exemplo: `notebook_list` sem argumentos. Devolveu `success` e a lista de cadernos com id, title, source_count, url, ownership, is_shared, created_at, modified_at e emoji. O campo `count` e o total real, nao o tamanho da lista cortada.

### notebook_get

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |

Exemplo: `notebook_get` com o id de um caderno de 6 fontes. Devolveu `success` e as 6 fontes, cada uma so com id e titulo. Tipo e status de cada fonte so aparecem em `source_list_drive` (ver fontes.md). Nenhuma ferramenta devolve o endereco original da fonte.

### notebook_describe

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |

Exemplo: `notebook_describe` num caderno. Devolveu `success`, um resumo de 1 paragrafo e `suggested_topics` vazio. O resumo saiu em ingles nas duas vezes testadas, e a ferramenta nao tem parametro de idioma. Se o aluno quiser o resumo em portugues, traduzir na resposta ou usar `notebook_query` (ver perguntar.md).

### notebook_create

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| title | texto | vazio | nao | qualquer texto |

Exemplo: `notebook_create` com `title` "Teste". Devolveu `success`, o id do caderno novo, e `notebook{id,title,url}`. O agente (Claude Code) barrou a primeira tentativa, pedindo permissao para a escrita. Nada foi criado. A chamada passou depois que o aluno liberou a permissao.

### notebook_rename

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |
| new_title | texto | nenhum | sim | nao pode ser vazio nem so espacos |

Exemplo: `notebook_rename` do caderno de teste para "Teste (renomeado)" e de volta para "Teste". Os dois voltaram `success`. A resposta traz `notebook_id`, `new_title` e `message`.

### notebook_delete

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |
| confirm | booleano | False | nao, mas sem ele nao apaga | True so depois do "sim" do aluno |

NAO testado. Forma de chamada: `notebook_delete` com `notebook_id` e `confirm=true`. Sem `confirm=true` volta erro com aviso de irreversivel, antes de qualquer chamada ao Google.

### alias

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| action | texto | `list` | nao | `list`, `get`, `set`, `delete` |
| name | texto | vazio | sim em get, set, delete | nao pode parecer um id (formato UUID) |
| value | texto | vazio | sim em set | o id real do caderno |
| alias_type | texto | `unknown` | nao | rotulo livre, ex. `notebook` |

Exemplos testados:
- `alias` com `action` list: `success`, 0 apelidos no comeco.
- `alias` com `action` set, `name` "teste", apontando para o caderno de teste: `success`. Grava so no arquivo local do conector, nao na conta Google.
- `alias` com `action` get: devolveu o id do caderno de teste.
- `studio_status` com o apelido no lugar do id em `notebook_id`: funcionou. Prova que o apelido vale em `notebook_id`.
- `alias` com `action` delete: NAO testado. Forma de chamada: `action` delete e `name`.

Regras do apelido: vale so no parametro `notebook_id`. Para fonte, material, nota, etiqueta e colecao e preciso o id real. Apelido errado nao da erro de apelido: passa como id e o Google responde "nao encontrado".

## Erros conhecidos

| Mensagem exata | Causa | O que fazer |
|---|---|---|
| Aviso do agente pedindo permissao ou dizendo que a escrita nao foi pedida (vem do agente, nao do conector) | O agente barrou uma escrita. | Parar, pedir ao aluno liberar a permissao, reenviar a mesma chamada. Nao tentar `nlm notebook create` nem outro caminho. |
| `Deletion not confirmed. You must ask the user to confirm before deleting. Set confirm=True only after user approval.` | `notebook_delete` sem `confirm`. | So repetir com `confirm=true` depois do "sim" do aluno. |
| `Notebook <id> not found.` | Caderno inexistente. | Conferir o id com `notebook_list`. |
| `Notebook title cannot be empty.` | `notebook_rename` com titulo vazio. | Mandar titulo com texto. |
| `Failed to create notebook - no confirmation from API.` / `Rename may have failed - no confirmation from API.` / `Failed to delete notebook - no confirmation from API.` / `Failed to get notebook summary - no data returned.` | Resposta vazia do Google. | Conferir o estado com `notebook_list` antes de repetir, para nao duplicar. |
| `Received unexpected data format from the API.` | Formato de caderno desconhecido. | Repetir uma vez; se persistir, avisar o aluno. |
| `Alias '<nome>' not found.` | `alias get` ou `delete` com nome inexistente. | Listar com `alias` list. |
| `An alias cannot look like a real ID.` / `Both name and value are required.` | `alias set` com nome em formato de id, ou sem nome ou valor. | Usar nome curto com letras, e mandar `value`. |
| `Could not save aliases: <detalhe>` | Disco sem permissao ao gravar o arquivo de apelidos. | Avisar o aluno. |

## Armadilhas

- `notebook_list`: `max_results` nao limita a busca, so corta a lista devolvida.
- `notebook_get` mostra fontes so com id e titulo. Para tipo e status usar `source_list_drive`.
- Fonte importada por pesquisa pode chegar com o endereco como titulo.
- Apelido vale so em `notebook_id`.
- Apelidos, marcas e roteiros vivem no computador do conector. Trocar de computador nao leva os apelidos.
- Abrir ou ler um caderno muda a data de ultimo acesso dele. So essa data foi medida no teste.
- Nao se sabe quantos cadernos uma conta pode ter nem o tamanho maximo do titulo.

## Marca de teste da pagina

- notebook_list: testado
- notebook_get: testado
- notebook_describe: testado
- notebook_create: testado
- notebook_rename: testado
- notebook_delete: NAO testado
- alias: testado (list, set, get); delete NAO testado
