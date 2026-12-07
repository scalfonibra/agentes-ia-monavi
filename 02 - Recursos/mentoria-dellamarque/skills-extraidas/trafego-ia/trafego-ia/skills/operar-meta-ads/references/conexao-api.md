# Conexao pela Graph API (Marketing API)

Fonte dos campos: uso anterior da Graph API, levantado em 23-11-2026. Versao padrao: `v25.0`. Campos nunca testados estao marcados como LACUNA: conferir na primeira subida.

## Conectar

```
SE o integrante usa a API:
  o token fica numa variavel de ambiente chamada META_ACCESS_TOKEN
  o token e do proprio integrante: token de usuario do sistema do Gerenciador de Negocios, com `ads_read` e `ads_management`, sem expirar [padrao Claudio, M28]
  NUNCA escrever o token em arquivo do pacote, em historico, em dados.json ou na conversa
SE META_ACCESS_TOKEN esta vazio:
  modo conversa → parar; pedir ao integrante para definir a variavel; nao pedir o valor do token no chat
  modo rotina → registrar "sem token" no historico do cliente, pular o cliente e constar no resumo final, secao "Avisos"
```

Para gerar: Gerenciador de Negocios, usuarios do sistema, gerar token com as duas permissoes e sem data para expirar; guardar em lugar seguro. Para rotina, a variavel precisa existir no ambiente em que o agendador roda.

## Conferir (so leitura)

```
Passo 1: GET /me/adaccounts?fields=account_id,name,account_status,currency,timezone_name   (token valido, contas visiveis)
Passo 2: conferir que a conta do cliente (act_<ID>) aparece e account_status = 1 (ativa)
SE a resposta traz erro 190 (token invalido ou revogado):
  nao repetir; avisar o integrante para gerar outro token
SE account_status e diferente de 1:
  nao criar nada na conta; avisar o integrante
SE erro de permissao (code 100 sem subcode):
  o token nao tem acesso a essa conta; avisar o integrante
```

## Forma das chamadas

```
Endpoints (v25.0):
  POST /act_<ID>/campaigns | /adsets | /adcreatives | /ads | /adimages (multipart) | /customaudiences
  POST /<id>              editar (status, daily_budget, ...)
  GET  /<id>?fields=...   ler
  GET  /act_<ID>/campaigns|adsets|ads?fields=...   listar
Campos que sao JSON (targeting, promoted_object, attribution_spec, tracking_specs): enviar como texto JSON valido.
Resposta de criacao: {"id": "..."}; de edicao: {"success": true}.
Resposta com "error": ler code, error_subcode e message; parar naquela peca.
```

## Campos por peca

Todos nascem com `status: PAUSED`. Valores de moeda vao na menor unidade da moeda (centavos: 1600 = 16,00). `<...>` vem do `dados.json` do cliente.

### Campanha (todos os tipos)

| Campo | Valor |
|---|---|
| `name` | ver `nomes.md` |
| `objective` | Compra: `OUTCOME_SALES`. Seguidor: `OUTCOME_TRAFFIC`. Engajamento: `OUTCOME_ENGAGEMENT`. Mensagem: `OUTCOME_ENGAGEMENT` (LACUNA: objetivo exato de mensagem no WhatsApp nao foi testado; padrao da Meta e engajamento com destino WhatsApp; conferir na primeira subida) |
| `status` | `PAUSED` |
| `special_ad_categories` | `[]` |
| `buying_type` | `AUCTION` |
| `is_adset_budget_sharing_enabled` | `false`, sempre explicito (armadilha G3 e G11) |
| `bid_strategy` | NAO enviar na campanha quando o orcamento e do conjunto; enviar `LOWEST_COST_WITHOUT_CAP` no conjunto. LACUNA: so foi testado `bid_strategy` na campanha com verba na campanha. Se a Meta pedir na campanha, enviar `LOWEST_COST_WITHOUT_CAP` |
| Orcamento | Nenhum na campanha (o orcamento mora no conjunto, decisao C1) |

### Conjunto (compra e mensagem: um por anuncio; seguidor e engajamento: um com varios anuncios)

Comuns:

| Campo | Valor |
|---|---|
| `name` | ver `nomes.md` |
| `campaign_id` | da campanha nova da leva, do tipo do conjunto |
| `daily_budget` | so engajamento e seguidor: a diaria do conjunto unico, em centavos (regras-de-trafego.md, secao 3c) |
| `lifetime_budget` | so compra e mensagem: diaria de referencia x dias cobertos, em centavos (regras-de-trafego.md, secao 3b) |
| `pacing_type` | so compra e mensagem: `["day_parting"]` |
| `adset_schedule` | so compra e mensagem: janelas de `negocio.horario_anuncio_venda` |
| `billing_event` | `IMPRESSIONS` |
| `bid_strategy` | `LOWEST_COST_WITHOUT_CAP` |
| `status` | `PAUSED` |
| `start_time` | agora, UTC, formato `AAAA-MM-DDTHH:MM:SS+0000` |
| `end_time` | compra e mensagem: 23:59 (horario local) da segunda do "fim semanal" (secao 3b; obrigatorio com orcamento total). Engajamento e seguidor: NAO enviar [padrao Claudio, M26] |
| `targeting.geo_locations` | cidade com `radius` em km (`distance_unit: kilometer`), ou `custom_locations` com `latitude`, `longitude`, `radius` (usar quando `negocio.latitude` e `longitude` existem). Raio de `negocio.raio_km` |
| `targeting.age_min` | LACUNA: idade nao esta no caso do cliente; padrao da Meta e 18. Com Advantage, `age_max` e obrigatoriamente 65 (armadilha A8) |
| `targeting.age_max` | `65` |
| `targeting.targeting_automation` | `{"advantage_audience": 1}` |
| `targeting.custom_audiences` | `[{"id": "<id>"}]` dos publicos do caso pela combinacao do tipo (regras-de-trafego.md, secao 3d); sem nenhum, omitir (decisao C13) |
| `targeting.device_platforms` | `["mobile"]` |

Por tipo:

| Tipo | `optimization_goal` | `destination_type` | `promoted_object` | Posicionamentos |
|---|---|---|---|---|
| Compra | `OFFSITE_CONVERSIONS` | `WEBSITE` | `{"pixel_id": <inteiro>, "custom_event_type": "PURCHASE"}` | `publisher_platforms` `["facebook","instagram"]`; `facebook_positions` `["feed","story","facebook_reels"]` (ver nota de reels abaixo); `instagram_positions` `["stream","story","reels"]` |
| Mensagem | `CONVERSATIONS` [testado pelo MCP 23-11-2026] | `WHATSAPP` [testado pelo MCP] | sem `promoted_object`: a Meta preencheu o `page_id` sozinha no teste do MCP. Exige pagina com WhatsApp Business vinculado (erro 2446886). Pela API, conferir na primeira subida; falhou, registrar e pular o tipo [C4] | igual a Compra |
| Seguidor | `VISIT_INSTAGRAM_PROFILE` (o mesmo goal do MCP, otimiza por visita ao perfil; NAO usar `LINK_CLICKS`). Ordem fixa [C4]: tentar `VISIT_INSTAGRAM_PROFILE`, depois `PROFILE_VISIT`; se as duas falharem, nao sobe o tipo e registra | `INSTAGRAM_PROFILE` | nao tem | `publisher_platforms` `["instagram"]`; `instagram_positions` `["stream","story","reels"]`; sem `facebook_positions` |
| Engajamento | `POST_ENGAGEMENT` [testado pelo MCP 23-11-2026] | `ON_POST` [testado pelo MCP] | nao tem | igual a Seguidor |

Compra, em mais detalhe:
- `attribution_spec`: `[{"event_type":"CLICK_THROUGH","window_days":7},{"event_type":"VIEW_THROUGH","window_days":1}]`
- `pixel_id` como numero inteiro, sem aspas.
- Sem pixel instalado, compra nao sobe (decisao C12).

Seguidor, em mais detalhe: `destination_type: INSTAGRAM_PROFILE` e o que abre o app do Instagram no clique; com `WEBSITE` a pessoa cai no navegador (armadilha A4). Sem `facebook_positions`.

Reels no Facebook [Della, C3; M30]: o nome e `facebook_reels` (aceito no teste do MCP de 23-11-2026; e o que a armadilha G4 acusava sobre `reels`). Pela API, usar `facebook_reels`; se a Meta recusar, criar com `["feed","story"]`, registrar no historico do cliente e avisar.

### Criativo a partir de post do Instagram

```
POST /act_<ID>/adcreatives
{
  "name": "<nome do post> - Creative",
  "source_instagram_media_id": "<id do post>",
  "instagram_user_id": "<meta.instagram_id>",
  "call_to_action": { "type": "<ver tabela>", "value": { "link": "<link>" } },
  "link": "<mesmo link>"
}
```

| Tipo | Botao (`call_to_action.type`) | Link |
|---|---|---|
| Compra | `ORDER_NOW` quando os anuncios da conta ja usam esse botao ou o negocio e pronta entrega; senao `SHOP_NOW` [M43] | `meta.url_destino` |
| Seguidor | `VIEW_INSTAGRAM_PROFILE` com o link do perfil do Instagram do cliente; recusado, `NO_BUTTON` [M43; nao testado pela API; no MCP o botao nao e aceito, 30-11-2026] | link do perfil, ou nenhum com `NO_BUTTON` |
| Mensagem | `WHATSAPP_MESSAGE` [M43; testado pelo MCP] | `https://api.whatsapp.com/send` |
| Engajamento | `NO_BUTTON` [M43] | nenhum |

Regras do criativo:
- Em compra o botao com link e obrigatorio; sem ele, erro 1815159 (armadilha A3). `NO_BUTTON` dispensa o link nos outros tipos [testado 23-11-2026]. `VIEW_MENU` nao e botao valido; usar `LEARN_MORE` (A7).
- `instagram_user_id` e obrigatorio, senao o anuncio sai sem o perfil (G2). Nao usar `instagram_actor_id` (descontinuado).
- Para post de Instagram: enviar SO `source_instagram_media_id` e campos de topo; nao enviar `object_story_spec` junto (erro 1487929).
- Boost de post e proibido no pacote [M37]. O erro 2061015 (falta de `link` de topo) so vale como referencia: criativo de anuncio leva `link` de topo alem do botao.
- `url_tags` (marcacao de rastreio no endereco) so via Graph API direta, nao pelo MCP (G1). LACUNA: o pacote nao decidiu usar `url_tags`.
- Criativo nao se edita (erro 1815573): para corrigir, criar outro e apontar o anuncio para ele.

### Anuncio

```
POST /act_<ID>/ads
{ "name": "<ver nomes.md>", "adset_id": "<conjunto>", "creative": {"creative_id": "<id>"}, "status": "PAUSED" }
```

Pixel no anuncio (todo anuncio, de todos os tipos, quando o caso tem pixel [Della, 30-11-2026]): aplicar `tracking_specs` no anuncio com a versao `v23.0` (nao v25.0), `[{"action.type":["offsite_conversion"],"fb_pixel":[<pixel inteiro>]}]` (armadilha A5). Em compra o pixel vai tambem no `promoted_object` do conjunto. Decisao do Della: "o pixel entra em toda campanha, no nivel do anuncio". LACUNA: aplicar `tracking_specs` tambem em mensagem, engajamento e seguidor e o padrao do pacote; conferir por leitura que persistiu.

### Ler resultados

```
GET /act_<ID>/insights?level=ad&fields=ad_id,ad_name,campaign_id,spend,impressions,ctr,frequency,actions,cost_per_action_type,purchase_roas&time_range={"since":"AAAA-MM-DD","until":"AAAA-MM-DD"}
```

LACUNA: lista de campos de insights escrita a partir do padrao da Graph API; a leitura de resultados por anuncio nao foi testada pela API. Conferir o retorno na primeira analise. O resultado do tipo se acha dentro de `actions` pelo tipo da acao (compra, conversa iniciada, visita ao perfil, engajamento com o post). Gravar no historico qual `action_type` foi usado para cada tipo.

### Ler anuncios reprovados

```
GET /act_<ID>/ads?fields=id,name,adset_id,effective_status,issues_info,ad_review_feedback&effective_status=["DISAPPROVED","WITH_ISSUES"]
```

LACUNA: nomes dos campos de motivo (`issues_info`, `ad_review_feedback`) vem do padrao da Graph API e nao foram testados.

### Criar publico a partir da lista de compradores

```
Passo 1: POST /act_<ID>/customaudiences  com name, subtype=CUSTOM, customer_file_source=USER_PROVIDED_ONLY, description
Passo 2: POST /<audience_id>/users  com payload { "schema": [...], "data": [[...]] } com os dados ja em hash SHA-256
Passo 3: ler o publico de volta (GET /<audience_id>?fields=name,approximate_count_lower_bound,operation_status) e gravar o id em meta.lista_compradores_publico_id
```

LACUNA: este fluxo e o padrao da Graph API; nao foi testado. A lista deve ser normalizada (email minusculo sem espaco; telefone so numeros com DDI) antes do hash. Os Termos de Custom Audience precisam estar aceitos na conta, senao erro 1870090 (aceite manual em `https://business.facebook.com/ads/manage/customaudiences/tos/?act=<ID>`). Dado pessoal de comprador: nunca gravar a lista em historico nem imprimir.

### Publicos e pixel (leitura)

```
GET /act_<ID>/customaudiences?fields=id,name,subtype,approximate_count_lower_bound,operation_status
GET /act_<ID>/adspixels?fields=id,name,last_fired_time
LACUNA: as duas chamadas nao foram testadas pelo pacote; campo que nao vier = "nao lido"
```

### Pausar, ativar, mudar orcamento

```
Pausar:   POST /<id>  status=PAUSED
Ativar:   POST /<id>  status=ACTIVE   (campanha, conjunto e anuncio; depois GET ?fields=status,effective_status)
Orcamento do conjunto: POST /<adset_id>  daily_budget=<centavos>   (engajamento e seguidor)
                       POST /<adset_id>  lifetime_budget=<centavos> end_time=<ISO 8601>   (venda; calculo na secao 3b das regras)
                       a diaria nunca sobe mais de 20% por semana
Horario do conjunto:   POST /<adset_id>  adset_schedule=<JSON> pacing_type=["day_parting"]   (LACUNA: mudanca em conjunto no ar nao testada)
```

effective_status em `IN_PROCESS` ou `PENDING_REVIEW` logo apos ativar e a analise normal da Meta.

## Como garantir que nada sobe ativo

```
1. todo POST de criacao leva status PAUSED
2. depois de criar tudo, GET em cada peca: confere nome, objetivo, evento, posicionamento, raio, orcamento, botao, perfil do Instagram, pixel
3. SE todas as conferencias passaram: ativar campanha, conjunto e anuncio, nessa ordem, e GET de status de cada um
4. SE alguma falhou: deixar pausado e registrar
```
