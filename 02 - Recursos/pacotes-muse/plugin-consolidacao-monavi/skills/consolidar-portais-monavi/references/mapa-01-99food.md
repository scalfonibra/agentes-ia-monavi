# Mapa 01 — 99Food Admin (Enfileirar Primeiro)

- **URL:** `https://merchant.99app.com/pt-BR/manager/report`
- **Login/Sessão:** se redirecionar para `page.didiglobal.com/pc-login-page` (`errno 990003`), a sessão expirou porque a 99Food só permite **1 sessão ativa** por usuário (`82987120784`). Deixar a aba visível e pedir ao Leonardo para refazer o login (nunca inventar senha/código).

## Passo a passo exato na tela `Baixar dados`

1. **Aba:** `Configuração do relatório` (ativa por padrão).
2. **Tipo de relatório (TRAVA DOM OBRIGATÓRIA):** clicar nas coordenadas do radio card **`Dados do pedido`** (nunca clicar só no texto) e **validar via DOM** que `(document.body.innerText || '').includes('ID do pedido')` em *Métricas padrão* antes de continuar. Isso garante o prefixo **`7001_`** e evita gerar por engano `6001_` (*Dados da loja*, rejeitado com HTTP 400).
3. **Configuração da loja:**
   - Clicar em **`Selecionar lojas`**.
   - Abre o modal `.pb-dialog` (`dialog "Selecionar lojas"`).
   - Atenção: existe outro modal oculto de Feedback na DOM — sempre mirar no `.pb-dialog` visível (`display !== 'none'`).
   - Marcar o checkbox **`Todas as lojas`** (seleciona `Pizzaria Monavi`, exibindo `1 loja(s) selecionada(s)`).
   - Clicar em **`Confirmar`**.
4. **Métricas personalizadas (OBRIGATÓRIO):**
   - Marcar **`Selecionar tudo`** em *Métricas personalizadas* (total ~41 checkboxes; garante `Forma de pagamento`, `Receita de vendas`, `Receita real da loja`, `Despesas de comissão`, taxas e entregas).
5. **Selecionar datas (`D-2` até `D-1`) — NÃO digitar no input:**
   - O componente Vue `.pb-date-editor.pb-range-editor` (`input.pb-range-input`) **limpa valores digitados no `blur`**.
   - Clicar no container `.pb-date-editor.pb-range-editor` para abrir o popup `.pb-picker-panel.pb-date-range-picker` (anexado no final de `document.body`).
   - Dentro de `.pb-picker-panel__content.is-left`, localizar as células `td.available` (ignorando `.prev-month`, `.next-month` e `.disabled`) correspondentes aos dias **`D-2`** e **`D-1`**.
   - Clicar no dia **`D-2`** e em seguida no dia **`D-1`**.
   - Conferir que os dois `input.pb-range-input` ficaram preenchidos (`DD/MM/AAAA`) e que o botão **`Criar tarefa de relatório`** mudou para `disabled = false`.
6. **Criar a tarefa:**
   - Rolar até o botão **`Criar tarefa de relatório`** e clicar.
   - Abre o modal `"Gerando..."` → clicar em **`Ver`** (leva para a aba **`Baixar relatório`**).
7. **Aguardar fila (5 a 12 minutos):**
   - Enquanto processa (`Status = Aguardando`), **siga para os portais 2 a 5** (iFood, Rede, Pluxee, Tuna) para não perder tempo parado.
   - Ao voltar, recarregar a página e clicar na aba **`Baixar relatório`** (`.pb-tabs__item` com texto `Baixar relatório`).
   - Quando a linha 1 (`7001_...`) mudar para **`Concluído`**, **NUNCA chamar `origOpen`** nem abrir janela "Salvar como" do Windows: injetar antes `window.open = (u) => { window.__url99 = u; return null; };`, clicar em **`Baixar`** na linha `7001_...`, ler `window.__url99` (`img1.didiglobal.com/static/soda_private_m/...`) e baixar silenciosamente via:
     `python scripts/coletar_downloads_muse.py --url-99 "<URL>" --so-coletar`

## Validação em disco e pegadinhas
- O arquivo é um **`.zip`** contendo `_Dados do pedido(...).xlsx` (o importador do Gestão Certa aceita o `.zip` direto — não precisa descompactar).
- Validar com `zipfile` + `openpyxl` confirmando linhas de `D-2` e `D-1`.
- **Pegadinha de virada:** a 99Food agrupa pedidos pelo `Horário da conclusão` civil e bloqueia a seleção do dia atual `D`. Por isso, pedidos de `D-1` concluídos após `00:00` só aparecem no relatório do dia seguinte (`D+1`) — daí a regra de sempre pedir `D-2` até `D-1`.
