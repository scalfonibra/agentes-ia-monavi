# Mapa 03 — Rede (Meu Portal Rede)

- **URL:** `https://meu.userede.com.br/i/relatorio/vendas/#/`

## Passo a passo exato

1. Abrir `https://meu.userede.com.br/i/relatorio/vendas/#/`.
2. Verificar o período no topo (padrão geralmente já cobre os últimos 7 dias, ex.: `30 nov 2026 - 07 dez 2026`, englobando `D-1` e madrugada de `D` até `06:00`). Se não cobrir `D-1` e `D`, ajustar o filtro de data.
3. Clicar no link **`Excel`**:
   - Seletor exato: `a.-Excel` (`<a role="button" aria-label="Excel " class="description -Excel">Excel</a>`).
4. **Segundo passo obrigatório — Modal `exportar em Excel`:**
   - Clicar em `Excel` **não inicia o download direto** — abre o modal `.modal-export-report-excel`.
   - Manter selecionado o radio **`relatório detalhado`** (*visão detalhada venda a venda*).
   - Clicar no botão **`gerar arquivo para baixar`** (`button.rede-button.-secondary[type="submit"]`).
5. **Aguardar fila inferior e clicar em `baixar`:**
   - A página dispara `GET /api/fl2/prd/v1/reports/sales?format=xlsx...` e faz polling em `/api/fl2/prd/v1/downloads/queue`.
   - Em ~5 a 15 segundos aparece o ícone verde (`green_check.svg`) e o botão `<button id="download-start"> baixar </button>` na barra inferior.
   - **PEGADINHA CRÍTICA:** um elemento `<div class="backdrop-target">` pode interceptar cliques por coordenada `(x, y)` no botão `baixar`. Acionar direto no DOM:
     ```js
     document.querySelector('#download-start').click();
     ```
   - O download gera `Rede_Rel_Vendas_<INI>-<FIM>-<UUID>.xlsx`.

## Validação em disco e pegadinhas
- Validar com `openpyxl` (planilha `vendas`, cabeçalho na linha 2: `data da venda`, `hora da venda`, `status da venda`, `valor da venda original`, `modalidade`...) confirmando as vendas de `D-1` (e madrugada de `D`, se houver).
- Vendas passadas no **Voucher Pluxee** na maquininha Rede vêm com taxa MDR = `0` e ficam aguardando a taxa real do extrato da **Pluxee**.
- Vendas de fim de noite (ex.: `23:57`) podem aparecer com status **`em processamento`** na manhã de `D+1` e mudar para `aprovada` na reimportação de `D+2`.
- Pix QR Code gerado na maquininha Rede que também entrou no extrato bancário Itaú pode aparecer como `sem_pedido` se o pedido já tiver sido baixado pelo extrato bancário — conferir antes para não duplicar receita.
