# Nomes das pecas

Padrao proprio do pacote [Della, 30-11-2026]: o nome diz o que e a peca e a data. Ele substitui seguir o padrao que a conta usava. Sem bolinha de cor (decisao C5, 23-11-2026).

## Tabela

| Peca | Padrao | Exemplo |
|---|---|---|
| Campanha | `<Cliente> \| <Vendas, Mensagem, Engajamento ou Seguidores> \| <DD-MM da leva>` | `Cantina Modelo \| Vendas \| 10-03` |
| Conjunto | `Advantage \| <raio>km \| <DD-MM>` | `Advantage \| 4km \| 10-03` |
| Anuncio | `<Foto, Video, Carrossel ou Post> \| <o que e, em palavras simples> \| <DD-MM da leva>` | `Video \| Preparo do prato \| 10-03` |
| Criativo | o mesmo nome do anuncio [padrao Claudio] | `Post \| Molho da casa \| 10-03` |

```
separador: espaco, barra vertical, espaco (" | ")
<Cliente>: nome curto do cliente, igual ao campo `cliente` do dados.json
tipo na campanha: compra = "Vendas"; mensagem = "Mensagem"; engajamento = "Engajamento"; seguidor = "Seguidores"
conjunto [Della, 30-11-2026]: os publicos entram como SUGESTAO no Advantage, entao o conjunto nao vende so para eles; o nome nao lista publicos e nao leva o nome do anuncio
  SE o conjunto e fechado em um publico (Advantage desligado, so aquele publico) → o nome do publico no lugar de "Advantage" [padrao Claudio], ex.: "Compradores | 4km | 10-03"
  conjuntos da mesma campanha podem ter o mesmo nome; identificar conjunto sempre pelo id (adset_id), nunca pelo nome
<raio>: negocio.raio_km usado no conjunto
<DD-MM>: no conjunto, a data da leva; no anuncio, a data da leva, e anuncio acrescentado em conjunto ativo leva a data da subida dele [padrao Claudio]
primeira parte do anuncio: anuncio de post do Instagram = "Post"; anuncio criado de arquivo = "Foto", "Video" ou "Carrossel" [padrao Claudio]
sem codigo de material (ex.: COD 07) e sem nome de arquivo
exemplos inventados: conjunto "Advantage | 4km | 10-03"; anuncio "Post | Molho da casa | 10-03"
juntar anuncios pelo material continua sendo por post ou arquivo, nunca pelo nome
campanha antiga e identificada pelo objetivo, nunca pelo nome
```

## Como gerar o "o que e" (em palavras simples)

```
SE o post tem legenda:
  pegar as primeiras palavras da legenda que dizem do que o post fala
  tirar emoji, hashtag, link, quebra de linha e aspas
  deixar poucas palavras (LACUNA: o limite de tamanho nao foi decidido)
SE o post nao tem legenda ou a legenda so tem emoji e hashtag:
  olhar a imagem ou a capa e dizer o que aparece
SE dois anuncios da mesma campanha dariam o mesmo nome:
  acrescentar ao segundo uma palavra que mostre a diferenca
```

## Como identificar o tipo de uma campanha que ja existe

```
SE a campanha ja existe na conta (criada por fora do pacote):
  pelo OBJETIVO da campanha na Meta; o nome so confirma [padrao Claudio, C6]
  OUTCOME_SALES -> Compra
  OUTCOME_TRAFFIC com destino perfil do Instagram -> Seguidor
  OUTCOME_ENGAGEMENT com destino WhatsApp -> Mensagem
  OUTCOME_ENGAGEMENT com destino no post -> Engajamento
SE o objetivo nao fecha com nenhum dos quatro:
  avisar o integrante; nao mexer fora da migracao
  na migracao: o padrao e encerrar (pausar, com o sim) e passar o papel dela para o engajamento (regras-de-trafego.md, secao 10b) [Della, 30-11-2026]
```

LACUNA: OUTCOME_TRAFFIC cobre tanto "seguidor" quanto trafego para site. Pelo destino (perfil do Instagram) se separa; campanha de trafego para site nao e tipo do pacote.
