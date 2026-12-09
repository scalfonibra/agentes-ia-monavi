---
name: extratos-vendas-mobile
description: >-
  Extrai diretamente da tela do celular Android conectado (via T3 Device panel /
  agent-device) os extratos bancários do iFood Pago, Ton Lourdes e Ton Galego,
  valida 100% pela prova matemática de saldo diário, importa no Gestão Certa e
  sincroniza as vendas das maquininhas Ton com o Fechamento de Caixa. Use sempre
  que o Leonardo pedir "puxar extratos do celular", "atualizar iFood Pago e Ton",
  "puxar vendas da Ton", ou "sincronizar Ton Galego e Ton Lourdes".
---

# Extratos e Vendas Mobile (iFood Pago + Ton Lourdes + Ton Galego)

## Regra de Ouro (Validada com o Leonardo em 2026-12-09)
- **NUNCA usar "Exportar por e-mail"** no iFood Pago ou na Ton: o e-mail cadastrado é o pessoal do Leonardo (`*alfoni@gmail.com`), que o agente não acessa.
- **SEMPRE ler direto da tela** via `device_open` + `agent-device.cmd` (`snapshot --force-full` + `scroll down 0.45`), validar cada dia com a **prova matemática de saldo diário** (`Saldo[dia] - Saldo[dia_anterior] == Soma(movs[dia])`, tolerância `R$ 0,00`), gerar CSV limpo (`Data;Descricao;Valor`) e importar no Gestão Certa via `extrato_service.importar_extrato`.
- **Backup prévio obrigatório** no banco da VPS (`/var/backups/gestaocerta/`) antes de qualquer importação.

---

## Mapeamento de Contas e Maquininhas no Gestão Certa

| App / Instância no Xiaomi (`LZVOOB7HVSKFZDHU`) | Package / Usuário | Conta Bancária (`fin_contas_bancarias`) | Maquininha (`maquininhas`) |
| :--- | :--- | :--- | :--- |
| **iFood Pago** | `br.com.movilepay.banking.application` (user `0`) | `conta_id = 14` (`Pizzaria Monavi - Ifood`) | *(somente extrato)* |
| **Ton Lourdes** (`Maria de Lourdes`) | `br.com.stone.ton` (user `0`) | `conta_id = 6` (`Maria de Lourdes dos Santos Silva`) | `maquininha_id = 2` (`Ton - Lourdes`) |
| **Ton Galego** (`Francisco José`) | `br.com.stone.ton` (**Dual App XSpace / user `999`**) | `conta_id = 5` (`Francisco José da Silva`) | `maquininha_id = 3` (`Ton - Galego`) |

---

## Passo a Passo Operacional

### 0. Conectar no celular (T3 Device Panel)
1. Chamar `device_list` → pegar `hostId: "local"` e `deviceId: "LZVOOB7HVSKFZDHU"` (`Xiaomi 2412DPC0AG`).
2. Chamar `device_open(hostId, deviceId)` → guardar o caminho exato de `agent-device.cmd`.
3. Consultar no banco da VPS (`?mode=ro`) a última data importada (`MAX(data_movimento)`) nas contas `14`, `6` e `5` para saber exatamente até qual data rolar (evitando trabalho extra).

### 1. iFood Pago (`conta_id = 14` — somente extrato)
1. Abrir `agent-device.cmd open br.com.movilepay.banking.application` (sem `--relaunch`).
   - **Pegadinha:** o iFood Pago trava a sessão por inatividade ou ao trocar de app. Se aparecer botão `Entrar`, tocar nele e pedir para o Leonardo digitar a senha no celular (nunca pedir senha no chat).
2. Na tela inicial, tocar em **`Ver extrato`** (`R$ ..., Ver extrato`).
3. Se precisar de mais de 30 dias: tocar em **`Período`** → **`90 dias`** (ou **`180 dias`**) → **`Aplicar filtro`**.
4. Rodar rolagem `scroll down 0.45` + `snapshot --force-full` até atingir data anterior ao `MAX(data_movimento)` já importado (script base: `05 - Trabalho/Extratos e Vendas Mobile - iFood Pago e Ton/B - Em Produção/ler_ifood_pago.py`).
5. **Pegadinhas conhecidas do iFood Pago:**
   - Itens cortados no topo após scroll vêm sem título antes do valor (`descricao == ""`): descartar antes de deduplicar.
   - Itens de **Retenção** (`Retenção - Pagamento fatura cartão, Retenção automática para cobrança de dívidas`) às vezes vêm com `"Você recebeu R$ X"` sem o sinal `-` no accessibility label, mas são **débitos** — a **prova matemática de saldo diário** detecta imediatamente qualquer divergência!
6. Gerar CSV (`Data;Descricao;Valor`, separador `;`, vírgula decimal) e importar via `extrato_service.importar_extrato(14, csv_bytes, nome, 'csv')` + `extrato_service.auto_classificar_pendentes({'conta_id': 14})`.

### 2. Ton Lourdes (`conta_id = 6` + `maquininha_id = 2`)
1. Abrir `agent-device.cmd open br.com.stone.ton` (instância `user 0` = `Maria de Lourdes`). Confirmar o nome no topo da home.
2. **Extrato:** tocar em **`Dinheiro na carteira ... Extrato`** → aguardar 2–3s (sair do `progressbar`) → rodar `ler_ton_extrato.py --nome lourdes --desde <ULT_DATA_MAIS_1>` (usa `snapshot --force-full` + `scroll down 0.45`, remove valor monetário antes de dividir a string por vírgula e valida saldo diário com erro `R$ 0,00`).
3. Importar CSV via `extrato_service.importar_extrato(6, ...)` + `auto_classificar_pendentes({'conta_id': 6})`.
4. **Vendas (para o Fechamento de Caixa):** dar `back --settle` para voltar à home → rolar se necessário e tocar em **`Minhas Vendas`** → aguardar 2s → tocar em **`Conferir vendas`**.
   - Ler as vendas (`Data`, `Hora`, `Modalidade`, `Bandeira`, `Bruto`, `Taxa -R$`, `Status Aprovada`).
   - Conferir soma de bruto e taxas com o resumo (`Total vendido` / `Taxas`).
   - Cruzar na VPS (`?mode=ro`) contra `cw_pedidos` + `caixa_pedido_conferencia` e conciliar vendas pendentes via `caixa_service.salvar_lancamento_caixa(dia, {maquininha_id: 2, bandeira, taxa_fixa_rs, conferido: True, ...})`.

### 3. Ton Galego (`conta_id = 5` + `maquininha_id = 3` — Dual App XSpace)
1. **ATENÇÃO CRÍTICA (Dual App Xiaomi):** **NUNCA chamar `agent-device.cmd open br.com.stone.ton`** quando for acessar a **Ton Galego** — esse comando sempre abre a instância `user 0` (Ton Lourdes)!
   - Pedir ao Leonardo para abrir/trazer para a frente a **Ton Galego (app duplicado)** e mandar `ok`.
   - Em seguida usar **apenas** `snapshot --force-full`, `press`, `scroll` e `back` (sem `open`). Confirmar `"Francisco José da Silva"` no topo!
2. **Extrato:** tocar em **`Dinheiro na carteira ... Extrato`** → aguardar **3 segundos** para carregar a 1ª tela (evita pular os dias mais recentes no `progressbar`) → rodar `ler_ton_extrato.py --nome galego --desde <ULT_DATA_MAIS_1>`.
3. Validar prova matemática de saldo diário (`0,00` de erro; verificar duplicatas de borda caso algum item apareça truncado sem subtítulo).
4. Importar CSV via `extrato_service.importar_extrato(5, ...)` + `auto_classificar_pendentes({'conta_id': 5})`.
5. **Vendas:** dar `back --settle` → tocar em **`Minhas Vendas`** → **`Conferir vendas`** → ler as vendas, conferir soma com resumo, cruzar na VPS e conciliar pendentes via `caixa_service.salvar_lancamento_caixa(..., maquininha_id=3)`.

---

## Verificação antes de encerrar
- [ ] Todos os 3 extratos (`conta_id` `14`, `6`, `5`) importados com **`0` duplicados** e **prova matemática de saldo diário = `R$ 0,00`**.
- [ ] Vendas recentes da **Ton Lourdes (`id=2`)** e **Ton Galego (`id=3`)** cruzadas com o Fechamento de Caixa e pedidos pendentes conciliados com taxa real exata.
- [ ] Backup do banco salvo na VPS antes da escrita.
