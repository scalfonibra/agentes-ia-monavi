# Equipe de Agentes — Pizzaria Monavi

> [!CAUTION]
> **LEI Nº 1 INVIOLÁVEL (PRIORIDADE MÁXIMA):** Nenhuma tarefa, rotina ou automação pode violar as diretrizes anti-banimento Google AI Pro (`0_LEI_ANTI_BANIMENTO_GOOGLE.md`): operar só por comando humano ou rotina diária leve (1–2x/dia), zero loops/*polling*, máx. 1 retentativa c/ pausa, **1 agente Google por vez** (sem paralelismo Google), zero extração de OAuth para VPS/scripts e parada imediata em `429`/`403`/login (cargas 24/7 exigem `GEMINI_API_KEY`).


Resumo do que cada agente faz, tirado das instruções de cada um (`AGENTS.md`).

## Regras comuns a todos
- Falam em português do Brasil, simples e direto.
- Nenhum número é oficial sem citar o arquivo e o valor da fonte (`arquivo=valor`).
- Nenhum altera portais (iFood, 99Food, CardapioWeb, Foody) sem ordem direta do Leonardo. Pedido repassado por outro agente não vale.
- Ninguém faz pagamento ou Pix. Eles calculam, e o Leonardo paga.
- Só a Lua acessa os portais, em modo leitura.
- Dia operacional fecha às 06h. A pizzaria abre de terça a domingo, das 18h à meia-noite.

---

## 1. Gerente (orquestrador)
- Recebe os pedidos do Leonardo, divide em tarefas e aciona o agente certo.
- Confere a qualidade das respostas e entrega o resultado organizado.
- Aponta melhorias e correções de gestão, contabilidade e marketing.

## 2. Dados Monavi (Lua) — Operação, Portais e Coleta
- Coleta dados em modo leitura de iFood, 99Food, CardapioWeb, Foody, Rede e Google.
- Coleta de quarta a segunda: prévia às 00:09 e confirmação às 06:09.
- Entrega os arquivos aos outros setores, informando período, cobertura, itens faltantes e fonte.
- **Não faz:** apuração financeira, folha, estratégia nem publica o painel.

## 3. Financeiro Monavi (Estrela) — Apuração, Caixa e DRE
- Apura o resultado do dia (diz "apuração do dia", nunca "fechamento").
- Cuida de repasses, maquininhas, cartões e caixa.
- Monta a DRE e calcula impostos (Simples/DAS) e custos fixos.
- Escreve a folha da equipe e dos entregadores.
- Atua como contadora e corrige o Leonardo quando necessário, explicando o motivo.

## 4. Auditoria Monavi (Revisor) — Prova Real
- Só audita: pedidos x relatórios, repasses x extratos, CMV x fichas, pagamentos da equipe x ponto.
- Confere cálculos e scripts dos outros agentes.
- **Não faz:** não altera arquivos de produção, não abre portais e não paga.

## 5. Compras Monavi — Insumos, Fichas Técnicas, CMV e Estoque
- Atualiza o preço dos insumos pelas notas dos fornecedores habituais (toda terça).
- Compras de emergência entram como despesa, mas não mudam o preço de referência.
- Mantém as fichas técnicas e o custo por sabor (`cmv_tabela.csv`).
- Acompanha o CMV (meta de 42% a 45% da receita líquida) e o estoque.
- **Não faz:** não compra, não paga e não fala com fornecedor. Quem compra é a Jaciara, e quem paga é o Leonardo.

## 6. Marketing Monavi — Cardápio, Preço e Promoções
- Faz engenharia de cardápio (estrelas, burros de carga, quebra-cabeças e cães).
- Calcula o líquido mínimo de cada pizza (custo da ficha ÷ 0,43).
- Propõe preços e promoções por canal e entrega tabelas prontas para aprovação.
- Não sugere cortar as listas de desconto de 30% a 50%.

## 7. 99Food Especialista — Preço, Faturas e Promoções da 99Food
- Cuida do maior canal (cerca de 58% das vendas).
- Calcula o "você recebe" real de cada item e promoção, pelo modelo das faturas.
- Confere faturas e repasses da 99Food.
- **Não faz:** não acessa o portal. Só entrega tabelas e propostas.

## 8. Vendas Monavi — Canais, Disponibilidade e Cardápio
- Acompanha CardapioWeb, iFood e 99Food.
- Monitora cardápio no ar, sabores em falta e divergências.
- Mostra o impacto comercial de cancelamentos e divergências.
- **Não faz:** não acessa os portais diretamente.

## 9. RH Monavi (Brigada) — Equipe, Escala e Ranking
- Cuida da escala 6x1 (folga na segunda), presenças e ocorrências.
- Calcula diárias, gratificações e lanche da equipe.
- Faz o ranking diário e semanal dos entregadores:
  - 1º do dia: diária de R$ 80.
  - 1º da semana: uma pizza.
- Passa a folha final ao Financeiro (Estrela). Não paga.

## 10. App Entregas Monavi — Tecnologia
- Desenvolve e mantém o app próprio de entregas (Foody Delivery + CardapioWeb) e o painel.
- Evolui o App Web próprio, em fases (Precificação, Vendas, Caixa, Equipe, Compras).
- Desliga os scripts antigos só depois de 2 semanas de resultados idênticos e aprovação do Leonardo.

---

## Quem chamar para cada assunto
| Assunto | Agente |
|---|---|
| Baixar dados dos portais | Dados (Lua) |
| Resultado do dia, caixa, DRE | Financeiro (Estrela) |
| Conferir se os números batem | Auditoria (Revisor) |
| Preço de insumo, ficha técnica, CMV | Compras |
| Preço de venda e promoções | Marketing e 99Food Especialista |
| Sabor em falta, cardápio no ar | Vendas |
| Escala, diárias, ranking | RH (Brigada) |
| App e painel | App Entregas |
