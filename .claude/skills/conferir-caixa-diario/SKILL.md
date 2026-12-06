---
name: conferir-caixa-diario
description: >-
  Executa o fechamento e a conciliação diária de caixa da Pizzaria Monavi no
  Gestão Certa: baixa os relatórios de D-1 (+ madrugada de D) nos 5 portais
  (iFood, 99Food, Rede, Pluxee Alimentação/Refeição e Tuna), consolida sem
  gastar tokens via Planilhas Monavi Entrada, sincroniza as 3 contas no Pluggy e
  cruza pedido a pedido por valor, modalidade e horário real de entrega
  (detectando trocas de forma de pagamento pelos entregadores e pagamentos
  divididos). Use quando o Leonardo pedir "conferir caixa", "fechar caixa",
  "baixar relatórios dos portais" ou "conciliar pagamentos do dia".
---

# Conferir Caixa Diário (5 Portais + Pluggy + Cruzamento por Horário de Entrega)

## Quando usar (e quando não usar)

- **Ativa quando:** o pedido for baixar relatórios financeiros/pedidos dos 5 portais, consolidar no Gestão Certa, atualizar extrato via Pluggy ou investigar pagamentos em aberto / divergências de modalidade no fechamento de caixa.
- **Não ativa quando:** o pedido for apenas apurar ranking de GPS / folha de entregadores / CMV técnico (usar `fechamento-diario-monavi`) ou auditar estrutura de campos/itens entre CardápioWeb e portais (usar `conciliacao-pedidos-monavi`).

## Regra de Ouro do Corte Operacional (`18:00` às `06:00`)

A Pizzaria Monavi abre às `18:00` e encerra o `dia_operacional` às **`06:00` da manhã seguinte**. Pedidos feitos às `23:30` frequentemente são entregues e cobrados na maquininha entre `00:00` e `01:30` do dia civil seguinte (`D`).

```
SE baixando relatórios de um dia operacional D-1 (ex.: hoje é dia 06, conferindo dia 05):
  incluir sempre D-1 e D nos filtros por data civil (Rede, Tuna e 99Food quando disponível)
SENAO:
  risco de perder vendas passadas na maquininha ou concluídas após meia-noite
```

---

## Modo Econômico (Subagente Leve — `gemini-4-hydrogen` / `low`)

Quando o Leonardo pedir **"puxar relatório do dia"** (ou baixar e consolidar os 5 portais):
- **NÃO fazer Pluggy** (o Leonardo atualiza o Pluggy manualmente).
- **NÃO clicar em diálogos "Salvar como" do Windows** (nunca travar esperando o usuário escolher pasta).
- **Fluxo automático em 3 passos (baixo consumo de tokens):**
  1. Verificar as abas já abertas (`preview_status`) dos 5 portais (`iFood`, `99Food`, `Rede`, `Pluxee`, `Tuna`). Se `tabId: null` (comum ao rodar em subagente) ou se alguma aba não estiver aberta, abrir pela URL mapeada abaixo usando `preview_open` (perfil `default`, onde os logins ficam salvos) e fechar as abas abertas ao terminar.
  2. Disparar a exportação de `D-1` (+ madrugada `D`) em cada portal:
     - **iFood, Rede, Tuna e Pluxee:** o download cai automaticamente em `C:\Users\Home\.t3\userdata\server-browser\downloads\`.
     - **99Food:** se o botão **Baixar** abrir janela do sistema, capturar a URL assinada (`img1.didiglobal.com/static/soda_private_m/...`) ou usar `coletar_downloads_t3.py --url-99 "<URL>"` para baixar direto sem travar.
  3. Rodar **1 único comando** para identificar, copiar tudo para `E:\Agentes IA Monavi\Planilhas Monavi Entrada\` e consolidar via API (zero tokens de IA):
     ```powershell
     python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_downloads_t3.py" --minutos 20
     ```
  4. Ler as últimas 15 linhas de `E:\Agentes IA Monavi\Planilhas Monavi Entrada\consolidacao.log` e devolver o placar dos 5 portais (`OK` / `Aguardando D+1` / `Erro`).

---

## Etapa 1 — Baixar os Relatórios dos 5 Portais

Salvar todos os arquivos diretamente em:
`E:\Agentes IA Monavi\Planilhas Monavi Entrada`

*(Se baixados pelo navegador compartilhado `preview_*` do T3, copiar de `C:\Users\Home\.t3\userdata\server-browser\downloads\...` para `E:\Agentes IA Monavi\Planilhas Monavi Entrada\`.)*

### 1. iFood (`https://portal.ifood.com.br/reports-for-merchant`)
- **O que baixar:** Relatório de **Pedidos** (`.xlsx`, janela padrão ou últimos 7–30 dias cobrindo `D-1`).
- **Pegadinhas conhecidas:**
  1. O `.xlsx` do iFood não grava `<dimension>` no XML (`openpyxl(..., read_only=True)` retorna só 1 linha; sempre ler sem `read_only=True`). O importador do Gestão Certa já lê todas as linhas normalmente.
  2. Pedidos concluídos após ~`21:00` costumam vir com `STATUS FINAL = CONCLUIDO`, mas `VALOR LIQUIDO (R$)` em branco na manhã/tarde de `D+1`. Não é falta de pagamento: reimportando a planilha no dia seguinte (`D+2`), o Gestão Certa atualiza os líquidos automaticamente.
  3. Pedidos pagos no app via **Vale Refeição/Alimentação Pluxee/Sodexo** aparecem no iFood com líquido negativo (apenas desconto das taxas do canal), enquanto o valor bruto da compra aparece no portal **Pluxee** com `Rede Captura = MPAL`.

### 2. 99Food (`https://merchant.99app.com/pt-BR/manager/report`)
- **Fluxo exato:**
  1. Aba **Configuração do relatório** → tipo **Dados do pedido**.
  2. **Selecionar lojas** → marcar `Pizzaria Monavi` → Confirmar.
  3. **Selecionar datas** → preencher **`D-2` até `D-1`** (para capturar também a madrugada anterior que tenha ficado pendente, e até `D` se já liberado).
  4. Clicar em **Criar tarefa de relatório**.
  5. Mudar para a aba **Baixar relatório**, aguardar status **Concluído** e clicar em **Baixar** (gera `.zip` contendo `_Dados do pedido(...).xlsx` — não precisa descompactar).
- **Pegadinha conhecida:** a 99Food agrupa os pedidos pela **data civil da conclusão no portal (`Horário da conclusão`)**, não pelo `Horário do pedido`, e bloqueia a exportação do dia civil corrente (`D`). Pedidos de `D-1` entregues após `00:00` entram automaticamente quando a planilha de `D` for baixada no fechamento seguinte.

### 3. Rede (`https://meu.userede.com.br/i/relatorio/vendas/#/`)
- **Fluxo exato:** filtrar período **`D-1` a `D`** (cobrindo vendas de `D-1` + madrugada de `D` até `06:00`) → clicar em **Exportar** em Excel (`Rede_Rel_Vendas_...xlsx`).
- **Pegadinha conhecida:** compras no **Voucher Pluxee** passadas na maquininha Rede vêm com `taxa MDR = 0` na Rede e ficam no Caixa com `aguardando_taxa_real = True` até importar o extrato **Pago** da Pluxee.

### 4. Pluxee (`https://estabelecimentos.pluxee.com.br/merchant/frontend-portal-merchant/estabelecimentos/area-logada/extratos/extrato-de-pagamentos`)
- **Fluxo exato (Flutter Web):**
  1. Em **Extrato de Pagamentos**, selecionar o produto **PLUXEE ALIMENTACAO**, período cobrindo os últimos 7–30 dias → solicitar arquivo `.xlsx` → baixar na lista de downloads.
  2. Trocar o filtro de produto para **PLUXEE REFEICAO** → solicitar arquivo `.xlsx` → baixar na lista de downloads.
- **Pegadinha conhecida:**
  - Transações recentes (`D+1`) vêm no bloco `NÃO PAGOS*` com `Status = ANTECIPADO` e `Taxa de Administração` vazia.
  - O importador do Gestão Certa recusa (`HTTP 400`) planilhas Pluxee sem transações `PAGO` (pois ainda não há taxa/líquido efetivo). Nesse caso:
    1. Guardar a planilha em `A - Insumos/` para comprovar que a autorização consta agendada (`Nº de Autorização`, `Rede Captura = REDE` para maquininha ou `MPAL` para iFood/99Food, e `Data do Pagamento`).
    2. No dia da liquidação (`Status = PAGO`), importar normalmente em `Planilhas Monavi Entrada` para baixar `aguardando_taxa_real`.

### 5. Tuna Pagamentos (`https://console.tuna.uy/cardapio-web/cardapio-web/14642/transactions` ou `/settings/reports`)
- **Fluxo exato:** filtrar `D-1` a `D` (`Status = Finalizado`) e exportar `.xlsx` (`tuna-merchant-transactions-HH_MM_SS.xlsx`).
- **Conferência rápida:** a coluna `ID Pedido` começa com o `cw_order_id` do CardápioWeb e a coluna `Valor` já traz o líquido descontando R$ 0,50 por Pix (`Tuna Split para PIX V8`).

---

## Etapa 2 — Consolidar no Gestão Certa (Zero Tokens)

```
SE todas as planilhas válidas estiverem em E:\Agentes IA Monavi\Planilhas Monavi Entrada:
  executar python "E:\Agentes IA Monavi\02 - Recursos\scripts\consolidar_planilhas.py"
  (ou acionar o botão "Consolidar pasta do PC" em Financeiro no Gestão Certa / Consolidar_Agora.bat)
  conferir E:\Agentes IA Monavi\Planilhas Monavi Entrada\consolidacao.log
SENAO:
  mover antes os arquivos baixados para a pasta de entrada
```

- Planilhas aceitas vão automaticamente para `Planilhas Monavi Entrada\Processados\AAAA-MM\`.
- Planilhas recusadas vão para `Planilhas Monavi Entrada\Erro\` com `.erro.txt` explicando o motivo.

---

## Etapa 3 — Extrato Bancário (Pluggy fora da automação)

- **NÃO abrir nem exigir login no Meu Pluggy** (cadastrado no Gmail principal do Leonardo, mantido desconectado por segurança).
- O próprio Leonardo clica em **Sincronizar** direto em `Financeiro -> Extrato` no Gestão Certa quando necessário e avisa no chat se quiser cruzar algo do extrato.

---

## Etapa 4 — Cruzamento Fino Pedido a Pedido (Horário Real da Entrega)

Para todo pedido de `D-1` que ficar sem conciliação automática ou com divergência:

1. **Nunca cruzar apenas pelo horário de criação do pedido (`created_at`):**
   - Um pedido criado às `19:00` ou `20:50` pode sair para entrega às `21:30` e ser cobrado na porta às `21:42`–`22:25`.
   - Buscar sempre a janela real da entrega em `despacho_paradas` + `despacho_viagens` (`saida_em`, `chegou_em`, `entregue_em`, `entregador_id` e `forma_pagamento_cobrada`).
2. **Padrões clássicos de divergência para investigar antes de perguntar ao Leonardo:**
   - **Troca de modalidade pelo entregador (com ou sem marcação no app):** pedido era `Pix` ou `Dinheiro` no CardápioWeb, mas o cliente pagou no `Débito` ou `Crédito` (ou vice-versa). Procurar venda de **mesmo valor** na Rede ou nos comprovantes Ton (`Galego` / `Lourdes`) dentro da janela `[chegou_em - 2 min, entregue_em + 5 min]` daquele entregador, verificando se não existe outro pedido do mesmo valor naquele horário.
   - **Pagamento dividido / combinado:** ex.: pedido de `R$ 58,70` pago em `R$ 48,70 + R$ 10,00` (2 Pix em sequência de 1 minuto), ou `R$ 48,00` na Rede + `R$ 1,00` no Pix, ou duas parcelas no CardápioWeb (`R$ 48 + R$ 1`) passadas numa única venda de `R$ 49,00` na maquininha.
   - **Lanche gratuito da equipe vs. Fiado de colaborador:**
     - `eh_lanche_equipe = 1` (cliente `Pizzaria Monavi`): consumo interno, **não entra na receita do caixa**.
     - Colaborador em nome próprio (`eh_lanche_equipe = 0`): entra como venda no caixa (desconto em folha).
   - **Reenvios manuais (`#NN-R`, R$ 0,00):** reposição de item faltante no Despacho; validar que `valor_pedido_centavos = 0`.
3. **Segurança e alçada:**
   - Banco de produção lido sempre em `mode=ro` durante a auditoria.
   - Qualquer baixa manual não óbvia ou diferença física de dinheiro/repasse deve ser apresentada ao Leonardo com pedido, horário da entrega, entregador e comprovante antes de fechar o caixa.

---

## Verificação antes de entregar

- [ ] Os 5 portais de `D-1` (+ madrugada `D`) foram baixados/verificados e consolidados sem erro não explicado.
- [ ] Nenhum pedido direto ficou aberto sem cruzamento de valor + janela de entrega (`saida_em` / `chegou_em` / `entregue_em`).
- [ ] Pedidos pendentes em iFood (liquidação D+2) e 99Food (virada da meia-noite) foram conferidos nominalmente por código externo.
- [ ] Divergências ou confirmações físicas (envelope de dinheiro e repasses Ton/Pluggy) foram listadas de forma direta para decisão do Leonardo.
