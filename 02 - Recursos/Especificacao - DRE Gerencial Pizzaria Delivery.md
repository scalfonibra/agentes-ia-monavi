---
tags: dre, financeiro, especificacao, gestaocerta
Data de Criacao: 2026-12-01
Ultima Atualizacao: 2026-12-01
---

# ESPECIFICAÇÃO COMPLETA — DRE GERENCIAL (PIZZARIA DELIVERY)

## CONTEXTO DA OPERAÇÃO
- Negócio: Pizzaria 100% delivery (EPP no Simples Nacional).
- Canais de venda: Cardápio Web (canal próprio), iFood e 99Food.
- Objetivo: Estruturar plano de contas, cálculos, análise vertical e alertas automáticos de margem sem distorção contábil ou mistura entre DRE e Fluxo de Caixa.

## 1. REGRAS OBRIGATÓRIAS DE CÁLCULO (NÃO QUEBRAR)
1. **Regime de Competência:** A receita entra na data do pedido e a despesa no mês de consumo/competência, independentemente de quando o dinheiro entra ou sai da conta bancária.
2. **Análise Vertical em Todas as Linhas:** Exibir valor em **R$** e **%** sobre a **Receita Operacional Bruta (100%)** (e também destacar a % das margens sobre a Receita Líquida).
3. **CMV Real (nunca usar compras do mês como CMV):** Usar Ficha Técnica ou `CMV = Estoque Inicial + Compras do Período - Estoque Final`.
4. **Pró-labore != Distribuição de Lucros:** Salário fixo dos sócios entra em **Despesas com Pessoal**. Retiradas extras ficam no bloco final fora da DRE (Distribuição de Lucros).
5. **Imposto (DAS) != Contabilidade:** DAS entra em **Deduções da Receita Bruta**. Honorários contábeis entram em **Despesas Fixas**.
6. **Provisões Mensais (1/12):** Provisionar mensalmente 1/12 de 13º salário, férias, encargos, alvarás, seguros e taxas anuais.
7. **Fluxo de Caixa != DRE:** Empréstimos, financiamentos, CAPEX (equipamentos/reformas) e distribuição de lucros NÃO alteram o Lucro Líquido Operacional; ficam isolados no bloco final.

## 2. ESTRUTURA LINHA A LINHA DA DRE
- **(+) 1. RECEITA OPERACIONAL BRUTA (100%):** 1.1 Canal Próprio, 1.2 iFood, 1.3 99Food, 1.4 Taxas de Entrega Cobradas do Cliente.
- **(-) 2. DEDUÇÕES DA RECEITA BRUTA:** 2.1 Cancelamentos/Estornos/Cupons Loja, 2.2 DAS (Simples Nacional), 2.3 Comissões/Taxas Marketplaces, 2.4 Taxas de Meios de Pagamento (Rede/Tuna/PIX).
- **(=) 3. RECEITA OPERACIONAL LÍQUIDA:** `(1) - (2)`.
- **(-) 4. CUSTOS VARIÁVEIS DIRETOS:** 4.1 CMV Insumos/Alimentos, 4.2 CMV Bebidas/Sobremesas, 4.3 CMV Embalagens/Descartáveis, 4.4 Entregas Variáveis (motoboys), 4.5 Gás de Cozinha (GLP).
- **(=) 5. MARGEM DE CONTRIBUIÇÃO:** `(3) - (4)`.
- **(-) 6. DESPESAS COM PESSOAL (CMO):** 6.1 Salários/Diárias/Extras, 6.2 Encargos + Provisão 1/12 13º/Férias, 6.3 Benefícios/Alimentação Equipe, 6.4 Entregadores Fixos, 6.5 Pró-labore.
- **(-) 7. DESPESAS FIXAS E ADMINISTRATIVAS:** 7.1 Ocupação (Aluguel/IPTU/Cond.), 7.2 Utilidades (Energia/Água/Internet), 7.3 Sistemas/Tecnologia, 7.4 Serviços Profissionais (Contabilidade/Jurídico), 7.5 Marketing/Aquisição (Ads), 7.6 Manutenção/Limpeza/Utensílios, 7.7 Despesas Anuais Rateadas (1/12).
- **(=) 8. RESULTADO OPERACIONAL (EBITDA):** `(5) - (6) - (7)`.
- **(+/-) 9. RESULTADO FINANCEIRO:** 9.1 (+) Rendimentos/Juros Recebidos, 9.2 (-) Tarifas Bancárias/Boletos/Juros/Multas.
- **(=) 10. RESULTADO LÍQUIDO DO EXERCÍCIO:** `(8) +/- (9)`.

## 3. BLOCO EXTRA — FORA DA DRE OPERACIONAL (CONCILIAÇÃO DE CAIXA)
- (-) Investimentos (CAPEX), (-) Amortização Empréstimos/Financiamentos, (-) Distribuição de Lucros -> (=) Geração Líquida de Caixa no Período.

## 4. MAPEAMENTO PARA GRUPOS DO GESTÃO CERTA
- **Despesas Operacionais:** Bloco 2 (DAS, taxas), Bloco 4 (CMV, gás, entregas variáveis), Marketing/Ads (7.5) e Manutenção/Limpeza (7.6).
- **Despesas de Pessoal:** Bloco 6 completo (inclui Pró-labore).
- **Despesas Fixas:** 7.1, 7.2, 7.3, 7.4 e 7.7.
- **Resultado Financeiro:** Bloco 9.
- **Fora da DRE (Sócios & Empréstimos):** Bloco Extra completo.

## 5. BENCHMARKS E ALERTAS AUTOMÁTICOS
- **CMV:** saudável `28%–35%` (crítico `> 40%`).
- **Margem de Contribuição:** saudável `55%–70%`.
- **CMO (Pessoal + Pró-labore):** saudável `20%–30%`.
- **Resultado Operacional:** saudável `10%–20%`.
- **Lucro Líquido:** saudável `8%–15%`.
