# Criar material (Estudio)

O prefixo das ferramentas depende do agente (no Claude Code, `mcp__gemini-notebook-mcp__<ferramenta>`). Esta pagina escreve so o nome da ferramenta. Os exemplos vem de uma conta real testada em outubro de 2026, com nomes e ids trocados por exemplos.

## Por que existe

Este grupo cria materiais a partir das fontes do caderno (audio, video, infografico, slides, relatorio, cartoes, prova, tabela, mapa mental), acompanha a fila, baixa o arquivo pronto e exporta para o Google Docs e Sheets. O risco principal e gastar cota sem perceber: no teste, infografico, slides e audio somaram cerca de 25 pontos da janela curta de uso.

O segundo risco e esquecer que `studio_create` roda em segundo plano. A chamada volta na hora e o material fica pronto minutos depois.

## Ferramentas do grupo

| Ferramenta | O que faz | Efeito na conta | Marca de teste |
| --- | --- | --- | --- |
| `studio_create` | Cria um material de um dos 9 tipos aceitos (existe tambem `interactive_report`, nao testado). | cria tarefa em segundo plano; gasta cota | testado (ver "Marca de teste da pagina" por tipo) |
| `studio_status` | Lista materiais e andamento; renomeia material; lista os tipos aceitos. | leitura (`status`, `list_types`); escrita (`rename`) | testado `status` e `list_types`; `rename` NAO testado |
| `studio_revise` | Cria um slide deck NOVO a partir de um existente, com instrucoes por slide. | cria tarefa em segundo plano; gasta cota | NAO testado |
| `studio_delete` | Apaga um material. | apaga (irreversivel) | NAO testado |
| `report` | Le e gera elementos de um relatorio INTERATIVO. | leitura (`get`, `elements`); `generate` com `confirm` cria tarefa e gasta cota | NAO testado |
| `download_artifact` | Baixa um material pronto para o computador do aluno. | leitura da conta; escrita no disco | testado (ver abaixo por formato) |
| `download_all_artifacts` | Baixa todos os materiais prontos de um caderno ou de todos. | leitura da conta; escrita no disco | NAO testado |
| `export_artifact` | Exporta relatorio para Google Docs ou tabela para Google Sheets. | escrita (cria arquivo novo no Drive do aluno) | testado (docs e sheets) |

## Antes de chamar

```
SE o login nao foi conferido nesta sessao:
  conferir antes (SKILL.md, Passo 1); invalido: parar e pedir ao aluno rodar `nlm login`
  nao ler nem imprimir cookie ou arquivo de login
SENAO SE a chamada e so leitura (studio_status em status ou list_types, report em get ou elements):
  pode chamar
SENAO SE a chamada cria material (studio_create, studio_revise, report generate):
  e escrita e gasta cota: so depois de pedido do aluno, no alcance dele; `confirm` true so depois desse pedido
  conferir `usage_get` antes: a janela curta foi de 15% a 48% em cerca de 17 minutos de teste
  SE e so para experimentar → usar um caderno de teste que o aluno criou
SENAO SE a chamada baixa (download_artifact, download_all_artifacts):
  grava no disco do aluno, so dentro da pasta de downloads do conector
SENAO SE a chamada exporta (export_artifact) ou renomeia (studio_status rename):
  export cria arquivo novo no Drive do aluno, efeito fora do NotebookLM: so com pedido dele
SENAO SE a chamada apaga (studio_delete):
  mostrar ao aluno qual material, de qual caderno; esperar o "sim" dele; so entao chamar com `confirm` true
SENAO:
  nenhuma acao necessaria
```

## Como chamar cada ferramenta

### studio_create

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| `notebook_id` | texto | nenhum | sim | id ou apelido |
| `artifact_type` | texto | nenhum | sim | `audio`, `video`, `infographic`, `slide_deck`, `report`, `flashcards`, `quiz`, `data_table`, `mind_map` (existe tambem `interactive_report`, nao testado) |
| `confirm` | booleano | False | sem ele so mostra previa e NAO cria | True so depois do pedido do aluno |
| `source_ids` | lista | vazio (todas as fontes) | nao | ids reais de fonte |
| `language` | texto | variavel `NOTEBOOKLM_HL` ou `en` | nao | codigo de idioma (ex.: `pt-BR`); `pt-BR` foi aceito em 8 criacoes que passaram (relatorio, quiz, flashcards, tabela, infografico, slides, audio, video), mas quiz e flashcards ignoram idioma e o quiz saiu em ingles |
| `focus_prompt` | texto | vazio | nao | texto livre; so audio, video, infografico, slides, cartoes, prova; nao usado no teste |

O teste so chamou com `confirm` true, depois de o aluno liberar. Nenhuma previa foi testada; o texto da previa vem so da leitura do codigo do conector (`status: pending_confirmation`, `settings`, `note`). A validacao do TIPO vem antes do `confirm`; a dos valores das opcoes so depois, entao previa com formato errado nao reclama.

A leitura do codigo do conector indica que o material que demora volta `artifact_status: in_progress`. O teste mostrou outra coisa: `queued` (quiz, cartoes, infografico, slides, audio, video) e `unknown` (relatorio, tabela). Vale o teste.

Campos que a chamada devolve: `artifact_type`, `artifact_id`, `artifact_status`, `message`, `notebook_url`, `status`.

#### Opcoes e exemplo por tipo

| Tipo | Opcoes (padrao em negrito) | Exemplo e resultado |
| --- | --- | --- |
| audio | `audio_format` **deep_dive**, brief, critique, debate; `audio_length` short, **default**, long; `language`; `focus_prompt` | `audio_format` brief, `audio_length` short, `language` pt-BR, `confirm` true. Ficou `queued`. Pronto com titulo gerado pelo Google; m4a de 96 s |
| video | `video_format` **explainer**, brief, cinematic, short; `visual_style` **auto_select**, custom, classic, whiteboard, kawaii, anime, watercolor, retro_print, heritage, paper_craft (nao vale em cinematic e short); `video_style_prompt` (exige custom); `language`; `focus_prompt` | `video_format` brief, `visual_style` classic, `language` pt-BR, `confirm` true. Ficou `queued` por cerca de 20 minutos, com outros itens na frente, e depois `completed`. Baixado como MP4 de 149 s |
| infographic | `orientation` **landscape**, portrait, square; `detail_level` concise, **standard**, detailed; `infographic_style` **auto_select**, sketch_note, professional, bento_grid, editorial, instructional, bricks, clay, anime, kawaii, scientific; `language`; `focus_prompt` | `orientation` portrait, `detail_level` concise, `language` pt-BR, `confirm` true. Ficou `queued`. Pronto com titulo gerado pelo Google |
| slide_deck | `slide_format` **detailed_deck**, presenter_slides; `slide_length` short, **default**; `language`; `focus_prompt` | `slide_format` presenter_slides, `slide_length` short, `language` pt-BR, `confirm` true. Ficou `queued`. Pronto |
| report | `report_format` **Briefing Doc**, Study Guide, Blog Post, Create Your Own, Interactive (maiuscula e espaco importam); `custom_prompt`; `report_template` (so Interactive: learning_overview); `language`. Sem `focus_prompt` | `report_format` Briefing Doc, `language` pt-BR, `confirm` true. `artifact_status` unknown. Interactive: NAO testado |
| flashcards | `difficulty` easy, **medium**, hard; `focus_prompt`. Sem idioma | `difficulty` easy, `language` pt-BR, `confirm` true. Ficou `queued` |
| quiz | `question_count` (padrao 2, sem maximo conhecido); `difficulty`; `focus_prompt`. Sem idioma | `question_count` 3, `difficulty` easy, `language` pt-BR, `confirm` true. Ficou `queued`. Saiu em INGLES |
| data_table | `description` OBRIGATORIO; `language`. Sem `focus_prompt` | `description` preenchida, `language` pt-BR, `confirm` true. Status `unknown`. Pronto em portugues |
| mind_map | `title` (padrao Mind Map). O codigo do conector indica mapa pronto na chamada | `title` "Mapa mental de teste", `confirm` true: FALHOU. Sem titulo: FALHOU igual. `INVALID_ARGUMENT` duas vezes; nesta conta e hora o mapa mental nao saiu; causa nao descoberta |

### studio_status

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| `notebook_id` | texto | nenhum | sim (ate em `list_types`) | id ou apelido |
| `action` | texto | `status` | nao | `status`, `rename`, `list_types` |
| `artifact_id` | texto | None | sim em `rename` | em `status` filtra um material (e ignora `limit` e `offset`) |
| `new_title` | texto | None | sim em `rename` | novo titulo |
| `include_details` | booleano | False | nao | True traz prompts, ids de fonte, texto do relatorio, enderecos de midia |
| `limit` / `offset` | inteiro | 20 / 0 | nao | 1 a 100 / 0 ou mais |

Exemplos testados:
- `action` status, 28 s depois de pedir o relatorio: devolveu o relatorio com `status: unknown` e `completed: 0`.
- `include_details` true: ainda `unknown`; `report_content` "Briefing Doc"; `source_ids` com 4 fontes.
- `notebook_id` com apelido, sem outros argumentos: devolveu os 7 materiais; o apelido vale em `notebook_id`. Com `limit` 3 tambem funcionou.
- `action` list_types: devolveu 9 tipos com as opcoes de cada um. A lista omite `infographic_style` e o formato `Interactive`.
- `rename`: NAO testado. Forma de chamada: `action` rename, `artifact_id`, `new_title`.

Valores de `status` de um material: `queued`, `in_progress`, `completed`, `failed`, `suggested`, `unknown`. Qualquer codigo numerico do Google fora da lista conhecida vira `unknown`.

Achados do teste:
- O relatorio apareceu `unknown` logo depois de criar, e o download dele funcionou cerca de 46 s depois do pedido. Minutos depois ja estava `completed`. A tabela tambem saiu `unknown` ao ser criada. `unknown` logo depois de criar nao quer dizer falha.
- A fila anda um item por vez (infografico, audio, slides, video). Audio e slides ficaram `queued` por cerca de 2 minutos ou mais.
- O titulo do material muda quando ele fica pronto (o relatorio passou de "Teste" para um titulo gerado pelo Google).
- `studio_status` nao espera: cada chamada e uma consulta.

### studio_revise

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| `notebook_id`, `artifact_id` | texto | nenhum | sim | caderno; id de slide deck pronto |
| `slide_instructions` | lista de `{slide, instruction}` | nenhum | sim | `slide` inteiro a partir de 1; `instruction` nao vazia |
| `confirm` | booleano | False | sem ele so mostra previa | True so depois do pedido do aluno |

NAO testado: o teste parou de criar material para poupar cota. Forma da chamada: `slide_instructions` [{"slide": 1, "instruction": "..."}], `confirm` true. Cria slide deck NOVO e o original nao muda. O retorno traz `status: in_progress` no lugar de `success`; conferir o `artifact_id` novo.

### studio_delete

Parametros: `notebook_id`, `artifact_id`, `confirm` (False; sem True nao apaga). NAO testado.

### report

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| `notebook_id`, `artifact_id`, `action` | texto | nenhum | sim | `get`, `elements`, `generate` |
| `wait_for` | lista ou texto | vazio | nao | ids de elementos a esperar (so `elements`) |
| `timeout` | inteiro | 600 | nao | segundos de `wait_for` |
| `include_content` | booleano | False | nao | traz conteudo de quiz, cartoes e mapa mental prontos |
| `plan` | lista ou texto JSON | None | sim em `generate` | 1 a 20 itens com `element_id`, `steering_prompt` (ate 4000 caracteres), `settings` |
| `language` | texto | vazio | nao | vazio = idioma do relatorio |
| `confirm` | booleano | False | so em `generate` | True so depois que o aluno aprovar ESTE plano |

NAO testado: o teste criou relatorio Briefing Doc, nao Interactive, e `report` so abre relatorio interativo. Fluxo segundo a leitura do codigo: `studio_create` com `report_format` Interactive, esperar `completed`, `report` action elements, `generate` sem `confirm` (so valida e mostra o plano), mostrar ao aluno, repetir com `confirm` true.

### download_artifact

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| `notebook_id`, `artifact_type`, `output_path` | texto | nenhum | sim | tipos: `audio`, `video`, `report`, `interactive_report`, `mind_map`, `slide_deck`, `infographic`, `data_table`, `data_table_xlsx`, `file`, `quiz`, `flashcards` |
| `artifact_id` | texto | None | nao | sem ele baixa o ultimo |
| `output_format` | texto | `json` | nao | so quiz e cartoes: `json`, `markdown`, `html` |
| `slide_deck_format` | texto | `pdf` | nao | `pdf`, `pptx` |
| `wait`, `wait_timeout`, `poll_interval` | booleano, numero, numero | False, 180.0, 5.0 | nao | espera o material ficar disponivel |

Onde o arquivo vai: a descricao da ferramenta fala em `~/Downloads/gemini-notebook`, mas no teste (num computador com Linux) tudo foi gravado numa pasta `downloads` dentro da pasta de configuracao do conector. `output_path` e relativo a essa pasta; caminho fora dela e recusado. Depois de baixar, ler o caminho que a resposta mostra e contar ao aluno onde o arquivo ficou.

| Formato | Exemplo (argumentos e resultado) |
| --- | --- |
| report md | `artifact_type` report, `wait` true, `output_path` "Teste/relatorio-briefing.md". Gravou 14 KB em portugues do Brasil |
| quiz md | `artifact_type` quiz, `output_format` markdown. Gravou quiz.md de 8 KB, em ingles |
| flashcards json | `artifact_type` flashcards, `output_format` json. Gravou flashcards.json de 13 KB |
| data_table csv | `artifact_type` data_table. Gravou tabela.csv de 1,5 KB, com BOM no inicio |
| infographic png | `artifact_type` infographic. Gravou infografico.png de 4,4 MB |
| audio m4a | `artifact_type` audio, `wait` true, `wait_timeout` 120. Gravou audio.m4a de 96 s |
| slide_deck pdf | `artifact_type` slide_deck, `slide_deck_format` pdf. Gravou slides.pdf de 13 MB, 11 paginas |
| data_table_xlsx | `artifact_type` data_table_xlsx. Gravou tabela.xlsx que e TEXTO CSV, nao Excel |
| video mp4 | `wait` true. Gravou video.mp4 de 14 MB, 1280 x 720, 149 s, com audio |
| quiz json, quiz html, flashcards md ou html, slide_deck pptx, mind_map, interactive_report, file | NAO testado |

O conector promete xlsx, mas o teste gravou texto CSV com nome .xlsx. Para planilha de verdade, usar `export_artifact` com `sheets`.

### download_all_artifacts

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| `notebook_id` | texto | None | um dos dois | id ou apelido |
| `all_notebooks` | booleano | False | um dos dois | True varre todos os cadernos (ate 100) |
| `output_dir` | texto | `.` | nao | pasta relativa a pasta de downloads |
| `artifact_types` | lista | None (todos) | nao | mesmos tipos de download |
| `output_format`, `slide_deck_format` | texto | `json`, `pdf` | nao | como em `download_artifact` |
| `skip_existing` | booleano | False | nao | True pula arquivo existente |

NAO testado. Forma da chamada: `notebook_id` de um caderno, `skip_existing` true. Devolve `status` (`success`, `partial`, `error`), `output_dir`, `items[]`, `skipped[]`, `downloaded`, `failed`. Nao usar `all_notebooks` sem pedido claro do aluno.

### export_artifact

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
| --- | --- | --- | --- | --- |
| `notebook_id`, `artifact_id` | texto | nenhum | sim | ids reais |
| `export_type` | texto | nenhum | sim | `docs` ou `sheets` |
| `title` | texto | None | nao | padrao `NotebookLM Export` |

Exemplos testados: relatorio para `docs`, `title` "Teste - relatorio exportado": devolveu `success` e o endereco de um Google Doc no Drive. Tabela para `sheets`, `title` "Teste - tabela exportada": devolveu `success` e o endereco de uma planilha no Drive.

Cada export cria arquivo NOVO no Drive, sem checar duplicata. E efeito fora do NotebookLM: so com pedido do aluno. Avisar o aluno que o arquivo ficou no Drive dele.

## Erros conhecidos

| Mensagem exata | Causa | O que fazer |
| --- | --- | --- |
| `Could not create mind map - API error (code 3): INVALID_ARGUMENT.` | Mapa mental falhou duas vezes no teste; causa nao descoberta | Nao repetir sem o aluno pedir; avisar que o mapa mental nao saiu |
| quiz sai em ingles | Quiz nao tem opcao de idioma | Avisar o aluno antes de criar prova em portugues |
| `Cannot create <tipo>: NotebookLM auth is not valid. Run nlm login in a terminal ...` | Login vencido | Parar e pedir ao aluno rodar `nlm login` |
| `No sources found in notebook. Add sources before creating artifacts.` | Caderno sem fontes | Pedir fontes ao aluno |
| `Rate limited - <detalhe>. Wait a few minutes before retrying <tipo> creation.` | Codigo 8 do Google; o conector nao separa ritmo rapido de cota esgotada | Esperar 1 a 2 minutos, conferir `usage_get`, nao repetir em laco |
| `Unknown <rotulo> '<x>'. Valid options: ...` | Valor invalido de opcao, so depois do `confirm` | Corrigir o valor |
| `video format 'cinematic' does not support --style. Use --focus to pass creative direction ...` | `visual_style` em `cinematic` ou `short` | Tirar o estilo ou usar `focus_prompt` |
| `Invalid report_format: '<x>'. Must be one of: ...` | Formato de relatorio errado | Copiar o nome exato, com maiuscula e espaco |
| `Refusing to write outside the download directory. '<caminho>' is not inside '<raiz>'. ...` | `output_path` fora da pasta de downloads | Usar caminho relativo |
| `NotebookLM delivers AAC audio in an MP4 container; cannot honor '<ext>' suffix. ...` | Audio salvo com .mp3, .wav e parecidos | Usar .m4a |
| `<Tipo> is complete, but its media may still be propagating or may be unavailable.` / `<tipo> is not ready or does not exist.` | Baixou antes de ficar pronto | Repetir com `wait` true |
| `Export type must be 'docs' or 'sheets' (got '<x>')` / `Export failed: <detalhe>` | Tipo de export errado ou falha do Google | Corrigir ou avisar o aluno |
| `Deletion not confirmed. Set confirm=True after user approval.` | `studio_delete` sem confirm | So repetir com `confirm=true` depois do "sim" do aluno |

## Armadilhas

- `confirm` true so depois do pedido do aluno. Sem ele o conector so mostra previa.
- A previa nao valida valores de opcao. O erro vem depois do `confirm`, quando o pedido ja foi.
- Idioma: vazio vira `en`. Mandar `language` em audio, video, infografico, slides, relatorio e tabela. Quiz, cartoes e mapa mental nao recebem idioma.
- Cota: relatorio, quiz, cartoes e tabela somaram cerca de 2,6 pontos da janela curta (15,64% para 18,22%). Infografico, slides e audio somaram cerca de 25 pontos (18,22% para 43,38%). A janela desliza: o numero pode cair. Medido numa conta com plano pago; o conector nao diz o custo por chamada.
- `unknown` logo depois de criar nao e falha. Conferir de novo, ou tentar o download com `wait` true.
- Fila: um item por vez; nao pedir tudo achando que sai junto. Audio e slides esperaram minutos, e o video cerca de 20 minutos.
- `studio_status` nao espera; repetir a consulta. O titulo muda quando o material fica pronto, entao achar por `artifact_id`, nao por titulo.
- No teste, a pasta de downloads ficava dentro da pasta de configuracao do conector, que tambem guarda o login. Nao listar nem abrir o resto dessa pasta.
- `report` nao abre relatorio comum. Para ler Briefing Doc: `download_artifact` tipo report.
- `pipeline run` e `batch studio` pulam a previa e podem criar varios materiais; nao usar sem pedido claro do aluno.

## Marca de teste da pagina

- `studio_create` audio: testado
- `studio_create` video: testado (criar, acompanhar e baixar; leva cerca de 20 minutos na fila)
- `studio_create` infographic: testado
- `studio_create` slide_deck: testado
- `studio_create` report (Briefing Doc): testado; formato Interactive: NAO testado
- `studio_create` flashcards: testado
- `studio_create` quiz: testado (saiu em ingles)
- `studio_create` data_table: testado
- `studio_create` mind_map: falhou duas vezes: `Could not create mind map - API error (code 3): INVALID_ARGUMENT.`
- `studio_status` status e list_types: testado; rename: NAO testado
- `studio_revise`: NAO testado
- `studio_delete`: NAO testado
- `report`: NAO testado
- `download_artifact`: testado em report md, quiz md, flashcards json, data_table csv, infographic png, audio m4a, slide_deck pdf e video mp4; data_table_xlsx testado com defeito (gravou CSV); quiz json, pptx, mind_map: NAO testado
- `download_all_artifacts`: NAO testado
- `export_artifact`: testado (docs e sheets)
