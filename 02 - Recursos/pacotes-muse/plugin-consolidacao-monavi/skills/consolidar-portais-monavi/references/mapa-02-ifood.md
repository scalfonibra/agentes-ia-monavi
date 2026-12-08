# Mapa 02 — iFood (Portal do Parceiro + Fallback Gmail Operacional)

- **URL principal:** `https://portal.ifood.com.br/orders`
- **URL Central de Relatórios:** `https://portal.ifood.com.br/reports-for-merchant/?tab=1`
- **E-mail operacional da loja (fallback oficial):** `pizzariamonavi@gmail.com` (`https://mail.google.com/mail/u/0/#inbox`)

## Passo a passo exato

1. Abrir `https://portal.ifood.com.br/orders` (renderiza dentro de micro-frontend/iframe — usar árvore de acessibilidade / `aria-ref` se o seletor CSS no topo não achar).
2. Clicar no botão **`Exportar`** (canto superior direito da lista de pedidos).
3. No painel lateral **`Exportação de relatório`**:
   - Conferir loja `Esta loja` (`Pizzaria Monavi`) e período padrão (últimos 30 dias cobrindo `D-2` e `D-1`).
   - Manter **`Personalizado`** com **`Padrão (20/20 Campos)`** selecionado.
   - Clicar em **`Gerar relatório`**.
4. Confirmar o alerta:
   `"Relatório criado com sucesso! Faça o download do documento na Central de Relatórios ou verifique seu e-mail no endereço pizzariamonavi@gmail.com"`.
5. **Tentativa 1 — Central de Relatórios:**
   - Clicar em **`Ver em central de relatórios`** (`/reports-for-merchant/?tab=1`). Se a tabela `Relatórios exportados` listar o arquivo, baixar por lá.
6. **Tentativa 2 — Fallback validado via Gmail da loja (`pizzariamonavi@gmail.com`):**
   - *Motivo:* em várias contas, `/reports-for-merchant/?tab=1` retorna `AxiosError 403` e deixa a tabela vazia, mas o e-mail chega em ~30 segundos em `pizzariamonavi@gmail.com`.
   - Abrir `https://mail.google.com/mail/u/0/#inbox` (somente se já estiver autenticado como `pizzariamonavi@gmail.com`; nunca usar Gmail pessoal do Leonardo).
   - Abrir o e-mail mais recente de **`naoresponder@ifood.com.br`** com assunto **`relatório de pedidos`**.
   - Extrair o `href` do botão **`Baixar relatórios`** (`https://relatorios.ifood.com.br/merchant-kpis-export/portal-parceiro-relatorio-pedidos/...`).
   - **PEGADINHA CRÍTICA DO FORMATO:** a URL termina em `.zip`, mas os bytes baixados são um **`.xlsx` direto** (contém `xl/workbook.xml`, `xl/worksheets/sheet1.xml`, `[Content_Types].xml`, sem `.xlsx` interno).
   - Salvar diretamente com extensão **`.xlsx`** em `E:\Agentes IA Monavi\Planilhas Monavi Entrada\relatorio-pedidos_ifood_<DATA_INI>_<DATA_FIM>.xlsx` (ou usar `coletar_downloads_muse.py --url-ifood "<URL>" --so-coletar`, que já detecta e salva como `.xlsx`).

## Validação em disco e pegadinhas
- **NUNCA abrir o `.xlsx` do iFood com `openpyxl(..., read_only=True)`:** o XML gerado pelo iFood não grava a tag `<dimension>`, então `read_only=True` lê apenas 1 linha. Sempre usar `openpyxl.load_workbook(..., data_only=True)` sem `read_only`.
- **Liquidação D+2 (`A Faturar`):** pedidos concluídos à noite (geralmente após ~`19:45`/`21:00`) vêm com `STATUS FINAL = CONCLUIDO` mas `VALOR LIQUIDO (R$)` em branco em `D+1`. Isso é normal — ao reimportar o relatório no dia seguinte (`D+2`), o Gestão Certa atualiza todos os líquidos automaticamente.
- **Pluxee no app iFood:** pedidos pagos no app com Vale Refeição/Alimentação Pluxee aparecem no iFood com líquido negativo (desconto da comissão/taxas) e o bruto entra no extrato da **Pluxee** com `Rede Captura = MPAL`.
