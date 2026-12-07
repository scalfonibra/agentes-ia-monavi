# Regras de trafego (fonte unica das skills do pacote)

Quem le: `subir-campanha-meta-ads`, `analisar-campanha-meta-ads`, `otimizar-campanha-meta-ads`, `iniciar-trabalho-de-trafego`. Elas leem este arquivo e NAO copiam as regras. Por que: regra em dois lugares diverge.

Origem de cada regra:
- [Della] = o Della decidiu ou ensinou na aula de 23-11-2026.
- [padrao Claudio, C-n ou M-n] = padrao operacional do Claudio (padroes C1 a C18 e M1 a M44 do pacote), vale ate o Della mudar.
- LACUNA: ponto que as decisoes nao fecharam; depende de teste na Meta ou de confirmacao do Della.

## Regra de leitura dos numeros

```
SE o dados.json do cliente tem valor para o campo (limiares, metas, verba, divisao):
  usar o valor do cliente (vence o padrao)
SENAO:
  usar o padrao deste arquivo
SE nem o caso nem este arquivo tem o numero:
  nao inventar; escrever "LACUNA:" no historico do cliente e seguir sem aplicar a regra
```

## 1. A ideia em uma frase [Della]

Toda semana entra algo novo em teste. Toda semana o custo de cada anuncio e comparado com a media de custo dos anuncios do mesmo tipo. Custo na media ou abaixo dela: ganha mais uma semana. Custo bem acima da media: sai.

## 2. Os quatro tipos

| Tipo | Objetivo da Meta | Evento de otimizacao | Metrica de decisao | Posicionamento | Origem |
|---|---|---|---|---|---|
| Compra | Vendas (`OUTCOME_SALES`) | Compra no pixel (`OFFSITE_CONVERSIONS`, evento `PURCHASE`) | Custo por compra e retorno sobre o investimento | Facebook e Instagram: feed, stories e reels | [Della] tipo e metrica; [padrao Claudio, C4] evento |
| Mensagem | Engajamento com destino WhatsApp | Conversa iniciada no WhatsApp | Custo por conversa | Facebook e Instagram: feed, stories e reels | [Della] tipo e metrica; [padrao Claudio] evento |
| Seguidor | Trafego, destino perfil do Instagram (`OUTCOME_TRAFFIC`) | Visita ao perfil | Custo por visita ao perfil (se a Meta trouxer custo por seguidor, registrar tambem) | So Instagram | [Della] tipo e posicionamento; [padrao Claudio, M23] metrica; [padrao Claudio, C4] evento |
| Engajamento | Engajamento no Instagram (`OUTCOME_ENGAGEMENT`) | Engajamento com o post | Custo por engajamento (nao decide pausa; ver secao 9) | So Instagram | [Della] |

Notas:
- Compra: funil padrao: chegou no cardapio ou site, viu item, colocou na sacola, foi ao fechamento, comprou [Della].
- Seguidor: a metrica de decisao e o custo por visita ao perfil. Se a Meta trouxer custo por seguidor, registrar tambem, sem decidir por ele [padrao Claudio, M23].
- Mensagem: nao da para medir a venda [Della]. Olhar so o custo por conversa.
- Posicionamento de Instagram: feed (`stream`), stories (`story`) e reels (`reels`). Explore fica fora; a aula falou feed, stories e reels [padrao Claudio, M22].
- Reels no Facebook [Della, C3]: compra e mensagem rodam no Facebook em feed, stories e reels. O nome do posicionamento de reels no Facebook e `facebook_reels`, nao `reels` (esquema do MCP oficial, 23-11-2026; e o que a armadilha G4 acusava). Pelo lado API, usar o mesmo `facebook_reels`; se a Meta recusar, criar com `feed` e `story`, registrar no historico do cliente e avisar o integrante.

## 3. Estrutura (vale para todos os tipos)

| Regra | Origem |
|---|---|
| Cada leva semanal abre uma campanha nova do tipo; dentro dela, em compra e mensagem (buscam conversao), um conjunto por anuncio, um anuncio por conjunto. Por que: forca a entrega e deixa comparar um contra o outro | [Della] ("sobe uma nova leva, uma nova campanha"); [padrao Claudio, M5] |
| Seguidor e engajamento: um conjunto por leva, com varios anuncios dividindo a verba do conjunto (seguidor 3 por padrao; engajamento ate 6); a Meta distribui. Com a verba do tipo ocupada, os anuncios novos entram no conjunto ativo, sem campanha nem conjunto novo (secao 3c) | [Della, 30-11-2026] conjunto unico; limites e conjunto ativo: [padrao Claudio] |
| Nomes: campanha, conjunto e anuncio no padrao proprio do pacote, com " \| " e a data (ver `nomes.md`) | [Della, 30-11-2026] |
| Campanha com todos os anuncios pausados e pausada tambem | [padrao Claudio, M5] |
| Compra e mensagem: tres conjuntos novos por semana em cada tipo que roda, toda semana, limitados pelo piso (secao 8, M4). Nao depende de quantas vagas abriram | [Della] ("toda semana subir 3 materiais novos"); [padrao Claudio, C14, M13] |
| Orcamento no conjunto, nao na campanha | [padrao Claudio, C1] |
| Compra e mensagem: verba diaria do conjunto = verba semanal do criativo do tipo / 7. Verba semanal do criativo do tipo = verba semanal do tipo / 3, nunca abaixo de 50 reais (o piso, `verba.por_criativo_semana`). O piso nao e o plano. Seguidor e engajamento: secao 3c | [padrao Claudio, C2, M32] |
| Verba semanal do tipo = verba mensal x fatia do tipo, dividida por 4,3 | [padrao Claudio, M14] |
| Compra e mensagem (tipos de venda): orcamento TOTAL no conjunto igual a verba dos dias cobertos (uma semana), com data de fim na segunda da proxima analise, esticada semana a semana, rodando so no horario da loja, nunca com orcamento diario (secao 3b) | [Della, 30-11-2026]; mensagem e dia do fim: [padrao Claudio] |
| Engajamento e seguidor: orcamento diario no conjunto, sem data de fim, o dia todo | [Della, 30-11-2026]; [padrao Claudio, M26] |
| Mesmo post em dois tipos na mesma semana: pode (engajamento usa todo material de qualquer forma) | [padrao Claudio, M15] |
| SE o cliente tem pixel: TODO anuncio, dos quatro tipos, inclusive anuncio de post, leva no anuncio `tracking_specs` `[{"action.type":["offsite_conversion"],"fb_pixel":["<pixel_id>"]}]`; sem isso nao ativa (skill Subir, Passo 7). Em compra o pixel vai tambem no conjunto (`promoted_object`). Em anuncio no ar da para acrescentar [testado 30-11-2026]. Pixel `0`, `null` ou vazio = sem pixel | [Della, 30-11-2026]; [padrao Claudio, B3, C5] |
| Publico: Advantage, com comprador do pixel (180 dias) e lista de compradores como referencia; engajados em seguidor e engajamento (secao 3d) | [Della, 30-11-2026]; combinacao por tipo [padrao Claudio] |
| Sem nenhum publico: Advantage sem referencia; a lista entra quando o dono mandar | [padrao Claudio, C13] |
| Raio apertado. Base: 3 km em cidade grande (entre 2 e 5); 5 km em cidade do interior, regiao menor. Teto em cidade menor: 16 km. O integrante decide. Vem de `negocio.raio_km` | [Della; 30-11-2026]; bases [padrao Claudio] |
| Material: em 99% dos casos, posts que o cliente ja postou no Instagram e ainda nao rodam como anuncio. Nao busca em pasta nem planilha | [Della] |
| Compra, mensagem e seguidor: escolha dos tres posts: os mais recentes que ainda nao rodam como anuncio (seguidor: ate as vagas do conjunto). Menos de tres: sobe o que tem e avisa o dono | [padrao Claudio, C7] |
| Sem pixel instalado: compra nao sobe. Propor mensagem ate o pixel existir | [padrao Claudio, C12] |
| Levas novas do pacote rodam em paralelo com as levas anteriores do pacote | [Della] |
| Campanha que ja rodava antes do pacote e migrada: primeiro adaptar; se nao der, trocar em duas semanas (secao 10b) | [Della] |
| Raio: a entrevista guarda latitude e longitude do ponto de entrega (o integrante passa o endereco ou o ponto no mapa) e o raio em km. O MCP oficial nao tem busca de cidade por nome. Sem coordenadas no caso: em conversa, perguntar; em rotina, nao subir o cliente e registrar | [padrao Claudio, M31] |
| Todo material entra tambem em engajamento, ate 6 anuncios ligados por conjunto (secao 3c). O engajamento ativo nunca passa da fatia | [Della] (D4; 30-11-2026); [padrao Claudio, M42] |
| Fatia por tipo: antes de subir, a Subir conta o gasto diario ativo do tipo (secao 10b: inclui orcamento na campanha, orcamento total e campanha anterior). So sobe o que cabe na fatia do tipo (verba mensal x fatia / 30 por dia), em todos os tipos. Sem espaco para nenhum criativo: nao sobe o tipo e avisa "verba do tipo cheia: sem teste novo nesta semana" (seguidor e engajamento: antes disso, os anuncios entram no conjunto ativo, secao 3c) | [padrao Claudio, M42] |
| Antes de subir a leva, a Subir confere o teto mensal em duas checagens: (1) projecao: orcamento diario ativo mais o novo, projetado ate o fim do mes, mais o gasto do mes, nao passa de `verba.mensal`; (2) ritmo: (orcamento diario ativo total mais o novo) x 30 nao passa de `verba.mensal`. Se qualquer uma passa, sobe menos criativos (seguidor e engajamento: conjunto novo com diaria menor, secao 3c) | [padrao Claudio, M36, M41] |
| Cada item de `anuncios[]` guarda `campaign_id` e `leva`, gravados pela Subir; a Otimizar liga o anuncio a campanha por eles. Em seguidor e engajamento, varios itens tem o mesmo `adset_id` | [padrao Claudio, M44] |
| Repeticao de rotina: a Subir pula o cliente se `ultima_subida` tem menos de 6 dias; a Otimizar pula se `ultima_otimizacao` e igual ou posterior a data da analise | [padrao Claudio, M39] |
| Post sazonal sem data de saida: em conversa, perguntar; em rotina, nao subir e registrar | [padrao Claudio, M16] |

Formato de coordenada com raio provado [testado 23-11-2026]: `geo_locations.custom_locations` `[{"latitude","longitude","radius","distance_unit":"kilometer"}]`; a leitura de volta do rascunho mostrou o raio gravado.

## 3b. Tipos de venda: orcamento da semana e horario da loja [Della, 30-11-2026]

Anuncio de venda fora do horario gasta verba e chama pedido que ninguem atende. A Meta so aceita horario programado com orcamento total. A campanha de venda dura uma semana: o orcamento vem da semana, e toda semana a analise decide se o conjunto continua e com quanto [Della, 30-11-2026].

```
tipos de venda = compra e mensagem [mensagem: padrao Claudio, a conversa so vira pedido com a loja atendendo]
tipos sem horario = engajamento e seguidor

SE o conjunto e de tipo de venda:
  ciclo = verba.ciclo_dias = 7 [Della, 30-11-2026]
    SE o caso traz outro numero (caso antigo, ex.: 30) → usar 7, gravar 7 e registrar no historico [padrao Claudio]
  diaria de referencia = verba semanal do criativo / 7 (secao 3)
  inicio = momento da subida; fim = o "fim semanal" (abaixo)
  dias cobertos = dias do calendario de hoje ate o dia do fim, contando os dois
  orcamento total (lifetime_budget) = diaria de referencia x dias cobertos
  pacing_type = ["day_parting"]
  adset_schedule = janelas de negocio.horario_anuncio_venda
  NAO enviar orcamento diario; venda nunca sobe sem horario programado [Della, 30-11-2026]
  o total nunca fica abaixo do orcamento diario minimo da conta x dias cobertos; se ficar, sobem menos criativos
SENAO:
  orcamento diario no conjunto, sem data de fim, sem horario programado

Onde este pacote diz "orcamento diario do conjunto", em tipo de venda ler a diaria de referencia (na criacao) ou `diaria_planejada` (depois).
```

Fim semanal:

```
fim = 23:59, horario local, de uma segunda-feira (o dia da analise semanal), para a analise acontecer antes de o conjunto acabar [padrao Claudio]
qual segunda (hoje no fuso de Brasilia):
  pegar a primeira segunda depois de hoje
  SE faltam menos de 2 dias para ela (hoje e domingo) → usar a segunda seguinte
subida na terca → segunda daqui a 6 dias (7 dias cobertos)
subida no sabado → segunda daqui a 2 dias (3 cobertos)
subida no domingo → segunda daqui a 8 dias (9 cobertos)
subida na segunda → segunda daqui a 7 dias (8 cobertos)
```

Horario:

```
negocio.horario_anuncio_venda = [ { "dias": [0 a 6, 0 = domingo], "abre": "18:00", "fecha": "00:00" } ], no horario local
a Iniciar puxa o horario do site ou cardapio digital, do Instagram e das campanhas que ja rodam, mostra e confirma (iniciar-trabalho-de-trafego, estudo-da-conta.md, "Horario da loja") [Della, 30-11-2026]
vale o que o integrante confirma; as tres fontes sao sugestao; o horario de abertura da loja vale mais que o horario de anuncio
hora quebrada [padrao Claudio]: a abertura arredonda para a hora cheia de CIMA
  fechamento a 10 minutos ou menos da proxima hora cheia (ex.: 23:55) → arredonda para CIMA (00:00), para nao perder quase uma hora de anuncio
  demais fechamentos → hora cheia de BAIXO, para o anuncio nao rodar com a loja fechada
  mostrar a janela final e esperar o sim
para a Meta: start_minute e end_minute = hora x 60; 00:00 no fechamento = 1440
fechamento depois da meia-noite: duas janelas (ate 1440 no dia; de 0 ate o fechamento no dia seguinte)
janela com menos de 60 minutos nao vale; dia fechado fica fora da lista
SE o integrante disser que a venda roda o dia todo (ex.: encomenda) → gravar a janela de 00:00 a 00:00 e a frase dele; o orcamento continua total
SE o tipo e de venda E o caso nao tem horario → nao subir; em conversa perguntar; em rotina pular o tipo e constar em "Avisos"
SE a leitura de volta nao mostra o horario e o orcamento total gravados → nao ativar
```

Diaria planejada: cada item de `anuncios[]` de venda guarda `diaria_planejada` (reais por dia). A Subir grava a diaria de referencia ao criar; toda mudanca de verba grava o valor novo. E ela que manda nas contas abaixo. Por que: a divisao "o que sobrou / dias que faltam" dispara depois de uma parada e distorce a semana seguinte.

```
ja gasto = gasto do conjunto no periodo maximo da conta (desde o inicio dele), nunca numa janela de dias
conjunto de venda em `anuncios[]` = do pacote, ou anterior mantido ou adaptado ao padrao (secao 10b)
```

Decisao da semana (a conta nao para por fim de prazo, e a semana seguinte so roda depois de olhada) [Della, 30-11-2026]:

```
quais conjuntos: venda em `anuncios[]`, com anuncio ligado, cujo fim cai de hoje ate a vespera da proxima segunda (na segunda: o que acaba hoje)
  SE o fim e na proxima segunda ou depois → o conjunto ja tem a semana dele; nao esticar nesta passada
a Otimizar decide, conjunto a conjunto, antes do fim:
  (a) foi bem E o cliente pode aumentar (regras de aumento e travas de teto da secao 7) → aumentar a diaria (ate 20% por semana) e esticar
  (b) fica → mesma diaria e esticar. Entra aqui: dentro sem aumento, "teste" ainda sem 7 dias, observacao, sobrevida, sem classificacao
      tambem fica o que nao sai: reprovado ou sem entrega, sem dado na analise, anterior que nao pode ser pausado; avisar o motivo [padrao Claudio]
      subida ate o piso (secao 5, "sem gasto minimo"): fica, com a diaria no piso
  (c) sai (pausar, sem conversao, saturado, data vencida, ou pausa por gasto minimo) → pausar e NAO esticar
esticar:
  novo fim = o "fim semanal" calculado hoje (na segunda = 7 dias a mais)
  novo total = ja gasto + diaria_planejada x dias de hoje ate o novo fim, contando hoje (com aumento, usar a nova diaria)
  total e data de fim vao na mesma chamada
  passa antes por "A conta consegue anunciar"; conta nao apta → nao esticar e avisar no topo
  manter a mesma diaria NAO passa pela projecao do mes
  SE a soma das diarias planejadas e das diarias ativas passa de verba.mensal / 30 → reduzir todas as diarias de venda na mesma proporcao e esticar; nunca deixar de esticar por teto
  conferir por leitura o fim, o total e o horario
quem decide e estica: Otimizar. quem avisa no topo: Analisar
LACUNA: esticar conjunto no ar (total e data de fim) pelo pacote nao foi testado; conferir por leitura no primeiro uso
```

Rotina atrasada (o fim ja passou) [padrao Claudio]:

```
SE o fim passou ha ate 2 dias (fim na segunda; hoje e terca ou quarta) E o conjunto era para ficar (casos a ou b):
  em conversa → perguntar; com o sim, esticar
  em rotina → esticar e avisar no topo "venda parou no fim do prazo em <data>; estiquei hoje"
SE o fim passou ha mais de 2 dias → nao religar sozinho
  em conversa → avisar e perguntar; com o sim, esticar
  em rotina → nao esperar resposta: constar em "Avisos" e seguir (o material novo entra pela leva da Subir) [padrao Claudio]
novo fim = "fim semanal" calculado hoje; mesma conta do total
```

Mudar a verba de um conjunto de venda (aumento, redistribuicao, piso, reducao):

```
diaria atual = diaria_planejada
novo total = ja gasto + nova diaria x dias ate o fim, contando hoje
  conjunto que vai ser esticado nesta passada: "fim" = o novo fim; uma chamada so
os limites de 20% por semana valem sobre a diaria planejada
conferir por leitura e gravar diaria_planejada = nova diaria
SE o gasto ou a data de fim nao vieram → nao mudar; avisar
```

Acertar o conjunto ao caso (Otimizar, toda semana; e antes de religar cliente ou conta que ficou parada):

```
saldo parado (conjunto com fim por vir que nao vai ser esticado nesta passada): SE (total - ja gasto) / dias ate o fim difere mais de 20% da diaria_planejada → novo total = ja gasto + diaria_planejada x dias ate o fim
  antes de religar conjunto parado: fazer essa conta ANTES de ativar; SE o fim ja passou → esticar (novo "fim semanal"), com o sim
prazo longo: SE o conjunto e do pacote E o fim passa do "fim semanal" calculado hoje (ex.: criado com 30 dias) → encurtar para o "fim semanal"; novo total = ja gasto + diaria_planejada x dias ate o novo fim, contando hoje [padrao Claudio]
verba reduzida: SE a soma das diarias passa de verba.mensal / 30 → reduzir as diarias de venda na mesma proporcao
horario mudou: SE o adset_schedule lido difere de negocio.horario_anuncio_venda → mudar o horario do conjunto e conferir por leitura
  LACUNA: mudar horario de conjunto no ar nao foi testado
  SE a Meta recusar ou a leitura divergir E o conjunto roda com a loja fechada → pausar o conjunto e avisar
reduzir, encurtar e acertar horario vale em conversa e em rotina; aumentar so pelas regras de aumento
```

## 3c. Conjunto unico: seguidor e engajamento [Della, 30-11-2026]

Compra e mensagem buscam conversao e ficam isolados: um anuncio por conjunto. Seguidor e engajamento moram em um conjunto, com varios anuncios que dividem a verba, e a Meta distribui [Della, 30-11-2026].

```
limite de anuncios ligados no conjunto: seguidor 3; engajamento 6 [padrao Claudio, ajustavel]
orcamento diario no conjunto, sem data de fim, o dia todo
nao ha verba por criativo nem piso por anuncio na subida: o piso vale para o conjunto [padrao Claudio]
material: do post mais novo para o mais antigo, enquanto houver vaga no conjunto
como subir (skill Subir):
  espaco = fatia diaria do tipo (verba mensal x fatia / 30) - diario ja ativo do tipo
  SE o espaco paga um piso (piso / 7 por dia, e o minimo diario da conta):
    campanha nova da leva com UM conjunto; diaria do conjunto = o menor entre (verba semanal do tipo / 7) e o espaco; anuncios ate o limite [padrao Claudio]
  SENAO SE ha conjunto do pacote ativo, do mesmo tipo, com menos anuncios ligados que o limite:
    acrescentar os anuncios novos nele (se ha mais de um, no da leva mais nova); nao abrir campanha nem conjunto; nao mudar a verba [padrao Claudio]
  SENAO:
    nao sobe; avisar "verba do tipo cheia: sem teste novo nesta semana"
  o diario ativo do tipo nunca passa da fatia diaria do tipo [padrao Claudio, M42]
  teto mensal (secao 3): vale para o conjunto novo; se nao cabe, diaria menor, nunca abaixo de piso / 7; se nem assim cabe, tratar como sem espaco. Acrescentar anuncio nao muda o gasto
pausar:
  pausar o ANUNCIO, e nao o conjunto, enquanto sobrar outro anuncio ligado nele [padrao Claudio]
  SE era o ultimo anuncio ligado → pausar tambem o conjunto (e a campanha que ficou sem anuncio ligado)
julgar [padrao Claudio]:
  o custo por resultado continua por anuncio
  anuncio sem entrega nao e julgado como ruim; reprovado → avisar o dono com o motivo
  nao ha "sem gasto minimo" por anuncio: nao se pausa nem se sobe verba porque a Meta deu pouco gasto a um anuncio
  engajamento: sem custo de corte (secao 9)
  seguidor: o piso de entrada na media vale para o CONJUNTO
    SE o conjunto gastou 90% do piso ou mais na semana → cada anuncio dele com 7 dias, gasto e resultado entra na media e e classificado
    anuncio sem resultado so e "sem conversao" se gastou sozinho 90% do piso; abaixo disso → "sem classificacao"
    SE o conjunto gastou menos de 90% do piso → "sem classificacao" nos anuncios dele; avisar
    aumento: no conjunto, uma vez por semana, SE ao menos um anuncio ligado cumpre os criterios da secao 7; gravar ultimo_aumento em todos os anuncios ligados do conjunto
    redistribuicao: custo do conjunto = gasto total / resultados totais dos anuncios dele
```
LACUNA: acrescentar anuncio em conjunto ja no ar, pelo MCP ou pela API, nao foi testado (skill Subir, Passo 8).

## 3d. Publico, nome e raio do conjunto [Della, 30-11-2026]

```
publico de comprador do pixel (compra nos ultimos 180 dias) e o melhor: entra no conjunto junto com a lista; vale para venda e engajamento [Della]
padrao do pacote [padrao Claudio]:
  compra e mensagem: Compradores 180D (pixel) + lista de compradores
  engajamento e seguidor: Compradores 180D (pixel) + lista + engajados 180D
Advantage ligado; os publicos entram como referencia (targeting.custom_audiences)
SE nao ha publico de comprador (nem do pixel nem lista) → usar o que houver (visitantes do site, engajados) e dizer ao integrante
SE um publico do padrao nao existe ou esta inativo → usar os outros, avisar e oferecer criar pelo Gerenciador de Anuncios; o pacote nao cria sozinho
SE a Meta mostra o tamanho minimo (20) → avisar o integrante para conferir
SE nao ha publico nenhum → Advantage sem referencia; registrar
definir no inicio (Iniciar), com a fonte, e gravar no caso: publicos e negocio.raio_km; os nomes seguem nomes.md
a Subir usa o que esta no caso e registra no historico qual publico, nome e raio usou e por que
```

## 4. Rotina semanal [Della]

```
Toda semana (analise na segunda, fuso de Brasilia; os 7 dias do anuncio contam de `subido_em`, a data da subida gravada no caso) [padrao Claudio, C8, M35]:
  1. Subir materiais novos (skill Subir): tres por tipo em compra e mensagem; seguidor e engajamento pela secao 3c
  2. Ler o resultado dos 7 dias de cada anuncio (skill Analisar)
  3. Calcular a media de custo por tipo e classificar cada anuncio (skill Analisar)
  4. Aplicar a decisao e decidir a semana de cada conjunto de venda que esta acabando (skill Otimizar, secao 3b)
```

Ordem de execucao na rotina [padrao Claudio, por delegacao]: Analisar (itens 2 e 3), depois Otimizar (item 4), depois Subir (item 1). A lista acima diz o que acontece toda semana. Por que a ordem: a verba que a pausa libera vira teste na mesma segunda.

Frequencia: toda semana, mesmo com verba baixa. Por que: a analise e feita por agente; humano olharia a cada 14 dias por falta de dado [Della].

## 4b. A rotina semanal no agendador [Della, 30-11-2026]

Quem comeca um trabalho de trafego e sobe uma campanha comeca um processo: toda semana alguem precisa analisar e otimizar. A rotina semanal faz isso sozinha, pela skill `programar-execucoes`.

### Antes de criar qualquer rotina do pacote

A `programar-execucoes` roda o agente sem conversa (ex.: `claude -p`), a partir da pasta da execucao, e nao libera ferramenta nenhuma. Sem liberacao, a rodada pode terminar como "sucesso" sem ter feito nada. Vale para a rotina semanal, a de recarga e a conferencia do Pix [padrao Claudio].

```
1. dizer ao integrante o que ELE precisa liberar, e pedir que libere:
   as ferramentas da Meta, para uso sem conversa
   o navegador (saldo e Pix) e o WhatsApp, quando houver
   ler e escrever na pasta do trabalho; na recarga, tambem criar a conferencia (programar-execucoes e agendador)
   a conexao da Meta registrada para o usuario, e nao so para uma pasta (conexao-mcp.md, "Conectar")
   no Codex: acesso de escrita a pasta do trabalho (a execucao parte de outra pasta)
   na conexao por API: a variavel META_ACCESS_TOKEN visivel para o agendador
2. o agente nunca libera permissao para si mesmo: nao edita configuracao de permissao e nao usa modo que pula a permissao
3. passar no pedido o caminho ABSOLUTO da pasta do trabalho
4. exigir na agenda o fuso do config.json quando o sistema aceitar
     (systemd: o OnCalendar aceita o nome do fuso no fim, ex.: "Mon *-*-* 07:00:00 America/Sao_Paulo")
   onde nao aceitar, converter para a hora da maquina
   antes de declarar criada, ler o proximo disparo e conferir que cai na hora local certa (fuso do config)
5. gravar a rotina como criada e SEM PROVA: verificada_em vazio
   prova = o historico.md do cliente mostra uma rodada dessa rotina que leu e gravou de verdade, sem bloqueio de permissao
   codigo de saida "sucesso" nao e prova; a proxima conversa confere e avisa (estrutura-do-trabalho.md, "Rotina que nao rodou")
```
LACUNA: nao foi testado se o agente sem conversa abre o navegador e o WhatsApp. SE nao abrir, a rotina so avisa.

### Quando criar

```
SE ha campanha no ar e conferida por leitura E rotinas.semanal do caso esta sem criada_em e sem dispensada_em:
  modo conversa → "Criar" (abaixo)
  modo rotina → nao criar (a rotina so pega cliente com o sim)
SENAO:
  nenhuma acao necessaria
```

### Criar

```
1. dizer ao integrante, em linguagem simples, o que ela faz SEM perguntar, toda segunda, nesta ordem:
   mede os ultimos 7 dias e classifica cada anuncio
   pausa (nunca apaga) o anuncio caro, sem resultado, cansado ou com data vencida; e o conjunto ou a campanha que ficou sem anuncio
   estica por mais uma semana os anuncios de venda que ficam, inclusive os que pararam ha ate 2 dias por fim de prazo
   aumenta ate 20% por semana a verba do que vai bem (so cliente de crescimento) e move verba entre campanhas do mesmo tipo
   sobe uma vez ate o minimo por criativo a verba de quem nao gastou o minimo (essa subida pode passar de 20%)
   acerta o total, o prazo e o horario dos conjuntos de venda ao que esta no cadastro
   por fim sobe material novo: escolhe posts do Instagram ainda nao usados (faltando post novo, pode repetir um material antigo que foi bem),
     cria campanhas e anuncios e LIGA; anuncio novo gasta verba
   conta sem saldo ou com saldo baixo: ela so avisa; quem gera e envia o Pix e a rotina de recarga (recarga.md)
   limite: o aumento e o material novo respeitam a verba mensal combinada
   nao faz: apagar, pagar, migrar campanha antiga, criar legenda nova, subir venda sem horario da loja, criar anuncio em conta sem saldo
   depois do seu sim ela nao pede nova aprovacao [Della, 30-11-2026]; dizer as excecoes ("O que ainda depende da pessoa")
2. dizer: o computador e o agente precisam estar disponiveis no horario; se a rodada nao acontecer, a proxima conversa avisa;
   ela nao chama voce sozinha: os avisos ficam no resumo da rodada e no historico de cada cliente, e a proxima conversa mostra
3. cumprir "Antes de criar qualquer rotina do pacote" e esperar o sim
   SE ele nao quiser → registrar no historico a dispensa, com a frase dele; gravar rotinas.semanal = { "dispensada_em": "<hoje>" }; fim
4. SE outro cliente ja tem rotinas.semanal.criada_em:
     nao criar outra; este cliente entra na que existe: gravar o mesmo nome, dia e hora, com criada_em = hoje e verificada_em = null; fim
5. criar pela `programar-execucoes`: executor agente, recorrente, uma vez por semana, segunda de manha (padrao 7h [padrao Claudio]),
   com o fuso do config.json na agenda, com o pedido:
     "modo rotina: rotina semanal de trafego. Pasta do trabalho: <caminho absoluto de pasta_base>. Siga operar-meta-ads, references/regras-de-trafego.md, secoes 4 e 4b."
6. conferir que a execucao aparece na lista e que o proximo disparo cai na segunda e na hora local certas
   NAO disparar a rotina inteira como teste: ela cria e liga anuncio [padrao Claudio]
   conferir, so com leitura, o que der: se o agente sem conversa enxerga as skills, a pasta e a conexao com a Meta
7. gravar rotinas.semanal = { "nome", "dia": "segunda", "hora", "criada_em": "<hoje>", "verificada_em": null, "dispensada_em": null }; linha no historico.md
   dizer: "criada, ainda sem prova de que roda sozinha"
SE nao foi possivel criar → dizer ao integrante, anotar no historico "rotina semanal pendente" e nao gravar criada_em
```
criada_em e o dia em que ESTE cliente entrou na rotina. Existe UMA rotina para todos os clientes.

### Rodar

```
clientes da rodada: status "ativo" em clientes.json E rotinas.semanal.criada_em preenchido E dispensada_em vazio [padrao Claudio]
  cliente ativo sem o sim (inclusive indicado no pedido) → nao mexer; constar em "Avisos": "fora da rotina semanal" e o motivo
PARA cada cliente da rodada, um por vez, tudo em modo rotina, nesta ordem [padrao Claudio, por delegacao]:
  1. analisar-campanha-meta-ads
  2. otimizar-campanha-meta-ads
  3. subir-campanha-meta-ads
  SE a Analisar falhar → nao otimizar este cliente; registrar; seguir para a Subir [padrao Claudio]
  SE a Otimizar falhar → registrar e seguir para a Subir
  SE ha campanha antiga em migracao.campanhas_antigas[] com concluida = false → constar em "Avisos": "migracao parada: <campanha>, semana <n>; so anda em conversa"
  ao fim de cada cliente, escrever no historico.md "rodada da rotina semanal <data e hora>": o que leu, o que fez e o que foi bloqueado
fim: resumo curto por cliente e a secao "Avisos"
```
O executor da `programar-execucoes` corta a rodada em 30 minutos. Com muitos clientes ela pode nao caber; quem ficou de fora aparece como "nao rodou".
LACUNA: a rotina semanal rodando sozinha, do comeco ao fim, nao foi testada.

### O que ainda depende da pessoa

Depois do sim dado na criacao, nenhum passo da rotina semanal pede nova aprovacao [Della, 30-11-2026]. As travas continuam: sim por cliente, limites de verba, nao apagar, nunca pagar e mensagem ao cliente so no horario comercial. Nestes casos a rotina nao espera resposta: faz o resto e avisa. As excecoes do Pix estao em `recarga.md`, "Excecoes".

```
migracao de campanha antiga → so em conversa, com o sim
legenda nova ou arte nova → a pessoa aprova ou manda
material com data, promocao ou preco sem confirmacao → a pessoa confirma
termos de publico personalizado → a pessoa aceita na Meta; ate la sobe sem esses publicos
cadastro incompleto (horario da loja, latitude, longitude, pagina, Instagram, pixel, WhatsApp, endereco) → o que depende dele nao sobe
conta bloqueada, sem pagamento, sem saldo ou no limite de gasto → a pessoa resolve
venda parada ha mais de 2 dias por fim de prazo → a rotina nao religa; religar e pedido dela
login ou token vencido, permissao nao liberada → a pessoa refaz
```

## 5. A media e as faixas [Della, 23-11-2026]

Como a media e calculada [padrao Claudio, M1]:

```
Para cada tipo (compra, mensagem, seguidor):
  pegar os anuncios elegiveis do tipo na semana (com 7 dias de entrega completos, gasto maior que zero, nao reprovados, com resultado)
  media do tipo = gasto total desses anuncios / total de resultados deles (media ponderada), na semana
  comparar compra com compra, mensagem com mensagem, seguidor com seguidor; nunca tipos diferentes
SE o tipo tem menos de 2 anuncios elegiveis na semana [padrao Claudio, M25]:
  nao ha media neste tipo
  comparar com metas.custo_aceitavel do tipo, se o caso tem
  SENAO manter o anuncio e registrar "sem media"
```

Faixas (custo MENOR e melhor):

| Custo do anuncio contra a media do tipo | Classificacao | O que acontece |
|---|---|---|
| Abaixo da media, ou ate 10% acima | Dentro da media | Ganha mais uma semana |
| De 10% a 20% acima | Em observacao | Acompanha mais de perto; nao pausa |
| Mais de 20% acima | Pausa | Pausar; a proxima leva repoe (secoes 3 e 3c) |

Valores 10% e 20% vem de `limiares.dentro_da_media_ate` e `limiares.observacao_ate` [Della]. Fronteiras [padrao Claudio, M3]: ate 10% acima, inclusive, e dentro da media; acima de 10% ate 20%, inclusive, e observacao; acima de 20% e pausa.

Excecao de pausa: sobrevida (secao 6).

### Sem conversao

```
SE o anuncio rodou 7 dias E gastou o valor minimo fixo E teve zero resultado do tipo:
  pausar [Della]
valor minimo fixo = verba.por_criativo_semana do caso (padrao 50 reais por semana) [padrao Claudio, M2]
gastou o piso = gastou pelo menos 90% do piso na semana [padrao Claudio, M34]
nao se aplica a engajamento (so sai por saturacao ou data, secao 9) [padrao Claudio, M9]

SE o anuncio e de compra ou mensagem E tem 7 dias de entrega E gastou menos de 90% do piso na semana (sem gasto minimo) [padrao Claudio, M34]:
  (seguidor e engajamento nao entram: varios anuncios dividem a verba do conjunto, secao 3c)
  nao entra na media; a Otimizar sobe a verba do conjunto ate o piso, UMA vez
  SE ja subiu uma vez e segue abaixo do piso → pausar e registrar
```

### Anuncio sem entrega

```
SE o anuncio esta reprovado, limitado ou sem entrega:
  nao entra na media
  nao e pausado nem sobrevive por regra de custo
  avisar o dono com o motivo que a Meta deu
[padrao Claudio, C9]
```

Para tipo engajamento, nao ha media de custo nem faixa de pausa (secao 9) [padrao Claudio, M9].

## 6. Vida do anuncio [Della]

- Anuncio novo tem 7 dias para se provar.
- Anuncio que ja funcionou e teve uma semana ruim, com custo um pouco acima da media, ganha uma semana de sobrevida. Por que: pode ter mudado o grupo de pessoas alcancado.
- Se na semana seguinte o custo volta a ficar acima da media, pausa [Della: "ficar acima da media novamente, ai a gente pausa"].
- Vale para compra, mensagem e seguidor. Engajamento nao tem sobrevida (secao 9).

Detalhes [padrao Claudio, C10, M7, M24]:

```
"Ja funcionou" = duas semanas seguidas na media ou abaixo dela (campo semanas_na_media >= 2)
"Semana ruim com custo um pouco acima" = a faixa de mais de 20% acima da media (a que pausaria)
Sobrevida: uma vez por anuncio (campo sobrevida_usada)

SE o anuncio caiu na faixa de pausa E semanas_na_media >= 2 E sobrevida_usada = false:
  a Analisar classifica "sobrevida" e NAO mexe em semanas_na_media nem em sobrevida_usada
  a Otimizar concede: marca sobrevida_usada = true e zera semanas_na_media; ele segue mais uma semana
SE na semana seguinte o custo esta mais de 10% acima da media (observacao ou pausa):
  pausar
SE na semana seguinte o custo esta dentro da media:
  manter; semanas_na_media volta a contar
SE o anuncio caiu na faixa de pausa E (semanas_na_media < 2 OU sobrevida_usada = true):
  pausar
SE pausar:
  compra e mensagem: pausar o anuncio e o conjunto dele (um anuncio por conjunto) [padrao Claudio, M27]; seguidor: pausar pelo conjunto unico, secao 3c
```

Por que a sobrevida so vale na faixa de pausa: na faixa de observacao (10% a 20% acima) o anuncio ja nao e pausado; a sobrevida so muda algo quando o custo passaria a pausa [padrao Claudio, leitura da aula].

### Sazonalidade do material [Della]

Antes de julgar, subir ou reativar um material, saber ate quando ele vale. Promocao vencida ou prato que saiu do cardapio gasta verba e frustra o cliente.

```
para cada material: ler a legenda E olhar a imagem ou a capa do video (o preco e a data costumam estar na arte); ver a data do post e quando rodou
classificar:
  "sempre"    vale o ano todo (marca, preparo, entrega, produto fixo, sem preco nem data)
  "semana"    promocao de um dia ou da semana (ex.: "toda quinta", "so hoje")
  "mes"       promocao de um mes ou periodo
  "data"      data comemorativa, evento ou aniversario
  "cardapio"  produto que entra e sai do cardapio
  "preco"     cita preco, desconto ou frete sem dizer ate quando
  "nao_sei"   nao deu para saber, ou nao deu para ver a imagem
gravar em sazonalidade_materiais[] = { material, tipo, dia_semana, vale_ate, confirmado_por: "integrante" | "leitura" }
"semana", "mes", "data", "cardapio", "preco" e "nao_sei" → perguntar ao integrante se ainda vale e ate quando; so "sempre" dispensa a pergunta
em conversa sem resposta → nao subir e nao reativar
em rotina: so sobe com tipo "sempre" ou com confirmacao gravada e vale_ate nao vencido; senao nao sobe e consta em "Avisos"
ao subir material com validade, gravar em anuncios[].sazonal_ate = vale_ate (todo tipo de campanha)
promocao de dia da semana ("semana" com dia_semana) → so sobe se o integrante disser como ligar e desligar nos dias certos; senao nao sobe
imagem com telefone, endereco, preco ou site que nao vale mais → tratar como vencido e avisar
vale_ate passado → pausar (todo tipo) e nao reativar
promocao que se repete (todo ano, toda semana) → so volta dentro do periodo dela, com preco conferido
material sazonal e julgado e mostrado a parte: o resultado dele nao entra como base fora do periodo
```

### Arte e legenda do material reaproveitado [Della]

```
SE o material vendeu bem E a ARTE tem informacao que nao vale mais (telefone, endereco, preco, data, site que nao abre):
  nao descartar: propor o ajuste so do trecho errado
    SE o integrante tem skill de imagem (ex.: FotoRAD) → usar para ajustar, mostrar antes e depois e esperar o sim
    SENAO → pedir arte nova, dizendo exatamente o que trocar
  sem arte corrigida → o material nao sobe
legenda: SE o material reaproveitado tem legenda vencida, sazonal ou ha varias legendas para o mesmo material:
  usar a legenda base do caso (legenda.base); SE nao existe ou nao serve ao material → seguir legenda.md
  legenda nova exige criativo novo a partir da imagem ou do video (post existente mantem a legenda do post):
    criar o criativo com o arquivo (image_hash ou video_id), a legenda nova, o botao do tipo e meta.url_destino
    [testado 30-11-2026: criacao por imagem (image_hash) e por video (video_id) com ORDER_NOW aceita]; conferir por leitura
    video de anuncio antigo: usar o id da biblioteca (armadilhas.md, M-16)
conferir a ARTE antes de subir [testado 30-11-2026]:
  imagem: pegar o permalink_url em ads_get_ad_images e abrir no navegador; olhar endereco, telefone e preco
  video: so a capa e visivel → conferir a capa e avisar o integrante que o resto do video nao foi visto
  SE nao deu para ver a imagem → classe "nao_sei" (secao 6, "Sazonalidade do material")
  SE o material esta vencido (e sem arte corrigida) → trocar pelo proximo vencedor limpo, dizendo qual saiu e por que
```

### Reativar material [Della]

O anuncio tem uma vida: comeca bem, perde forca, encarece e e pausado. Material que funcionou em algum momento pode voltar depois de um descanso.

```
candidato a reativar = material que:
  teve um periodo bom: 2 semanas seguidas ou mais na media do tipo ou abaixo, com o piso gasto [padrao Claudio]
  E nao roda ha 30 dias ou mais [padrao Claudio]
  E nao tem data vencida, preco ou promocao que ja acabou (ler a legenda e olhar a imagem; em duvida, perguntar)
  E o destino do botao e o do caso e abre
a volta e sempre como anuncio NOVO numa leva nova (nunca religar o anuncio ou a campanha antiga)
entra em "teste", com 7 dias para se provar de novo, e conta no teto e nas vagas da leva
material que voltou e foi pausado de novo recebe bloqueado_ate = 90 dias e nao volta antes disso [padrao Claudio]; a Subir confere bloqueado_ate
em conversa: mostrar o candidato com o historico e esperar o sim
em rotina: so quando faltam posts novos para as vagas do tipo, no maximo 1 por tipo por leva [padrao Claudio]
```

## 7. Escala e redistribuicao

| Regra | Origem |
|---|---|
| Aumentar a verba do conjunto que da resultado em no maximo 20% de cada vez, uma vez por semana. O aumento e no conjunto | [Della] |
| Aumento e redistribuicao recebidos por um mesmo conjunto somam no maximo 20% por semana. A Otimizar le e grava `anuncios[].ultimo_aumento` (data e percentual) | [padrao Claudio, M38] |
| Sem dado de gasto do mes: nao aumenta nada. Gasto do mes: `ads_get_ad_entities` da conta com a janela do mes corrente (a confirmar no primeiro uso) | [padrao Claudio, M36, M44] |
| Ritmo: alem da projecao do mes, (orcamento diario ativo total do cliente mais o aumento ou o novo) x 30 nao passa de `verba.mensal`. Vale na Subir e na Otimizar | [padrao Claudio, M41] |
| Sem `purchase_roas` da Meta, nao aumenta compra | [padrao Claudio, M44] |
| "Campanha mais cara" (M12): custo da campanha = gasto total / resultados totais dos anuncios dela na semana, calculado pela Otimizar com a analise. Na redistribuicao, o conjunto de pior custo da campanha cara cede e o de melhor custo da campanha barata recebe | [padrao Claudio, M12, M44] |
| A regra e fixa de proposito, para manter padrao. Havera casos de "depende", mas o padrao vale | [Della] |
| Redistribuir: tirar de uma campanha mais cara e passar para outra mais barata do mesmo tipo, aos poucos, no maximo 20% por semana | [Della] ideia; [padrao Claudio, C11] limite e "mesmo tipo" |
| "Campanha mais cara" = custo por resultado mais de 10% acima da media do tipo (mesma faixa do anuncio) | [padrao Claudio, M12] |
| Redistribuir nao aumenta o total e baixa o custo; por isso vale tambem para cliente de eficiencia. Eficiencia nunca aumenta o total | [padrao Claudio, M8] |
| Teto mensal: gasto do mes ate hoje mais a projecao do resto do mes, com os orcamentos atuais, nao passa de `verba.mensal`. Se passaria, redistribui em vez de aumentar | [padrao Claudio, M11] |
| Aumento em mensagem e seguidor sem custo aceitavel no caso: so aumenta se o objetivo e crescimento e o anuncio esta dentro da media; registrar que faltou o custo aceitavel | [padrao Claudio, M10] |

```
SE o anuncio esta dentro da media E o objetivo do cliente e "crescimento" E o retorno (compra) ou o custo esta dentro do aceitavel do caso (ou, sem custo aceitavel em mensagem e seguidor, regra M10):
  aumentar a verba do CONJUNTO do anuncio em ate 20% (uma vez por semana), respeitando o teto mensal
SE o objetivo e "eficiencia":
  nao aumentar verba; limpar anuncios e, se houver campanha mais cara e mais barata do mesmo tipo, redistribuir
SE o conjunto ja foi aumentado nesta semana:
  nao aumentar de novo
SE a redistribuicao do tipo ja foi feita nos ultimos 7 dias:
  nao repetir
SE o tipo e engajamento:
  nao aumentar e nao redistribuir (secao 9)
SE o tipo e seguidor:
  aumento e redistribuicao sao no conjunto unico (secao 3c)
```

## 8. Objetivo do cliente, verba por faixa e retornos

Objetivo [Della]:

| Objetivo | O que olhar | O que fazer |
|---|---|---|
| Eficiencia (nao quer investir mais, quer pagar menos) | Reducao de custo | Limpar anuncios e redistribuir. Nao aumentar o total |
| Crescimento (quer expandir e ja paga dentro do aceitavel) | Custo dentro do aceitavel e volume | Testar mais criativos e aumentar verba |

Se o dono nao sabe o objetivo: a entrevista decide (skill Iniciar).

Verba por faixa (vem de `verba.mensal`):

| Verba por mes | O que rodar | Origem |
|---|---|---|
| Menos de 1.000 reais | Uma das duas: so mensagem, ou so engajamento e seguidor (67% engajamento e 33% seguidor). A entrevista decide | [Della] faixa; [padrao Claudio, M17] proporcao |
| De 1.000 a 2.000 reais | Compra 70%, engajamento 20%, seguidor 10% (exemplo do Della: 1.500). Encomenda: mesma regra de 2.000 ou mais | [Della]; [padrao Claudio, M18] |
| 2.000 reais ou mais, venda direta | 70, 20, 10, mais ou menos | [Della] |
| 2.000 reais ou mais, encomenda | Mesma divisao; os 70% de conversao podem ser repartidos entre compra e mensagem, conforme o cliente (inclusive "meio a meio") | [Della] |
| Mensagem em produto de encomenda (festa, marmita fit) | Entra em qualquer faixa | [Della] |

```
SE a marca tem presenca ("presenca_marca": "tem"):
  ponto de partida 70, 20, 10
SE a marca tem pouca presenca:
  ponto de partida algo como 60, 20, 20 (mais para seguidor); a entrevista decide
A divisao 70, 20, 10 e regra de distribuicao, nao lei. O Della aceita mexer caso a caso
(mais para venda, ou mais para seguidor se o dono quer crescer o perfil).
A divisao do cliente mora em dados.json, verba.divisao.
```

Verba minima para testar toda semana, em compra e mensagem [Della, M2, M4, M32] (seguidor e engajamento: o piso vale para o conjunto, secao 3c):
- Cada criativo precisa de pelo menos 50 reais por semana (`verba.por_criativo_semana`). Com mais (100, 200), melhor. O minimo e piso, nao conta de planejamento.
- O plano de cada criativo do tipo = verba semanal do tipo dividida por 3, nunca abaixo de 50 [padrao Claudio, M32]. Exemplo: tipo com 244 por semana = 81 por criativo.
- O piso vale por criativo em compra e mensagem [padrao Claudio, M4]. Em seguidor e engajamento ha um conjunto com varios anuncios [Della, 30-11-2026]: o conjunto precisa pagar um piso por semana [padrao Claudio].
- Em compra e mensagem, com tres criativos, pelo menos 150 reais por semana no tipo.

```
SE o tipo e compra ou mensagem E a verba semanal do tipo nao paga tres criativos no piso:
  sobem menos (dois ou um) [padrao Claudio, M4]
SE nao paga nem um:
  o tipo nao roda e a skill registra no historico do cliente
```

- Nas semanas seguintes: quem fica ganha mais verba (dentro dos 20%) e entra nova leva.

Retornos (compra) [Della]:

| Numero | Valor | Uso |
|---|---|---|
| Retorno minimo aceitavel | 4 por 1 real investido (o cliente paga no maximo 25% da venda em anuncio) | `metas.retorno_minimo` |
| Retorno que libera verba nova | 5 por 1 | `metas.retorno_libera_verba` (decisao D5) |
| Retorno ideal | 10 por 1 (anuncio em torno de 10% da venda) | meta |
| Em torno de 8 | Ja e bom | referencia |

Fora de delivery e alimentacao, os numeros 4, 5 e 10 valem como ponto de partida; a entrevista pergunta e o caso do cliente manda [padrao Claudio, M21].

```
SE o retorno esta perto do minimo (4) E o dono quer crescer:
  mais testes de criativo e mais investimento. Por que: esta crescendo com lucro e comprando participacao de mercado
SE o retorno do conjunto passa do que libera verba (5 ou o valor do caso):
  pode receber aumento, dentro dos 20% por semana (crescimento)
SE o retorno esta abaixo de 4 (ou do minimo do caso):
  nao aumentar verba
```

Custo aceitavel quando o cliente nao sabe [Della, C18, M19]: a skill Iniciar le o historico da conta dos ultimos 90 dias e tira os custos medios por tipo. Menos de 10 resultados do tipo no periodo = dado fraco: usa o padrao e marca `primeiro_ciclo`. Conta sem historico: roda um primeiro ciclo para levantar. Depois confirma com o cliente. Grava em `metas.custo_aceitavel` e `metas.origem_metas`. Para mensagem, o custo aceitavel vem do cliente ou do historico; a aula nao traz numero.

## 9. Engajamento e saturacao

```
SE o tipo e engajamento:
  estrutura, subida, limite de 6 e pausa: secao 3c (conjunto unico) [Della, 30-11-2026]
  todo material entra para rodar [Della], enquanto houver vaga no conjunto
  nao tem media de custo, sobrevida, aumento nem redistribuicao [padrao Claudio, M9]
  anuncio sem entrega ou com pouco gasto na divisao do conjunto nao e julgado como ruim [padrao Claudio]
  so sai por saturacao ou data vencida: pausa o anuncio, nao o conjunto, enquanto sobrar outro ligado
  usar o resultado so para distribuir material, criar publico novo e reencontrar quem ja comprou
SE o material e sazonal ou tem data (ex.: oferta de Natal):
  gravar a data em `sazonal_ate` do anuncio
  quando a data passar: pausar [Della]
SE o material e atemporal:
  fica ate saturar [Della]
  saturado = frequencia da semana acima de 3 OU CTR caiu mais de 30% contra a primeira semana do anuncio
  (limiares.saturacao_frequencia e limiares.saturacao_queda_ctr) [padrao Claudio, delegado pelo Della, M33]
  saturado -> pausar o anuncio (o conjunto so se era o ultimo ligado) e subir material novo no lugar
SE o engajamento completou 7 dias de entrega:
  estado passa de "teste" para "dentro" (sem entrar na media) [padrao Claudio, B5]
```

A saturacao se le por metricas da Meta: queda de CTR e frequencia alta [Della]. Saturacao nos outros tipos: nao decide. Compra, mensagem e seguidor ja saem pela regra de custo; a frequencia e o CTR so aparecem no relatorio como sinal [padrao Claudio, M29].

Material com data vale em qualquer tipo: quando a data passa, pausar [padrao Claudio, M29; a aula deu o exemplo da oferta de Natal].

## 10. Trava de gasto

```
Toda peca nasce pausada (API) ou em rascunho (MCP); ativa so depois de conferida por leitura [padrao Claudio, C16]. No MCP, `ads_activate_entity` na campanha publica campanha, conjunto e anuncio como ATIVOS de uma vez [testado 23-11-2026]
A publicacao e assincrona e pode falhar em parte sem aviso na resposta: depois de ativar, ler campanha, conjuntos e anuncios (skill Subir, Passo 8) [testado 30-11-2026]
O agente pode criar e ativar sozinho [Della, D3]
O agente nao apaga nada; so pausa (o MCP tem apagar rascunho, mas o pacote nao usa [M40])
Pelo agente, `status` so recebe PAUSED. Nunca DELETED nem ARCHIVED. Ativar so por ads_activate_entity, sem publish_as_active [padrao Claudio, M40]
Boost de post (ads_boost_ig_post) e proibido [testado so o plano, 23-11-2026: cria campanha, conjunto e anuncio proprios, R$ 30 por dia, pais inteiro]: toda peca passa por campanha, conjunto e anuncio em rascunho e conferencia [padrao Claudio, M37]
Aumento de verba: no maximo 20% por conjunto por semana [Della], sem passar do teto mensal (secao 7)
```

## 10b. Conta que ja anunciava

### Gasto diario ativo

Vale em toda checagem de teto (Subir e Otimizar). Onde as secoes 3 e 7 dizem "orcamento diario ativo", ler este numero.

```
gasto diario ativo = soma de:
  orcamento diario de cada conjunto ou campanha ativa (do pacote, anterior ou fora dos quatro tipos)
  + para conjunto de venda em `anuncios[]` (orcamento total esticado semana a semana, secao 3b): a diaria_planejada dele,
    inclusive com o fim vencido ha ate 2 dias enquanto ele ainda vai ser esticado
  + para campanha ou conjunto com orcamento total que NAO e esticado pelo pacote (anterior ou de fora): valor que resta / o MAIOR entre (dias ate o fim, contando hoje) e 30
  campanha com data de fim vencida ou encerrada: nao conta (fora o caso acima)
SE o orcamento total nao tem data de fim ou o valor que resta nao veio:
  usar o gasto medio diario dele nos ultimos 7 dias e registrar
Projecao do mes com orcamento total: contar o menor entre o valor que resta e (valor que resta / dias ate o fim) x dias que faltam no mes;
essa parcela entra no lugar da diaria dela vezes os dias do mes
(conjunto de venda em `anuncios[]` e esticado toda semana: na projecao, contar a diaria_planejada x dias que faltam no mes)
```

### A conta consegue anunciar

```
ler status da conta, forma de pagamento, saldo (conta pre-paga) e limite de gasto da conta
como ler (API, valores em centavos):
  limite: spend_cap igual a 0 ou vazio = sem limite; senao folga = spend_cap - amount_spent
  `balance` NAO e saldo disponivel (e o valor ainda nao cobrado): nao usar
  conta pre-paga (is_prepay_account, ou funding_source_details do tipo pre-pago): saldo = o valor escrito em funding_source_details.display_string
  pre-paga sem esse texto legivel = "saldo nao lido"
  conta pos-paga com pagamento valido e sem limite = apta
SE a conta esta bloqueada, sem pagamento ou com o limite de gasto atingido:
  nao criar nem ativar nada; avisar o integrante com o motivo
SE a conta esta sem saldo (saldo zero):
  em conversa: avisar que nada entrega ate o pagamento e que o prazo da venda corre; com o sim → pode criar e ativar [Della, 30-11-2026: "quero subir agora"]
    sem o sim → nao criar nem ativar
  em rotina: nao criar nem ativar; constar em "Avisos"
  a excecao vale so para criar e ativar em conversa; para aumentar verba e esticar, a conta segue nao apta
SE o saldo (acima de zero) ou a folga do limite cobre menos de 7 dias do gasto diario ativo mais o novo:
  avisar quantos dias cobre; em conversa perguntar se segue; em rotina seguir e constar em "Avisos"
SE a conexao nao devolve saldo nem limite:
  dizer "saldo nao lido"
  em conversa: pedir ao integrante que confira; so criar, ativar ou aumentar depois da resposta dele
  em rotina: SE a conta esta ativa, com forma de pagamento E teve gasto ontem ou hoje → seguir e constar "saldo nao lido" em "Avisos" [padrao Claudio]
    SENAO → nao criar, nao ativar, nao aumentar verba; constar em "Avisos" (pausar continua permitido)
Vale na Subir, no aumento de verba da Otimizar e na reativacao de cliente
```
Pelo MCP, o campo exato de saldo e limite e LACUNA: conferir no primeiro uso.

### Migracao [Della]

Cada campanha antiga tem a sua situacao em `migracao.campanhas_antigas[]`: `decisao` (manter no padrao, adaptar, trocar em duas semanas, encerrar), `semana` (0, 1, 2) e `concluida` (false ou true).

```
SE decisao = "adaptar":
  ajustar a campanha antiga ao padrao so no que nao cria peca nova; conferir por leitura; concluida = true
  SE a Meta recusar → decisao = "trocar em duas semanas"
SE decisao = "trocar em duas semanas":
  semana 1: leva nova com metade da verba do tipo; a SOMA das antigas do tipo passa a ser o MENOR entre o gasto diario atual delas e metade da verba diaria do tipo, repartida na proporcao atual. Nunca aumentar verba antiga
  SE metade da verba diaria do tipo nao paga um criativo no piso (piso / 7) → trocar numa etapa so: leva nova com a verba do tipo,
    antigas pausadas depois da conferencia; seus anuncios recebem estado "pausado"; concluida = true
  semana 2: so se a leva da semana 1 esta entregando (lida na Meta); a leva da semana 2 usa a verba do tipo MENOS o que a leva da semana 1 ja gasta; antigas pausadas; seus anuncios em `anuncios[]` recebem estado "pausado"; concluida = true
  SE a leva da semana 1 nao esta entregando → nao avancar; manter como esta e avisar
SE decisao = "encerrar": pausar a campanha, com o sim; concluida = true
campanha fora dos quatro tipos (ex.: remarketing, reconhecimento) [Della, 30-11-2026]:
  padrao do pacote: decisao = "encerrar" (pausar, nunca apagar); o papel dela passa para a campanha de engajamento
  verba.mensal e a divisao do cliente nao aumentam por isso; o engajamento continua limitado a fatia dele
  mostrar no plano, junto da migracao; so executar com o sim; sem o sim → nao mexer, e a verba dela continua contando no teto
  SE ha engajamento novo para subir na mesma passada → criar e conferir antes de pausar a antiga (ordem abaixo)
  SE a divisao do caso nao tem fatia de engajamento → dizer isso no plano antes de pedir o sim
venda anterior "manter no padrao" ou "adaptar": so com o sim para ser esticada semana a semana; o fim dela passa a ser o "fim semanal" (secao 3b) [Della, 30-11-2026]
ordem de cada semana: criar a leva nova e conferir (Passos 6 e 7 da Subir) → reduzir ou pausar a antiga → ativar a nova
SE a nova nao passou na conferencia → nao mexer na antiga
SE a ativacao da nova falhar (inclusive publicacao em parte, skill Subir, Passo 8) → devolver a antiga ao valor e ao status anteriores (anotados antes de mudar), conferir por leitura e avisar
  religar so o que estava ativo na anotacao; SE religar a campanha tambem religaria peca que estava pausada → nao ativar sem o integrante confirmar a lista
orcamento total: novo total = ja gasto + diaria desejada x dias ate o fim, nunca acima do total atual; sem o gasto ou sem a data de fim → nao mudar e avisar
antiga com orcamento na campanha ou total: tentar reduzir pela chamada de conexao-mcp.md ("Mudar orcamento de campanha"), com o sim, e conferir por leitura
SE a Meta recusou, ou a leitura divergiu → nao ativar a nova daquele tipo; avisar
o gasto diario ativo (antigas mais novas) nunca passa de verba.mensal / 30
migracao.situacao geral vira "concluida" quando todas estao concluidas
toda mudanca de migracao pede o sim do integrante em conversa; rotina nunca migra
SE o integrante pedir "trocar tudo de uma vez" (decisao = "trocar de uma vez"):
  criar e conferir a estrutura nova inteira com a verba cheia → pausar as antigas → ativar a nova; mesmas regras de volta se a ativacao falhar; concluida = true
os posts vencedores (migracao.vencedores) entram primeiro na primeira leva do tipo
nunca apagar campanha antiga
```
LACUNA: mudar orcamento de campanha (diario ou total) pelo MCP nao foi testado; conferir por leitura no primeiro uso.

## 11. Token da API do integrante [padrao Claudio, M28]

Token de usuario do sistema do Gerenciador de Negocios, com `ads_read` e `ads_management`, sem expirar, na variavel `META_ACCESS_TOKEN`. Gera-se no Gerenciador de Negocios, em usuarios do sistema (conexao-api.md, "Conectar").

## 12. Resumo para quem so quer a tabela

| Pergunta | Resposta | Origem |
|---|---|---|
| Quantos anuncios novos por semana? | Compra e mensagem: 3 por tipo (menos se a verba nao paga o piso). Seguidor e engajamento: o que couber no conjunto (3 e 6 ligados) | [Della]; [padrao Claudio, M4, M13] |
| Quanto dura a venda? | Uma semana, ate a segunda da analise; toda semana estica ou sai | [Della, 30-11-2026]; [padrao Claudio] |
| Campanha nova ou reaproveitada? | Nova por leva e por tipo, nome `<Cliente> \| <Tipo> \| <DD-MM da leva>` (`nomes.md`). Seguidor e engajamento com a verba ocupada: usam o conjunto ativo | [padrao Claudio, M5] |
| Quantos anuncios por conjunto? | 1 em compra e mensagem; 3 em seguidor (padrao); ate 6 em engajamento | [Della]; limites [padrao Claudio] |
| Orcamento onde? | No conjunto | [padrao Claudio, C1] |
| Como e a media? | Gasto total / resultados totais dos anuncios elegiveis do tipo, na semana | [padrao Claudio, M1] |
| Pausa quando? | Mais de 20% acima da media do tipo; ou 7 dias e piso gasto sem resultado | [Della]; [padrao Claudio, M2, M3] |
| Observacao quando? | De 10% a 20% acima, inclusive | [Della]; [padrao Claudio, M3] |
| Dentro da media? | Abaixo ou ate 10% acima, inclusive | [Della]; [padrao Claudio, M3] |
| Sobrevida? | Uma vez, para quem ja esta 2 semanas na media; depois, mais de 10% acima = pausa | [padrao Claudio, C10, M7] |
| Escala? | Ate 20% por conjunto por semana, dentro do teto mensal | [Della]; [padrao Claudio, M11] |
| Redistribui? | Sim, tambem em eficiencia, sem aumentar o total | [padrao Claudio, M8] |
| Retorno que libera verba? | 5 por 1 | [Della] |
| Quando analisar? | Toda segunda, horario de Brasilia | [padrao Claudio, C8] |
