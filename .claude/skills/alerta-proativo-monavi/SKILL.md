---
name: alerta-proativo-monavi
description: "Ative quando o Leonardo pedir 'alerta semanal', 'alerta proativo', 'checar margem e promoções', 'onde estou perdendo dinheiro' ou 'oportunidades 99food', e também nas rotinas semanais agendadas de monitoramento da Pizzaria Monavi. Roda o script determinístico em modo leitura pura e apresenta desvios e Top 3 ações."
---

# Alerta Proativo Monavi (Margem, CMV, Promoções & Insumos)

> Escopo: monitoramento semanal e sob demanda da saúde financeira por canal, pedidos no vermelho, benchmarks da DRE e cotações de insumos. Estritamente **somente leitura**.

## Trava de segurança

- **Nunca** escrever no banco de produção na VPS, **nunca** alterar promoções/preços em portais externos (`iFood`, `99Food`, `CardapioWeb`) e **nunca** executar Pix ou transferências.
- Usar exclusivamente o script local determinístico (que lê cópia temporária isolada e remove o diretório temporário ao final), evitando queries ad-hoc que desperdiçam tokens.

## Processo

1. Descobrir a data de hoje (`AAAA-MM-DD`) e executar no diretório `E:\Agentes IA Monavi`:

```powershell
python "E:\Agentes IA Monavi\02 - Recursos\scripts\alerta_proativo_monavi.py" --modo completo --fonte vps --salvar "E:\Agentes IA Monavi\05 - Trabalho\Inteligencia Proativa Monavi\C - Pronto\Relatorio - Alerta Proativo AAAA-MM-DD.md"
```

2. Ler o relatório salvo e checar na seção **Prova dos Nove & Saúde da Base** se `pendente_vinculo = 0` e quais dias de iFood/99Food ainda aguardam planilha (não tratar dia não liquidado como prejuízo).
3. Anexar um resumo curto (5 a 8 linhas) no diário do dia em `01 - Sistema/Diario/Diario - AAAA-MM-DD.md`.
4. Entregar ao Leonardo:
   - Números reais por canal vs. semana anterior (`CardápioWeb`, `iFood`, `99Food`).
   - Pedidos no vermelho ou margem crítica, peso dos incentivos da loja (principalmente `99Food`) e insumos vencendo `>= 20–30d`.
   - **Top 3 ações recomendadas** para aprovação antes da abertura das 18h.
