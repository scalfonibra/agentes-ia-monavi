# Métricas e decisões

## Regra de fonte

Métrica da Meta mede entrega e atribuição segundo a janela configurada. Não é automaticamente caixa, margem ou lucro do negócio.

```
SE o número vem de `insights`:
  nomear como dado da Meta
SE vem de checkout, CRM ou sistema financeiro:
  nomear a fonte externa
SE duas fontes divergem:
  mostrar a divergência; não escolher silenciosamente a mais favorável
```

## Objetivo → pergunta principal

```
SE objetivo = OUTCOME_SALES:
  resultado principal = compra ou valor de compra atribuído
  decisão usa custo por compra OU ROAS comparado ao equilíbrio do negócio

SE objetivo = OUTCOME_LEADS:
  resultado principal = lead
  decisão usa custo por lead e, quando disponível, qualidade fora da Meta

SE objetivo = OUTCOME_TRAFFIC:
  resultado principal = landing_page_view; fallback = outbound_click
  decisão usa custo por visita ou clique de saída, não clique total

SE objetivo = OUTCOME_ENGAGEMENT:
  resultado principal = engajamento correspondente à configuração
  decisão usa custo por resultado, frequência e qualidade do engajamento

SE objetivo = OUTCOME_AWARENESS:
  resultado principal = alcance ou impressão conforme optimization_goal
  decisão usa CPM, alcance e frequência

SE objetivo = OUTCOME_APP_PROMOTION:
  resultado principal = instalação ou evento do aplicativo configurado
  decisão usa custo pelo evento e qualidade dentro do aplicativo
```

## Glossário traduzido

- **Alcance:** pessoas estimadas que viram o anúncio.
- **Impressões:** quantas vezes o anúncio apareceu, incluindo repetições.
- **Frequência:** média de vezes que cada pessoa viu o anúncio.
- **CPM:** custo para mil impressões.
- **CTR:** porcentagem de impressões que virou clique.
- **CPC:** custo médio por clique.
- **Clique de saída:** clique que leva para fora da Meta.
- **Visita à página:** carregamento da página depois do clique; costuma ser mais confiável que clique total.
- **CPA/CPL:** custo por compra ou por lead.
- **ROAS:** valor de compra atribuído dividido pelo gasto. Não é lucro.
- **Janela de atribuição:** período em que a Meta aceita relacionar uma ação ao anúncio.

## Volume mínimo e confiança

Não existe número universal de impressões que autoriza qualquer decisão. O volume precisa ser comparado ao custo-alvo e à natureza do resultado.

```
SE não existe meta de custo:
  confiança máxima = MÉDIA
  não emitir corte ou escala categóricos por rentabilidade

SE há zero resultados e gasto < 1 custo-alvo:
  veredito = OBSERVAR ou INCONCLUSIVO
SE há zero resultados e gasto >= 1,5 custos-alvo com rastreamento válido:
  veredito candidato = REDUZIR/PAUSAR
SE há pelo menos 3 resultados e custo <= meta nas duas janelas:
  veredito candidato = MANTER
SE custo <= meta com margem, duas janelas consistentes e frequência sem saturação:
  veredito candidato = ESCALAR
SE custo piorou mais de 30% mas ainda há pouco volume:
  veredito = OBSERVAR
SE custo piorou mais de 30% com volume suficiente e sem causa técnica:
  veredito candidato = REDUZIR/PAUSAR
```

Esses limiares são guardrails, não estratégia universal. A meta informada pelo dono vence valores genéricos.

## Diagnóstico por camada

```
SE CPM subiu e CTR ficou estável:
  hipótese = leilão/público/posicionamento mais caro
SE CPM está estável e CTR caiu:
  hipótese = criativo perdeu força ou mensagem não encaixa
SE clique de saída existe e visita à página cai muito:
  hipótese = página lenta, erro de carregamento ou perda de medição
SE visitas existem e conversão caiu:
  hipótese = oferta, página, checkout, preço ou rastreamento de conversão
SE frequência sobe e resultado piora:
  hipótese = saturação; confirmar por criativo e público antes de trocar tudo
```

Hipótese nunca deve ser apresentada como causa comprovada sem evidência adicional.

## Breakdowns úteis

- `publisher_platform` — Facebook, Instagram, Audience Network, Messenger.
- `platform_position` — feed, stories, reels e outras posições.
- `impression_device` — dispositivo de impressão.
- `age` — faixa etária agregada.
- `gender` — gênero agregado retornado pela Meta.
- `country` ou `region` — localização agregada quando disponível.

```
SE usar breakdown:
  comparar custo e resultado, não apenas quantidade de impressão
  manter a mesma janela e o mesmo nível
  não combinar breakdowns incompatíveis numa única chamada
```

