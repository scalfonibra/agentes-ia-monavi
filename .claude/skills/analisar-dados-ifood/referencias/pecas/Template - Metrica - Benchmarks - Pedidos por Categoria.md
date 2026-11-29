SE a rotina ou o estudo da regiao precisa de pedidos ou crescimento de uma categoria:
  consultar este documento
SENAO:
  nenhuma acao necessaria

> Escopo: pedidos e crescimento por categoria no iFood e no Brasil e o mapa do que existe e falta por segmento | NAO cobre ticket por categoria (ver Processo - Ajustes por Segmento) nem horarios.

# Benchmarks - Pedidos e Crescimento por Categoria

## Regra de decisao

```
SE um numero daqui levar a sugerir categoria, produto ou promocao:
  mostrar a sugestao ao aluno
  o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood
SENAO (so leitura):
  seguir
```

## Como ler

- Percentual vale mais que contagem; a contagem e ordem de grandeza.
- Referencia: 2025 contra 2024, salvo indicacao. Pizza, lanches e japonesa (categoria) nao tem percentual publicado.
- Nenhum numero e da regiao do aluno.
- BM = Benchmarks.md; CS = Complemento - Segmentos e Telas do Portal.md.

## Pedidos por categoria

| Metrica | Valor | Periodo | Confianca e fonte | Quando NAO se aplica | ids |
|---|---|---|---|---|---|
| Pedidos no iFood | Lanches 253 mi; Brasileira 118 mi; Pizza 92 mi; Marmitas 52 mi; Japonesa mais de 50 mi | 2025 | oficial via imprensa, BM C01 e secao 4; ver Conflito 1 | sem total geral; feijoada e mineira dentro de "Brasileira" | T-79 |
| Hamburguer | 206,6 mi de pedidos em 2025; 72 mi no 1T/2025 (+12% sobre 1T/2024) | 2025 | oficial via imprensa, BM C10 | | T-85 |
| Acai | 3o produto mais pedido, depois de hamburguer e pizza de calabresa | 2025 | oficial, BM C16 | sem contagem nem crescimento nacional no BM e no CP; o CS traz 84.851 pedidos no Para (2025) | T-91 |

## Crescimento por categoria

| Metrica | Valor | Periodo | Confianca e fonte | Quando NAO se aplica | ids |
|---|---|---|---|---|---|
| Nacional | sorvete +25%; marmita +24%; asiatica +23%; doces e bolos +22% (padaria +22%) | 2025 contra 2024 | oficial via imprensa, BM C05 a C08 | a fonte diz "asiatica", nao "japonesa" | T-83 |
| Regional | sorvete Nordeste +41%; marmita e cafeteria Norte +33%; acai Centro-Oeste +32%; padaria Sul +29%; marmita e doces Sudeste +21% | 2025 contra 2024 | oficial via imprensa, BM C09 | so vale para a regiao citada | T-84 |

## Tamanho e concorrencia

| Metrica | Valor | Periodo | Confianca e fonte | Quando NAO se aplica | ids |
|---|---|---|---|---|---|
| Pizzarias | 40.332 em operacao (+10,29%); 1.990 aberturas de jan a mai/2026 (+6,1%) | 2025-2026 | especialista, Apubra, BM C12 | leitura de saturacao e da extracao, nao da fonte | T-87 |
| Setor japones | cerca de 13 mil restaurantes asiaticos; 29 mi de pedidos de jan a ago/2025 (outro trecho diz 33 mi) | 2025, data nao reconciliada | estimativa, O Hoje, BM C14; ver Conflito 2 | nao generalizar | T-89 |

## O que existe e falta por segmento

| Segmento | BM e CP | CS acrescenta (ano) | Falta |
|---|---|---|---|
| Acai | 3o item em 2025; +32% Centro-Oeste; 21% da tarde | 84.851 no Para (2025) | ticket do iFood (+37% no Para foi descartado) |
| Pizza | 92 mi; 61% de sexta a domingo; pizzarias | nada | crescimento e ticket do iFood |
| Japonesa | mais de 50 mi; asiatica +23%; setor | nada | crescimento da categoria e ticket |
| Hamburguer | 206,6 mi e +12%; Lanches 253 mi | nada | ticket por pedido do iFood |
| Doces e confeitaria | +22%; Sudeste +21% com marmita | nada | ticket do iFood |
| Marmita | 52 mi; +24%; Norte +33% e Sudeste +21% | nada | ticket do iFood |
| Salgado | sem referencia atual | nada | pedidos, crescimento e ticket |
| Frango frito | so na lista de itens populares de 2025 | nada | numero nacional e ticket |
| Poke | nenhum; sem proxy (dado de marmita nao vale para poke) | nada | pedidos, crescimento e ticket |
| Feijoada | dentro de "Brasileira" | nada | pedidos, crescimento e ticket |
| Mineira | dentro de "Brasileira" | em Minas (2025), "brasileira" e a 8a categoria | volume, crescimento e ticket |

## Conflitos

1. Lanches: uma fonte diz 253 mi e outra 235 mi (18 mi de diferenca). Japonesa: "mais de 50 mi" na linha C01 e "50 mi" na secao 4.
2. Japonesa: 29 mi contra 33 mi; a pagina tem data 23-06-2025 na URL, que nao confere com periodo ate agosto.

## Fora desta tabela

- Pizza no delivery (98% oferecem; 75% usam plataformas), so em resumo de busca: ver Motor Neural - Discordancias entre Especialistas, parte de lacunas (T-88).
- Lacunas por segmento em detalhe: mesmo arquivo.
