---
name: conferir-caixa-diario
description: >-
  Executa o fechamento e a conciliação diária de caixa da Pizzaria Monavi no
  Gestão Certa: baixa os relatórios de D-1 (+ madrugada de D) nos 5 portais
  (99Food, iFood, Rede, Pluxee Alimentação/Refeição e Tuna), valida os
  arquivos em disco, consolida sem gastar tokens via Planilhas Monavi Entrada,
  valida o gate fail-closed via API/VPS (somente leitura) e cruza pedido a pedido
  por valor, modalidade e horário real de entrega (detectando trocas de forma
  de pagamento pelos entregadores e pagamentos divididos). Use sempre que o
  Leonardo pedir "iniciar consolidação", "iniciar relatórios do dia",
  "puxar relatório do dia", "conferir caixa", "fechar caixa",
  "baixar relatórios dos portais" ou "conciliar pagamentos do dia".
---

# Conferir Caixa Diário (5 Portais + Gate Fail-Closed + Cruzamento por Entrega)

## Quando usar (e quando não usar)

- **Ativa quando:** o Leonardo pedir **"iniciar consolidação"**, **"iniciar relatórios do dia"**, **"puxar relatório do dia"**, **"conferir caixa"**, **"fechar caixa"** ou conciliar pagamentos do dia.
- **Não ativa quando:** o pedido for apenas apurar ranking de GPS / folha de entregadores / CMV técnico (usar `fechamento-diario-monavi`) ou auditar estrutura de campos/itens entre CardápioWeb e portais (usar `conciliacao-pedidos-monavi`).
- **Pluggy fora da automação:** nunca abrir, acessar ou solicitar login no Pluggy nem no Gmail pessoal do Leonardo. Quando precisar cruzar extrato bancário, o próprio Leonardo aciona **Sincronizar** direto em `Financeiro -> Extrato` no Gestão Certa.

## Regra de Ouro do Corte Operacional (`18:00` às `06:00`)

A Pizzaria Monavi abre às `18:00` e encerra o `dia_operacional` às **`06:00` da manhã seguinte**. Pedidos feitos às `23:30` frequentemente são entregues e cobrados na maquininha entre `00:00` e `01:30` do dia civil seguinte (`D`).

```
SE baixando relatórios de um dia operacional D-1 (ex.: hoje é dia 07, conferindo dia 06):
  incluir sempre D-2, D-1 e D quando aplicável nos filtros por data civil (99Food, Rede, Pluxee e Tuna)
SENAO:
  risco de perder vendas passadas na maquininha ou concluídas após meia-noite
```

---

## Rotina Automática Fail-Closed (`"iniciar consolidação"` / `"iniciar relatórios do dia"`)

Ao receber **"iniciar consolidação"** (ou **"iniciar relatórios do dia"** / **"puxar relatório do dia"**), o agente executa **tudo de ponta a ponta** no navegador compartilhado do T3 (`preview_*`, perfil `default`) e pelos scripts locais — nunca pedindo ao Leonardo para clicar em downloads manuais (só pedir ajuda se uma sessão estiver deslogada/com 2FA).

### Regras operacionais obrigatórias do navegador T3
- **Abas:** verificar `preview_status`. Se alguma aba não existir ou pertencer a outro contexto, abrir com `preview_open(profileId="default", open=false, reuseExistingTab=false)`. **Ao terminar, fechar todas as abas abertas com `t3_preview_close`.**
- **Iframes e seletores seguros:** sempre usar `preview_snapshot` + `locator="aria-ref=..."` (nunca supor que `document.querySelectorAll` no topo acessa elementos dentro de `<iframe>`).
- **Retry automático (até 3 tentativas):** se um clique, solicitação de relatório ou download falhar ou não aparecer em disco no tempo esperado, tentar até 3 vezes diagnosticando toast/modal/requisição antes de reportar erro.
- **Validação em disco antes de consolidar:** todo arquivo baixado deve ser inspecionado com Python (`openpyxl` ou `zipfile` + `openpyxl`) confirmando conteúdo e datas esperadas antes de mover para importação. *(Lembrete: UUIDs em `C:\Users\Home\.t3\userdata\server-browser\downloads\` não têm extensão no nome — ler com `openpyxl.load_workbook(io.BytesIO(open(fp, 'rb').read()), data_only=True)` **sem `read_only=True`**.)*

---

## Ordem Otimizada de Coleta nos 5 Portais

### Passo 1 — Enfileirar 99Food PRIMEIRO (`https://merchant.99app.com/pt-BR/manager/report`)
*(A fila do servidor da 99Food costuma levar **5 a 12 minutos**; enfileirando primeiro, ela processa em paralelo enquanto você baixa os outros 4 portais.)*
1. Aba **Configuração do relatório** → **Dados do pedido**.
2. **Selecionar lojas** → marcar `Todas as lojas` (`Pizzaria Monavi`) → **Confirmar**.
3. **Configuração de métricas de dados** → marcar **Selecionar tudo** em *Métricas personalizadas* (garante `Forma de pagamento`, `Receita de vendas`, `Receita real da loja`, taxas e entregas).
4. **Selecionar datas (`D-2` a `D-1`) — NÃO usar digitação simples:** o datepicker Vue (`pb-date-range-picker`) limpa valores digitados no `blur`.
   - Clicar em `.pb-date-editor.pb-range-editor` para abrir `.pb-picker-panel`.
   - Clicar diretamente nos dias `D-2` e `D-1` válidos (`td.available`, sem `prev-month`/`next-month`/`disabled`) dentro de `.pb-picker-panel__content.is-left`.
   - Confirmar via DOM que os dois `input.pb-range-input` têm `D-2` e `D-1` e que o botão **Criar tarefa de relatório** está habilitado.
5. Clicar em **Criar tarefa de relatório** → confirmar modal `"Gerando..."` (clicar em **Ver**).
- **Pegadinha conhecida:** a 99Food agrupa pedidos pelo `Horário da conclusão` civil e bloqueia a seleção do dia corrente `D`; pedidos entregues após `00:00` entram no fechamento de `D+1`.

### Passo 2 — iFood (`https://portal.ifood.com.br/orders` + fallback Gmail da loja)
1. Abrir `https://portal.ifood.com.br/orders`.
2. Clicar em **Exportar** (`Relatório personalizado`, janela padrão cobrindo os últimos 30 dias até `D-1`) → clicar em **Gerar relatório**.
   - Se **Central de Relatórios** (`https://portal.ifood.com.br/reports-for-merchant/?tab=1`) exibir o arquivo pronto, baixar por lá.
3. **Fallback oficial validado (quando `reports-for-merchant/?tab=1` retorna 403 / tabela vazia):**
   - Abrir em segundo plano `https://mail.google.com/` no perfil `default` (conta operacional da loja `pizzariamonavi@gmail.com`).
   - Abrir o e-mail mais recente de `naoresponder@ifood.com.br` com assunto `relatório de pedidos` e extrair o link assinado de **Baixar relatórios** (`relatorios.ifood.com.br/merchant-kpis-export/...`).
   - **Atenção:** o link assinado do iFood vem com extensão `.zip` na URL, mas os bytes são um `.xlsx` direto (`xl/workbook.xml`, `xl/worksheets/sheet1.xml`). Salvar em `E:\Agentes IA Monavi\Planilhas Monavi Entrada\relatorio-pedidos_ifood_<DATA_INI>_<DATA_FIM>.xlsx` com extensão `.xlsx`.
4. **Pegadinhas conhecidas:**
   - O XML do iFood não grava `<dimension>` (`read_only=True` lê só 1 linha; **nunca usar `read_only=True`**).
   - Pedidos concluídos após ~`21:00` podem vir sem `VALOR LIQUIDO (R$)` em `D+1`; ao reimportar em `D+2`, o Gestão Certa atualiza os líquidos automaticamente.
   - Pagamentos no app com **Pluxee** aparecem no iFood com líquido negativo (desconto das taxas do canal) e valor bruto na Pluxee com `Rede Captura = MPAL`.

### Passo 3 — Rede (`https://meu.userede.com.br/i/relatorio/vendas/#/`)
1. Garantir que o período inclua **`D-1` e `D`** (`30 dias` / últimos dias cobrindo até `D` às `06:00`).
2. Clicar em `a.-Excel` (`Excel`).
3. **Segundo passo obrigatório no modal `exportar em Excel`:** manter **relatório detalhado** selecionado e clicar em **gerar arquivo para baixar** (dispara `GET /api/fl2/prd/v1/reports/sales?format=xlsx...` e abre a fila inferior).
4. Aguardar o ícone verde (`green_check.svg`) e o botão `<button id="download-start">baixar</button>`. Se um `.backdrop-target` interceptar cliques por coordenada, acionar `document.querySelector('#download-start').click()` no DOM.
5. **Pegadinha conhecida:** compras no **Voucher Pluxee** passadas na maquininha Rede vêm com `taxa MDR = 0` na Rede e ficam aguardando o extrato da Pluxee.

### Passo 4 — Pluxee (`https://estabelecimentos.pluxee.com.br/merchant/frontend-portal-merchant/estabelecimentos/area-logada/extratos/extrato-de-pagamentos`)
1. Aplicação **Flutter Web**: interagir via `aria-ref` (`preview_snapshot` / `preview_act`), começando pelo `flt-semantics-placeholder` se a árvore semântica estiver oculta.
2. Em **Consultar Extrato**, baixar **OS DOIS produtos** separadamente (período de 30 dias até `D`, ex.: `07/11/2026 - 07/12/2026`):
   - **PLUXEE ALIMENTACAO**: marcar checkbox do cabeçalho (selecionar todas as linhas) → **Download** → ir para **Arquivos Solicitados** → baixar a linha 1 (`XLSX` de hoje).
   - Voltar para **Consultar Extrato**, trocar produto para **PLUXEE REFEICAO**: marcar todas as linhas → **Download** → **Arquivos Solicitados** → baixar a linha 1 (`XLSX` de hoje).
3. **Regra do `coletar_downloads_t3.py`:** planilhas com `TOTAL LÍQUIDO > 0` (mesmo com lançamentos recentes em `EM PROCESSAMENTO`) são enviadas para importação e atualizam linhas já liquidadas no Gestão Certa; apenas arquivos sem nenhum líquido apurável (`100% ANTECIPADO`, HTTP 400 esperado) são movidos automaticamente para `Planilhas Monavi Entrada\Pluxee_Agendados\`.

### Passo 5 — Tuna Pagamentos (`https://console.tuna.uy/cardapio-web/cardapio-web/14642/settings/reports` ou `/transactions`)
1. Filtrar **`D-1` a `D`** (`Status = Finalizado`) e exportar `.csv` ou `.xlsx`.
2. Se já importado no mesmo dia operacional e sem novos lançamentos, confirmar `maquininha_importacoes` / `consolidacao.log`. O `coletar_downloads_t3.py` auto-detecta tanto `.csv` (`Autorizador de Pagamento` / `Tuna Split`) quanto `.xlsx`.

### Passo 6 — Voltar à 99Food e baixar `.zip` pronto
1. Recarregar `https://merchant.99app.com/pt-BR/manager/report` → abrir aba **Baixar relatório** → verificar a linha da tarefa criada no Passo 1 com status **Concluído**.
2. Clicar em **Baixar** (ou capturar a URL assinada `img1.didiglobal.com/static/soda_private_m/...` via `networkEntries`/`preview_status` e baixar com `coletar_downloads_t3.py --url-99 "<URL>" --so-coletar`).
3. Validar `.zip` com Python (`zipfile` + `openpyxl`) confirmando pedidos de `D-2` e `D-1`.

---

## Etapa 2 — Consolidar e Validar Gate Fail-Closed (Obrigatório)

1. Coletar todos os arquivos baixados (ajustar `--minutos` para cobrir o início da sessão, ex.: `--minutos 180`), mover para `Planilhas Monavi Entrada\`, importar via API e validar:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_downloads_t3.py" --minutos 180 --verificar
   ```
2. Conferir as últimas 30 linhas de `E:\Agentes IA Monavi\Planilhas Monavi Entrada\consolidacao.log` garantindo **`0 erro(s)`** e `[OK]` em todos os portais. Se houver arquivo em `Erro/`, ler o `.erro.txt` e corrigir antes de continuar.
3. Fechar **todas** as abas abertas com `t3_preview_close`.
4. Rodar a auditoria completa (estritamente `?mode=ro` na VPS):
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\verificar_consolidacao_dia.py" --dia-alvo <D-1> --auditar-vps --dias <D-2>,<D-1>
   ```
   *(Atalho manual para o Leonardo em 1 clique: `E:\Agentes IA Monavi\02 - Recursos\scripts\Verificar_Consolidacao_Hoje.bat`.)*
5. **Trava fail-closed:** **NUNCA declarar consolidação concluída** se `verificar_consolidacao_dia.py` retornar código != `0` (`dias_faltantes` não vazio para `ifood`, `food99` ou `rede`).

---

## Etapa 3 — Cruzamento Fino Pedido a Pedido (Horário Real da Entrega)

Para todo pedido de `D-1` (e pendentes de `D-2`) que ficar sem conciliação automática ou com divergência:

1. **Nunca cruzar apenas pelo horário de criação do pedido (`created_at`):**
   - Um pedido criado às `19:00` ou `20:50` pode sair para entrega às `21:30` e ser cobrado na porta às `21:42`–`22:25`.
   - Buscar sempre a janela real da entrega em `despacho_paradas` + `despacho_viagens` (`saida_em`, `chegou_em`, `entregue_em`, `entregador_id` e `forma_pagamento_cobrada`).
2. **Padrões clássicos de divergência para investigar antes de perguntar ao Leonardo:**
   - **Troca de modalidade pelo entregador (com ou sem marcação no app):** pedido era `Pix` ou `Dinheiro` no CardápioWeb, mas o cliente pagou no `Débito` ou `Crédito` (ou vice-versa). Procurar venda de **mesmo valor** na `maquininha_vendas` (Rede) ou nos comprovantes Ton (`Galego` / `Lourdes`) dentro da janela `[chegou_em - 2 min, entregue_em + 5 min]` daquele entregador, verificando ambiguidade.
   - **Pagamento dividido / combinado:** ex.: `R$ 48,70 + R$ 10,00`, ou parte Rede + parte Pix/Dinheiro.
   - **Lanche gratuito da equipe vs. Fiado de colaborador:** `eh_lanche_equipe = 1` (Pizzaria Monavi) não entra em receita; `eh_lanche_equipe = 0` (`debt_book`) entra como fiado de colaborador.
   - **Reenvios manuais (`#NN-R`, R$ 0,00):** reposição de item faltante no Despacho; validar `total_centavos = 0`.
   - **Vouchers Pluxee recentes (`EM PROCESSAMENTO`):** conferir `Rede Captura = REDE` vs `MPAL` (app iFood) e número de autorização nos `.xlsx` da Pluxee.
3. **Segurança e alçada:**
   - Banco de produção (`monavi_novo.db`) lido **sempre em `?mode=ro`** durante auditorias. Nunca executar `INSERT/UPDATE/DELETE` direto no banco de produção sem solicitação explícita.
   - Qualquer baixa manual no ERP ou diferença física de dinheiro/Ton/fiado deve ser apresentada objetivamente ao Leonardo para decisão/conferência no painel do Gestão Certa.

---

## Verificação antes de entregar

- [ ] Os 5 portais de `D-1` (+ madrugada `D`) foram baixados, validados em disco e consolidados sem erros não explicados (`0 erro(s)` no lote atual).
- [ ] `verificar_consolidacao_dia.py --dia-alvo <D-1> --auditar-vps --dias <D-2>,<D-1>` retornou **código 0** (`dias_faltantes = []`).
- [ ] Todas as abas abertas pelo agente foram fechadas (`t3_preview_close`).
- [ ] Nenhum pedido direto aberto ficou sem cruzamento de valor + janela de entrega (`saida_em` / `chegou_em` / `entregue_em`) e divergências reais foram listadas de forma direta para o Leonardo.
