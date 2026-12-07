# Plano e objetivos

## Estrutura do plano

O plano pode conter uma peça única ou uma estrutura completa. Cada payload usa exatamente os nomes de campos aceitos pela Graph API.

```json
{
  "account": {
    "id": "act_123",
    "currency": "BRL",
    "timezone": "America/Sao_Paulo"
  },
  "intent": "criar",
  "max_spend_explained": "R$ 30 por dia",
  "campaign": {
    "name": "Campanha de exemplo",
    "objective": "OUTCOME_SALES",
    "status": "PAUSED",
    "special_ad_categories": [],
    "daily_budget": 3000,
    "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
    "is_adset_budget_sharing_enabled": false
  },
  "adset": {
    "name": "Conjunto de exemplo",
    "campaign_id": "ID_DA_CAMPANHA",
    "status": "PAUSED",
    "billing_event": "IMPRESSIONS",
    "optimization_goal": "OFFSITE_CONVERSIONS",
    "promoted_object": {
      "pixel_id": "PIXEL_ID",
      "custom_event_type": "PURCHASE"
    },
    "targeting": {
      "geo_locations": {"countries": ["BR"]},
      "age_min": 18,
      "age_max": 65,
      "publisher_platforms": ["facebook", "instagram"],
      "facebook_positions": ["feed", "story"],
      "instagram_positions": ["stream", "story", "reels", "explore"]
    }
  },
  "creative": {
    "name": "Criativo de exemplo",
    "object_story_spec": {
      "page_id": "PAGE_ID",
      "instagram_user_id": "IG_ID",
      "link_data": {
        "message": "Texto com quebra de linha real.",
        "link": "https://exemplo.com",
        "image_hash": "HASH_DA_IMAGEM",
        "call_to_action": {
          "type": "LEARN_MORE",
          "value": {"link": "https://exemplo.com"}
        }
      }
    },
    "url_tags": "utm_source=meta&utm_campaign={{campaign.name}}"
  },
  "ad": {
    "name": "Anúncio de exemplo",
    "adset_id": "ID_DO_CONJUNTO",
    "creative": {"creative_id": "ID_DO_CRIATIVO"},
    "status": "PAUSED"
  }
}
```

## Objetivo em linguagem comum

```
SE ação desejada = comprar no site:
  objective = OUTCOME_SALES
  destination = WEBSITE
  optimization_goal = OFFSITE_CONVERSIONS quando houver evento válido

SE ação desejada = deixar contato:
  objective = OUTCOME_LEADS
  escolher destino antes: formulário instantâneo, site ou mensagem

SE ação desejada = visitar site:
  objective = OUTCOME_TRAFFIC
  optimization_goal = LANDING_PAGE_VIEWS quando disponível e mensurável

SE ação desejada = visitar perfil do Instagram:
  objective = OUTCOME_TRAFFIC
  destination_type = INSTAGRAM_PROFILE

SE ação desejada = comentar, curtir, assistir ou conversar:
  objective = OUTCOME_ENGAGEMENT
  escolher optimization_goal correspondente

SE ação desejada = alcançar pessoas:
  objective = OUTCOME_AWARENESS
  optimization_goal = REACH ou IMPRESSIONS conforme intenção
```

## Orçamento

```
SE orçamento mora na campanha:
  usar daily_budget OU lifetime_budget na campanha
  não repetir orçamento no conjunto

SE orçamento mora no conjunto:
  omitir orçamento na campanha
  declarar is_adset_budget_sharing_enabled explicitamente
  em teste comparativo usar false para isolar conjuntos

SE usar lifetime_budget:
  exigir start_time e end_time coerentes

SE conta usa BRL:
  converter R$ 30,00 para 3000 unidades mínimas
SENAO:
  validar a unidade mínima da moeda antes de montar o inteiro
```

## Público e posicionamento

```
SE não há público quente:
  usar geografia + idade + amplitude coerente; não inventar lista
SE há custom audience:
  usar ID exato e validar operation_status antes
SE Advantage+ está ligado:
  age_max = 65
SE posicionamento é automático:
  omitir listas manuais de posições
SE posicionamento é manual:
  reels aparece somente em instagram_positions
```

## Condições especiais

Categorias como crédito, emprego, moradia, temas sociais, eleições e política possuem regras próprias de público e declaração.

```
SE o anúncio pertence a categoria especial:
  declarar special_ad_categories corretamente
  não reutilizar targeting comum sem validar restrições
```

