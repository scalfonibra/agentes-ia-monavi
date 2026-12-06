---
tags: projeto, ecm, formato, etapa-4
Data de Criacao: 2026-12-01
Ultima Atualizacao: 2026-12-01
connects_to:
  - {doc: '1 - Destino Desejado do Engenheiro de Cardapio Monavi.md', why: 'Define o que o formato escolhido precisa entregar toda semana'}
  - {doc: '5 - Sequencia do Engenheiro de Cardapio Monavi.md', why: 'Define o criterio de pronto da Etapa 4'}
  - {doc: 'Metodo - Engenheiro de Cardapio Monavi.md', why: 'Define as regras, indicadores e ciclo semanal que o formato precisa executar'}
---

SE decidindo o formato do Engenheiro de Cardápio Monavi (Etapa 4) ou revisando a escolha de implementação:
  consultar este comparativo antes de aprovar a construção na Etapa 5
SENAO:
  nenhuma ação necessária

> Escopo: comparativo objetivo entre método manual, planilha e rotina/ferramenta com IA para o Engenheiro de Cardápio Monavi | não autoriza construir nenhuma ferramenta antes da escolha explícita de Leonardo

# Comparativo - Formatos do Engenheiro de Cardápio

Este documento cumpre a **Etapa 4** do projeto. Compara os três formatos previstos em `5 - Sequencia` contra o que foi definido no Destino Desejado (Fundação), na Base de Conhecimento (Etapa 1), nos dados reais (Etapa 2) e no Método semanal (Etapa 3). *(Nota: as faixas de esforço e tempo na tabela abaixo são estimativas operacionais.)*

---

## 1. Tabela comparativa

| Critério | A — Método Manual (checklist + doc) | B — Planilha Estruturada (Excel/Sheets) | C — Rotina / Skill com IA (lendo Gestão Certa + canais) |
|---|---|---|---|
| **Atende ao Destino Desejado?** | Parcial (sem proposta visual nem explicação automática) | Parcial (calcula números, mas não analisa vitrine/fotos nem cria proposta visual) | **Sim, 100%** (diagnóstico, explicação com fontes, proposta visual e medição 7/15/30 dias) |
| **Esforço semanal do Leonardo** | Alto (1h a 2h coletando, calculando e escrevendo) | Médio (30 a 60 min alimentando dados manualmente) | **Baixo** (10 a 15 min: login se precisar + aprovar/rejeitar 1–2 testes) |
| **Risco de erro nas travas do Método** (conciliação, PDVs, dupla subtração) | Alto (depende de lembrar todas as travas toda semana) | Médio (fórmulas protegem a conta, mas a entrada é manual) | **Baixo** (as travas do Método ficam codificadas na rotina e checadas toda semana) |
| **Leitura de vitrine, fotos e descrições** | Manual (olhar 3 portais toda semana) | Não faz (precisa anotar à mão) | **Faz** (lê vitrine/catálogo com calma nos portais + cruza com Gestão Certa) |
| **Proposta visual (antes vs depois)** | Não gera sozinho | Não gera sozinho | **Gera** (mockup/card visual comparativo antes de aprovar) |
| **Tempo para construir e testar (Etapa 5)** | Imediato (horas) | Curto (1 a 2 sessões) | Curto/Médio (1 a 2 sessões como skill; maior se virar tela nova dentro do Gestão Certa) |
| **Custo de manutenção** | Baixo, mas alto risco de abandono na correria | Baixo/Médio (quebra se mudar coluna/exportação) | Baixo se ler direto do Gestão Certa; portais podem mudar layout às vezes |

---

## 2. Detalhamento das opções

### Opção A — Método Manual
- **O que é:** usar `Metodo - Engenheiro de Cardapio Monavi.md` como checklist semanal e registrar o diagnóstico e os testes num documento de acompanhamento.
- **Quando vale a pena:** apenas se você quiser testar 1 ou 2 semanas na mão sem construir nada.
- **Principal limite:** depende de disciplina e tempo livre toda semana; quando a pizzaria aperta, a rotina para.

### Opção B — Planilha Estruturada
- **O que é:** uma planilha com abas por canal, matriz Kasavana & Smith automática, alertas de P0–P3 e controle de testes (7/15/30 dias).
- **Quando vale a pena:** se você quiser ter um painel numérico editável no Excel/Sheets para mexer nos números por conta própria.
- **Principal limite:** não resolve a parte visual (fotos, descrições, destaques, antes vs depois) nem a explicação baseada na base de conhecimento, e ainda exige preencher dados na mão toda semana.

### Opção C — Rotina / Skill com IA integrada aos dados do Gestão Certa
- **O que é:** uma rotina semanal estruturada (skill dedicada do Engenheiro de Cardápio no workspace) que:
  1. Lê os números oficiais do **Gestão Certa** (conferindo status de conciliação e `conferido = 1` em `caixa_pedido_conferencia`, sem retrabalho manual);
  2. Verifica a vitrine e os pontos de higiene nos 3 canais (Cardápio Web, iFood e 99Food — sempre de forma calma e somente leitura);
  3. Aplica o Método da Etapa 3 (Kasavana & Smith + P0–P3 + guardrails);
  4. Entrega o **diagnóstico semanal** com explicação ancorada nas fontes da Etapa 1 + **proposta visual antes/depois** para sua aprovação;
  5. Registra cada teste aprovado e mede o resultado em **7, 15 e 30 dias**.
- **Duas formas de implementar a Opção C:**
  - **C1 — Skill / Rotina com IA no workspace (mais rápida):** constrói e testa 1 ciclo completo em 1–2 sessões, aproveitando o banco/serviço do Gestão Certa para leitura.
  - **C2 — Módulo/tela dentro do próprio Gestão Certa + IA (mais pesada):** exige mexer no frontend/backend do Gestão Certa antes mesmo de rodar o primeiro ciclo semanal.

---

## 3. Recomendação

**Recomendação: Opção C1 (Rotina / Skill com IA no workspace, lendo os dados oficiais do Gestão Certa).**

- **Por quê:** é a única opção que entrega **todo** o Destino Desejado (diagnóstico semanal, explicação com especialistas, proposta visual antes/depois e medição em 7/15/30 dias) com baixo esforço semanal para você e sem o risco de construir uma tela grande dentro do Gestão Certa antes de validar o ciclo real na prática.
- **Evolução natural:** depois de rodar 2 a 4 ciclos semanais e provar o valor da rotina (Etapa 6), se você quiser, os indicadores mais usados podem virar uma tela fixa dentro do Gestão Certa.
- **Decisão registrada [usuario, 01/12/2026]:** Leonardo escolheu a **Opção C2 — Tela/Módulo novo dentro do Gestão Certa + IA**. A Etapa 4 está concluída e a construção começa na Etapa 5.
