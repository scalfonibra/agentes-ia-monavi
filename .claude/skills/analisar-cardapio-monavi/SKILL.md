---
name: analisar-cardapio-monavi
description: Use quando Leonardo pedir para interpretar um relatório de vendas da Monavi, comparar produtos de delivery por volume e margem e propor um teste de cardápio para revisão.
---

# Analisar o cardápio da Monavi · rascunho v1

> Escopo: interpretar relatórios já conferidos e propor uma alteração por vez. O resultado é uma proposta para Leonardo revisar. A aplicação no canal depende de decisão posterior.

## Entradas e saída

SE houver relatório de leitura, identificar canal, datas inclusivas, pedidos válidos, produto principal, tamanho, sabor ou combinação, unidades, margem total, critério de custos e cobertura dos dados. Usar a saída de ler-gestao-certa para o recorte que ela cobre. Para analisar sabores de um agrupador, usar também o detalhamento financeiro por sabor dos pedidos daquele canal.
SENÃO, apontar o dado ausente e a decisão que depende dele.

## Como decidir

1. SE os itens tiverem o mesmo canal, período, tamanho e forma de venda, comparar unidades, margem média por pizza e margem total. Calcular a margem total somando as margens dos itens e dividir o total pelas unidades correspondentes para obter a média. Arredondar no fim. Comparar com a média ponderada da categoria. SENÃO, apresentar grupos separados. A margem do combo inteiro só pode ser atribuída aos componentes com um critério explícito.
2. SE o relatório for anterior à entrega, comparar receita dos itens após descontos e taxas registradas, menos CMV com embalagem, sempre na mesma base. Usar o rateio do relatório para taxas e descontos compartilhados. SE faltar custo ou taxa, identificar a cobertura e marcar o resultado provisório. Manter unidades vendidas separadas das unidades com custo conferido.
3. SE um sabor apresentar procura repetida, margem por pizza acima da média da categoria e contribuição total relevante frente aos demais sabores, verificar onde ele aparece na jornada de compra. SE a apresentação puder deixar essa opção mais fácil de reconhecer, propor uma mudança reversível naquela superfície. Indicar o dado observado e, separadamente, a hipótese sobre a escolha do cliente. SENÃO, explicar o que falta para escolher um teste. Uma venda isolada com margem alta é evidência insuficiente de procura recorrente.
4. SE houver recomendação específica na base de conhecimento da Monavi, citar a fonte e explicar como se aplica ao caso. SENÃO, identificar a sugestão como hipótese operacional. Devolver achado, dados de apoio, uma alteração proposta, indicador com referência, condições de comparação e decisão pendente de Leonardo.
5. SE o teste atingir um item que concorre com outras pizzas P avulsas, medir a margem total das P avulsas por 100 pedidos válidos do canal. Comparar períodos com os mesmos dias da semana e critérios financeiros, anotando promoções ou indisponibilidades. SE a melhora se repetir em períodos comparáveis e conciliados, recomendar manter. SE o sabor ganhar vendas sem ganho de margem do grupo, registrar que o objetivo não foi demonstrado. SE a cobertura ou o volume impedir a conclusão, declarar o resultado inconclusivo.

## Exemplo conferido no relatório histórico

[externo: Gestão Certa, diagnóstico das pizzas P do Cardápio Web, 26/10 a 22/11/2026] Foram 354 pedidos válidos. Das 58 P avulsas, 36 eram de sabor único e 22 eram meio frango com requeijão e meio calabresa. Outras 11 P saíram em combos. Os valores abaixo são margens antes da entrega.

| Recorte | Unidades | Margem por pizza | Margem total |
|---|---:|---:|---:|
| Calabresa de sabor único | 11 | R$ 19,12 | R$ 210,29 |
| Frango com requeijão premium de sabor único | 1 | R$ 29,29 | R$ 29,29 |
| Meio frango com requeijão e meio calabresa avulsa | 22 | R$ 17,63 | R$ 387,94 |
| Todas as P avulsas, incluindo os exemplos acima | 58 | R$ 18,53 | R$ 1.074,81 |

A Calabresa teve 11 das 36 escolhas de sabor único (30,6%) e a maior margem total entre esses sabores. As 36 P de sabor único somaram R$ 686,87 (R$ 1.074,81 menos R$ 387,94), média de R$ 19,08. A vantagem unitária da Calabresa foi de cerca de quatro centavos. A procura repetida e a contribuição acumulada pesam mais nesta sugestão. Hipótese: mencionar o sabor no título do agrupador pode ajudar o cliente a reconhecer uma opção desejada ao percorrer o catálogo. Teste proposto: trocar apenas o nome “Pizza Pequena (4 Fatias) - Sabor Único” por “Pizza Pequena (4 fatias, sabor único) – Calabresa e outros sabores”.

A referência é R$ 1.074,81 ÷ 354 × 100 = R$ 303,62 por 100 pedidos. O indicador inclui a meio a meio avulsa, que também pode ganhar ou perder vendas com a mudança. A referência é provisória: havia taxas de pagamento pendentes e o Raio-X mostrava CMV completo em 35 das 36 unidades de sabor único. Recalcular a referência e o resultado pelo mesmo critério após a conciliação.

