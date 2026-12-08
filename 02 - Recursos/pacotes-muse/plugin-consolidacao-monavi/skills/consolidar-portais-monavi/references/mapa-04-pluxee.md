# Mapa 04 — Pluxee (Alimentação + Refeição — Flutter Web)

- **URL:** `https://estabelecimentos.pluxee.com.br/merchant/frontend-portal-merchant/estabelecimentos/area-logada/extratos/extrato-de-pagamentos`

## Passo a passo exato (Flutter Web)

1. A interface é **Flutter Web** (`<canvas>`). Antes de tentar ler botões, garantir que a árvore de acessibilidade esteja ativa clicando em `flt-semantics-placeholder` (ou usar snapshot de acessibilidade / `aria-ref`).
2. Na aba **`Consultar Extrato`**, baixar **OS DOIS produtos separadamente** (janela padrão de 30 dias até hoje `D`, ex.: `07/11/2026 - 07/12/2026`):

   ### A) `PLUXEE ALIMENTACAO`
   - Selecionar o produto **`PLUXEE ALIMENTACAO`** no filtro.
   - Clicar no checkbox do cabeçalho da tabela (seleciona todas as datas do período, incluindo linhas `Em Processamento` e `Pago`).
   - Clicar no botão **`Download`** (que habilita após marcar ao menos 1 linha).
   - No modal de confirmação, clicar em **`Ir para Arquivos solicitados`**.
   - Na tabela **`Arquivos solicitados`**, clicar no ícone de download da **linha 1** (data de solicitação = hoje `D`).

   ### B) `PLUXEE REFEICAO`
   - Clicar na aba **`Consultar Extrato`**.
   - Trocar o produto para **`PLUXEE REFEICAO`**.
   - Marcar o checkbox do cabeçalho → clicar em **`Download`** → **`Ir para Arquivos solicitados`** → clicar no ícone de download da **linha 1** (o mais recente de hoje `D`).

## Validação em disco e regras de importação
- Validar ambos os `.xlsx` com `openpyxl`: confirmar linha 8 (`Produto`: `PLUXEE ALIMENTACAO` em um e `PLUXEE REFEICAO` no outro) e linha 9 (`Filtro selecionado`).
- **Regra crítica de `EM PROCESSAMENTO` vs `ANTECIPADO`:**
  - Extratos de 30 dias trazem transações antigas já `PAGO` (`TOTAL LÍQUIDO > 0`) junto com transações de ontem/hoje em `EM PROCESSAMENTO`. O Gestão Certa **aceita** esses arquivos e atualiza as linhas já liquidadas.
  - Somente arquivos que tenham **`TOTAL LÍQUIDO = 0`** (100% `ANTECIPADO` / `NÃO PAGOS*`, sem taxa apurável) são recusados (`HTTP 400`) e devem ir para `Planilhas Monavi Entrada\Pluxee_Agendados\` (o script `coletar_downloads_muse.py` já faz essa triagem automaticamente).
- Conferência de origem na coluna **`Rede Captura`**:
  - `REDE` = voucher passado na maquininha Rede da pizzaria/entregador.
  - `MPAL` = voucher pago online dentro do app (iFood / 99Food).
