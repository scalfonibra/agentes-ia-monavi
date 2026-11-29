SE montando, rodando ou interpretando o estudo da regiao (concorrentes e precos perto do restaurante do aluno):
  consultar este documento
SENAO:
  nenhuma acao necessaria

> Escopo: coleta no app do iFood como cliente, valor da regiao, comparacao com a loja, limites e ficha de segmento | NAO cobre a leitura do portal do parceiro nem a criacao de combo ou preco.

# Processo - Estudo da Regiao

**Objetivo:** montar uma referencia datada (2026) de preco por item dos concorrentes da regiao, para comparar com o restaurante do aluno.

**Ordem:** o estudo da regiao roda antes da coleta no portal.

## Quem decide

```
SE for abrir o iFood para coletar:
  mostrar ao aluno o endereco, o segmento e o que sera coletado
  esperar o sim antes de coletar
  SENAO (sem o sim): nao coletar
SE o resultado sugerir mudar preco, combo ou cardapio:
  o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood
```

## Passos

1. **Pedir o sim do aluno** (bloco acima).
2. **Abrir o iFood como cliente**, com o endereco do restaurante (ou da regiao), e escolher o segmento na lista de 12.
3. **Escolher as 10 lojas do segmento com mais avaliacoes.** A quantidade de avaliacoes e o sinal de quem vende mais e menos (autor da rotina).
4. **Registrar de cada loja:** nome, nota e quantidade de avaliacoes.
5. **Registrar os 8 itens do topo da primeira categoria** (os mais vendidos), com o preco de cada um. SE o app mostrar a etiqueta "mais pedidos dos ultimos 14 dias", anotar (dica, opiniao de Joao Pedro Goncalves).
6. **Datar a coleta.** Amostra: 10 lojas por 8 itens, 80 precos.
7. **Calcular o valor da regiao:** mediana dos precos dos itens em cada loja; depois, mediana desses valores entre as lojas. E preco de referencia por item. Nao e ticket do pedido.
8. **Comparar com o restaurante do aluno:** preco contra preco, item a item e contra o valor da regiao, em percentual de diferenca. Nao comparar o valor da regiao com o ticket medio da loja.
9. **Gravar** no arquivo de referencia regional, com data.

## Ficha de registro

| Campo | Conteudo |
|---|---|
| Data da coleta | referencia de 2026 |
| Segmento | um dos 12 |
| Endereco | do restaurante ou da regiao |
| Loja | uma das 10 |
| Nota | nota da loja no app |
| Quantidade de avaliacoes | numero no app |
| Itens do topo | 8 da primeira categoria |
| Preco | de cada item |
| Valor da loja | mediana dos precos dos itens coletados |
| Valor da regiao | mediana entre as lojas |
| Comparacao | diferenca percentual da loja do aluno |

## O que o estudo pode afirmar

- So o que o cliente ve no app: vitrine, avaliacoes, nota, cardapio e preco.
- Avaliacoes e posicao no topo sao sinais (proxy). Nao afirmar venda real de concorrente.
- Valor em reais so vale se for de 2026 e da regiao do restaurante, como valor datado. Nao vira meta nem se aplica a outra regiao. Percentual vale mais.
- O estudo nao mostra funil. A comparacao de funil e do painel do parceiro.
- O ticket da loja vem do portal (Desempenho > Vendas), nunca da memoria do aluno.
- O portal nao mostrou faixa de gasto dos consumidores da regiao na aba Concorrencia (so comparacao do funil). Nao usar nem estimar essa faixa.

## Como o autor da rotina faz a mao

Ele olha os maiores, tira a metrica de quem vende mais e menos pelos comentarios e conversa com os donos da regiao. A skill automatiza so parte: a conversa com donos fica de fora, e a skill pode apenas lembrar que ela existe.

## Opinioes de especialista

- Opiniao de Joao Pedro Goncalves: olhar os concorrentes com maior volume de avaliacoes nos ultimos 90 dias (nos exemplos, lojas com 680, 800 e 1.300). A amostra desta rotina e a do autor da rotina (10 lojas com mais avaliacoes). A frase dele nao fixa numero de corte. (No funil, o portal usa outro criterio: mesma regiao, mesmo segmento e media de pedidos parecida.)
- Opiniao de Fernando Mello: copiar o concorrente que esta fazendo errado e o erro mais classico do dono de delivery.
- Opiniao de Leandro Salgadeiro: vender mais no iFood nao exige sempre baixar preco.

## Quando este estudo e a unica referencia

- Segmento sem dado nacional.
- Crescimento ou queda do mercado do nicho: a extracao registra que nao ha fonte nacional e aponta o estudo da regiao. Limite: o estudo coleta preco e itens, nao crescimento.
- Pista regional (Fipe/iFood, proxy, nao e regra): preferencia de sobremesa "Goias sorvete, Santa Catarina chocolate, Minas doce de leite"; em Minas 2025, cozinhas que mais cresceram: gaucha +43,2%, baiana +31,1%, indiana +29,5%.

## Segmentos

**Lista fechada da rotina (12, Roteiro da Pesquisa, secao 2):** pizzaria, hamburgueria, poke, culinaria japonesa, acai, confeitaria, frango frito, salgado, feijoada, comida mineira, comida brasileira e sobremesas.

**Perguntas padrao da ficha do segmento:** 1) tamanho e crescimento; 2) ticket medio; 3) o que mais vende; 4) sazonalidade; 5) erros comuns; 6) especialistas. Campo sem dado fica omitido; lacuna conhecida vira "sem dado proprio".

**Segmentos do benchmark:** com numero proprio: geral, pizza, hamburguer/lanches, japonesa, acai, doces/confeitaria, marmita/brasileira, sorvete, padaria. Sem numero proprio: poke, frango frito, salgado, feijoada, comida mineira.

**Exemplo de ficha de segmento (acai; numeros nacionais, de outro app ou antigos; nao sao da regiao do aluno):**

- Tamanho e crescimento: 3o item mais pedido do iFood em 2025 (retrospectiva).
- Ticket: sem numero proprio do iFood. Proxy: gelados em geral, R$ 28,66 por pedido no verao com 2,6 itens (aiqfome, interior, 22-12-2025; valor datado; nao e so acai nem do iFood).
- O que mais vende: sem lista propria. Referencia de combo: 500 ml com 3 acompanhamentos por R$ 22,90 (valor datado, Material Oficial, pagina de 30-06-2026).
- Sazonalidade: -28% do 1o para o 2o trimestre em outro app; -36% de janeiro a maio de 2026 (conta do pesquisador, aiqfome); picos de 12h as 15h e de 17h as 20h (Material Oficial).
- Erros comuns: ver Processo - Ajustes por Segmento.
- Especialistas: iFood Parceiros; Anderson Cruz.

## Resultado esperado

80 precos datados, 10 lojas com nota e quantidade de avaliacoes, valor da regiao e comparacao percentual.

## Nao provado

- Se o iFood deixa ver a lista de lojas por endereco sem login (ponto aberto no documento 4 - Caminho).
- A frase do autor da rotina "Cada canal e individual" tem sentido incerto (cada restaurante e um caso, canal de venda ou canal de video). Nao usar como criterio.

## Conflitos entre fontes

- Mapa de segmentos: o Roteiro separa feijoada e comida brasileira; a Base de Fontes agrupa em 8 grupos e poe feijoada e marmita em "comida brasileira".
- Lacunas por segmento: poke, feijoada e mineira "sem dado proprio"; frango frito e salgado "sem dado nacional" (podem ter dado regional).
