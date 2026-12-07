# Pesquisar na internet

O prefixo das ferramentas depende do agente (no Claude Code, `mcp__gemini-notebook-mcp__<ferramenta>`). Esta pagina escreve so o nome da ferramenta. Os exemplos vem de uma conta real testada em outubro de 2026, com nomes e ids trocados por exemplos.

## Por que existe

Este grupo manda o Google buscar fontes NOVAS na internet (ou no Drive) e colocar no caderno. Funciona em tres passos, sempre nesta ordem: `research_start`, `research_status` ate `completed`, `research_import`. O risco principal: `research_start` sem `notebook_id` cria um caderno novo na conta. Sempre passar o id.

## Ferramentas do grupo

| Ferramenta | O que faz | Efeito na conta | Marca de teste |
| --- | --- | --- | --- |
| `research_start` | Manda o Google buscar fontes novas. Sem `notebook_id` e com `title`, cria caderno novo antes. | cria tarefa em segundo plano; escrita (cria caderno se faltar `notebook_id`); nao se sabe se gasta cota | testado (modo fast, fonte web) |
| `research_status` | Consulta (e por padrao ESPERA) o andamento. Com `auto_import` true tambem importa. | leitura; escrita se `auto_import` for true | testado |
| `research_import` | Coloca no caderno as fontes achadas pela busca. | escrita | testado |

## Antes de chamar

```
SE o login nao foi conferido nesta sessao:
  conferir antes (SKILL.md, Passo 1)
  login invalido: parar e avisar o aluno para rodar `nlm login`
SENAO:
  seguir

SE a chamada e research_start ou research_import:
  e escrita: so a pedido do aluno e no alcance dele
  SE e so para experimentar → usar um caderno de teste que o aluno criou
SENAO SE a chamada e research_status sem auto_import:
  e leitura: pode chamar
SENAO:
  nenhuma acao necessaria

SE vai chamar research_start:
  passar sempre `notebook_id`
  nao passar so `title` (cria caderno novo na conta, e o aluno nao pediu caderno novo)
SENAO:
  seguir

SE vai chamar research_status:
  decidir se espera: o padrao bloqueia a conversa por ate 900 s
  para olhar sem esperar, passar `max_wait` 0
SENAO:
  seguir

SE login ou cookie apareceria na saida:
  nunca imprimir
SENAO:
  seguir
```

## Como chamar cada ferramenta

### research_start

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| query | texto | nenhum | sim | nao vazio |
| source | texto | `web` | nao | `web`, `drive` |
| mode | texto | `fast` | nao | `fast`, `deep` (`deep` so com `web`) |
| notebook_id | texto | nenhum | um dos dois | caderno existente |
| title | texto | nenhum | um dos dois | titulo do caderno a criar; ignorado se `notebook_id` vier |

Exemplo: `notebook_id` de um caderno de teste, `mode` fast, `source` web, `query` "taxas de comissao de aplicativos de entrega de comida para restaurantes no Brasil". Devolveu um `task_id`.

Modo `deep` (cerca de 5 minutos, mais fontes) e fonte `drive`: NAO testados. A leitura do codigo do conector indica `fast` com cerca de 30 s e 10 fontes e `deep` com cerca de 5 min e 40 fontes; sao estimativas escritas por quem fez o conector, nao medidas.

### research_status

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id ou apelido |
| poll_interval | inteiro | 30 | nao | segundos entre consultas |
| max_wait | inteiro | 900 | nao | segundos maximos; 0 faz uma consulta so |
| compact | booleano | true | nao | true corta o relatorio em 500 caracteres e mostra 5 fontes |
| task_id | texto | nenhum | nao | acompanha uma tarefa especifica |
| query | texto | nenhum | nao | casa tarefa quando o id muda (busca profunda) |
| auto_import | booleano | false | nao | true importa TUDO ao terminar |

Exemplo: `max_wait` 90, `poll_interval` 10. Devolveu `completed` em menos de 20 segundos, 10 fontes encontradas (a lista mostrou 5 e disse "e mais 5") e relatorio vazio no modo fast.

O `status` devolvido e o da busca (`in_progress`, `completed`, `no_research`), nunca `success`. Quando `completed` e sem `auto_import`, o retorno traz `next_action` com a chamada pronta de `research_import`.

### research_import

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| notebook_id | texto | nenhum | sim | id ou apelido |
| task_id | texto | nenhum | sim | id da tarefa devolvido por `research_start` |
| source_indices | texto ou lista de inteiros | todas | nao | posicoes na lista COMPLETA, comecando em 0 |
| timeout | numero | 300.0 | nao | segundos |
| cited_only | booleano | false | nao | true importa so as citadas no relatorio e ignora `source_indices` |

Exemplo: `source_indices` [0, 2]. Devolveu `success`, mas `imported_count` 1, nao 2: so a fonte de indice 0 apareceu na resposta. A ferramenta nao disse por que a de indice 2 ficou de fora.

Depois, a segunda fonte entrou no caderno mesmo assim, com o ENDERECO no lugar do titulo. Ela apareceu no `notebook_get` alguns minutos depois.

Divergencia: a leitura do codigo do conector indica que indice fora da lista e descartado sem aviso, mas o indice 2 estava dentro da lista de 10 fontes. Vale o teste: `imported_count` pode ser menor que o numero de fontes que de fato entram.

## Erros conhecidos

Nenhum destes apareceu no teste. As mensagens vem da leitura do codigo do conector.

| Mensagem | Causa | O que fazer |
| --- | --- | --- |
| `Please provide either a notebook_id or a title for a new notebook.` | `research_start` sem caderno e sem titulo. | Passar `notebook_id`. |
| `Invalid source '<x>'. Must be one of: web, drive` | `source` invalido. | Usar `web` ou `drive`. |
| `Invalid mode '<x>'. Must be one of: fast, deep` | `mode` invalido. | Usar `fast` ou `deep`. |
| `Deep research is web-only. Use --mode fast for Drive search.` | `deep` com `drive`. | Usar `fast`. |
| `Please provide a search query.` | `query` vazio. | Escrever a busca. |
| `Failed to start research - Google API error code N (<detalhe>).` + `This is likely a transient issue. Try again in a few minutes, or use --mode fast.` | Erro do Google ao iniciar. | Esperar e repetir, ou usar `fast`. |
| `Failed to start research - no confirmation from API.` | Resposta vazia. | Conferir o caderno antes de repetir. |
| `Research task not found. Ensure the task has completed.` | `research_import` nao achou a tarefa. | Conferir o `task_id` e o `research_status`. |
| `No sources were found in the research results.` | Busca sem fontes. | Refazer a busca com outro texto. |
| `None of the specified indices matched available sources.` | Nenhum indice de `source_indices` bateu. | Conferir a lista completa. |
| `Failed to import sources - no confirmation from API.` | Resposta vazia na importacao. | Conferir as fontes do caderno antes de repetir. |

## Armadilhas

- `research_start` sem `notebook_id` cria caderno novo (se vier `title`). O caderno novo fica mesmo se a busca falhar.
- `research_status` bloqueia por ate 900 s por padrao. No teste o modo fast terminou em menos de 20 s, mas `max_wait` 0 evita esperar.
- Com `compact` true so 5 fontes aparecem, mas as posicoes de `source_indices` valem para a lista completa (10 no teste).
- `imported_count` pode dizer menos do que entrou. Depois de importar, conferir com `notebook_get` e esperar um pouco.
- Fonte importada pode chegar com o endereco no lugar do titulo; renomear com `source_rename` se precisar.
- `auto_import` true importa todas as fontes e engole o erro: se falhar, `imported` fica false sem mensagem.
- `research_import` nao confere se a busca terminou. Esperar o `completed` antes.
- `cited_only` true: se nenhuma fonte citada puder ser importada, o conector importa TODAS.
- O modo fast nao trouxe relatorio (campo vazio).
- Importar fonte escreve no caderno. Em caderno real do aluno, so com o pedido dele.
- Nao se sabe se a busca gasta cota. No teste, a janela curta de `usage_get` foi de 15,11% para 15,64% depois de escritas e da pesquisa; o teste nao separa o que cada uma custou.

## Marca de teste da pagina

- `research_start`: testado (modo fast, fonte web, com `notebook_id`). Modo deep e fonte drive: NAO testado.
- `research_status`: testado (`max_wait` 90, `poll_interval` 10).
- `research_import`: testado (`success`, mas `imported_count` 1 para `source_indices` [0, 2]; a segunda fonte entrou depois, com o endereco como titulo).
