---
tags: projeto, fundacao, ecm
Data de Criacao: 2026-11-26
Ultima Atualizacao: 2026-12-01
connects_to:
  - {doc: 'README.md', why: 'Pertence a fundacao do projeto'}
  - {doc: '1 - Destino Desejado do Engenheiro de Cardapio Monavi.md', why: 'Documento anterior da fundacao'}
  - {doc: 'Mapa de Fontes.md', why: 'Registra as fontes iniciais usadas na base de conhecimento'}
---

SE trabalhando no projeto Engenheiro de Cardapio Monavi:
  consultar este documento para responder a pergunta "2 - Situacao Atual"
SENAO:
  nenhuma acao necessaria

> Escopo: uma pergunta da fundacao do projeto Engenheiro de Cardapio Monavi | nao substitui os outros quatro documentos

# 2 - Situacao Atual

## Resumo em uma tela

- Negocio: pizzaria Monavi (declarado por Leonardo em 2026-11-26).
- Canais declarados: operação 100% delivery. Canais em análise: Cardápio Web, iFood e 99Food.
- NotebookLM: base de conhecimento da Etapa 1 concluída e auditada (13 fontes selecionadas, incluindo mapas curados e guias); URLs oficiais que falham na importação direta são consultadas nas fontes originais e mapas curados.

## O retrato

[externo: Gestão Certa, consultas de 26/10 a 22/11 e de 19 a 25/10/2026] Já foram medidas unidades de pizzas P do Cardápio Web e margens provisórias. Na primeira janela, 58 P avulsas e 11 P em combos. Na segunda, 8 avulsas e 7 em combos. Algumas taxas de pagamento ainda não estavam conciliadas. Esses recortes são exercícios de leitura, não um diagnóstico completo dos três cardápios.

## O que ja existe

- NotebookLM "Engenheiro de Cardapio Monavi — Base de Conhecimento".
- Levantamento exploratorio de fontes oficiais do iFood e 99Food, livros e estudos sobre engenharia de cardapio; catalogo inicial em `B - Base/Mapa de Fontes.md`.

## Onde ler no Gestão Certa

[externo: Gestão Certa, consulta em 28/11/2026; mapa das telas, não fechamento dos números]
[usuario, 28/11/2026] Usar o Gestão Certa como fonte dos números de vendas, custos, taxas e margens. Os portais podem ter dados financeiros errados ou ausentes.

| Dado | Caminho de consulta | Leitura e limite |
|---|---|---|
| Catálogo Cardápio Web | Pedidos → Cardápio | Categorias, produtos, nomes, descrições, preços, estado, complementos e código interno. A tela mostrava 5 categorias, 23 itens e 15 produtos ativos. |
| Escolhas e custos vinculados | Pedidos → Vínculos CMV | Liga produtos e opções às fichas técnicas. Distinguir produto completo de agrupador cujo preço e CMV dependem das escolhas. |
| Unidades e margem por canal | Pedidos → Raio-X por Produto | Filtrar De/Até; abrir o produto e ler a linha do canal. Colunas: Unidades, Receita bruta, Descontos, Preço final, CMV médio, Margem bruta, Receita líquida (média), Margem de contribuição e Situação. "Unidades" exclui cancelados e lanche da equipe. |
| Composição do CMV | Ficha Técnica → Produtos | Receita, ingredientes, embalagens e custo unitário por tamanho. Exemplo visto: Calabresa P, CMV R$ 9,66 = ingredientes R$ 7,74 + embalagens R$ 1,92. |
| Receita, taxas e pendências | Financeiro → Resumo & Canais | Período, pedidos por canal, descontos, receita, CMV, taxas conhecidas e margem; CardápioWeb é separado em Catálogo/Site, Portal/Balcão e WhatsApp. |
| Pedido e entrega | Pedidos → Pedidos; Entregas → Entregas | Conferir origem, itens, escolhas e situação do pedido; entrega e custo no detalhe quando houver. |

Na consulta do resumo financeiro de novembro, a tela indicava 117 pedidos de iFood/99Food aguardando planilha e 108 lançamentos de cartão/Pix online sem conferência. Esses números mudam com a conciliação. Não usar margem parcial como margem final nem descontar de novo taxas e descontos já incluídos na coluna escolhida.

## Onde ler no Cardápio Web

[usuario: Leonardo indicou `https://www.pizzariamonavi.com.br/` como página do cliente e `https://portal.cardapioweb.com/latest-orders` como portal da loja, 28/11/2026. Externo: telas consultadas no mesmo dia]

| Dado | Caminho de consulta | Leitura e limite |
|---|---|---|
| Cardápio visto pelo cliente | `https://www.pizzariamonavi.com.br/` | Conferir ordem, nomes, descrições, categorias visíveis, destaques, preço final "a partir de", disponibilidade e "Peça também". Na consulta, apareceram quatro categorias públicas e a pizza grande de até dois sabores apareceu duas vezes nos Destaques; registrar como observação para análise posterior. |
| Cadastro de produtos e fotos | Portal → Catálogo → Produtos → abrir produto → Informações | Foto/preview, nome, categoria, destaque, preço normal/promocional, código interno, descrição e custo informado. A aba Complementos mostra as escolhas ligadas ao produto. Não salvar alterações durante a leitura. |
| Complementos e opções | Portal → Catálogo → Complementos / Opções | Estrutura e preços das escolhas apresentadas ao cliente. |
| Promoções e sugestões | Portal → Catálogo → Produtos → Ações; Portal → Cupons e descontos | Ações contém Ordenar promoções, Ordenar destaques, Configurar "Peça também" e "Venda sugestiva". Cupons e descontos mostra campanhas e usos. |
| Relatórios do portal, apenas para confronto | Portal → Desempenho → Vendas; Desempenho → Catálogo → Categorias / Produtos / Opções | Há filtros e exportação de quantidade, faturamento, preço, custo e margem, mas Leonardo informou que muitos desses dados estão incorretos ou faltando. Não usar como base financeira do engenheiro. A tela antiga Desempenho → Produtos avisa que será substituída pela nova visão Catálogo. |
| Caminho do cliente | Portal → Food marketing → Site Analytics | Funil visita, visualização, sacola, checkout e pedido; desempenho por produto. Tela Beta, com dados somente a partir do lançamento e atraso de atualização informado de até 15 minutos. Estava sem resultados no período exibido; não inferir conversão zero antes de validar a coleta. |

O preço base de um agrupador no cadastro pode ser menor que o preço "a partir de" visto pelo cliente porque as escolhas somam ao valor. Comparar o preço final da configuração, não só o preço base.

## Primeiro inventário do Cardápio Web

[externo: Gestão Certa → Pedidos → Cardápio e site público, 28/11/2026] O cadastro mostrava 23 itens, 15 ativos, 11 grupos de complementos e 74 opções. No site do cliente, apareceram quatro categorias públicas: Pizzas Campeãs, Grandes Promoções, Bom & Barato e Bebidas. A categoria "Ocultos - Não mostrar" fica fora da página pública. Entre os 15 itens ativos, havia 4 em Pizzas Campeãs, 3 em Grandes Promoções, 2 em Bom & Barato e 6 bebidas. O título "Pizza Grande (8 Fatias) - Até 2 Sabores" aparece em dois cadastros ativos de categorias diferentes, códigos internos 100016 e 100014. Conferir cada ID separadamente antes de somar vendas ou sugerir mudança.

### Itens ativos e vendas no Gestão Certa

[externo: Gestão Certa → Pedidos → Cardápio e Raio-X por Produto, 26/10 a 22/11/2026, linha CardápioWeb. Consulta em 28/11/2026] A coluna "Unidades" da linha do produto exclui cancelados e lanches da equipe. A lista lateral do Raio-X mostra contagens históricas e não é o número do período. "Margem" abaixo é a média da coluna "Margem de contribuição", antes do custo de entrega. Em combos, a unidade é o combo vendido; não somar como uma pizza física sem ler suas escolhas. Valores com CMV incompleto são provisórios.

| Categoria | Produto (código interno; ID Raio-X) | Unidades | Margem média exibida | Situação "completos" / unidades |
|---|---|---:|---:|---:|
| Pizzas Campeãs | Pizza P Frango c/ Requeijão & Calabresa (100017; 1697774) | 22 | R$ 17,63 | 22/22 |
| Pizzas Campeãs | Pizza G até 2 sabores (100016; 3600813) | 100 | R$ 29,12 | 92/100 |
| Pizzas Campeãs | Combo P meia Calabresa, meia Frango + refri 1l (100018; 2389597) | 9 | R$ 14,17 | 8/9 |
| Pizzas Campeãs | Combo G meia Frango, meia Calabresa + refri 1l (100019; 2778251) | 12 | R$ 19,57 | 12/12 |
| Grandes Promoções | Monte Seu Combo: Pizza + Refri 1l (100021; 1556753) | 79 | R$ 27,42 | 77/79 |
| Grandes Promoções | Duas Pizza Grande, Super Desconto (100022; 1556757) | 34 | R$ 43,41 | 33/34 |
| Grandes Promoções | Monte seu Combo 2: duas G + refri 2l (100020; 1556758) | 6 | R$ 37,30 | 6/6 |
| Bom & Barato | Pizza G até 2 sabores (100014; 1658829) | 92 | R$ 24,93 | 81/92 |
| Bom & Barato | Pizza P sabor único (100015; 1556768) | 36 | R$ 19,08 | 35/36 |
| Bebidas | Coca-Cola Original 350ml (100011; 1556769) | 2 | R$ 3,47 | 2/2 |
| Bebidas | Guaraná Antarctica 1l (100009; 1556773) | 1 | R$ 5,44 | 1/1 |
| Bebidas | Coca-Cola Original 1L (100010; 1570855) | 3 | R$ 5,79 | 3/3 |
| Bebidas | Coca-Cola sem Açúcar 1l (100007; 1733368) | 2 | R$ 5,00 | 2/2 |
| Bebidas | Kuat 2l (100008; 1556774) | 1 | R$ 7,00 | 1/1 |
| Bebidas | Coca Cola Original 2l (100013; 1556771) | 3 | R$ 3,08 | 3/3 |

Os oito itens retornados pelo filtro Oculto no Gestão Certa eram os códigos internos 100001 a 100006, 100023 (Dupla dos Sonhos) e 100012 (Guaraná lata). Na consulta posterior ao portal, Dupla dos Sonhos aparecia como EM FALTA, coerente com Esgotado na página pública. A equivalência desse estado com o filtro Oculto do Gestão Certa permanece pendente de explicação.

O item Dupla dos Sonhos (100023; Raio-X 1556756), fora dos 15 ativos atuais, teve 2 unidades na linha CardápioWeb de 26/10 a 22/11/2026. A margem média exibida foi R$ 36,09 por combo, com 2 completos. Cada combo continha uma G e uma P. Ele precisa entrar na análise histórica, mesmo fora da lista ativa atual.

A coluna final reproduz a Situação do Raio-X. O título anterior "CMV completo" era uma interpretação excessiva da completude financeira. As margens foram transcritas da tela, sem recalcular médias. A conciliação de todas as taxas e a inclusão da entrega ainda precisam ser verificadas antes de usá-las como sobra final.

### Grupos de escolhas

[externo: Gestão Certa → Pedidos → Cardápio → Complementos e Opções, 28/11/2026] Havia 11 grupos: 9 ativos e 2 ocultos. Nas 74 opções globais, 61 estavam ativas e 13 ocultas; nenhuma apareceu no filtro "Sem vínculo CMV". Uma opção global pode ser reutilizada em vários grupos.

| Grupo | Estado | Ligado a |
|---|---|---:|
| Escolha 2 Sabores! | Ativo | 4 produtos |
| Escolha 2 Sabores! - Pizza G | Ativo | 3 produtos |
| Escolha um Sabor - Pizza Pequena | Ativo | 1 produto |
| Turbine sua Pizza! Até 2 Opções | Ativo | 1 produto |
| Escolha 4 Sabores! - 2x Pizza G | Ativo | 2 produtos |
| 1 Pizza P | Ativo | 3 produtos |
| Escolha uma Borda! | Oculto | 7 produtos |
| Refrigerante - Combo G | Ativo | 3 produtos |
| Refrigerante Supremo | Ativo | 1 produto |
| Deseja Adicionar Mais Molho? | Ativo | 9 produtos |
| Escolha até 2 Bordas! | Oculto | 2 produtos |

### Presença de imagens no portal

[externo: portal Cardápio Web, consulta em 28/11/2026] O editor mostrou imagem e o botão REMOVER IMAGEM nos quatro produtos de Pizzas Campeãs e nos quatro de Grandes Promoções, incluindo Dupla dos Sonhos. São oito cadastros com presença de imagem confirmada. A avaliação visual posterior está descrita abaixo.

[externo: portal Cardápio Web, consultas em 28/11 e 01/12/2026] As duas pizzas de Bom & Barato e as sete bebidas, incluindo uma oculta, apresentaram miniaturas. Na categoria oculta, três cadastros apresentaram imagem padrão; os outros três mostraram miniaturas de produtos. Isso verifica presença visual, não qualidade nem correspondência da foto.

[externo: portal Cardápio Web, avaliação visual das miniaturas em 01/12/2026] As fotos dos combos usam fundos vermelhos semelhantes e mostram as pizzas e, quando presente, o refrigerante. As duas pizzas configuráveis de Bom & Barato usam uma imagem ilustrativa para várias escolhas possíveis: a imagem não identifica o sabor escolhido. As bebidas aparecem por embalagem. Avaliação limitada à visualização no portal; não mede atratividade, fidelidade ao produto entregue ou resultado de vendas.

Os combos conferidos incluem: uma G e bebida; duas G; duas G e bebida; uma G e uma P doce (Dupla dos Sonhos); e os combos fixos P ou G meio frango e meio calabresa com bebida. No cadastro da Dupla, a descrição menciona três sabores doces e o grupo lista cinco (disponibilidades conferidas no parágrafo abaixo).

Em 01/12, a lista de complementos do portal mostrou dois grupos sem produto ligado: Refrigerante - Combo P e Escolha o Sabor. Essa lista do portal inclui grupos não usados, portanto não é diretamente comparável à contagem anterior de 11 grupos no Gestão Certa. A leitura das opções mostrou estados que podem mudar, incluindo itens em falta.

[externo: portal Cardápio Web → Catálogo → Opções, 01/12/2026] Das cinco opções P doces listadas no grupo da Dupla, Brigadeiro e Doce de Leite com Paçoca apareciam ativas; Dois Amores, Ninho com Chocolate Avelã e Ouro Branco apareciam em falta. A descrição menciona três sabores disponíveis: havia diferença em relação aos dois ativos no momento da consulta. A Dupla estava em falta na consulta anterior; não se concluiu como o cliente veria essas escolhas quando o combo estiver disponível. Os estados de estoque podem mudar.

Na tentativa de 01/12, o acesso à aba privada de pedidos foi recusado pela revisão automática devido ao risco de exposição de dados de clientes; posteriormente o catálogo foi acessado com autorização de Leonardo e as leituras de opções, preços e disponibilidades foram concluídas abaixo. Nenhuma alteração no cardápio foi feita neste inventário.

### Escolhas, preços e disponibilidade no Cardápio Web (01/12/2026)

[externo: portal Cardápio Web (Produtos, Complementos, Opções) e página pública `pizzariamonavi.com.br`, leitura em 01/12/2026]

- **Disponibilidade dos 23 cadastros no momento da consulta:** 16 itens nas quatro categorias públicas (10 ativos e 6 em falta: `Pizza (P) Frango c/ Requeijão & Calabresa`, `Combo Pizza (P)`, `Combo Pizza (G)`, `Dupla dos Sonhos`, `Coca-Cola Original 1L` e `Coca Cola Original 2l`) + 6 itens na categoria `Ocultos - Não mostrar` + 1 item oculto em Bebidas (`Guaraná Antarctica Lata 350ml`), totalizando 23 cadastros.
- **Composição física e preços "a partir de" nos combos configuráveis:**
  - `Monte Seu Combo: Pizza + Refri de 1l` (base R$ 3,00; cliente vê a partir de R$ 53,00 de R$ 58,00, -9%): 1 pizza G (`Escolha 2 Sabores!`, obrigatória, 2 metades de R$ 19,00 a R$ 26,00) + `Refrigerante - Combo G` (obrigatória, 1 opção de R$ 12,00 a R$ 16,00; lista `Coca-Cola Original 2l` em um combo anunciado como 1l) + molho extra opcional (+ R$ 2,00/un, até 5).
  - `Duas Pizza Grande (8 Fatias). Super Desconto!` (base R$ 5,00; a partir de R$ 81,00 de R$ 91,00, -11%): 2 pizzas G (`Escolha 4 Sabores!`, obrigatória, 4 metades de R$ 19,00 a R$ 26,00) + molho extra opcional.
  - `Monte seu Combo 2: Duas Pizzas (8 fatias) + Refri 2l` (base R$ 5,00; a partir de R$ 95,00 de R$ 105,00, -10%): 2 pizzas G (`Escolha 4 Sabores!`, obrigatória, 4 metades de R$ 19,00 a R$ 26,00) + `Refrigerante Supremo` (obrigatória, Kuat 2l ou Coca-Cola 2l a + R$ 14,00; texto cita apenas Kuat 2L) + molho extra opcional.
- **Pizzas avulsas configuráveis:**
  - `Pizza Grande (8 Fatias) - Até 2 Sabores` (`3600813` e `1658829`, base R$ 3,00; a partir de R$ 47,00): 2 metades obrigatórias em `Escolha 2 Sabores! - Pizza (G)` de + R$ 22,00 (ex.: Calabresa, Portuguesa, Mista, Milho Verde, Brigadeiro, Doce de Leite c/ Paçoca) até + R$ 36,00 (Carne de Sol c/ Cream Cheese). O item aparece duplicado nos Destaques da página pública.
  - `Pizza Pequena (4 Fatias) - Sabor Único` (`1556768`, base R$ 3,00; a partir de R$ 29,00): 1 escolha obrigatória (`min 1, máx 1`) em `Escolha um Sabor - Pizza Pequena` (+ R$ 26,00 a + R$ 41,00), embora a descrição diga "único sabor ou meio a meio".
- **Opções e imagens conferidas:** nos grupos de sabores P e G, todas as opções de frango listadas no portal (Frango, Frango Acebolado, Frango c/ Requeijão Clássico/Premium, Frango c/ Milho Verde, Frango c/ Cheddar, Frango c/ Cream Cheese, Frango c/ Bacon e Cream Cheese), além de Lombo c/ Requeijão, Atum, Dois Amores, Ninho com Chocolate Avelã e Ouro Branco apareciam `EM FALTA` no momento da consulta. Os dois grupos de bordas (`Escolha uma Borda!` e `Escolha até 2 Bordas!`) tinham opções `OCULTO` ou `EM FALTA`. Na categoria Bebidas, `Coca-Cola sem Açúcar 1l` (`1733368`) usa miniatura de garrafa 2L (`refrigerante-coca-cola-sem-acucar-2l.jpg`). Nas descrições, há pequenos erros de texto para revisão posterior ("Acompanharda", "Requejão", "Uma pizzas grandes", aspa sobrando em dois combos, "O que achou dessa? 😊" no molho extra).

## Inventário inicial do iFood

[externo: Portal do Parceiro iFood → Cardápio, 01/12/2026] A aba Produtos mostra 83 cadastros no filtro Todos, incluindo itens principais e complementos; não são 83 produtos principais. A aba Cardápio mostra Pizzas Campeãs Monavi (5 itens), Combo Coca-Cola (1), Combos & Promoções (3), Monte Sua Pizza (2) e Bebidas (vazia, 0 itens), conforme detalhado na subseção abaixo.

A aba Complementos mostrou oito grupos: Borda Recheada (pausado); Combo: Escolha sua Bebida; Escolha a sua Coca-Cola Geladinha; Escolha o Sabor (Pizza P) Sabor Único; Escolha o sabor doce; Escolha os Sabores; Refrigerante (Combo Saboroso); e Turbine sua Pizza. Estados refletem o momento da consulta.

Exemplo a conferir: o item de duas pizzas grandes mais Coca-Cola 2l menciona Coca-Cola no nome, mas a descrição cita Guaraná Kuat ou Coca-Cola. Falta conferir as opções efetivas do grupo antes de decidir se há divergência para o cliente. Números financeiros devem vir do Gestão Certa. Não houve mudança no cardápio durante o inventário.

[externo: iFood → Cardápio → Complementos, 01/12/2026] O grupo Escolha o sabor doce apresenta Brigadeiro, Doce de Leite com Paçoca e Ouro Branco; os três tinham botão Ativar produto na consulta. Os dois combos listados com esse grupo estavam pausados. Situação sujeita a mudança.

[usuario, 01/12/2026] Itens pausados durante a consulta são despausados mais tarde e rodam todo dia; considerar o cardápio completo na análise.

### Catálogo, preços, imagens e códigos PDV no iFood (01/12/2026)

[externo: Portal do Parceiro iFood → Cardápio e aba PDV, leitura em 01/12/2026]

- **Estrutura confirmada:** 5 categorias e **11 itens principais** (todos com foto cadastrada em alta resolução, `833×625` a `1300×975`). A categoria `Bebidas` estava **vazia (0 itens)** no cardápio principal.
- **Pizzas Campeãs Monavi (5 itens):**
  - `1x Pizza Pequena (4 fatias): Frango c/ Requeijão & Calabresa` — R$ 36,90 — PDV `1697774`
  - `1x Pizza Grande (8 fatias): 1/2 Calabresa + 1/2 Frango c/ Requeijão` — R$ 56,90 (de R$ 85,60) — PDV `3600813`
  - `1x Pizza Grande (8 Fatias) + Refrigerante 1l` — R$ 66,90 — PDV `1556753`
  - `1x Pizza Grande (8 Fatias): 1/2 Frango c/ Requeijão & 1/2 Calabresa + Guaraná 1l` — R$ 66,90 (de R$ 100,50) — PDV `1556751`
  - `2x Pizza Grande (8 Fatias) de sua Escolha` — R$ 109,90 (de R$ 171,20) — PDV `1556757`
- **Combo Coca - Cola (1 item):**
  - `1x Pizza Grande (8 Fatias) + Coca - Cola 1l` — R$ 68,90 — PDV `1556751` (mesmo código PDV do combo de Guaraná 1l acima; conferir impacto na conciliação do Gestão Certa)
- **Combos & Promoções (3 itens):**
  - `1x Pizza Grande (8 Fatias) + 1x Doce Pequena (4 Fatias)` — R$ 82,90 (de R$ 124,50) — PDV `1556756`
  - `1x Pizza Grande (8 Fatias) + 1x Doce Pequena (4 Fatias) + Refrigrante 2l` — R$ 99,90 (grafia "Refrigrante"; descrição não cita o refrigerante; 1 item sem código PDV na listagem)
  - `2x Pizza Grande (8 fatias) sua Escolha + Coca - cola 2l` — R$ 119,90 (de R$ 195,00) — PDV `1556758` (descrição menciona Guaraná Kuat 2l ou Coca-Cola)
- **Monte Sua Pizza (2 itens):**
  - `Pizza Grande (8 Fatias) - 2 Sabores` — R$ 56,90 (de R$ 85,60) — PDV `1658829`
  - `Pizza Pequena (4 Fatias) - Sabor Único` — R$ 0,00 base (preço vem da escolha) — PDV `1556768` (descrição diz "único sabor ou meio a meio")

## Inventário inicial da 99Food

[externo: 99Food → Cardápios → Cardápio da loja, 01/12/2026] O cardápio online e a aba Itens exibiram 56 entradas em seis categorias: Pizzas Campeãs Monavi (5), Grandes Promoções (5), Escolha 2 Sabores - Pizza G (34), Descontos Arretados (6), Bebidas (4) e Refrigerante - Combo G (2). A contagem inclui metades e bebidas utilizadas como escolhas, não representa 56 pizzas vendáveis independentes. A aba de itens adicionais mostra seis grupos.

Os grupos exigem escolhas de bebida (1), sabores da G (2), sabor doce (1), sabores da G no combo doce (2) ou sabores de duas G (4). Um sexto grupo, Selecione um de Cada, estava sem vínculo com itens. Os valores das escolhas variam por grupo; não interpretar a diferença entre canais como erro de custo ou margem.

Na lista Itens, Monte seu Combo Pizza G + Refri 1l usa código PDV 1556753; duas G usa 1556757; duas G + refrigerante usa 1556758; a pizza G configurável usa 1658829. Xodó da Casa e Dupla Arretada, além de versões por horário, apareciam sem código PDV. Identidade por nome deve ser conferida antes de associar vendas. A disponibilidade muda: na consulta, pizzas com frango e combos com pizza doce apareciam indisponíveis, enquanto as duas G estavam disponíveis. Dados de vendas e custos devem ser lidos do Gestão Certa.

### Catálogo completo, preços e códigos PDV na 99Food (01/12/2026)

[externo: 99Food Admin → Cardápio da loja (abas Cardápio online e Itens, 56 entradas), leitura em 01/12/2026]

- **Pizzas Campeãs Monavi (5 itens, todos com imagem `itemImage`):**
  - `Pizza Pequena (4 fatias): Frango c/ Requeijão & Calabresa` — R$ 39,90 — PDV `1697774`
  - `Monte sua Pizza (8 Fatias) - 2 Sabores` — R$ 85,60 (Em oferta) — PDV `1658829`
  - `Xodó da Casa: 1/2 Calabresa + 1/2 Mista` — R$ 85,60 (Em oferta) — **sem código PDV**
  - `Dupla Arretada: 1/2 Calabresa + 1/2 Muçarela` — R$ 96,70 (Em oferta) — **sem código PDV**
  - `Pizza (G): 1/2 Frango c/ Requeijão & 1/2 Calabresa + Guaraná de 1l` — R$ 100,50 (Em oferta) — PDV `2778251`
- **Grandes Promoções (5 itens, todos com imagem `itemImage` e `Em oferta`):**
  - `Monte seu Combo: Pizza G + Refri 1l` — R$ 103,90 — PDV `1556753`
  - `Pizza Grande (8 Fatias) + 1x Doce Pequena (4 Fatias)` — R$ 96,00 — PDV `1556756`
  - `Pizza Grande (8 Fatias) + 1x Doce Pequena (4 Fatias) + Refrigrante` — R$ 118,00 — **sem código PDV** (grafia "Refrigrante")
  - `2x Pizza Grande (8 Fatias) de sua Escolha` — R$ 148,90 — PDV `1556757`
  - `2x Pizza Grande (8 fatias) sua Escolha + Refrigerante` — R$ 165,90 — PDV `1556758`
- **Descontos Arretados (6 itens):** versões por horário (18h, 19h, 20h, 21h, 22h e 23h) de `Dupla Arretada: 1/2 Calabresa + 1/2 Muçarela` a R$ 58,00 cada — **todos sem código PDV**.
- **Bebidas (4 itens, todos com código PDV):** `Guaraná Antarctica 1l` (R$ 16,00; `1556773`), `Coca-Cola 1l` (R$ 18,00; `1570855`), `Kuat 2L` (R$ 22,00; `1556774`) e `Coca-Cola 2L` (R$ 22,00; `1556771`).
- **Relatórios e operação na 99Food:** a aba `Relatórios` (`manager/report`) permite exportar `Dados da loja`, `Dados do pedido` e `Dados do item` com métricas de funil (Alcance, Visitantes, Carrinho, Pedidos e Conversão). Na `Visão geral` (01/12/2026), a loja tinha nota **4.7** (02/09 a 30/11), 155 clientes, 0,00% de cancelamentos pela loja, 0,00% de itens incorretos/faltando e tempo médio de preparo de 8,12 min. Os números financeiros oficiais seguem no Gestão Certa.

## Primeira comparação entre canais

[externo: Gestão Certa → Pedidos → Raio-X por Produto, 01/11 a 30/11/2026, consulta em 01/12] O agrupador #1658829, pizza grande até dois sabores, mostrou CardápioWeb 90 unidades e margem média R$ 24,90 (76 completos); 99Food 97 e R$ 29,92 (96 completos); iFood 83 e R$ 27,43 (80 completos). O agrupador #1556753, pizza grande com refrigerante, mostrou CardápioWeb 90 e R$ 28,23 (86 completos); 99Food 173 e R$ 28,91 (171 completos); iFood 46 e R$ 29,53 (46 completos). São margens exibidas pelo sistema, não lucro final. São agrupadores cujas escolhas e custos podem diferir, e a comparação não prova causa ou desempenho de uma mudança.

O Raio-X informa que receita líquida e contribuição usam planilhas dos aplicativos em pedidos fechados; nos canais próprios, embora o texto da tela mencione módulo separado, foi confirmado diretamente no código do Gestão Certa (`cw_service.py`, linha 2961) em 01/12/2026 que o Raio-X soma `taxa_centavos` de todos os lançamentos com `conferido = 1` em `caixa_pedido_conferencia` e rateia proporcionalmente nos produtos do pedido (além de entrar no detalhe do pedido e na DRE/Financeiro geral). O painel financeiro de 29/11 mostrava 66 de 74 pedidos de aplicativos conciliados e 16 de 35 pagamentos diretos pendentes: totais e margens dependentes de pedidos ou lançamentos ainda não conferidos exigem atenção. Antes de comparar com exatidão, confirmar o tratamento de taxas, subsídios e entrega; receita líquida média acima do preço final no iFood não é, por si só, prova de erro.

[usuario: Leonardo, 01/12/2026] Na análise, conferir no Gestão Certa se cada pedido está conciliado ou não. Identificar pedidos ainda pendentes e usar o cálculo do próprio Gestão Certa para os valores financeiros; não presumir que diferença entre médias seja erro.

[externo: Gestão Certa, mesmo período] Combo duas G #1556757: CardápioWeb 34 unidades e contribuição média exibida R$ 43,66 (33 completos); 99Food 10 e R$ 51,71 (10 completos); iFood 5 e R$ 59,31 (5 completos). Na linha 99Food, receita líquida média R$ 93,70 menos CMV médio R$ 40,56 resulta R$ 53,14, diferente da contribuição exibida de R$ 51,71. [usuario: Leonardo, 01/12/2026] O Gestão Certa faz o cálculo completo do pedido e sua margem exibida é a referência. Não substituir essa margem por subtração das médias nem considerar a diferença, sozinha, erro do sistema. A composição exata da diferença não foi verificada.

[externo: 99Food → cadastro Xodó da Casa, 01/12] O campo Código PDV e a descrição apareceram vazios. Há imagem cadastrada. O Gestão Certa tem cadastro com nome semelhante, mas sem código no portal a equivalência não está comprovada.

### Matriz de equivalência entre canais e lacunas de conciliação (Subetapa 2.5 — 01/12/2026)

| Código PDV / Raio-X | Produto / Agrupador | Cardápio Web | iFood | 99Food | Ponto de atenção na conciliação |
|---|---|---|---|---|---|
| `1697774` | Pizza P Frango c/ Requeijão & Calabresa | R$ 29,00 (de R$ 30) | R$ 36,90 | R$ 39,90 | Equivalente nos 3 canais |
| `1658829` | Pizza G (8 Fatias) - Até 2 Sabores | A partir R$ 47,00 | R$ 56,90 (de R$ 85,60) | R$ 85,60 (oferta) | Principal agrupador G nos 3 canais |
| `3600813` | Pizza G (Pizzas Campeãs CW / Fixa iFood) | A partir R$ 47,00 (2 sabores) | R$ 56,90 (fixa 1/2 Cal + 1/2 Frango) | — | **Mesmo PDV para item configurável no CW e fixo no iFood** |
| `1556768` | Pizza P Sabor Único | A partir R$ 29,00 | Base R$ 0 + escolha | — | Não listado como item principal na 99Food |
| `1556753` | Monte Seu Combo: Pizza G + Refri 1l | A partir R$ 53,00 | R$ 66,90 | R$ 103,90 (oferta) | Principal combo nos 3 canais |
| `2389597` | Combo Pizza P fixo + Refri 1l | A partir R$ 41,00 | — | — | Exclusivo do Cardápio Web |
| `2778251` | Combo Pizza G fixo + Refri/Guaraná 1l | A partir R$ 53,00 | Usa PDV `1556751` | R$ 100,50 (oferta) | **No iFood usa outro PDV (`1556751`)** |
| `1556751` | Colisão no iFood (2 combos distintos) | — | Combo G Guaraná 1l (R$ 66,90) **e** Combo G Coca 1l (R$ 68,90) | — | **Dois itens diferentes com o mesmo PDV no iFood** |
| `1556756` | Dupla dos Sonhos (Salgada G + Doce P) | A partir R$ 70,00 | R$ 82,90 (de R$ 124,50) | R$ 96,00 (oferta) | Equivalente nos 3 canais |
| `1556757` | Duas Pizza Grande (8 Fatias) | A partir R$ 81,00 | R$ 109,90 (de R$ 171,20) | R$ 148,90 (oferta) | Equivalente nos 3 canais |
| `1556758` | Monte seu Combo 2 (2x G + Refri 2l) | A partir R$ 95,00 | R$ 119,90 (de R$ 195,00) | R$ 165,90 (oferta) | Equivalente nos 3 canais |
| `1556769`..`1570855` | Bebidas avulsas (6 CW / 0 iFood / 4 99Food) | R$ 8 a R$ 16 | Categoria vazia | R$ 16 a R$ 22 | Códigos PDV batem entre CW e 99Food |
| Sem PDV | 1 item iFood + 9 itens 99Food | — | Pizza G + Doce P + Refrigrante 2l (R$ 99,90) | Xodó da Casa, Dupla Arretada, Pizza G + Doce P + Refrigrante, Descontos Arretados (18h–23h) | **Sem código PDV; conciliação automática comprometida** |

**Lacunas de dados consolidadas ao fim da Etapa 2:**
1. **Códigos PDV ausentes ou colidindo:** 10 itens sem PDV (9 na 99Food, 1 no iFood), 2 itens do iFood dividindo o código `1556751` e o código `3600813` representando produto configurável no CW e fixo no iFood.
2. **Conciliação financeira pendente:** no Gestão Certa, pedidos de aplicativos aguardando planilha do canal e pagamentos diretos (cartão/Pix) sem conferência tornam a margem provisória até o fechamento.
3. **Funil de visualização e clique:** Cardápio Web Site Analytics ainda sem histórico consolidado (Beta); relatórios de funil da 99Food (`manager/report`) e do iFood ainda não estão em rotina semanal de exportação.
4. **Custo de entrega separado da margem do produto:** o Raio-X por Produto mostra margem de contribuição antes do entregador; o desconto do entregador aparece apenas no detalhe do pedido.

## O que nao foi medido

[externo: Cardápio Web → Catálogo → Complementos e Opções, 01/12/2026] Os grupos de pizza G pedem duas metades e o grupo de duas pizzas G pede quatro metades; os dois permitem repetição. O grupo da pizza P pede uma escolha. O grupo de molho permite zero a cinco pacotes; o grupo Turbine permite zero a duas escolhas. Guaraná Antarctica 1l estava ativo e Coca-Cola 1l em falta nos grupos de refrigerante; disponibilidade pode mudar. A listagem mostra dois cadastros chamados Pizza Doce de Ouro Branco vinculados a grupos diferentes; não se concluiu que sejam erro nem se devem ser unidos.

[externo: Gestão Certa → Pedidos → Raio-X por Produto, 01/11 a 30/11/2026] Dupla dos Sonhos #1556756: três unidades e três com CMV fechado; duas CardápioWeb, margem de contribuição média R$ 36,09, e uma 99Food, R$ 38,04. Os três combos representam três pizzas G e três pizzas P pela composição cadastrada; a tela mostra as escolhas das três P. A amostra é pequena e “completo” não prova conciliação individual; confirmar a situação dos pedidos antes de conclusões financeiras.

[externo: Gestão Certa → Financeiro → Fechamento de Caixa e Pedidos, 29/11/2026, consulta em 01/12] O pedido iFood #7987 aparece como não conciliado e em fechamento; a margem aguarda a planilha do canal. No pedido iFood #2788, o resumo da lista apresenta margem de contribuição de R$ 28,06; o detalhe apresenta R$ 25,06 como sobra após R$ 3,00 pagos ao entregador. São campos distintos: verificar o campo e os custos incluídos antes de usá-los, sem descontar novamente valores já considerados. O estado dos pedidos pode mudar após a conciliação.

[externo: Cardápio Web → Catálogo, 01/12/2026] O combo P fixo de calabresa e frango com requeijão com refrigerante e o combo G fixo dos mesmos sabores com refrigerante tinham imagem cadastrada e apareciam em falta. A descrição do combo G não menciona o refrigerante, embora o nome o mencione; não foi verificada a percepção do cliente nem feita alteração no catálogo. O combo P descreve o refrigerante; seu texto contém a grafia “Acompanharda”.

- Cobertura completa de vendas por item, fichas técnicas, custos, descontos, taxas, embalagens e rentabilidade conciliadas nos três canais (os catálogos foram inventariados na Etapa 2; o fechamento financeiro depende da conciliação no Gestão Certa).
- Cobertura completa dos relatórios e campos dos três canais e conciliação das taxas pendentes.
- Como os clientes escolhem as pizzas em cada aplicativo.
