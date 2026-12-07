# Perguntar

O prefixo das ferramentas depende do agente (no Claude Code, `mcp__gemini-notebook-mcp__<ferramenta>`). Esta pagina escreve so o nome da ferramenta. Os exemplos vem de uma conta real testada em outubro de 2026, com nomes e ids trocados por exemplos.

## Por que existe

Este grupo faz perguntas ao caderno e devolve resposta com citacao das fontes que ja estao nele. Tambem muda o jeito do chat responder e le o historico de conversa. O risco principal e gastar cota sem perceber e achar que a conversa ficou guardada. No teste, `notebook_query` com `new_conversation` true e a pergunta de acompanhamento com `conversation_id` NAO gravaram historico. Por isso `chat_list`, `chat_get` e `chat_export` mostraram conversa vazia e `chat_save_to_note` falhou. O caminho sem `new_conversation` e sem `conversation_id` (a conversa permanente do caderno) nao foi testado.

Para guardar uma resposta, escreva a nota a mao com `note` action create (ver `organizar.md`).

## Ferramentas do grupo

| Ferramenta | O que faz | Efeito na conta | Marca de teste |
| --- | --- | --- | --- |
| `notebook_query` | Pergunta ao caderno sobre as fontes que ja estao nele e espera a resposta. | usa a cota do plano (custo nao medido) | testado |
| `notebook_query_start` | Mesma pergunta, volta na hora com `query_id` e trabalha em segundo plano. | usa a cota do plano (custo nao medido); cria tarefa em segundo plano | testado |
| `notebook_query_status` | Consulta o andamento de uma pergunta iniciada por `notebook_query_start`. | leitura | testado |
| `chat_configure` | Muda o objetivo e o tamanho das respostas do chat do caderno. | escrita | testado |
| `chat_list` | Lista a sessao de conversa do caderno. | leitura | testado |
| `chat_get` | Traz o texto de uma conversa. | leitura | testado |
| `chat_export` | Devolve a conversa como texto Markdown ou JSON. Nao grava arquivo. | leitura | testado |
| `cross_notebook_query` | Faz a mesma pergunta a varios cadernos. | usa a cota do plano (uma pergunta por caderno) | NAO testado |

## Antes de chamar

```
SE o login nao foi conferido nesta sessao:
  conferir antes de qualquer pergunta (SKILL.md, Passo 1)
  login invalido: parar e avisar o aluno para rodar `nlm login`
SENAO:
  seguir

SE a chamada e so leitura (notebook_query_status, chat_list, chat_get, chat_export):
  pode chamar
SENAO SE a chamada pergunta (notebook_query, notebook_query_start) ou muda configuracao (chat_configure):
  e escrita ou gasta cota: so a pedido do aluno e no alcance dele
  conferir `usage_get` antes: a janela curta chegou a 43% depois de poucos materiais do Estudio
SENAO:
  nenhuma acao necessaria

SE vai perguntar a um caderno do aluno e o pedido dele nao citou esse caderno:
  perguntar ao aluno qual caderno, porque perguntar cria conversa e pode mudar a data de ultimo acesso
SENAO:
  seguir

SE a ferramenta e cross_notebook_query:
  nao chamar sem pedido claro do aluno (pergunta a varios cadernos, gasta cota em cada um)
SENAO:
  seguir

SE precisa guardar a resposta:
  escrever com `note` action create; nao depender de chat_save_to_note
SENAO:
  seguir

SE login ou cookie apareceria na saida:
  nunca imprimir
SENAO:
  seguir
```

## Como chamar cada ferramenta

### notebook_query

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id ou apelido |
| query | texto | nenhum | sim | nao vazio |
| source_ids | texto ou lista | todas as fontes | nao | ids de fontes; lista vazia vale como todas |
| conversation_id | texto | nenhum | nao | id devolvido antes, para continuar a conversa |
| timeout | numero | 120 s (ou variavel `NOTEBOOKLM_QUERY_TIMEOUT`) | nao | segundos; caderno com muitas fontes pode precisar de 180 ou mais |
| new_conversation | booleano | false | nao | true comeca conversa nova quando nao ha `conversation_id` |

Exemplo: `notebook_id` de um caderno de teste, `source_ids` so a fonte de texto, `new_conversation` true. Pergunta: "Quanto sobra para o restaurante num pedido de R$ 50,00 no plano basico, e quando o repasse cai?". Devolveu a resposta correta com citacao [1] ligada a fonte e um `conversation_id`. O trecho citado veio sem o simbolo `$` ("R 50,00").

Exemplo de acompanhamento: mesma chamada com o `conversation_id` devolvido, perguntando um percentual. Devolveu a resposta com citacao [1] e manteve a fonte da pergunta anterior.

Sem `conversation_id` e sem `new_conversation`, a pergunta cai na conversa permanente do caderno e o historico dela muda a resposta. Para pergunta independente, usar `new_conversation` true.

### notebook_query_start

Parametros: os mesmos seis de `notebook_query`.

Exemplo: `source_ids` so a fonte de uma pagina da Wikipedia, `new_conversation` true, `timeout` 120. Devolveu `in_progress` e um `query_id`.

O `query_id` fica so na memoria do conector. Se o conector reiniciar, ele some; depois de pronto, o resultado dura 10 minutos. Limite de 8 perguntas em andamento.

### notebook_query_status

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| query_id | texto | nenhum | sim | id devolvido por `notebook_query_start` |

Exemplo: logo depois de iniciar, devolveu `in_progress`. 9 segundos depois devolveu `completed`, resposta em portugues com 6 citacoes e um `conversation_id`. As citacoes trazem trechos em ingles do artigo.

O campo `status` e o do Google (`in_progress`, `completed`, `error`) e nunca vira `success`. Conferir `completed` e ler `result`.

### chat_configure

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id ou apelido |
| goal | texto | default | nao | `default`, `learning_guide`, `custom` |
| custom_prompt | texto | nenhum | sim se goal for `custom` | ate 10000 caracteres |
| response_length | texto | default | nao | `default`, `longer`, `shorter` |

Exemplo: `goal` custom, `custom_prompt` "Responda sempre em portugues simples, em frases curtas, e cite a fonte.", `response_length` shorter. Devolveu "Chat settings updated".

A configuracao muda o chat daquele caderno no Google, nao so a conversa atual. Nao se sabe o alcance no site. Por isso, so mudar a pedido do aluno e avisar que mudou.

### chat_list

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id, apelido ou parte do titulo |
| limit | inteiro | 20 | nao | maximo de sessoes |

Exemplo: logo depois da pergunta, devolveu so uma conversa vazia (0 turnos), NAO a conversa da pergunta. Repetido depois: o mesmo resultado. Num caderno antigo, `chat_list` mostrou 1 conversa com 2 turnos, feita antes, de um jeito que o registro nao explica.

### chat_get

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id, apelido ou parte do titulo |
| conversation_id | texto | vazio (conversa ativa) | nao | id da conversa |

Exemplo: chamado sem `conversation_id` e com o id da pergunta. Os dois deram `success`, com `turn_count` 0 e transcricao vazia.

### chat_export

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id, apelido ou parte do titulo |
| conversation_id | texto | vazio | nao | id da conversa |
| format | texto | `md` | nao | `md` ou `json` |

Exemplo: formato `md`. Devolveu `success`, mas so o cabecalho (conversa vazia). A ferramenta devolve o texto na resposta e nao grava arquivo.

### cross_notebook_query

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| query | texto | nenhum | sim | nao vazio |
| notebook_names | texto | nenhum | um dos tres | nomes ou ids separados por virgula |
| tags | texto | nenhum | um dos tres | marcas locais separadas por virgula |
| all | booleano | false | um dos tres | true pergunta a todos (so os 100 primeiros cadernos) |

NAO testado. Forma de chamada: `query` + `notebook_names` (ou `tags`, ou `all`). Pergunta ate 5 cadernos ao mesmo tempo, sem `new_conversation` e sem escolher fontes.

## Erros conhecidos

Nenhum destes apareceu no teste, exceto o de `chat_save_to_note` (na pagina `organizar.md`). As mensagens vem da leitura do codigo do conector.

| Mensagem | Causa | O que fazer |
| --- | --- | --- |
| `This notebook has no sources to query. Add a source first using 'nlm source add' or 'nlm research start'.` | Caderno sem fontes. O texto cita comandos de terminal, nao ferramentas. | Adicionar fonte com `source_add` (com pedido do aluno) e perguntar de novo. |
| `NotebookLM did not respond within the configured query timeout.` | Passou o tempo (120 s por padrao). | Repetir com `timeout` 180 ou mais, ou usar `notebook_query_start`. |
| `NotebookLM temporarily rejected the query because a usage limit was reached.` | Limite de uso (codigo 8 do Google), pode tentar de novo depois. | Esperar, conferir `usage_get`. |
| `NotebookLM authentication is no longer valid. Run 'nlm login' and retry.` | Login vencido. | Parar e pedir ao aluno rodar `nlm login`. |
| `Query ID '<id>' not found. It may have expired (queries are kept for 10 minutes) or was never started.` | `query_id` vencido ou conector reiniciado. | Refazer com `notebook_query_start`. |
| `Too many async notebook queries are already running (8/8).` | Limite de 8 perguntas em segundo plano. | Consultar as em andamento e tentar depois. |
| `Please provide a question to ask.` | Pergunta vazia. | Escrever a pergunta. |
| `Invalid goal '<x>'. Must be one of: default, learning_guide, custom` / `--prompt is required when goal is 'custom'.` | `chat_configure` com valor invalido ou sem `custom_prompt`. | Corrigir o valor. |
| `No active chat session found for notebook '<texto>'` | `chat_get` sem conversa ativa. | No teste isso NAO apareceu: `chat_get` devolveu sucesso com 0 turnos. |
| `Profile '<nome>' not found` | `chat_list`, `chat_get`, `chat_export` leem a conta salva em disco; o conector logado so por cookie de ambiente falha. | Avisar o aluno. |
| `Ambiguous notebook '<texto>'. Matches multiple notebooks: ...` | Trecho de titulo bate com mais de um caderno. | Usar id ou apelido. |
| `Unsupported format '<x>'. Allowed formats: 'md', 'json'.` | `chat_export` com formato fora da lista. | Usar `md` ou `json`. |
| `Please specify --notebooks, --tags, or --all.` | `cross_notebook_query` sem selecao. | Informar uma das tres. |

## Armadilhas

- A leitura do codigo do conector indica que `notebook_query` grava a conversa no historico do caderno. No teste (com `new_conversation` true e depois o `conversation_id` devolvido), o historico ficou vazio e `chat_save_to_note` falhou. Vale o teste, so para esse caminho; sem `new_conversation` nao foi testado.
- O Google pode devolver outro `conversation_id` que o enviado. Guardar o devolvido.
- `notebook_query` sem `new_conversation` continua a conversa permanente; a pergunta anterior muda a resposta.
- `notebook_query` nao acha fonte nova. Para buscar na internet, ver `pesquisar-na-internet.md`.
- Fonte adicionada com `wait` falso pode ainda estar em processamento ao perguntar.
- Citacao pode perder o simbolo `$` no trecho citado ("R 50,00").
- Nao se sabe o custo em cota de cada pergunta. Medir com `usage_get` antes e depois.

## Marca de teste da pagina

- `notebook_query`: testado (e de novo com `conversation_id`).
- `notebook_query_start`: testado.
- `notebook_query_status`: testado (`in_progress`, depois `completed`).
- `chat_configure`: testado.
- `chat_list`: testado (retornou sucesso, mas com conversa vazia).
- `chat_get`: testado (sucesso, 0 turnos).
- `chat_export`: testado (sucesso, so o cabecalho).
- `cross_notebook_query`: NAO testado.
