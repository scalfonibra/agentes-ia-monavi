---
name: Fechamento diário Monavi
description: Faz o fechamento diário da Monavi (pedidos, Foody, CMV, folha e
  ranking) neste computador, lendo o manual e a planilha CMV e Margem. Use
  quando pedirem fechamento, ranking de entregadores, painel ou repetir o
  serviço do Grokbot sem depender dele.
---

# Fechamento diário Monavi

Repita o serviço com os pedidos, o Foody e os arquivos da pizzaria. Não publique nem atualize o painel antigo do here.now. Não invente número, ordem de prêmio nem custo.

## Procedimento

1. Leia o manual local (regras do dia, diária, ranking, CMV e lanche da equipe) e a planilha **CMV e Margem**. O rastro dos entregadores está nas abas `Rastreio_GPS` e `dados_rastreio`, gravadas pelo Apps Script aberto de dentro dessa planilha, e não só na cópia local. Leia também `dados_pedidos`, `dados_entregas`, `dados_folha`, `dados_operacao`, `dados_sabores`, `dados_insumos` e os resumos do mês. Não procure o rastro numa pasta `rastreio` local: ela pode não existir. Não trate a lista de projetos do Apps Script como a fonte: o script que grava a planilha abre nela.

2. O dia da loja vai das 18h às 06h, de terça a domingo. Feche nessa janela, não no dia civil.

3. Reúna as fontes do dia, só para leitura nos portais: pedidos do CardápioWeb, entregas do Foody e relatórios de iFood, 99Food e Rede. Cruze venda pelo valor cheio, líquido pelo arquivo do portal e CMV pela ficha técnica mais a tabela de custo de cada sabor. Se a tabela de CMV por item não estiver no livro nem na planilha, não feche o custo desses dias pela receita: marque o líquido como estimativa e não publique.

4. Separe o lanche da equipe (cliente Pizzaria Monavi): entra no estoque e na conta como custo de pessoal, não como venda.

5. Feche a folha: diária de R$ 70 mais a taxa de cada entrega. O primeiro do ranking do dia, se a ordem for válida, recebe R$ 80. O primeiro da semana recebe uma pizza.

6. Monte o ranking só depois de ler `Rastreio_GPS` e `dados_rastreio` do período. Nota do dia = desempenho × disciplina. Desempenho: rapidez (60), quantidade (15), rota limpa (25). Disciplina: GPS ligado, coleta marcada no aplicativo, finalização na porta. Prêmio do dia exige 5 ou mais entregas, GPS de pelo menos 70%, coleta em pelo menos 90%, porta em pelo menos 85% e nenhum alerta grave de parada ou desvio. Ocorrência no dia tira 10 pontos e o prêmio do dia. Falta na folha tira 8 na semana. Foody traz nome, horários de coleta e entrega e endereço; isso não substitui o rastro. Sem as abas de GPS do período, não monte a ordem do prêmio de R$ 80. Uma lista só por quantidade ou minutos na rua não é esse ranking.

7. Atualize os arquivos locais que os scripts de fechamento leem (`rodar_dia.py`, `cmv_margem.py`, folha, gerador do painel) e registre a origem de cada arquivo. Não altere o livro `monavi.db` para inventar dado ausente. Não republica o site here.now, não reutilize a senha nem a chave antigas e não crie outro site no lugar.

## Resultado

Entregue em português, direto: o que foi lido, o que fechou, o que ficou de fora e onde está no computador. Separe número lido de estimativa. Mostre a ordem do prêmio só com o GPS da planilha. Diga que o site antigo não foi atualizado.

## Verificação

- O script de CMV lê as fichas sem erro.
- Cada arquivo novo tem origem registrada.
- Ranking de R$ 80 só existe se `Rastreio_GPS` e `dados_rastreio` cobrem o período.
- Dias sem tabela de CMV permanecem estimativa e não publicados.
- Lanche da equipe não entra como venda.
- Nenhum publish no here.now.
