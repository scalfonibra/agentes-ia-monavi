---
tags: projeto, ecm, metodo, etapa-3
Data de Criacao: 2026-12-01
Ultima Atualizacao: 2026-12-02
connects_to:
  - {doc: '2 - Situacao Atual do Engenheiro de Cardapio Monavi.md', why: 'Fornece os dados reais, codigos PDV e lacunas dos tres canais'}
  - {doc: '5 - Sequencia do Engenheiro de Cardapio Monavi.md', why: 'Define o criterio de pronto da Etapa 3'}
  - {doc: 'Sintese - Conhecimento para o Cardapio Delivery.md', why: 'Fornece as fontes e limites metodologicos da Etapa 1'}
  - {doc: 'Comparativo - Formatos do Engenheiro de Cardapio.md', why: 'Usa este metodo como base para a escolha de formato na Etapa 4'}
---

SE rodando a análise semanal do Engenheiro de Cardápio Monavi ou avaliando uma proposta de mudança em qualquer canal:
  aplicar este método antes de emitir diagnóstico ou sugerir alteração
SENAO:
  nenhuma ação necessária

> Escopo: regras de comparação, indicadores, prioridades e protocolo de decisão semanal do Engenheiro de Cardápio Monavi | não define ainda a ferramenta técnica (Etapa 4) nem autoriza alterações automáticas no cardápio

# Método - Engenheiro de Cardápio Monavi

Este documento consolida o método da **Etapa 3**, combinando a base de conhecimento da Etapa 1 (`Sintese - Conhecimento para o Cardapio Delivery.md`) com o retrato real e as lacunas dos três canais levantados na Etapa 2 (`2 - Situacao Atual`).

---

## Arquitetura Oficial do Método Monavi: Kasavana & Smith + Os 4 Pilares dos Mestres

Decisão estrutural validada pelo Leonardo em `02/12/2026`:

- **Camada A — Radar de Diagnóstico (`Matriz Kasavana & Smith` por Sabor, Tamanho e Prato):**
  - Usada especificamente para localizar **o que está sendo desperdiçado no prato/insumo** (*Cão*: baixo giro e baixa margem) e **a "Estrela adormecida que ainda não está vendendo"** (*Quebra-Cabeça*: alta margem líquida e baixa saída), além de *Estrela* e *Burro de Carga*.
- **Camada B — Mecânica de Execução (`Os 4 Pilares estruturados sobre os Mestres`: João Barcelos, Marcos Dellamarque, Domino's, Slice, Mike Bausch, Charles Spence, Pavesic e Noone & Cachia):**
  1. **Pilar 1 — Lucro Líquido Real por Canal & Peso no Caixa:** margem líquida descontando CMV da ficha técnica + comissão/taxas/subsídios reais de cada canal (`iFood`, `99Food`, `Cardápio Web`), ordenada pelo lucro líquido total deixado no caixa (*Pavesic*) e travando promoções de prejuízo.
  2. **Pilar 2 — Vitrine de Desejo & Captura em 8 Segundos:** funil digital (`Exposição/Visita → Sacola → Pedido`) separando baixa venda em *💎 Tesouro Escondido* (invisível na vitrine) vs. *🚧 Travado na Vitrine* (muito clique e pouca compra), topo com meio-a-meio/combos em 1 clique (*Barcelos + Domino's*), fotos reais apetitosas (*Dellamarque*) e descrições sensoriais claras sem palavras que travam a compra (*Mike Bausch + Charles Spence*).
  3. **Pilar 3 — Poder de Cesta, Repetição & Anti-Canibalização:** quanto cada sabor/item puxa de borda recheada, bebida e metade nobre (*Slice + Domino's*), recorrência semanal e migração para o Cardápio Web sem taxa de ~25% (*Dellamarque*), e régua de 7/15/30 dias que exige aumento do lucro líquido total da categoria sem canibalizar outras pizzas (*Noone & Cachia*).
  4. **Pilar 4 — Posicionamento de Mercado por Canal:** cruzamento com sabores, combos e preços dos Top 10 concorrentes reais de pizzaria em Maceió (`iFood` e `99Food`) e aproveitamento da taxa zero de marketplace no `Cardápio Web`.

---

## 1. Fontes de verdade e higiene de leitura

Cada tipo de dado tem uma fonte oficial. Misturar fontes gera erro de margem e decisões falsas.

- **Números financeiros (unidades, receita líquida, ticket médio, CMV, margem de contribuição e sobra após entrega):** sempre ler no **Gestão Certa** (`Pedidos → Raio-X por Produto`, `Pedidos → Pedidos` para detalhe de entrega e `Financeiro → Resumo & Canais`). Nunca usar relatórios financeiros dos portais como base oficial.
- **Vitrine, preços ao cliente, fotos, descrições, complementos e disponibilidade:** ler em cada canal (**Cardápio Web**, **iFood** e **99Food**), lembrando que itens pausados temporariamente no iFood rodam todos os dias e entram no cardápio analisado.
- **Funil de exposição, visita, carrinho, pedido e custo de anúncios:** ler nos relatórios nativos de cada canal quando disponíveis (99Food `Relatórios`, iFood `Desempenho`, Cardápio Web `Site Analytics` quando sair de Beta com histórico válido).

### Travas obrigatórias de leitura no Gestão Certa e nos catálogos

- **Não subtrair duas vezes:** conferir o que já foi abatido em cada coluna do Gestão Certa antes de descontar taxas, frete ou descontos; usar a margem de contribuição exibida pelo sistema como referência oficial (nunca substituir por subtração manual de médias).
- **Travas do Raio-X por Produto:**
  1. Ignorar a lista lateral do Raio-X (mostra contagens históricas, não o número do período filtrado).
  2. Em combos, a unidade é o combo vendido — nunca somar como uma pizza física sem ler suas escolhas.
  3. Incluir itens ocultos ou em falta que tiveram venda no período na análise histórica (ex.: `Dupla dos Sonhos`).
  4. A coluna `Situação ("completos")` indica fechamento de CMV, não prova conciliação financeira individual dos pedidos.
- **Preço de agrupadores:** comparar sempre o **preço final da configuração** visto pelo cliente, nunca apenas o preço base do cadastro.
- **Fidelidade visual e políticas:** fotos devem retratar o produto real entregue; não usar imagem inteiramente gerada por IA e conferir as políticas de cada plataforma antes de publicar.

```
SE iniciando a leitura semanal no Gestão Certa:
  conferir o status de conciliação dos pedidos (planilhas iFood/99Food e pagamentos cartão/Pix)
  SE houver pedidos não conciliados no período:
    marcar a margem daquele canal/período como PROVISÓRIA e não fechar decisão de preço com base nela
  SENAO:
    tratar a margem exibida pelo Gestão Certa como referência oficial
SENAO:
  nenhuma ação necessária
```

```
SE comparando um item entre canais pelo código PDV ou somando vendas no mesmo canal:
  verificar se o item está na lista de exceções da Etapa 2:
    - PDV `1556751` no iFood (dois combos distintos compartilham o mesmo código)
    - PDV `2778251` (Combo G fixo no CW e 99Food, mas no iFood usa PDV `1556751`)
    - PDV `3600813` (pizza configurável no Cardápio Web vs sabor fixo no iFood)
    - Dois cadastros homônimos ativos no Cardápio Web (`100016` / `3600813` e `100014` / `1658829`) — conferir cada ID separadamente
    - 10 itens sem PDV (9 na 99Food e 1 no iFood)
  SE o item estiver em exceção:
    não somar nem comparar automaticamente por PDV ou nome; sinalizar como pendência de higiene (P0)
SENAO:
  comparar normalmente pelo código PDV
```

---

## 2. Regras de comparação

1. **Mesmo canal, mesmo grupo, mesmo tamanho:** nunca comparar Pizza P com Pizza G, nem pizza avulsa com combo, nem Cardápio Web com iFood/99Food na mesma cesta sem separar o canal.
2. **Matriz Kasavana e Smith adaptada ao delivery:** dentro de cada grupo comparável (ex.: combos de 1 Pizza G no Cardápio Web), cruzar:
   - **Popularidade (volume):** unidades concluídas no período (excluindo cancelados e lanche da equipe).
   - **Rentabilidade (margem):** margem de contribuição unitária exibida pelo Gestão Certa (nos aplicativos fechados, considera CMV, taxas e descontos das planilhas dos canais; nos canais próprios como Cardápio Web, considera também as taxas de cartão/maquininha conferidas — `conferido = 1` em `caixa_pedido_conferencia` — rateadas proporcionalmente nos produtos do pedido, ficando de fora apenas lançamentos ainda pendentes de conferência) e **margem de contribuição total** (`unidades × margem unitária`).
   - Classificação operacional para gerar hipóteses (nunca decisão automática):
     - **Estrela** (alto volume + alta margem): proteger, manter visibilidade e foto fiel; testar apenas melhorias seguras de complemento/upsell.
     - **Burro de Carga** (alto volume + baixa margem): investigar preço, composição do combo, desconto subsidiado pela loja ou custo de opção mais escolhida.
     - **Quebra-Cabeça** (baixo volume + alta margem): investigar descoberta (posição, destaque, nome, foto, descrição ou falta de estoque).
     - **Cão** (baixo volume + baixa margem): avaliar reformulação, troca de oferta ou retirada.
3. **Efeito em substitutos (canibalização):** toda análise de um item ou combo precisa olhar o efeito sobre os itens vizinhos do mesmo canal (ex.: promover Combo G + Refri 1l pode migrar clientes da Pizza G avulsa — medir a **margem total da categoria**, não só do item promovido).
4. **Custo de entrega separado:** o Raio-X por Produto mostra margem antes do entregador. Quando a mudança envolver frete grátis ou subsídio de entrega, conferir a sobra após entrega em `Pedidos → Pedidos`.
5. **Grupos compartilhados de complementos:** antes de editar um grupo de complementos ou opção reutilizável, listar todos os produtos vinculados — alterar grupo compartilhado afeta vários itens ao mesmo tempo e pode quebrar o isolamento de um teste.

---

## 3. Indicadores oficiais

| Camada | Indicador | Fonte oficial | Uso na decisão |
|---|---|---|---|
| **Primário** | Unidades concluídas por item e canal | Gestão Certa (Raio-X) | Medir demanda real |
| **Primário** | Margem de contribuição unitária e total | Gestão Certa (Raio-X) | Medir ganho financeiro real |
| **Primário** | Sobra líquida após entregador (quando envolver frete) | Gestão Certa (Pedidos) | Validar promoções com entrega |
| **Primário** | Custo de campanha / anúncio vs margem incremental | Portais (anúncios) + Gestão Certa (margem) | Evitar lucro aparente em venda patrocinada |
| **Secundário** | Ticket médio por canal | Gestão Certa (Resumo & Canais) | Medir impacto no valor do pedido |
| **Secundário** | Funil (exposição → visita → carrinho → pedido) | 99Food / iFood / CW (quando válido) | Diagnosticar onde o cliente desiste |
| **Secundário** | Taxa de adição de complementos | Gestão Certa (Pedidos) / Portais (Opções) | Medir upsell (molho, borda, bebida) |
| **Guardrail** | Cancelamentos pela loja, itens faltantes, nota e preparo | Portais dos canais | Garantir que o teste não piorou a operação |

---

## 4. Ordem de prioridade (P0 a P3)

Quando o engenheiro encontrar vários problemas na semana, ordena obrigatoriamente nesta sequência:

- **P0 — Higiene de dados e erros objetivos de vitrine (resolver antes de rodar testes):**
  - Códigos PDV ausentes ou colidindo (`1556751` no iFood, `2778251` divergente no iFood, `3600813` divergente entre CW e iFood, 9 itens sem PDV na 99Food e 1 no iFood) e verificação separada dos homônimos `100016` e `100014` no CW.
  - Erros objetivos de vitrine e composição: foto de 2L em `Coca-Cola sem Açúcar 1l`, item duplicado nos Destaques do Cardápio Web, combo 1l do CW listando Coca 2l nas opções, texto "meio a meio" em `Pizza P Sabor Único`, descrições de combos omitindo o refrigerante ou divergindo entre Kuat e Coca-Cola, e grafias incorretas ("Refrigrante", "Acompanharda", "O que achou dessa? 😊").
- **P1 — Alto impacto financeiro (volume × margem nos itens líderes):**
  - Otimizações nos agrupadores de maior volume já comparados nos três canais (`#1556753`, `#1556757` e, após resolver o P0 dos homônimos `100014`/`100016` no Cardápio Web, também `#1658829`). O item `#3600813` (100 un no CW, sem cadastro na 99Food e com divergência de produto entre CW configurável e iFood fixo) entra em P1 somente depois de resolvido seu P0 de PDV e homônimos, junto aos demais itens líderes após fechamento completo das vendas conciliadas.
- **P2 — Descoberta, conversão e ticket médio:**
  - Categoria `Bebidas` vazia no iFood, fotos reais e padronizadas (seguindo a política de cada plataforma), clareza de nomes/descrições, destaques com objetivo definido e complementos coerentes.
- **P3 — Experimentos exploratórios (hipóteses sem garantia):**
  - Preço âncora, produto isca, novos combos ou reordenação experimental de categorias. Só entram após P0/P1 estabilizados.

---

## 5. Protocolo de decisão e ciclo semanal

```
SE executando o ciclo semanal do Engenheiro de Cardápio:
  1. Coletar: conferir conciliação no Gestão Certa + snapshot dos 3 canais (vitrine, disponibilidade, funil e anúncios).
  2. Diagnosticar: rodar a matriz Kasavana e Smith adaptada por canal e grupo; separar P0, P1, P2 e P3.
  3. Propor: escolher no máximo 1 mudança isolada por item/teste (nunca mudar preço, foto e descrição ao mesmo tempo no mesmo item; se propor 2 testes no mesmo canal, garantir que não atinjam itens substitutos nem compartilhem o mesmo grupo de complementos).
     Cada proposta deve conter:
       - Item e canal
       - Problema observado + dado próprio que confirma
       - Fonte/princípio da Etapa 1 que apoia a hipótese
       - Proposta visual (antes vs depois)
       - Possíveis efeitos em outros itens / substitutos (e impacto em grupos compartilhados, se houver)
       - Métrica principal + guardrail + janelas de medição (7, 15 e 30 dias)
  4. Aprovar: apresentar a Leonardo e aguardar confirmação explícita antes de qualquer alteração no cardápio.
  5. Medir e decidir: comparar janelas equivalentes (mesmos dias da semana e horários) após 7, 15 e 30 dias:
     - SE margem total do grupo subiu (descontado custo de campanha, se houver) sem piorar guardrails -> MANTER
     - SE margem total caiu ou guardrails pioraram -> REVERTER
     - SE volume ainda for pequeno para concluir -> ESTENDER até fechar amostra mínima
SENAO:
  nenhuma ação necessária
```
