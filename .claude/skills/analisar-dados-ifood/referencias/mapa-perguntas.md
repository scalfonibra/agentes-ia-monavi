SE conferindo de onde saiu um achado da analise, ou mudando uma regra dos programas:
  consultar este documento
SENAO:
  nenhuma acao necessaria

> Escopo: pergunta, dado, peca, regra e indicador de cada acao | NAO traz o texto das pecas (pasta `pecas/`) nem o formato do arquivo de acoes (`formato-das-acoes.md`)

# Mapa pergunta, dado, peca, regra e indicador

Como ler:

- `P.` quer dizer `coletas[escolhida].periodos.`. `J.` quer dizer `coletas[escolhida].janela_fixa.`.
- `R.` quer dizer a ultima rodada completa do estudo da regiao, na loja do aluno.
- Os nomes de peca sao arquivos de `pecas/`. As pecas sao a base de conhecimento de 26-11-2026. Elas citam arquivos (`Originais/`, `Rastro/`, mapas do projeto) que nao vem no pacote.
- Coleta completa: tem os blocos que a analise le em 7 e 30 dias e, quando tem plano, a conferencia final.
- Classe de fonte: `oficial do iFood`, `opiniao de <quem>`, `caderno (base fraca)` ou `sem fonte para a acao`. Leitura da propria base (ordem, definicao) vai como cuidado, nao como fonte.
- Toda regra de manter, ampliar ou trocar e "sem regra na base", menos a do selo Super.
- "Corte nosso" quer dizer escolha desta skill, sem referencia na base.

## Perguntas

| # | Dado (campo) | Peca (condicao "Consultar quando") | Regra aplicada | Chave da acao | Indicador (calculo) |
|---|---|---|---|---|---|
| 1 | `P.*.vendas.vendas`, `vendas_var_pct`; `J.super.indicadores_na_tela`; `P.30d.operacao.*`; `J.acoes_preventivas.alertas` | Ranking e Selo Super; Benchmarks Cancelamento e Super; Referencia de Comparacao; Rotina Semanal; Leitura de Numeros | Periodos que discordam: sem tendencia. Limite oficial: 4,7, 1% e 2,5%. Acao se passou o limite ou subiu em 30 dias | `atrasos-e-chamados` | `campo` P.30d.operacao.chamados_pct, 31 dias |
| 2 | `J.promocoes.*`; `J.campanha_inteligente.participando`, `promocoes.linhas`; `P.30d.clientes.area_de_entrega.entregue_por` | Promocoes e Cupons; Campanha Inteligente; Hits e Turbo; Ler a Tela; Discordancias | Fruta so quando a loja esta fora da campanha inteira ou do Hits. Entrada solta da campanha e conferencia (nivel 3), medida so no nome citado. Turbo exige logistica do iFood | `campanhas-ci-sem-participar`, `entrar-campanha-inteligente`, `avaliar-entrada-hits` | `inscricoes_ci_fora`; `campo` vendas 7d |
| 3 | `J.promocoes.minhas_promocoes.linhas` desta coleta e de uma 6 dias ou mais antes; `J.anuncios.atividades.linhas` | Promocoes e Cupons; Referencia; Ler a Tela; Rotina | Sem coleta anterior: sem dado. Promocao que saiu da lista com queda de vendas: sugestao, com aviso de coincidencia | `avaliar-volta:<nome>` | `campo` vendas 7d |
| 4 | `P.*.vendas.clientes_novos`; `P.30d.clientes.perfil.novos` (vem [anterior, atual]) | Cliente Novo; Promocoes; Discordancias | Periodos que discordam: sem tendencia. Cupom para novos: so conferir, porque a coleta nao prova que falta | `primeira-compra-cupom-novos` | `campo` clientes novos 7d |
| 4 | `P.30d.anuncios.resumo`, `funil.pedidos_por_dia`; `J.anuncios.atividades.linhas`; `P.30d.vendas.horarios_*` | iFood Ads; Diagnosticar o Funil | Acao se a verba acaba, em metade dos dias ou mais, antes da faixa mais forte de sexta a domingo (corte nosso). Sem fonte para a acao. Mostrar pedidos do anuncio por dia e mudanca de limite diario | `anuncio-verba-acaba-cedo`; sem anuncio: `avaliar-anuncio` | `campo` pedidos do anuncio 7d; apoio `dias_verba_acabou_antes` |
| 5 | `P.30d.clientes.perfil` [anterior, atual]; `P.30d.marketing.clientes_recuperados` (so a coluna com promocao) | Cliente Novo; Discordancias; Referencia | Acao se alerta sobe ou recuperados caem. Corrigir a operacao antes (opiniao) | `recuperar-clientes-perdidos` | `perfil_atual` recuperados, 31 dias |
| 6 | `P.*.cardapio.funil.*.visitas`; `P.30d.clientes.por_raio` | Diagnosticar o Funil; Referencia | Acao se as visitas ficam abaixo em 7 e em 30 dias; o periodo que contradiz vai escrito | `visitas-abaixo-da-concorrencia` | `campo` diferenca de visitas 7d |
| 6 | `P.{30d,90d,7d}.vendas.dias`, `horarios_*` | Horarios Fracos; Sazonalidade e Horarios; Promocoes | Dia mais fraco igual em 30 e 90 dias, de segunda a quarta (opiniao). Coleta sem 90 dias: usa os 90 dias da coleta anterior mais recente, com a data; sem nenhum: diz que falta o dado | `dia-fraco-<dia>` | `vendas_no_dia_da_semana` 7d |
| 7 | `R.lojas[loja].cardapio[]` (descricao, foto, preco), `pedido_minimo`; `J.pedido_minimo`; `J.entrega.faixas`; `P.30d.cardapio.complementos`; `J.avaliacoes` | Cardapio; Diagnosticar o Funil; Ajustes por Segmento | Minimo acima do prato de entrada (opiniao). Descricao com numero de pessoas (opiniao). Total zero de complemento nao prova venda baixa | `pedido-minimo-acima-da-entrada`, `descricao-numero-de-pessoas` | `funil_razao`; `campo` sacola 7d; apoio `itens_comida_sem_pessoas` |
| 8 | `P.{7d,30d}.cardapio.itens`; `R.lojas[loja].cardapio[].posicao`, `destaques` | Cardapio; Rotina | Prato que converte mais que o mais visto nos dois periodos, com menos visitas, visitas na mediana ou acima (corte nosso), fora dos destaques e da primeira categoria. Ate 3, por vendas. Cada um: dar mais visibilidade (posicao, foto e descricao, medidas juntas). Havendo escolhido, o mais visto vira revisao de foto e descricao | `subir-item:<nome>`; `revisar-item:<nome>` | `item` vendas 7d; apoio visitas e % |
| 9 | `P.30d.cardapio.itens`; `R.lojas[loja].cardapio[]`; `J.campanha_inteligente.itens`; precos `R.valor_da_regiao*` | Cardapio; Ajustes por Segmento; Estudo da Regiao | Sem sobremesa nas duas listas (palavras: corte nosso): fruta. Lanche entre os mais vendidos sem combo de lanche: fruta. Se ja existe combo de lanche: revisar foto, descricao e nome do que existe (iFood: revisar antes de tirar item fraco; nivel 3, nao e fruta). Preco da regiao e so informacao | `oferta-sobremesa`, `combo-do-lanche-campeao` | `vendas_por_palavra` (sobremesa); `item` vendas do combo existente, ou do lanche |
| 10 | `loja.json.segmento`; avaliacoes de duas rodadas da regiao | Pedidos por Categoria; Ajustes por Segmento; Sazonalidade; Estudo da Regiao; Leitura de Numeros | So numero nacional da base, com ano. Segmento sem numero: sem dado. Avaliacao e sinal, nao venda | sem acao | - |
| 11 | `J.campanha_inteligente.resumo`; `P.30d.marketing.por_promocao[]` (`investimento` e da loja; `investimento_texto` e do iFood); `P.30d.anuncios.resumo` | Campanha Inteligente; iFood Ads; Hits e Turbo; Promocoes; Discordancias | Faixa de R$ 5 do Hits (opinioes em conflito). Menores retornos com 5 pedidos ou mais (corte nosso). Retorno e venda | `hits-faixa-de-5`, `conferir-margem-das-promocoes` | `pedidos_hits_faixa_5`; `pedidos_das_promocoes` 7d, apoio `retorno_das_promocoes` |
| 12 | `P.*.cardapio.funil.sua_loja` e `concorrencia` | Diagnosticar o Funil; Referencia; Funil e Diagnostico por Etapa; Leitura de Numeros | Concorrencia do painel primeiro; especialista so informa. Acao se a loja perde da revisao ao pedido em todos os periodos (conta nossa) | `revisao-para-pedido` | `funil_razao` revisao para concluidos 7d |

## As areas e onde sao tratadas

| Area | Pergunta |
|---|---|
| Promocao | 2, 3, 6, 11 |
| Primeira compra | 4 |
| Cliente novo | 4, 6 |
| Comparacao com benchmark | 1, 6, 12 |
| Funil | 6, 7, 12 |
| Cardapio e adicionais | 7, 8, 9 |
| Campanha Inteligente | 2, 4, 11 |
| Hits e Turbo | 2, 11 |
| iFood Ads | 4, 11 |
| Horarios | 6 |
| Ranking e Super | 1 |
| Recuperar cliente | 5 |
| Regiao | 7, 9, 10 |

## As 20 pecas

| Peca (arquivo em `pecas/`) | Como a analise usa |
|---|---|
| Motor Neural - Discordancias entre Especialistas | mostra os dois lados em Campanha, cupom, Hits e recuperacao (acoes) |
| Motor Neural - Leitura de Numeros | classe de cada fonte; numero com ano; periodo que discorda (perguntas 1, 4, 10, 12) |
| Processo - Ajustes por Segmento | sobremesa, descricao, segmento (acoes e pergunta 10) |
| Processo - Campanha Inteligente | acoes das perguntas 2 e 11 |
| Processo - Cardapio Topo, Isca e Ancora | acoes das perguntas 7, 8 e 9 |
| Processo - Cliente Novo Recorrente e Recuperado | acoes das perguntas 4 e 5 |
| Processo - Diagnosticar o Funil e Escolher a Alavanca | acoes das perguntas 4, 6 e 12 |
| Processo - Estudo da Regiao | preco por item contra a regiao e avaliacoes das lojas (perguntas 6, 9, 10); nao gera acao porque a base nao tem regra de mudanca de preco |
| Processo - Hits e Turbo | acoes da pergunta 11 e da 2; elegibilidade |
| Processo - Horarios Fracos | acao de dia fraco |
| Processo - Ler a Tela de Desempenho do Portal | diz o que o portal nao mostra (perguntas 2 e 3); nao gera acao porque trata de coleta |
| Processo - Promocoes e Cupons Entrar Medir e Sair | acoes das perguntas 2, 3, 4, 5, 6 e 11 |
| Processo - Ranking e Selo Super | acao de atrasos e chamados |
| Processo - Referencia de Comparacao | loja contra ela mesma; regra de leitura de toda acao |
| Processo - Rotina Semanal e Assistentes do iFood | ordem das 12 perguntas e definicao de fruta baixa (perguntas, sem ser fonte de acao) |
| Processo - iFood Ads | acoes de anuncio e pergunta 11 |
| Template - Metrica - Benchmarks - Cancelamento e Super | limites oficiais |
| Template - Metrica - Benchmarks - Pedidos por Categoria | pergunta 10; sem acao porque numero nacional nao pede acao na loja |
| Template - Metrica - Benchmarks - Sazonalidade e Horarios | contexto da acao de dia fraco |
| Template - Metrica - Portal e Alavancas - Funil e Diagnostico por Etapa | opinioes de funil, so informativas |

## O que a base nao cobre ou o dado nao traz

| Tema | Limite |
|---|---|
| Custo, margem e lucro | a base manda declarar o limite |
| Foto boa ou ruim | a leitura so diz se tem foto |
| Verba de anuncio que acaba cedo | sem regra na base |
| Quanto de mudanca conta como melhora | sem regra na base |
| Mesmo prato com dois precos | sem regra na base |
| Frete e tempo de entrega | so quando a coleta nova ou o estudo da regiao leem |
| Mercado do nicho | sem numero para varios segmentos |
| Contato com cliente final | fora do escopo |
