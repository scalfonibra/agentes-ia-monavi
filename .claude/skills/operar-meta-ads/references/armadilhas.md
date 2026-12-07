# Armadilhas da Meta (valem para qualquer conta)

Levantadas de uso anterior da Meta (23-11-2026). Os codigos G e A sao so identificadores. Cada armadilha diz o que a Meta faz, o erro que aparece e o que fazer. Onde so vale para API ou so para MCP, esta escrito.

```
SE uma chamada de escrita deu erro:
  ler codigo e subcodigo na tabela abaixo
  SE esta na tabela -> aplicar o conserto
  SE nao esta -> parar naquela peca, registrar codigo, subcodigo e mensagem no historico do cliente, avisar o integrante
  nao repetir a mesma chamada mais de uma vez sem mudar nada
```

## Campanha

- **G3 e G11 (budget)**: a campanha precisa declarar `is_adset_budget_sharing_enabled` (true ou false). Sem declarar, erro subcode 4834011. Com orcamento no conjunto, usar `false`: cada conjunto gasta so a propria verba, e com `true` um conjunto rouba verba do outro e o teste perde a leitura. Com orcamento na campanha e `true`, erro 4834002.
- **G3 (lance)**: `bid_strategy` padrao vem como lance com teto e exige `bid_amount`. Usar `LOWEST_COST_WITHOUT_CAP` de forma explicita.
- **A18 (colisao de codigo)**: o codigo A18 aparece com dois assuntos nas fontes (`instagram_actor_id` descontinuado; budget sharing). Use o nome do assunto, nao o codigo.

## Conjunto

- **A8**: com `advantage_audience: 1`, `age_max` tem de ser 65. Senao erro 1870189. Conserto: `POST /<adset_id>` com o `targeting` corrigido.
- **A11**: existem dois campos de Advantage distintos (`targeting_automation.advantage_audience` e `targeting_relaxation_types`). Quando a campanha nao usa Advantage, zerar os dois. Nos conjuntos do pacote o Advantage de publico esta LIGADO, entao nao zerar o primeiro.
- **A1**: usar publico personalizado exige aceite dos Termos de Custom Audience na conta (erro 1870090). O aceite e manual, em `https://business.facebook.com/ads/manage/customaudiences/tos/?act=<ID da conta>`: e uma declaracao da pessoa sobre os dados, e o agente so clica com sim explicito dela. Conferir antes de criar. Depois do aceite, anuncio em rascunho que guardou o erro precisa de uma edicao sem mudanca (`ads_update_entity` com o mesmo `name`) para revalidar [testado 30-11-2026].
- **A2**: achar publico por nome pode pegar versao antiga em CAIXA ALTA (erro 3858527). Usar o id guardado em `meta.lista_compradores_publico_id`; se for buscar por nome, usar nome exato e conferir `operation_status` 200.
- **A14**: o `attribution_spec` do conjunto nao muda depois de criado (erro 1504040). Conserto: criar outro conjunto.
- **G4 (posicionamento, so API)**: o nome do reels no Facebook pode ser recusado como `reels`. Regra pela API: usar `facebook_reels`; se a Meta recusar, criar com `feed` e `story`, registrar no historico do cliente e avisar. Pelo MCP, `facebook_reels` foi aceito [testado 23-11-2026] (ver `conexao-mcp.md`).
- **A9 e A13**: horario por dia (`adset_schedule`) exige `pacing_type: ["day_parting"]`, orcamento total com data de fim e minutos em multiplos de 60. O pacote usa horario por dia em compra e mensagem (regras-de-trafego.md, secao 3b).
- **G10 (piso de gasto no conjunto)**: soma dos pisos acima de cerca de 25% do orcamento da campanha trava a ativacao (erro 1885648). O pacote nao usa piso por conjunto (orcamento no conjunto).
- **A16**: warning 1885697 (soma dos pisos igual ao orcamento) e ignoravel. Nao se aplica ao pacote.
- **A4 (destino do seguidor)**: conjunto de seguidor sem `destination_type: INSTAGRAM_PROFILE` leva a pessoa ao navegador, nao ao app do Instagram.
- **Data de fim**: data de fim hoje e recusada; a Meta exige pelo menos 24 horas de programacao (visto no teste de 23-11-2026).

## Criativo e anuncio

- **G2**: criativo sem `instagram_user_id` sai sem o perfil do Instagram, "capenga". Conferir lendo o criativo.
- **A3**: criativo de COMPRA (conjunto de conversao) sem botao de acao (`call_to_action`) com link falha (erro 1815159). Em compra, sempre mandar botao com link. Mensagem manda `WHATSAPP_MESSAGE` com `https://api.whatsapp.com/send`. Seguidor e engajamento: `NO_BUTTON` dispensa link, sem contradizer a M-11 [M43].
- **A7**: `VIEW_MENU` nao e botao valido. Usar `LEARN_MORE`.
- **Boost de post do Instagram** (proibido no pacote, M37; fica so como referencia do que o erro significa): enviar `source_instagram_media_id` e `instagram_user_id` no topo; NAO enviar `object_story_spec` junto (erro 1487929). O `link` de topo e obrigatorio junto com o botao (erro 2061015).
- **A10**: post que veio de Advantage+ Catalog nao pode ser reusado (erro 1815017). Conserto: trocar por outro post e avisar o integrante.
- **A15**: Reel com musica protegida nao vira anuncio (erro 1815159 ou 1815017). Conserto: trocar de post.
- **A17**: post publicado no Instagram por cross-post do Facebook se impulsiona por `object_story_id` no formato `<id da pagina>_<id do post>`, nao por `object_story_spec` com `instagram_actor_id`.
- **G7 (criativo nao se edita)**: tentar mudar conteudo de criativo da erro 1815573. Conserto: criar outro criativo e apontar o anuncio (`POST /<ad_id>` com `creative={"creative_id": "<novo>"}`). `url_tags` so se le no criativo, nao no anuncio.
- **G8**: a legenda de video (`video_data.message`) nao aparece no GET. Nao da para provar por leitura; conferir pelo que foi enviado.
- **G9**: legenda com `\n` escrito como texto aparece assim no anuncio. Normalizar para quebra de linha real antes de enviar. Vale em todo anuncio com legenda nova (criativo por arquivo, legenda.md).
- **G1 (so MCP)**: nao se sabe se o MCP oficial aceita `url_tags`. LACUNA: conferir no esquema da ferramenta de criar criativo (nao testado em 23-11-2026).
- **G5 (so API)**: subir imagem por link (`url`) falha com erro "#3 capability"; usar envio de arquivo (multipart). Vale quando o material precisa de arte nova ou de criativo por arquivo; o resto sai de post do Instagram.
- **G6 (listar posts)**: para achar a midia de um post organico, listar `/media` paginado. Converter o codigo do link (shortcode) em id nao e confiavel (`is_transient`).
- **A5 (tracking_specs, so API)**: pelo MCP o formato foi aceito e gravado (M-15). Pela API, `tracking_specs` no anuncio so grava na versao `v23.0` da Graph API e com o pixel como numero inteiro. Em outra versao a chamada aceita e nao grava. Conferir lendo `GET /<ad_id>?fields=tracking_specs`. Vale para todos os tipos, inclusive compra [Della, 30-11-2026].

## Armadilhas novas do MCP oficial (esquema e testes de 23 e 30-11-2026; o que nao tem marca [testado] segue como LACUNA)

- **M-1 (rascunho)**: toda campanha, conjunto e anuncio criado pelo MCP nasce em rascunho (DRAFT). Nao existe campo `status` nas ferramentas de criar. Nao tentar mandar `status`. [testado 23-11-2026]
- **M-2 (ativacao publica tudo)**: ir ao ar so por `ads_activate_entity`. `ads_update_entity` recusa `ACTIVE` e serve para pausar e mudar orcamento (`daily_budget`, ou `lifetime_budget` em venda). [testado 23-11-2026] `ads_activate_entity` na campanha PUBLICA campanha, conjunto e anuncio como ATIVOS de uma vez (gastam). Conferir todas as pecas antes dessa chamada unica; depois ler o status de novo. Nao ha ativacao peca por peca na ordem campanha, conjunto, anuncio. Excecao a provar: anuncio acrescentado em conjunto ja no ar se ativa sozinho, sem chamar na campanha (skill Subir, Passo 8; LACUNA: nao testado).
- **M-3 (mensagem nao e objetivo)**: nao existe objetivo "mensagem". `OUTCOME_ENGAGEMENT` na campanha, `destination_type` `WHATSAPP` e `optimization_goal` `CONVERSATIONS` no conjunto, sem `promoted_object` (a Meta preenche o `page_id`). [testado 23-11-2026]
- **M-3a (WhatsApp Business)**: mensagem exige pagina com WhatsApp Business vinculado. Sem isso o anuncio fica com erro 2446886 e nao sobe: nao subir mensagem e avisar o integrante. Botao `WHATSAPP_MESSAGE` em post do Instagram exige `link_url` `https://api.whatsapp.com/send`. A Meta acrescenta mensagem de boas-vindas padrao com 3 perguntas: avisar o integrante. [testado 23-11-2026] LACUNA: mensagem de ponta a ponta nao foi provada (falta pagina com WhatsApp Business).
- **M-4 (lista nao sobe)**: o MCP cria publico personalizado VAZIO e nao sobe a lista de clientes. O integrante sobe a lista uma vez no Gerenciador de Anuncios e o id do publico vai para `meta.lista_compradores_publico_id`. `targeting.custom_audiences` `[{"id"}]` e aceito; a Meta liga `targeting_relaxation_types.custom_audience` 1. [testado 23-11-2026]
- **M-5 (sem busca de cidade)**: o MCP nao tem busca de cidade por nome. `geo_locations.custom_locations` `[{"latitude","longitude","radius","distance_unit":"kilometer"}]` e aceito e voltou gravado na leitura do rascunho. [testado 23-11-2026]
- **M-6 (visita ao perfil sem campo)**: a leitura de resultados nao traz visita ao perfil como campo pedido. Plano B: cliques no link (`inline_link_clicks` ou `clicks`) como proxy, marcado no relatorio; se nem isso vier, "resultado nao lido". LACUNA: o campo de resultado so se confirma com campanha de seguidor publicada.
- **M-7 (centavos)**: `daily_budget` e valores de verba vao em centavos (5000 = R$ 50,00). Erro de unidade multiplica ou divide o gasto por 100.
- **M-7a (orcamento minimo)**: `ads_get_ad_accounts` traz `min_daily_budget_cents`. O `daily_budget` do conjunto nao pode ficar abaixo dele (em venda, o `lifetime_budget` nao fica abaixo dele x dias cobertos); se a verba do criativo der menos, sobem menos criativos. [testado 23-11-2026]
- **M-8 (reprovacao e erro de rascunho)**: `ads_get_errors` exige `entity_ids` e so serve para pecas publicadas (reprovacao, sem entrega); nao mostra rascunho. Erro de rascunho: ler `active_errors` na resposta de cada criar, ou `ads_get_ad_entities` com `object_state` `draft`. [testado 23-11-2026]
- **M-9 (status permitido)**: pelo agente, `status` so recebe `PAUSED`. Nunca `DELETED` nem `ARCHIVED`. Ativar so por `ads_activate_entity`, sem `publish_as_active` [M40].
- **M-10 (boost cria tres pecas)**: `ads_boost_ig_post` cria campanha, conjunto e anuncio proprios, R$ 30 por dia, pais inteiro. PROIBIDO [M37]. [testado so o plano, 23-11-2026]
- **M-11 (criativo e objeto real)**: criativo a partir de post do Instagram e objeto real da conta, mesmo com o resto em rascunho. Botao `NO_BUTTON` dispensa `link_url`; qualquer outro exige. [testado 23-11-2026] A3 vale para compra (botao com link); `NO_BUTTON` dispensa link nos outros tipos [M43].
- **M-12 (apagar existe, o pacote nao apaga)**: apagar rascunho existe (`ads_update_entity` com `discard_draft_changes`, em duas chamadas; `ads_creative_delete`), mas o pacote so pausa [M40]. Excecao [M44]: rascunho de peca do pacote que divergiu na conferencia e nunca foi ao ar pode ser descartado. [testado 23-11-2026]
- **M-13 (fuso)**: `ads_get_ad_accounts` traz moeda, status e `min_daily_budget_cents`, mas NAO o fuso: usar `config.json` `fuso`. [testado 23-11-2026]
- **M-14 (leitura de resultados)**: campo nulo = sem resultado (gravar zero), nao erro. CTR pode vir com virgula decimal ("0,84%"): converter. `effective_status` `with_issues` vai para "sem entrega"; `warning` de aprendizado e aviso. [testado 23-11-2026]
- **M-15 (tracking e cobranca)**: `tracking_specs` `[{"action.type":["offsite_conversion"],"fb_pixel":["<pixel_id>"]}]` e `billing_event` `IMPRESSIONS` aceitos. [testado 23-11-2026]
- **M-16 (video de anuncio antigo)**: o `video_id` lido no criativo pode dar "could not be found or accessed". Listar `ads_get_ad_videos` e usar o id da biblioteca (titulos como "Auto_Cropped_..._video.mp4"). Sem saber qual video da biblioteca e o mesmo, nao usar o material e avisar [padrao Claudio]. [testado 30-11-2026]
- **M-17 (publicacao em parte)**: a publicacao e assincrona; a campanha pode entrar e os conjuntos nao, sem aviso na resposta. Ler campanha, conjuntos e anuncios; sem aparecer em 2 a 3 minutos, ler `publish_error` (`object_state` `draft`, level `adset`, `object_ids` dos conjuntos). Filhos de campanha no ar: `ads_activate_entity` com `entity_type` `ad_set` e `object_ids` de todos os conjuntos e anuncios pendentes. Anuncio sem erro na criacao nao garante conjunto sem erro na publicacao. [testado 30-11-2026]
- **M-19 (mudar conjunto no ar)**: mudar nome e `targeting` funciona por `ads_update_entity`; o `targeting` substitui o conjunto inteiro de campos (campo omitido se perde). Depois publicar com `ads_activate_entity` `entity_type` `ad_set` + `object_ids`. [testado 30-11-2026]
- **M-20 (anuncio de post nasce sem pixel)**: anuncio criado de post nao ganha `tracking_specs` sozinho; mandar em TODO anuncio quando o caso tem pixel e conferir por leitura antes de ativar. Em anuncio no ar: `ads_update_entity` (`fields` `tracking_specs`) e publicar. [testado 30-11-2026]
- **M-18 (botao do seguidor)**: `VIEW_INSTAGRAM_PROFILE` nao esta na lista de botoes aceitos pela ferramenta; seguidor sobe sem botao. [testado 30-11-2026]

## Conta e acesso

- **Erro 190**: token invalido ou revogado. Nao repetir; o integrante gera outro token (API) ou refaz o login (MCP).
- **Permissao negada (code 100 sem subcode)**: o login ou token nao tem acesso a conta ou ao recurso. Avisar o integrante.
- **Conta pendente de pagamento ou desativada**: pode responder "Erro desconhecido" no MCP. Nao criar nada nela. Conta so sem saldo e outro caso: ver `regras-de-trafego.md`, secao 10b.
- **Conta nova, sem historico**: sem pixel com dados, compra nao otimiza bem; seguir a regra C12 (sem pixel, nao sobe compra).

## Leitura

- A leitura de resultados pode vir atrasada em ate algumas horas; analisar na segunda cobre a semana fechada. LACUNA: nao ha regra sobre atraso; padrao: se o dia de ontem veio zerado em todos os anuncios com gasto no dia anterior, refazer a leitura uma vez antes de concluir.
- Anuncio reprovado ou limitado pode ter `spend` zerado: nao e "sem resultado", e "sem entrega" (ver `regras-de-trafego.md`).

## Tabela rapida de erros

| Codigo | Subcodigo | Causa | Conserto |
|---|---|---|---|
| 190 | | token invalido | gerar outro; nao repetir |
| 100 | 4834011 | campanha sem budget sharing declarado | enviar `is_adset_budget_sharing_enabled=false` |
| 100 | 4834002 | budget sharing true com orcamento na campanha | enviar false |
| 100 | 1870090 | Termos de publico nao aceitos | aceite da pessoa; depois revalidar o rascunho (A1) |
| 100 | 3858527 | publico indisponivel (versao antiga) | usar id correto |
| 100 | 1870189 | `age_max` abaixo de 65 com Advantage | `age_max` 65 |
| 100 | 1815159 | criativo sem botao, ou musica protegida | mandar botao; trocar post |
| 100 | 1815017 | post de catalogo Advantage+ | trocar post |
| 100 | 1815573 | tentou editar criativo | criar outro e reapontar |
| 100 | 1487929 | `object_story_spec` junto com `source_instagram_media_id` | enviar so o segundo |
| 100 | 2061015 | `link` de topo ausente no boost | enviar `link` |
| 100 | 1504040 | mudou `attribution_spec` | recriar o conjunto |
| 100 | 1487675 | horario por dia sem `pacing_type` | enviar `pacing_type` `["day_parting"]` |
| 100 | 1885648 | soma de pisos acima do limite | nao usar pisos |
