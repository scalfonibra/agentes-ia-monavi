# Comandos de leitura

O script `scripts/meta_ads_read.py` usa `Authorization: Bearer` e nunca coloca o token na URL ou na saída.

## Configuração aceita

```
SE usar variáveis de ambiente:
  definir META_ADS_ACCESS_TOKEN e META_ADS_ACCOUNT_ID
  definir META_GRAPH_API_VERSION quando precisar substituir v25.0

SE usar arquivo JSON:
  definir META_ADS_CONFIG com caminho absoluto
  usar chaves access_token, ad_account_id e api_version

SE as duas formas existirem:
  variável de ambiente vence o arquivo
```

## Exemplos

```bash
python3 scripts/meta_ads_read.py check
python3 scripts/meta_ads_read.py list --level campaign
python3 scripts/meta_ads_read.py list --level adset --parent-id CAMPAIGN_ID
python3 scripts/meta_ads_read.py list --level ad --parent-id ADSET_ID
python3 scripts/meta_ads_read.py details --id OBJECT_ID --type campaign
python3 scripts/meta_ads_read.py insights --id OBJECT_ID --date-preset last_7d
python3 scripts/meta_ads_read.py insights --id OBJECT_ID --since 2026-08-01 --until 2026-08-07 --time-increment 1
python3 scripts/meta_ads_read.py snapshot --level campaign --date-preset last_7d
python3 scripts/meta_ads_read.py snapshot --level ad --date-preset last_7d --breakdowns publisher_platform,platform_position
```

Todos os comandos escrevem JSON em `stdout`. Para salvar sem misturar diagnóstico:

```bash
python3 scripts/meta_ads_read.py snapshot --level campaign --date-preset last_7d > /tmp/meta-campanhas-7d.json
```

## Endpoints usados

- `GET /me`
- `GET /me/permissions`
- `GET /act_<id>`
- `GET /act_<id>/campaigns`
- `GET /<campaign_id>/adsets`
- `GET /<adset_id>/ads`
- `GET /<object_id>`
- `GET /<object_id>/insights`
- `GET /act_<id>/insights?level=campaign|adset|ad`

## Campos principais de insights

`spend`, `reach`, `impressions`, `frequency`, `clicks`, `unique_clicks`, `ctr`, `cpc`, `cpm`, `inline_link_clicks`, `inline_link_click_ctr`, `outbound_clicks`, `outbound_clicks_ctr`, `cost_per_outbound_click`, `actions`, `action_values`, `cost_per_action_type`, `purchase_roas`, `website_purchase_roas`, `attribution_setting`.

Arrays de ação são devolvidos também como mapas normalizados em `_normalized` para facilitar a leitura do agente.

## Falhas

```
SE retornar GRAPH_API_ERROR:
  ler code, subcode, type e message
  não repetir chamada de escrita; este cliente não possui escrita
SE retornar CONFIG_ERROR:
  corrigir variáveis ou o JSON local
SE retornar HTTP_ERROR ou NETWORK_ERROR:
  tentar novamente uma vez somente quando a falha for temporária
```
