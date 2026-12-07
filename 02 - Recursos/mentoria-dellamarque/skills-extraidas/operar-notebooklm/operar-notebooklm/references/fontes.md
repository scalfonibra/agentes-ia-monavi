# Fontes

Nesta pagina o nome da ferramenta aparece sem prefixo. Cada agente mostra o prefixo do seu jeito (no Claude Code, `mcp__gemini-notebook-mcp__<ferramenta>`). Os exemplos vem de uma conta real testada em outubro de 2026, com nomes e ids trocados por exemplos.

## Por que existe

Fonte e o material que o caderno usa para responder: endereco web, texto colado, arquivo ou documento do Drive. Este grupo adiciona, lista, le, resume, renomeia e apaga fontes. O risco principal e adicionar fonte duplicada depois de um tempo estourado (a fonte pode ter sido criada) e apagar fonte do caderno errado, porque `source_delete` nao recebe o id do caderno.

## Ferramentas do grupo

| Ferramenta | O que faz | Efeito na conta | Marca de teste |
|---|---|---|---|
| source_add | Adiciona fonte: endereco web (inclui YouTube), texto, documento do Drive ou arquivo. | escrita | testado: text, url, file; drive NAO testado |
| source_list_drive | Lista TODAS as fontes do caderno com tipo e status. | leitura | testado |
| source_get_content | Devolve o texto bruto indexado de uma fonte. | leitura | testado |
| source_describe | Pede ao Google um resumo da fonte e palavras-chave. | leitura (nao se sabe se gasta cota) | testado |
| source_rename | Troca o titulo de uma fonte. | escrita | testado |
| source_delete | Apaga uma fonte ou varias. | apaga, sem volta | NAO testado |
| source_sync_drive | Atualiza fontes do Drive com a versao atual do arquivo. | escrita | NAO testado |

## Antes de chamar

```
SE vai chamar qualquer ferramenta deste grupo:
  conferir que o login esta valido (SKILL.md, Passo 1)
SE a chamada e leitura (source_list_drive, source_get_content, source_describe):
  chamar sem pedir autorizacao
SE a chamada e escrita (source_add, source_rename, source_sync_drive):
  ter pedido do aluno para aquela escrita e agir so no alcance dele
  SE e so para experimentar → usar um caderno de teste que o aluno criou
SE a chamada e source_delete:
  mostrar ao aluno qual fonte, de qual caderno, e esperar o "sim" dele nesta conversa
  so entao chamar com `confirm` true
SE source_add voltou erro ou tempo estourado:
  conferir a lista com notebook_get antes de repetir, para nao duplicar
SE a chamada pode imprimir login ou cookie:
  nao imprimir
SENAO:
  nenhuma acao necessaria
```

## Como chamar cada ferramenta

### source_add

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |
| source_type | texto | nenhum | sim | `url`, `text`, `drive`, `file` |
| url | texto | None | sim se `url` e sem `urls` | so `http://` ou `https://` |
| urls | lista de texto | None | alternativa a `url` | so com `source_type=url`; se vier, `url` e ignorado |
| text | texto | None | sim se `text` | texto nao vazio |
| title | texto | None | nao | em `text` o padrao e `Pasted Text`; em `drive`, `Drive Document`; em `file` renomeia depois do envio |
| file_path | texto | None | sim se `file` | caminho do arquivo no computador do aluno |
| document_id | texto | None | sim se `drive` | id do documento no Drive |
| doc_type | texto | `doc` | nao | `doc`, `slides`, `sheets`, `pdf`; valor desconhecido vira `doc` sem aviso |
| wait | booleano | False | nao | True espera a fonte ficar pronta |
| wait_timeout | numero | 120.0 | nao | segundos de espera quando `wait=True` |

Exemplo, texto: `source_add` com `source_type` text, `wait` true, um texto curto de teste e o titulo "Texto de teste". Devolveu `success`, `ready` true, o id da fonte e o titulo.

Exemplo, endereco: `source_add` no mesmo caderno com `source_type` url (uma pagina da Wikipedia) e `wait` true. Devolveu `success`, `ready` true, o id da fonte e o titulo da pagina.

Exemplo, arquivo: `source_add` com `source_type` file, um `.md` pequeno, `title` "Arquivo de teste" e `wait` true. Devolveu `success`, o id e o titulo.

Exemplo, Drive: NAO testado. Forma de chamada: `notebook_id`, `source_type` drive, `document_id`, `doc_type` e `title` opcional.

Campos da resposta: uma fonte devolve `status`, `ready`, `source_type`, `source_id`, `title`. Varios enderecos devolvem `status`, `ready`, `results[]`, `added_count`.

### source_list_drive

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |
| skip_freshness | booleano | False | nao | True pula a checagem de atualizacao fonte a fonte (mais rapido) |

Exemplo: `source_list_drive` com `skip_freshness` true num caderno de 6 fontes. Devolveu `success`, 0 fontes do Drive e 6 outras (5 `web_page`, 1 `youtube`).

Campos: `drive_sources[]` (com `stale`, `drive_doc_id`, `can_sync`), `other_sources[]` (com `id`, `title`, `type`, `status`), `drive_count`, `stale_count`. O nome engana: lista todas as fontes, nao so as do Drive. O endereco original da fonte nao aparece em nenhum campo. Status numericos: 1 processando, 2 pronta, 3 erro, 5 preparando. Tipos conhecidos: google_docs, google_slides_sheets, pdf, pasted_text, web_page, generated_text, youtube, audio, uploaded_file, image, word_doc.

### source_get_content

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| source_id | texto | nenhum | sim | id real da fonte (apelido nao vale) |
| wait | booleano | False | nao | True repete ate haver texto |
| wait_timeout | numero | 120.0 | nao | nao pode ser negativo |
| poll_interval | numero | 3.0 | nao | maior que zero |

Exemplo: `source_get_content` com o id de uma fonte de arquivo pequeno. Devolveu `success` e o texto, igual ao arquivo. Numa fonte de pagina web longa devolveu `char_count` de mais de 12 mil caracteres.

Divergencia: a leitura do codigo do conector indica que a resposta traz `source_type`. No teste de arquivo o campo veio `unknown`. Nao confiar em `source_type` desta ferramenta; usar `source_list_drive` para o tipo.

Campos: `content`, `title`, `source_type`, `char_count`. Com `wait=False`, fonte sem texto ainda volta `success` com `content` vazio e `char_count` 0.

### source_describe

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| source_id | texto | nenhum | sim | id real da fonte |

Exemplo: `source_describe` numa fonte de pagina web. Devolveu `success`, resumo em ingles e 5 palavras-chave. Repetido numa fonte de texto: de novo resumo em ingles e 5 palavras-chave. A ferramenta nao tem parametro de idioma e nao se sabe se gasta cota.

### source_rename

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |
| source_id | texto | nenhum | sim | id real da fonte |
| new_title | texto | nenhum | sim | nao pode ser vazio; espacos das pontas saem |

Exemplo: `source_rename` de uma fonte de texto para "Texto de teste (renomeado)". Devolveu `success`; o titulo passou a ser o novo.

### source_delete

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| source_id | texto | None | um dos dois | id real da fonte |
| source_ids | lista de texto | None | um dos dois | lista de ids |
| confirm | booleano | False | sem ele nao apaga | True so depois do "sim" do aluno |

NAO testado. Forma de chamada: `source_id` (ou `source_ids`) e `confirm=true`. Nao pede o id do caderno: id de fonte errado apaga fonte de outro caderno da mesma conta. No lote, o aviso de sucesso conta os ids enviados, nao confere quantos o Google apagou. Por isso, conferir com `notebook_get` depois.

### source_sync_drive

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| source_ids | texto ou lista | nenhum | sim | ids de fontes do Drive |
| confirm | booleano | False | sem ele nao sincroniza | True so depois do pedido do aluno |

NAO testado: os cadernos do teste nao tinham fonte do Drive. Forma de chamada: `source_ids` e `confirm=true`. Devolve `synced_count`, `total_count`, `results[{source_id,synced,error}]`; erro de uma fonte entra em `results[].error` e nao derruba as outras. O campo `can_sync` de `source_list_drive` diz se vale tentar.

## Erros conhecidos

| Mensagem exata | Causa | O que fazer |
|---|---|---|
| `Unknown source type '<x>'. Valid types: ...` | `source_type` invalido. | Usar um dos quatro tipos. |
| `url is required for source_type='url'` (e igual para text, drive, file) | Falta o parametro do tipo. | Mandar o parametro do tipo. |
| `URL scheme '<x>' is not allowed. Only http:// and https:// URLs are supported.` | Endereco com outro esquema. | Usar http ou https. |
| `File not found: <x>` / `Not a regular file: <x>` / `File is empty: <x>` / `Unsupported file type: <ext>` | Validacao local do arquivo. | Conferir caminho, tamanho e extensao. |
| `File path '<x>' is outside allowed directories configured by NOTEBOOKLM_ALLOWED_FILE_DIRS.` | Arquivo fora das pastas permitidas. | Mover o arquivo para pasta permitida. |
| `Could not add file source: <detalhe>` | Falha ao enviar arquivo. | Conferir o caminho no computador do aluno. |
| `Could not add <tipo> source.` | Falha geral; inclui tempo estourado com `wait=True`. | Conferir com `notebook_get` antes de repetir. |
| `Failed to add <tipo> source.` | O Google nao devolveu id; aparece tambem no tempo estourado de 120 s, e a fonte pode existir. | Conferir com `notebook_get` antes de repetir. |
| `Failed to add URL source: <endereco>` | Um endereco da lista voltou sem id e a chamada inteira falha. | Mandar os enderecos um por vez. |
| `Deletion not confirmed. Set confirm=True after user approval.` | `source_delete` sem `confirm`. | So repetir com `confirm=true` depois do "sim" do aluno. |
| `Sync not confirmed. Set confirm=True after user approval.` | `source_sync_drive` sem `confirm`. | Pedir o pedido do aluno e repetir com `confirm=true`. |
| `Source content is not ready yet.` | `wait=True` e tempo estourado. | Tentar de novo depois, ou subir `wait_timeout`. |
| `new_title cannot be empty.` | `source_rename` com titulo vazio. | Mandar titulo com texto. |
| `Failed to rename source.` / `Failed to get source summary.` / `Failed to get source content.` / `Could not list notebook sources.` | Falha do Google. | Repetir uma vez; se persistir, avisar o aluno. |

## Armadilhas

- `ready` na saida de `source_add` so repete o valor de `wait`. No teste, com `wait` true, veio `ready` true, o que nao prova o estado real. Para o estado real, usar `source_list_drive` e ler `status` (2 = pronta).
- Com `wait=False` a chamada volta antes da fonte estar pronta. Pergunta feita logo depois pode usar fonte em processamento.
- Arquivo: o caminho e lido no computador onde o conector roda, que e o do aluno. Se o agente nao achar o arquivo, conferir o caminho completo.
- Arquivo com `title`: o envio espera a fonte e renomeia depois; se a troca falhar, a fonte fica com o nome do arquivo e nao aparece erro.
- Extensoes aceitas (43): .pdf .txt .md .docx .csv .pptx .epub, imagens (.png .jpg .jpeg .gif .webp .bmp .heic e outras) e audio e video (.mp3 .wav .m4a .mp4 .avi e outras). Aceitar localmente nao garante que o Google processe. Nao se sabe o limite de tamanho.
- Lista `urls`: vai numa unica chamada; se um endereco falhar, falha tudo. Texto, Drive e arquivo nao tem modo em lista.
- Fonte vinda de `research_import` pode ficar com o endereco como titulo; trocar com `source_rename`.
- `source_describe` e `source_get_content` aceitam so o id real da fonte, nao apelido.

## Marca de teste da pagina

- source_add: testado (text, url, file); drive NAO testado
- source_list_drive: testado
- source_get_content: testado
- source_describe: testado
- source_rename: testado
- source_delete: NAO testado
- source_sync_drive: NAO testado
