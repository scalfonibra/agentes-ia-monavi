---
name: ler-gestao-certa
description: Use para contar pizzas P da Monavi vendidas pelo Cardápio Web em um período, distinguir avulsas e combos e conferir a leitura no Gestão Certa.
---

# Ler vendas de pizzas P no Gestão Certa

> Escopo: consulta de unidades por produto, tamanho e canal para o engenheiro de cardápio da Monavi. Entrada: datas inicial e final inclusivas. Saída: quantidades por produto, subtotais de avulsas e P em combos, diferenças e pendências. Ferramenta: navegador com acesso de consulta ao Gestão Certa.

1. **Escolher o período e o canal**
   - SE a consulta é de pizzas P do Cardápio Web, abrir a loja Pizzaria Monavi em app.gestaocerta.io. Em Início → Cardápio & Canais → Raio-X (Raio-X por Produto), preencher “De” e “Até”. Sair de cada campo e conferir as duas datas exibidas.
   - SENÃO, obter o canal, tamanho e período que faltam antes de aplicar esta versão.

2. **Ler os produtos**
   - SE o produto ou suas escolhas incluem pizza pequena, abrir o produto e registrar nome, ID, composição, “Canal” e “Unidades” da linha exata “CardápioWeb”. Revisar também agrupadores, duplas, promoções e produtos ocultos com venda histórica. Usar o ID para evitar duplicar o mesmo cadastro em duas categorias.
   - SE a tabela carregou sem linha do canal, anotar “sem linha CardápioWeb”. SE o relatório não carregou, registrar como pendente.
   - A coluna “Situação” informa completude financeira. A quantidade de pedidos da lista lateral e as quantidades de sabores no “Raio-X das Escolhas” têm outro escopo. A contagem física usa “Unidades”. O próprio Raio-X define “Unidades vendidas” como “Fora lanche equipe e cancelados”. Usar a linha do canal diretamente, sem subtrair os cancelados outra vez.

3. **Classificar cada linha**
   - SE o produto vendido é uma pizza P individual, somar a quantidade a avulsas. Uma P meio a meio conta uma vez. Bebida comprada em linha separada no mesmo pedido preserva a classificação avulsa.
   - SE o produto vendido é um pacote, multiplicar suas unidades pelo número de pizzas P incluídas em cada pacote. Uma G + uma doce P conta uma P em combo. Uma P + refrigerante também conta uma P em combo.
   - SE o tamanho ou a quantidade varia por escolha, abrir Cardápio & Canais → Pedidos, repetir as datas e filtrar Canal → Venda Direta. Conferir a origem “CardápioWeb” (Catálogo / Site) no pedido válido, data, número, quantidade do item principal e a composição em “Itens e escolhas do pedido”. Excluir cancelados, lanches da equipe e outras origens. Contar cada pizza uma vez, sem somar novamente sabores, metades ou linhas de receita. Registrar a data junto ao número do pedido, pois o número pode se repetir.
   - SE o nome de um grupo de escolhas sugerir outro tamanho (por exemplo, “Refrigerante - Combo G” dentro de um combo P), confirmar o tamanho pelo produto principal e pelas fichas das pizzas no pedido. O rótulo da bebida sozinho não define o tamanho.
   - SE o tamanho continuar incerto, listar a linha em pendências com a quantidade afetada. SENÃO, somar ao grupo correspondente. Os IDs do exemplo abaixo ajudam a localizar os cadastros antigos. Revisar novos cadastros a cada consulta.

4. **Conferir e devolver**
   - SE houver referência para o mesmo período, comparar os subtotais lidos com ela e informar a diferença (apurado menos referência). Se divergir, conferir datas, origem, ID, composição e multiplicadores, apontando onde a diferença foi localizada ou o que falta explicar.
   - SENÃO, devolver as unidades por ID, pizzas P por unidade do produto, subtotais e total físico.

## Primeira execução · 26/10 a 22/11/2026

[externo: Gestão Certa, Raio-X por Produto, linha CardápioWeb] Cada unidade dos quatro produtos abaixo continha uma pizza P.

| ID | Produto | Grupo | P |
|---|---|---|---:|
| 1556768 | Pizza Pequena (4 Fatias) - Sabor Único | Avulsa | 36 |
| 1697774 | Pizza (P) de Frango c/ Requeijão & Calabresa | Avulsa | 22 |
| 2389597 | Combo Pizza (P) meio a meio + Refrigerante 1l | Em combo | 9 |
| 1556756 | Dupla dos Sonhos: Salgada G + Doce P! | Em combo | 2 |

As variantes históricas 5621319 e 5621320 apareceram sem linha CardápioWeb. O agrupador 1556753 mostrou “Refrigerante - Combo G” nas escolhas. Resultado: 58 avulsas e 11 P em combos, total de 69. Diferença frente à referência [usuario]: 0 em cada grupo. Usar esses números apenas para conferir esse período.

