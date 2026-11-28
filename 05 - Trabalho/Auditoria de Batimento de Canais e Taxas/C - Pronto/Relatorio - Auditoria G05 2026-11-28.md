---
tags: trabalho, auditoria, g05, gestao-certa
Data de Criacao: 2026-11-28
Ultima Atualizacao: 2026-11-28
---

# Relatorio de Auditoria — Batimento de Canais, Tempos e Taxas (`G05`)

- **Data da auditoria:** `2026-11-28`
- **Fonte auditada (somente leitura, copia isolada):** `backups-vps-offsite/app_2026-11-28_100045.db.gz` (`SHA-256[:16] = ffc08a0f19356bf4`). Producao nao foi tocada.
- **Janela auditada (8 dias com caixa fechado):** `2026-11-17`, `2026-11-18`, `2026-11-19`, `2026-11-20`, `2026-11-21`, `2026-11-22`, `2026-11-24` e `2026-11-25` (dias `26/11` e `27/11` excluidos por ainda estarem em aberto; `13/11` conferido a parte como referencia).

## Veredito Executivo

**APROVADO (0 erros de calculo no motor do Gestao Certa).**
Todos os modulos auditados (CardapioWeb, CMV, iFood, 99Food nos dias importados, Caixa, Foody e Maquininha Rede) bateram matematicamente sem bugs. Os 3 pontos identificados sao de **processo manual / integracao futura** (nao defeito de calculo) e foram enderecados para a **Etapa 8 (futura)** apos a limpeza de telas (Etapa 6) e estruturacao da mentoria/automacoes (Etapa 7).

## 1. Resumo por Canal (8 dias fechados — pedidos validos, `eh_lanche_equipe = 0`)

| Canal | Pedidos | Total Bruto (R$) | CMV Completo | Pendencias CMV |
|---|---:|---:|---:|---:|
| 99Food (`food99`) | 171 | 10.726,92 | 171 | 0 |
| Catalogo (`catalog`) | 114 | 7.000,70 | 114 | 0 |
| iFood (`ifood`) | 77 | 3.908,41 | 77 | 0 |
| Portal (`portal`) | 19 | 967,00 | 19 | 0 |
| WhatsApp Ext. (`whatsapp_extension`) | 9 | 440,00 | 9 | 0 |
| **Total** | **390** | **23.043,03** | **390 (100%)** | **0** |

- **Separacao Lanche da Equipe vs. Fiado Colaborador:** validada no codigo (`cw_service.py`, `caixa_service.py`, `equipe_service.py`). Lanche gratuito (`cliente = "Pizzaria Monavi"` / `eh_lanche_equipe = 1`) fica fora do caixa e nao gera desconto individual.

## 2. Batimento dos Canais e Caixa

- **iFood:** `77/77` pedidos casados `1:1` (`100%`). No dia `25/11`, `3` pedidos (`#9`, `#26`, `#29`) estao `pendente` apenas porque o Excel foi puxado em `26/11` antes da liquidacao pelo iFood.
- **99Food:** `100%` casado nos dias com relatorio importado (`17/11` `15/15`, `18/11` `15/15`). Faltam importar relatorios manuais dos dias `20/11`, `21/11` e `25/11`.
- **Conferencia de Caixa:** `110/110` fatias conferidas nos 8 dias fechados (`0` pendentes). No dia `13/11` (referencia citada pelo Leonardo), confirmados os 2 pedidos diretos sem linha de conferencia (`#20` R$ 47,00 e `#39` R$ 54,00).
- **Tempos de Entrega (Foody):** `382` entregas auditadas nos 8 dias, `0` tempos negativos ou corrompidos; media entre coleta e entrega variou de `6,5 min` a `19,9 min`.

## 3. Taxas da Maquininha Rede (`42` transacoes)

- **Exatidao matematica:** `0` divergencias (`Bruto - Taxa = Liquido` exato em todas as vendas de debito/credito: `0,90%` debito, `3,07%` credito).
- **8 transacoes sem pedido vinculado (`20/11` a `24/11`):** ocorrencias normais de pagamento na porta com troca de forma de pagamento ou valor com gorjeta/acrescimo (ex.: pedido de R$ 57,00 pago em R$ 60,00 no debito em `24/11`).
- **Voucher Pluxee (`25/11`, R$ 55,00):** passa na maquininha Rede com taxa `0,00` e liquido `None`, pois a taxa real e cobrada pela propria Pluxee em portal separado.

## 4. Itens Enderecados para a Etapa 8 (Futura — Automacoes de Portais e Conciliacao)

1. Importacao automatizada (somente leitura) dos relatorios da **99Food**, **iFood**, **Rede** e **Pluxee** (incluindo taxa real de vouchers Pluxee).
2. Fluxo facilitado no Gestao Certa para vincular transacoes de maquininha com diferenca de gorjeta/acrescimo (ex.: R$ 60,00 em pedido de R$ 57,00).
