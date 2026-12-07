---
tags: club, material-aluno, ifood, coleta-de-dados, skill, procedimento
Data de Criacao: 2026-08-03
Ultima Atualizacao: 2026-08-03
connects_to:
  - {doc: 'SKILL.md', why: 'Documento de referencia que a skill consulta antes da primeira execucao ou quando uma rota, filtro ou regra de calculo precisa ser confirmada'}
---

SE executando a coleta do relatorio de performance de uma loja no iFood pela skill Coletar Relatorio iFood, ou precisando confirmar rota, filtro, campo ou formula deste procedimento:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: procedimento tecnico completo de coleta do relatorio de performance no portal do parceiro iFood — rotas do painel, sequencia de cliques, campos, formulas de calculo e checklist final. NAO cobre a definicao da skill em si (ver `SKILL.md`) nem outros materiais de apoio ao aluno do Club.

# Procedimento de Coleta — Relatório de Performance iFood

**Versão:** 1.0 — procedimento baseado na navegação real de uma loja usada no mapeamento inicial.

## 1. Objetivo

Executar semanalmente a coleta dos indicadores de performance de uma loja no iFood, usando uma conta que pode ter uma ou várias lojas, e entregar os dados organizados para o relatório final.

O processo é reutilizável por loja e por período. Os números de exemplo deste documento vêm da loja usada no mapeamento inicial — servem só para ilustrar cada cálculo, nunca como valor esperado de outra loja.

## 2. Entradas obrigatórias

Antes de iniciar, obter:

- conta do iFood já autenticada, ou autorização para o usuário fazer o acesso;
- nome ou ID da loja;
- mês ou período de referência;
- indicação se o período é mês fechado ou intervalo personalizado.

```
SE prestes a coletar qualquer número:
  loja, ID e período já foram confirmados nesta execução?
    SE não → confirmar os três antes de continuar
    SE sim → coletar
```

## 3. Checkpoint humano

1. Abrir `https://portal.ifood.com.br/`.
2. Retomar somente quando o portal mostrar a tela **Escolher loja** ou o painel autenticado.

```
SE aparecer tela de login, senha ou código de autenticação:
  parar e aguardar o usuário autenticar
  não preencher senha, código ou qualquer informação de autenticação em nome do usuário
SENAO (portal já mostra Escolher loja ou o painel autenticado):
  seguir pro passo 4
```

## 4. Selecionar a loja

1. Na tela **Escolher loja**, usar o campo **Busque pelo nome ou ID**.
2. Buscar pelo nome ou ID informado.
3. Selecionar a loja correta.
4. Confirmar no cabeçalho que a loja selecionada é a solicitada.

```
SE a busca retornar mais de um resultado:
  conferir nome, endereço e ID de cada resultado antes de selecionar
SENAO (resultado único):
  selecionar direto
```

O seletor suporta contas gestoras com várias lojas. Nunca assumir a loja de uma execução anterior como contexto válido — cada coleta confirma a loja de novo.

## 5. Definir o período padrão

Para as páginas de Desempenho:

1. Abrir **Análise → Desempenho**.
2. Acessar a área **Vendas**.
3. Abrir **Filtros**.
4. Selecionar **Mês fechado**.
5. Selecionar o mês solicitado.
6. Manter o canal **App e Site iFood**.
7. Clicar em **Aplicar**.

Rota observada: `https://portal.ifood.com.br/performance-v2/sales?period=MONTH`

O parâmetro `period=MONTH` indica o modo mensal. O mês efetivamente selecionado precisa ser conferido no texto **Filtros aplicados** — o parâmetro na URL não garante sozinho que o mês certo está ativo.

## 6. Coletar vendas e visão geral

Na página **Desempenho → Vendas**, capturar:

- total de vendas/pedidos;
- valor total das vendas/faturamento;
- ticket médio;
- novos clientes;
- variações exibidas;
- período aplicado.

Para o relatório mapeado, a origem de cada campo é:

- **Faturamento** vem de **Valor total das vendas**;
- **Pedidos** vem de **Total de vendas realizadas**;
- **Ticket médio** vem de **Ticket médio**;
- **Novos clientes** vem de **Novos clientes**.

### Clientes recorrentes

Neste relatório, cliente recorrente significa cliente existente que fez uma nova compra no período — não é medida de frequência de compra alta. Calcular assim:

`clientes recorrentes = pedidos totais - novos clientes`

Exemplo do mapeamento inicial: `661 - 314 = 347`.

Calcular também o percentual de novos:

`% de novos = novos clientes / (novos clientes + clientes recorrentes) × 100`

## 7. Coletar conversão e visitas

Usar a área de relatórios exportáveis:

1. Abrir **Análise → Relatórios**.
2. Selecionar o relatório **Cardápio — Vendas por item, complementos e funil de conversão**.
3. Selecionar **Personalizado**.
4. Preencher data inicial e data final do período.
5. Clicar em **Exportar relatório**.
6. Abrir a aba **Exportações**.
7. Aguardar o status **Disponível**.
8. Baixar o arquivo.
9. Ler a aba **Funil Loja**.

Capturar:

- visitas;
- visualizações;
- sacola;
- revisão;
- concluídos;
- conversão;
- visitas do período anterior;
- conversão do período anterior.

Rota observada: `https://portal.ifood.com.br/reports-for-merchant`

## 8. Coletar operação e qualidade

Rota observada: `https://portal.ifood.com.br/performance-v2/operation?period=MONTH`

Com o mesmo mês fechado aplicado, capturar:

- chamados;
- variação de chamados;
- cancelamentos;
- variação de cancelamentos;
- tempo aberto/disponibilidade;
- variação de disponibilidade.

```
SE a fonte mostrar uma casa decimal a mais que o relatório final (ex: fonte 0,75% e relatório 0,8%):
  aceitar a diferença de arredondamento, não corrigir o número
SENAO:
  registrar o valor como está
```

## 9. Coletar promoções

Rota observada: `https://portal.ifood.com.br/performance-v2/marketing?period=MONTH`

Com o mês fechado aplicado, capturar:

- retorno a cada real investido;
- variação do retorno;
- total investido pela loja;
- variação do investimento;
- pedidos com promoção;
- valor total das vendas com promoção, quando necessário.

## 10. Coletar anúncios

1. Abrir **Central de Crescimento → Anúncios**.
2. Entrar na aba **Desempenho**.
3. Abrir o filtro **Últimos 7 dias**.
4. Selecionar **Personalizado**.
5. Informar a data inicial e final do período.
6. Clicar em **Aplicar**.

Rota observada: `https://portal.ifood.com.br/ads`

Capturar diretamente do painel:

- retorno por real investido;
- ROAS;
- vendas via anúncios;
- pedidos via anúncios;
- novos clientes via anúncios;
- visitas via anúncios;
- total investido.

```
SE o campo Pedidos via Anúncios estiver disponível diretamente no painel:
  usar o valor direto
SENAO (campo indisponível):
  calcular por aproximação e registrar que foi estimado
```

No mapeamento inicial, o valor direto capturado no campo Pedidos via Anúncios foi 356 — exemplo de referência, não valor esperado de outra loja.

### Percentual investido em anúncios

Quando o percentual solicitado for investimento sobre vendas via anúncios:

`percentual investido = total investido / vendas via anúncios × 100`

Exemplo do mapeamento inicial: `R$ 4.350,51 / R$ 25.531,73 × 100 = 17,04%`.

Se o relatório final apresentar um percentual com outro denominador, registrar esse percentual separadamente — não misturar com o cálculo acima.

## 11. Coletar resultado financeiro

1. Abrir **Financeiro**.
2. Usar o seletor mensal.
3. Selecionar o mês de referência.
4. Clicar em **Escolher mês**.

Rota observada: `https://portal.ifood.com.br/revenue/billaas/home`

Capturar:

- valor das vendas;
- taxas e comissões, se necessário;
- serviços e promoções, se necessário;
- ajustes;
- total faturamento;
- repasses do mês.

Para o percentual de repasse do relatório:

`% repasse = total faturamento / valor das vendas × 100`

## 12. Coletar diagnóstico e alertas

Rota observada: `https://portal.ifood.com.br/preventive-actions`

Capturar o estado de **Ações preventivas ativas**.

```
SE o número de ações ativas for 0 e o portal indicar operação normal:
  registrar "Nenhum alerta crítico identificado"
SENAO (há ação preventiva ativa):
  registrar o alerta como está exibido no portal
```

Manter intervenções históricas separadas do alerta atual — não converter intervenção antiga automaticamente em alerta crítico.

## 13. Checklist final

Antes de entregar os dados, confirmar:

- [ ] conta correta;
- [ ] loja correta;
- [ ] ID da loja correto;
- [ ] período correto em todas as telas;
- [ ] canal correto;
- [ ] vendas, pedidos e ticket coletados;
- [ ] novos e recorrentes calculados;
- [ ] conversão e visitas coletadas;
- [ ] promoções coletadas;
- [ ] anúncios coletados;
- [ ] pedidos via anúncios coletados diretamente quando disponíveis;
- [ ] financeiro coletado;
- [ ] operação e disponibilidade coletadas;
- [ ] diagnóstico verificado;
- [ ] valores ausentes ou conflitos registrados, sem correção silenciosa.

## 14. Ordem otimizada de execução

Para evitar a lentidão de uma investigação do zero, executar nesta ordem:

1. autenticação humana;
2. seleção e confirmação da loja;
3. Vendas/visão geral;
4. exportação Cardápio/Funil Loja;
5. Operação;
6. Marketing;
7. Anúncios;
8. Financeiro;
9. Ações preventivas;
10. cálculos e checklist final.

Uma execução normal não redescobre menu nem testa outra loja no meio do caminho. Loja e período são parâmetros de entrada — as rotas e os campos já estão definidos neste procedimento.
