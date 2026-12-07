# Conta e limites

Nesta pagina o nome da ferramenta aparece sem prefixo. Cada agente mostra o prefixo do seu jeito (no Claude Code, `mcp__gemini-notebook-mcp__<ferramenta>`). Os exemplos vem de uma conta real testada em outubro de 2026.

## Como o conector se liga

O conector roda no computador do proprio aluno e fala com o NotebookLM usando o login Google dele. Esse login e criado pelo comando `nlm login`, que abre o Chrome. O agente nao faz o login: quem entra na conta Google e o aluno.

A skill nao depende de rede privada, servidor externo ou segundo conector. Se o computador do aluno estiver desligado ou sem internet, as ferramentas nao respondem.

## Regra de login

O login do Google pode expirar em poucos minutos ou em dias. Num teste, um login importado de uma copia deixou de valer em menos de 15 minutos, e `nlm login --check` devolveu `Authentication failed: Credentials have expired` e `server_info` passou a mostrar `auth_status: stale`. Um login refeito por uma janela anonima do navegador seguiu valido por mais de 44 minutos nas checagens. A causa da queda rapida nao foi confirmada, e nao sabemos se a janela anonima e o melhor jeito de refazer o login. O conector trata o login como vencido depois de cerca de 7 dias, e o cookie de conta Google pode morrer antes. A duracao total do login feito com `nlm login` direto nao foi medida por inteiro.

```
SE vai operar o NotebookLM:
  rodar uma leitura leve (`server_info` ou `notebook_list`) antes da primeira chamada e de novo antes de cada escrita seguinte
  SE responder sem erro de login → seguir
  SE vier erro de login → parar e pedir ao aluno rodar `nlm login` (abre o Chrome; ele entra na conta Google dele)
SE o login nao fica salvo (o aluno entrou e o erro volta logo em seguida):
  pedir ao aluno rodar `nlm auth storage set file` e depois `nlm login` de novo
  avisar que, nesse modo, o arquivo de login fica em texto simples no computador dele e nao deve ser enviado a ninguem
SE vai usar save_auth_tokens:
  nao usar; a ferramenta recebe cookies colados, que sao segredos da conta
SE vai usar refresh_auth, profile switch ou `nlm login --clear`:
  so se o aluno pedir; `nlm login --clear` apaga os dados do navegador do conector antes do login, usado para trocar de conta Google
SE a chamada pode imprimir cookie ou conteudo de login:
  nao imprimir
SENAO:
  nenhuma acao necessaria
```

## Por que existe

Este grupo mostra o estado da conexao e da cota, troca conta, mexe no login, roda operacoes em lote e compartilha cadernos. Quase tudo aqui ou tem efeito fora do alcance do teste (compartilhar, login) ou gasta cota em varios cadernos (lote, roteiros). O risco principal e agir sem pedido claro do aluno: compartilhar sem pedir, ou gastar cota sem previa, porque `batch` em `studio` e `pipeline run` pulam a previa de confirmacao.

## Ferramentas do grupo

| Ferramenta | O que faz | Efeito na conta | Marca de teste |
|---|---|---|---|
| server_info | Mostra versao, login, contas salvas e ferramentas visiveis. | leitura | testado |
| usage_get | Mostra quanto do plano resta nas duas janelas de uso. | leitura | testado |
| profile | Lista contas Google salvas, mostra detalhes ou troca a conta. | list e status: leitura; switch: escrita local | testado list; status e switch NAO testados |
| refresh_auth | Recarrega e renova o login. | escrita local (credenciais) | NAO testado |
| save_auth_tokens | Grava cookies colados como login. | escrita local (credenciais) | NAO testado; nao usar |
| batch | Mesma operacao em varios cadernos. | gasta cota, escreve, apaga ou cria tarefa em segundo plano | NAO testado |
| pipeline | Roda, lista ou define roteiros de varios passos. | list: leitura; create: escrita local; run: escreve e gasta cota | testado list; run e create NAO testados |
| notebook_share_status | Mostra se o caderno e publico e quem tem acesso. | leitura | testado |
| notebook_share_public | Liga ou desliga o link publico. | compartilha | NAO testado |
| notebook_share_invite | Convida uma pessoa por e-mail. | compartilha | NAO testado |
| notebook_share_batch | Convida varias pessoas. | compartilha | NAO testado |

## Antes de chamar

```
SE vai chamar server_info, usage_get, profile (list ou status), pipeline (list) ou notebook_share_status:
  chamar sem pedir autorizacao (so leitura)
SE vai gerar material, perguntar em varios cadernos ou rodar roteiro:
  chamar usage_get antes e olhar a janela curta
  SE a janela curta passa de 50% → parar e avisar o aluno (50% e limite de cautela desta skill; o conector nao fixa limite; num teste o video foi adiado com a janela em 43%)
SE vai chamar refresh_auth, save_auth_tokens ou profile switch:
  seguir a "Regra de login" acima
SE vai chamar notebook_share_public, notebook_share_invite ou notebook_share_batch:
  mostrar ao aluno o que sera compartilhado, com quem e com qual papel (viewer ou editor)
  esperar o "sim" dele nesta conversa; so entao chamar
  nao ha ferramenta para desfazer convite ou remover colaborador
SE vai chamar batch ou pipeline run:
  parar; criam material em varios cadernos ou gastam cota; so com pedido claro do aluno, dizendo antes ao aluno quais cadernos e o que sera criado
SENAO:
  nenhuma acao necessaria
```

## Como chamar cada ferramenta

### server_info

Sem parametros.

Exemplo: `server_info` sem argumentos. Devolveu `success`, 53 ferramentas visiveis, `auth_status` configured. Na primeira sessao: versao 0.15.8, sem atualizacao pendente, perfil `default`, armazenamento em arquivo, 53 registradas, 53 visiveis, 0 ocultas.

Valores de `auth_status`: `configured` login bom; `not_configured` sem login; `stale` vencido; `unverified` a checagem nao terminou e o login pode estar bom; `error` falha na checagem. O estado do login pode estar defasado ate 30 s. A ferramenta consulta o site PyPI com limite de 2 s. `provider_capabilities` vem `not_probed` em todo retorno.

### usage_get

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| profile | texto | None | nao | nome de conta salva; usa cliente isolado |

Exemplo: `usage_get` sem argumentos. Devolveu `success`: janela curta 15,1% usada com hora de reinicio; janela semanal 0,96% usada com data de reinicio; plano pago.

Medidas da janela curta no mesmo dia, numa conta com plano pago (uma observacao, nao tabela de custo): 15,11% antes das escritas, 15,64% depois de pergunta e pesquisa, 18,22% depois de relatorio, quiz, cartoes e tabela, 43,38% depois de infografico, slides e audio, 37,8% poucos minutos depois, porque a janela desliza e o numero nao so sobe. Semanal: 2,04%. O conector nao diz o custo de nenhuma chamada. `percent_used` vazio significa desconhecido, nao zero. Conta gratis tem limites menores e nao foi medida.

### profile

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| action | texto | `list` | nao | `list`, `status`, `switch` |
| name | texto | vazio | sim em `switch` | nome de conta salva |
| make_default | booleano | False | nao | True muda a conta padrao do terminal; so se o aluno pedir |

Exemplo: `profile` com `action` list. Devolveu `success`: 1 conta (`default`), ativa, armazenamento em arquivo. `status` e `switch`: NAO testado. `switch` troca a conta de TODO o conector, inclusive outras conversas, ate o conector reiniciar.

### refresh_auth

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| profile | texto | None | nao | conta a recarregar; nao troca a conta ativa |

NAO testado. Forma de chamada: `refresh_auth` sem argumentos. Recarrega o login do disco, valida e, se vencido, tenta renovar abrindo o navegador salvo sem tela. So a pedido do aluno.

### save_auth_tokens

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| cookies | texto | nenhum | sim | cabecalho de cookies de login (segredo da conta) |

NAO testado, e nao deve ser usado: a ferramenta recebe segredos do login. O agente nao monta nem pede cookie. O aluno refaz o login com `nlm login`.

### batch

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| action | texto | nenhum | sim | `query`, `add_source`, `create`, `delete`, `studio` |
| query / source_url / titles | texto | None | sim na acao correspondente | pergunta / endereco / titulos separados por virgula |
| artifact_type | texto | `audio` | nao | em `studio`, sem opcoes (idioma `en`) |
| notebook_names, tags, all | texto, texto, booleano | None, None, False | um dos tres | nomes ou ids / marcas / `all` pega os 100 primeiros |
| confirm | booleano | False | so em `delete` | True so depois do "sim" do aluno |

NAO testado: cria material em varios cadernos ou gasta cota. `query` e `studio` gastam cota; `add_source` e `create` escrevem; `delete` apaga. `studio` e `add_source` nao pedem `confirm`. `studio` cria sem opcao nenhuma, em ingles. Erro de um caderno vira `success: false` no item e nao para os outros.

### pipeline

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| action | texto | nenhum | sim | `run`, `list`, `create` |
| notebook_id | texto | None | sim em `run` | id ou apelido |
| pipeline_name | texto | None | sim em `run` e `create` | letras, numeros, ponto, hifen, sublinhado; 1 a 64 caracteres |
| input_url | texto | vazio | nao | substitui `$INPUT_URL` nos passos |
| steps | lista | None | sim em `create` | cada passo `{"action": nome, "params": {...}}` |

Exemplo: `pipeline` com `action` list. Devolveu `success` com 3 roteiros prontos: `ingest-and-podcast`, `research-and-report`, `multi-format`. Nenhum foi rodado: criam material e gastam cota. `run` e `create`: NAO testado. `run` nao tem `confirm`, pode ter passo de apagar caderno e para no primeiro erro.

### notebook_share_status

| Parametro | Tipo | Padrao | Obrigatorio | Valores aceitos |
|---|---|---|---|---|
| notebook_id | texto | nenhum | sim | id ou apelido |

Exemplo: `notebook_share_status` num caderno. Devolveu `success`: privado (`restricted`), 1 pessoa, o dono. Esta e a unica ferramenta de compartilhar que foi chamada.

### notebook_share_public, notebook_share_invite, notebook_share_batch

| Ferramenta | Parametros | Observacao |
|---|---|---|
| notebook_share_public | `notebook_id`; `is_public` (padrao True) | So com `notebook_id` LIGA o link publico. Sem `confirm`. |
| notebook_share_invite | `notebook_id`, `email`; `role` (`viewer` padrao, ou `editor`) | Envia o convite na hora. Sem `confirm`. |
| notebook_share_batch | `notebook_id`, `recipients` (lista de `{email, role?}`), `confirm` | Sem `confirm` devolve `status: "confirmation_required"`, que nao e erro nem sucesso. |

NAO testado: efeito externo. Nao se sabe se o convidado recebe e-mail. Nao existe ferramenta para remover colaborador nem desfazer convite. Como `notebook_share_public` e `notebook_share_invite` nao tem `confirm`, a confirmacao e do agente: mostrar o que vai fazer e esperar o "sim" do aluno antes de chamar.

## Erros conhecidos

| Mensagem exata | Causa | O que fazer |
|---|---|---|
| `Authentication failed: Credentials have expired` (do `nlm login --check`) | Login vencido. | Parar e pedir ao aluno rodar `nlm login`. |
| `No authentication found. Either: 1. Run 'nlm login' ...` | Sem login salvo nem cookies no ambiente. | Parar e pedir ao aluno rodar `nlm login`. |
| `Cached auth is no longer valid and <motivo>. Run nlm login in a terminal to re-authenticate.` | `refresh_auth` achou login vencido. | Pedir ao aluno rodar `nlm login`. |
| `OS credential store is locked or unavailable. ...` | Cofre do sistema travado. | Pedir ao aluno desbloquear o computador, ou rodar `nlm auth storage set file` e `nlm login` de novo. |
| `Missing required cookies: [...]` | `save_auth_tokens` sem cookie obrigatorio. | Parar; o aluno refaz o login com `nlm login`. |
| `Could not read plan usage - <detalhe>` | `usage_get` falhou; pode ser login vencido, nao cota esgotada. | Rodar `nlm login --check`. |
| `Gemini Notebook returned no usage information (plan: <nivel>).` | `usage_get` sem janelas. | Tratar uso como desconhecido. |
| `Profile '<x>' not found. Available profiles: ...` / `name is required for action='switch'` | `profile switch` mal chamado. | Listar com `profile` list. |
| `Batch delete not confirmed. Ask the user to confirm before setting confirm=True.` | `batch` delete sem `confirm`. | So repetir depois do "sim" do aluno. |
| `Please specify --notebooks, --tags, or --all.` | `batch` sem alvo. | Informar o alvo. |
| `Pipeline '<x>' not found. Use pipeline_list to see available pipelines.` | Roteiro inexistente. A ferramenta real e `pipeline(action="list")`; `pipeline_list` nao existe. | Listar com `pipeline` list. |
| `Role must be 'viewer' or 'editor' (got '<x>')` / `Google denied the invitation (permission denied).` | Convite com papel invalido, ou recusado pelo Google. | Avisar o aluno. |

## Armadilhas

- `notebook_share_public` com so o `notebook_id` torna o caderno publico.
- Roteiros vivem no computador do conector, nao na conta Google; `pipeline create` com nome existente sobrescreve sem aviso.
- O `nlm login` abre o Chrome e precisa de tela. O que acontece sem o Chrome instalado nao foi testado. O Windows tambem nao foi testado.

## Marca de teste da pagina

- server_info: testado
- usage_get: testado
- profile: testado (list); status e switch NAO testados
- refresh_auth: NAO testado
- save_auth_tokens: NAO testado; nao usar
- batch: NAO testado
- pipeline: testado (list); run e create NAO testados
- notebook_share_status: testado
- notebook_share_public: NAO testado
- notebook_share_invite: NAO testado
- notebook_share_batch: NAO testado
