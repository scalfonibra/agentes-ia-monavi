# Erros conhecidos e contramedidas

Estes casos vieram das subidas reais do DellOS e foram filtrados para o que é reutilizável fora de delivery e produto digital.

## Antes da chamada

```
SE usar custom_audiences:
  validar termos aceitos, ID exato e operation_status saudável

SE usar Advantage+ Audience:
  age_max = 65

SE campanha não tem orçamento próprio:
  enviar is_adset_budget_sharing_enabled explicitamente

SE houver adset_schedule:
  usar pacing_type day_parting
  usar minutos múltiplos de 60 e intervalo mínimo de uma hora

SE attribution_spec é necessária:
  acertar na criação; update posterior pode ser recusado
```

## Criativos

```
SE subir imagem:
  usar multipart de arquivo local e guardar image_hash

SE criar carrossel:
  usar image_hash em child_attachments; image_url pode ser descartada

SE texto contém a sequência literal barra+n:
  converter para quebra de linha real antes da chamada

SE boostar publicação existente:
  verificar elegibilidade antes
  lembrar que Reel com música licenciada pode ser bloqueado para anúncio

SE usar post do Instagram nativo:
  não misturar source_instagram_media_id com object_story_spec

SE alterar conteúdo de criativo existente:
  criar novo criativo e reapontar o anúncio
```

## Posicionamento e destino

```
SE lista manual inclui Facebook Reels:
  remover; reels pertence a instagram_positions

SE destino é perfil do Instagram:
  usar destination_type=INSTAGRAM_PROFILE

SE objetivo exige clique ou conversão fora da Meta:
  exigir link e call_to_action compatíveis
```

## Depois da chamada

```
SE a Meta responde success=true:
  consultar novamente; não presumir persistência de todos os campos

SE url_tags precisam ser verificadas:
  consultar o creative_id, não o ad_id

SE vídeo não devolve message na leitura:
  usar payload salvo + preview no Ads Manager como prova complementar

SE effective_status é PENDING_REVIEW ou IN_PROCESS depois da ativação:
  tratar como revisão normal, não como erro de criação
```

## Erros frequentes

| Código/subcódigo | Leitura | Ação |
|---|---|---|
| `190` | token inválido ou revogado | renovar token e provar conta novamente |
| `1870090` | termos de público personalizado não aceitos | aceitar manualmente antes de retentar |
| `3858527` | público indisponível/legado | resolver ID saudável |
| `1870189` | Advantage+ com age_max incompatível | usar age_max 65 |
| `4834011` | orçamento no conjunto sem declaração de compartilhamento | informar is_adset_budget_sharing_enabled |
| `1443225` | carrossel sem imagem válida | usar image_hash do upload |
| `1815159` | criativo incompatível com objetivo/destino | corrigir CTA, link ou substituir mídia |
| `1815573` | tentou editar conteúdo imutável | recriar criativo |
| `2490260` | horário inválido | arredondar para horas inteiras |
| `1504040` | janela de atribuição não atualizável | criar novo conjunto pausado |

