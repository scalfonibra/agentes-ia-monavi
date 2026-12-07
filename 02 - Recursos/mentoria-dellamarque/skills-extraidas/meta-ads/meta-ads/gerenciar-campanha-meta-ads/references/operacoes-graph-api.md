# Operações Graph API

## Configuração

O script aceita o mesmo contrato da skill de análise: variáveis `META_ADS_ACCESS_TOKEN`, `META_ADS_ACCOUNT_ID`, `META_GRAPH_API_VERSION` ou JSON apontado por `META_ADS_CONFIG`.

## Simulação e execução

Sem `--execute`, toda operação de escrita é apenas uma simulação sanitizada.

```bash
python3 scripts/meta_ads_write.py create-campaign --plan plano.json
python3 scripts/meta_ads_write.py create-campaign --plan plano.json --execute

python3 scripts/meta_ads_write.py create-adset --plan plano.json
python3 scripts/meta_ads_write.py create-adset --plan plano.json --execute

python3 scripts/meta_ads_write.py upload-image --file imagem.jpg
python3 scripts/meta_ads_write.py upload-image --file imagem.jpg --execute

python3 scripts/meta_ads_write.py create-creative --plan plano.json
python3 scripts/meta_ads_write.py create-creative --plan plano.json --execute

python3 scripts/meta_ads_write.py create-ad --plan plano.json
python3 scripts/meta_ads_write.py create-ad --plan plano.json --execute
```

## Consulta e atualização

```bash
python3 scripts/meta_ads_write.py check
python3 scripts/meta_ads_write.py list --level campaign
python3 scripts/meta_ads_write.py details --type campaign --id CAMPAIGN_ID
python3 scripts/meta_ads_write.py assets --type pages
python3 scripts/meta_ads_write.py assets --type pixels
python3 scripts/meta_ads_write.py assets --type audiences

python3 scripts/meta_ads_write.py update --type campaign --id CAMPAIGN_ID --changes mudanca.json
python3 scripts/meta_ads_write.py update --type campaign --id CAMPAIGN_ID --changes mudanca.json --execute
```

Aumento ou inclusão de orçamento exige uma segunda trava:

```bash
python3 scripts/meta_ads_write.py update --type campaign --id ID --changes verba.json \
  --execute --confirm-budget-change
```

Ativação exige trava exclusiva:

```bash
python3 scripts/meta_ads_write.py update --type campaign --id ID --changes ativar.json \
  --execute --confirm-activation
```

## Formato dos arquivos

`--plan` aceita o plano completo e seleciona a seção pelo comando. `--changes` aceita apenas um objeto com campos alterados:

```json
{
  "name": "Novo nome",
  "status": "PAUSED"
}
```

## Campos permitidos

- Campanha: `name`, `status`, `daily_budget`, `lifetime_budget`, `bid_strategy`, `is_adset_budget_sharing_enabled`.
- Conjunto: `name`, `status`, `daily_budget`, `lifetime_budget`, `bid_strategy`, `bid_amount`, `billing_event`, `optimization_goal`, `promoted_object`, `targeting`, `start_time`, `end_time`, `pacing_type`, `adset_schedule`, `daily_min_spend_target`, `lifetime_min_spend_target`, `destination_type`.
- Anúncio: `name`, `status`, `creative`, `tracking_specs`.

O script não oferece update de criativo nem DELETE.

`tracking_specs` deve ser aplicado isoladamente a um anúncio. Todas as chamadas usam a versão configurada (padrão `v25.0`); depois a skill consulta o anúncio e só aprova se o campo reaparecer.

## Encadeamento agentivo

O cliente expõe operações atômicas. Não existe um comando único que crie toda a estrutura. A própria skill orquestra `campaign → adset → upload-image → creative → ad`, injeta em cada plano o ID devolvido pela etapa anterior, interrompe a sequência no primeiro erro e executa `details` após cada escrita. Isso mantém a prova e a autorização visíveis entre as etapas.

## Verificação

```
SE criar ou atualizar:
  consultar a peça com details
  comparar com o plano
SE criar criativo:
  consultar object_story_spec,url_tags,source_instagram_media_id,effective_object_story_id
SE criar anúncio:
  consultar creative,status,effective_status,tracking_specs
```
