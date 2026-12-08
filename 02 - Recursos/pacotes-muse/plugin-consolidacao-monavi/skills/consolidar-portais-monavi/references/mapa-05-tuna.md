# Mapa 05 — Tuna Pagamentos (Pix Online do CardápioWeb)

- **URL:** `https://console.tuna.uy/cardapio-web/cardapio-web/14642/settings/reports` (ou `/transactions`)

## Passo a passo exato

1. Abrir a página de relatórios/transações da Tuna.
2. Filtrar o período cobrindo **`D-1` até `D`** (ou últimos 7 dias) com **`Status = Finalizado`**.
3. Exportar o relatório em **`.csv`** ou **`.xlsx`**.
4. Se o relatório da Tuna já tiver sido importado hoje e não houver novas vendas de `D-1`, confirmar em `E:\Agentes IA Monavi\Planilhas Monavi Entrada\consolidacao.log`.

## Validação e conferência rápida
- O `coletar_downloads_muse.py` detecta automaticamente tanto `.csv` (buscando `"autorizador de pagamento"` ou `"tuna split"`) quanto `.xlsx`.
- A coluna `ID Pedido` começa com o `cw_order_id` do CardápioWeb, permitindo casamento 100% automático.
- A tarifa padrão da Tuna no Pix (`Tuna Split para PIX V8`) é **R$ 0,50 por transação**, já descontada no valor líquido.
