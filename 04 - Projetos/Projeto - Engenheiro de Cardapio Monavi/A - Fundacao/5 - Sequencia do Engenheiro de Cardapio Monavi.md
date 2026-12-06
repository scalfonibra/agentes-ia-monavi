---
tags: projeto, fundacao, ecm
Data de Criacao: 2026-11-26
Ultima Atualizacao: 2026-12-02
connects_to:
  - {doc: 'README.md', why: 'Pertence a fundacao do projeto'}
  - {doc: '4 - Caminho do Engenheiro de Cardapio Monavi.md', why: 'Documento anterior da fundacao'}
  - {doc: '2 - Situacao Atual do Engenheiro de Cardapio Monavi.md', why: 'Registra o inventario e as lacunas das subetapas 2.2 a 2.5'}
---

SE trabalhando no projeto Engenheiro de Cardapio Monavi:
  consultar este documento para responder a pergunta "5 - Sequencia"
SENAO:
  nenhuma acao necessaria

> Escopo: uma pergunta da fundacao do projeto Engenheiro de Cardapio Monavi | nao substitui os outros quatro documentos

# 5 - Sequencia

## Onde paramos

Monavi opera 100% por delivery no Cardápio Web, iFood e 99Food. [usuario, 28/11/2026] O objetivo é um sistema unificado dentro do Gestão Certa combinando **Kasavana & Smith** (radar de desperdício e estrelas adormecidas) + **Os 4 Pilares dos Mestres** (Lucro Líquido Real, Vitrine de Desejo & 8s, Cesta/Repetição/Anti-Canibalização e Mercado por Canal). Em 01/12/2026, Leonardo escolheu a **Opção C2 — Tela/Módulo novo dentro do Gestão Certa + IA**. Em 02/12/2026, após captura real do Top 10 da 99Food via celular USB, revisão de código, correções e aprovação nos **29/29 testes**, toda a **Etapa 5 (`5.1` a `5.5`)** foi publicada em produção na **VPS (`https://app.gestaocerta.io/` · `v2.52.0` / commit `6c6b48d`)** com backup prévio seguro e conferência independente aprovada.

## O Marco

Marco 1 atingido (base metodológica). Marco 2 atingido (inventário e lacunas dos três canais). Marco 3 atingido (método de análise semanal: Kasavana & Smith + Os 4 Pilares dos Mestres). Marco 4 atingido [usuario, 01/12/2026]: formato escolhido = **C2 (Tela/Módulo novo dentro do Gestão Certa + IA)**. Marco 5 atingido em produção (`v2.52.0`, 02/12/2026): módulo unificado no Gestão Certa com os 3 canais, Top 10 limpo (iFood + 99Food), Cruzamento 3 Camadas × 4 Pilares e Ciclo de Medição Anti-Canibalização 7/15/30d no ar.

## A ordem

| Etapa | Nome | Estado | Pronto quando |
|---|---|---|---|
| 1 | Pesquisar e organizar conhecimento | Concluída | Fontes dos três canais, especialistas e estudos reunidas; ciclo completo auditado e apresentado. |
| 2 | Levantar cardápios e dados reais | Concluída e revisada | Produtos, códigos, fotos, categorias, pedidos, custos e métricas dos três canais inventariados; lacunas marcadas. |
| 3 | Definir o método de análise | Concluída e revisada [02/12/2026] | Consolidado como **Kasavana & Smith** (desperdício e estrela adormecida) + **Os 4 Pilares dos Mestres**. |
| 4 | Escolher o formato | Concluída [usuario, 01/12/2026] | Leonardo escolheu **C2 — Tela/Módulo novo dentro do Gestão Certa + IA**. |
| 5 | Construir e testar | Concluída e publicada em produção (`v2.52.0` / `6c6b48d` em 02/12/2026) | 3 canais (`iFood`, `99Food`, `Cardápio Web`) somados com funil, concorrentes Top 10 (iFood + 99Food), cruzamento dos 4 Pilares e medição 7/15/30d no ar. |
| 6 | Rodar e aperfeiçoar semanalmente | Em andamento — próxima rotina semanal | Rotina semanal registra hipóteses, mudanças aprovadas, resultados e ajustes; revisão em 7, 15 e 30 dias quando houver dados. |

## Subetapas da etapa 5

| Subetapa | Ação | Estado |
|---|---|---|
| 5.1 | Base inicial instalada no ERP (`v2.51.0`): módulo `Fruta Baixa` em 3 abas, matriz inicial de sabores, regras da loja e Fruta Baixa do iFood. | Concluída (publicada na `v2.51.0`) |
| 5.2 | Fruta Baixa da 99Food (`Dados da loja` + `Dados do item`) + Raio-X Interno do Cardápio Web (vitrine, cesta, economia de comissão e migração multicanal). | Concluída (publicada na `v2.52.0`) |
| 5.3 | Radar de Concorrentes Limpo (Sabores, Iscas & Combos de Maceió): limpar intrusos do Top 10 iFood, contar sabores/combos e ler concorrentes da 99Food pelo celular conectado. | Concluída (publicada na `v2.52.0` + Top 10 99Food capturado via USB) |
| 5.4 | Motor de Cruzamento das 3 Camadas (`Monavi × 3 Canais × Mercado`): aplicar Kasavana & Smith + Os 4 Pilares dos Mestres nas 3 abas antes de gerar sugestões. | Concluída (publicada na `v2.52.0`) |
| 5.5 | Ciclo de Medição Automática Anti-Canibalização (7 / 15 / 30 dias): validar no lucro total da categoria cada teste aprovado. | Concluída (publicada na `v2.52.0`) |

## Subetapas da etapa 2

| Subetapa | Ação | Estado |
|---|---|---|
| 2.1 | Localizar o que já existe no projeto, no Gestão Certa e nas fontes dos canais. | Concluída: há duas skills experimentais, duas consultas parciais de pizzas P e uma imagem; não há exportação bruta do catálogo ou dos pedidos no projeto. |
| 2.2 | Conferir catálogo e métricas do Cardápio Web. | Concluída no catálogo (01/12/2026): produtos, grupos, preços das opções, composição física dos combos, disponibilidades e miniaturas inventariados; achados visuais e de texto registrados em `2 - Situacao Atual`. Métricas financeiras ficam no Gestão Certa (subetapa 2.5). |
| 2.3 | Conferir catálogo e métricas do iFood. | Concluída no catálogo (01/12/2026): 5 categorias (Bebidas vazia), 11 itens principais, preços, fotos em alta resolução e códigos PDV inventariados em `2 - Situacao Atual`. Itens pausados rodam todo dia [usuario, 01/12/2026]. Métricas financeiras ficam no Gestão Certa (subetapa 2.5). |
| 2.4 | Conferir catálogo e métricas da 99Food. | Concluída no catálogo (01/12/2026): todas as 56 entradas (20 itens principais + 36 opções), preços, fotos, códigos PDV (9 itens principais sem PDV identificados) e relatórios de funil disponíveis registrados em `2 - Situacao Atual`. Métricas financeiras ficam no Gestão Certa (subetapa 2.5). |
| 2.5 | Conciliar produtos e custos entre canais; listar faltas de dados. | Concluída (01/12/2026): matriz de equivalência por código PDV entre Cardápio Web, iFood, 99Food e Gestão Certa consolidada e 4 lacunas de dados/conciliação registradas em `2 - Situacao Atual`. |

## Regras da Sequencia

- Sem prazo fixo; avanca por etapas e criterio de pronto.
- Aprender fazendo, uma etapa por vez.
- Nao construir ferramenta antes da etapa 3 e da decisao de Leonardo.
- Quem executa nao confere; Leonardo confere as etapas de direcao e as entregas combinadas.
- Depois de cada tarefa, mostrar um painel curto: etapas numeradas com estado visível; destacar "ESTAMOS AQUI" na etapa e subetapa atuais; dizer em uma frase o que foi concluído e qual é o próximo passo. Usar somente as etapas deste projeto, sem importar etapas ou regras de outros projetos [usuario, 28/11/2026].
