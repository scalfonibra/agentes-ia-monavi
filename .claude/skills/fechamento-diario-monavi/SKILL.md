---
name: Fechamento diário Monavi
description: Faz a apuração diária da Monavi (pedidos, Foody, CMV, folha e
  ranking) localmente no PC via T3 Code, lendo o manual, o ERP Gestão Certa e a planilha CMV e Margem. Use
  quando pedirem apuração, fechamento ou ranking de entregadores.
---

# Fechamento diário Monavi

Execute a apuração com os pedidos, o Foody, o banco `monavi_novo.db` (somente leitura ou cópia isolada) e os arquivos da pizzaria. Não invente número, ordem de prêmio nem custo.

## Procedimento

1. Leia o manual local (`02 - Recursos/acervo-monavi-legado/Manual_Monavi_v6.0.md`) e a planilha **CMV e Margem** (quando aplicável), além dos dados consolidados no ERP **Gestão Certa** (`app.gestaocerta.io` / `monavi_novo.db`). O rastro dos entregadores está nas tabelas do Gestão Certa e/ou nas abas `Rastreio_GPS` e `dados_rastreio`.

2. Distinga horário de loja e corte do sistema: a pizzaria abre ao público de terça a domingo, das 18h à meia-noite (inclusive em todos os feriados), mas o `dia_operacional` do Gestão Certa fecha às **06h da manhã** (`18:00` às `05:59:59`) para incluir entregas, taxas e pagamentos finalizados na madrugada (ex.: 01h–02h). Sempre apure nessa janela `18h–06h`, não no dia civil.

3. Reúna as fontes do dia, estritamente para leitura nos portais: pedidos do CardápioWeb, entregas do Foody e relatórios de iFood, 99Food e Rede (as taxas das maquininhas já ficam cadastradas e calculadas no próprio ERP Gestão Certa). Cruze venda pelo valor cheio, líquido pelo arquivo do portal e CMV pela ficha técnica mais a tabela de custo de cada sabor. Se a tabela de CMV por item não estiver no livro nem na planilha, não feche o custo desses dias pela receita: marque o líquido como estimativa e não publique.

4. Separe rigorosamente os dois casos da equipe:
   - **Lanche da equipe (cliente `Pizzaria Monavi` / `eh_lanche_equipe = 1`):** pizza dada de lanche para os entregadores/equipe; baixa estoque/CMV como consumo interno, **não entra como venda no caixa** e não desconta de ninguém.
   - **Pizza comprada por colaborador/entregador no fiado (`eh_lanche_equipe = 0`, em nome próprio):** venda normal em fiado (mesmo com desconto); **entra como venda/receita no caixa** e é descontada no pagamento/folha dele.

5. Feche a folha apenas para conferência (a IA nunca executa Pix ou pagamentos; só calcula os valores para o Leonardo pagar): diária de R$ 70 mais a taxa de cada entrega. O primeiro do ranking do dia, se a ordem for válida, recebe R$ 80. O primeiro da semana recebe uma pizza.

6. Monte o ranking só depois de ler `Rastreio_GPS` e `dados_rastreio` do período. Nota do dia = desempenho × disciplina. Desempenho: rapidez (60), quantidade (15), rota limpa (25). Disciplina: GPS ligado, coleta marcada no aplicativo, finalização na porta. Prêmio do dia exige 5 ou mais entregas, GPS de pelo menos 70%, coleta em pelo menos 90%, porta em pelo menos 85% e nenhum alerta grave de parada ou desvio. Ocorrência no dia tira 10 pontos e o prêmio do dia. Falta na folha tira 8 na semana. Foody traz nome, horários de coleta e entrega e endereço; isso não substitui o rastro. Sem as abas de GPS do período, não monte a ordem do prêmio de R$ 80. Uma lista só por quantidade ou minutos na rua não é esse ranking.

7. Registre a origem de cada arquivo e fonte consultada. Não altere `monavi_novo.db` para inventar dado ausente.

## Resultado

Entregue em português, direto: o que foi lido, o que fechou, o que ficou de fora e onde está salvo. Separe número lido de estimativa. Mostre a ordem do prêmio só com dados reais de GPS.

## Verificação

- O cálculo de CMV lê as fichas sem erro.
- Cada arquivo novo tem origem registrada.
- Ranking de R$ 80 só existe se os dados de GPS cobrem o período.
- Dias sem tabela de CMV permanecem estimativa.
- Lanche gratuito da equipe (`Pizzaria Monavi` / `eh_lanche_equipe = 1`) não entra como venda; já a pizza comprada por funcionário no fiado (`eh_lanche_equipe = 0`) entra no caixa como venda e é descontada na folha.
