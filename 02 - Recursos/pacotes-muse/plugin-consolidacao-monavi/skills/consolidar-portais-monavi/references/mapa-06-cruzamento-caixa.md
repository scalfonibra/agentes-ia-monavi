# Mapa 06 — Cruzamento Fino Pedido a Pedido (Horário Real da Entrega)

Após rodar `scripts/coletar_downloads_muse.py --verificar` e `scripts/verificar_consolidacao_dia.py --dia-alvo <D-1> --auditar-vps --dias <D-2>,<D-1>`, usar este roteiro para explicar toda pendência restante ao Leonardo.

## Regra de Ouro: Horário da Entrega ≠ Horário do Pedido

- Um pedido criado às `19:00` pode sair às `19:30` e ser cobrado na porta às `19:40`.
- Sempre cruzar usando a janela real da entrega em `despacho_paradas` + `despacho_viagens`:
  - **`[chegou_em - 2 min, entregue_em + 5 min]`** junto com o entregador (`entregador_id`) e o campo `forma_pagamento_cobrada`.

## Padrões Clássicos de Divergência (checar antes de perguntar ao Leonardo)

1. **Troca de modalidade pelo entregador:**
   - Exemplo real: pedido lançado no CW como `food_voucher` ou `money`, mas cobrado na entrega em `cartao_debito` ou `pix`.
   - Procurar venda solta (`sem_pedido`) na `maquininha_vendas` (Rede) com **mesmo valor** dentro de `[chegou_em - 2 min, entregue_em + 5 min]`.
2. **Venda Rede `em processamento` + Pix `expirado` no mesmo minuto:**
   - Cliente tenta Pix no balcão (expira) e passa débito/crédito segundos depois; o débito de fim de noite fica `em processamento` até `D+2`.
3. **Vouchers Pluxee (`aguardando taxa real`):**
   - Vinculados à Rede com taxa `0` enquanto na Pluxee estão `EM PROCESSAMENTO`. Confirmar o `Nº de Autorização` no extrato `PLUXEE ALIMENTACAO` / `PLUXEE REFEICAO` e aguardar virar `PAGO`.
4. **Maquininha Ton (`Galego` / `Lourdes`):**
   - Pedido de delivery em cartão (`credit_card` / `debit_card`) ausente na Rede e na Tuna → sinalizar com nome do motoboy e horário exato da entrega para conferência nos comprovantes Ton.
5. **Duplicidade Pix Rede × Extrato Bancário Itaú:**
   - Quando um Pix QR passado na maquininha Rede já foi conciliado no pedido via extrato bancário (`PIX QRS ...`), a linha correspondente na Rede fica `sem_pedido` — sinalizar para **não duplicar** receita.
6. **Dinheiro físico (`money`) e Fiado (`debt_book`):**
   - Retiradas em dinheiro vão para conferência física no envelope do caixa.
   - Fiados de colaboradores (`debt_book`, `eh_lanche_equipe = 0`) entram no controle de fiados; lanche interno da equipe (`eh_lanche_equipe = 1`, cliente `Pizzaria Monavi`) **não** entra em receita.
7. **Vendas avulsas na maquininha (`sem_pedido`):**
   - Valores pequenos ou sem pedido no CW (ex.: bebida/adicional no balcão) devem ser listados com hora, modalidade, NSU e valor para confirmação do Leonardo.

## Segurança
- Nunca executar escrita direta em `monavi_novo.db` na VPS. Todas as auditorias SQL são estritamente `?mode=ro`.
