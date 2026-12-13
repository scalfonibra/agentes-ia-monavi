---
name: extratos-vendas-mobile
description: >-
  Extrai diretamente da tela do celular Android conectado (via T3 Device panel /
  coletar_mobile_t3.py) os extratos bancários do iFood Pago, Ton Lourdes e Ton
  Galego, valida 100% pela prova matemática de saldo diário, importa no Gestão
  Certa com backup prévio, sincroniza vendas Ton no Caixa e encerra imediatamente
  a conexão do dispositivo por segurança. Use sempre que o Leonardo pedir
  "puxar extratos do celular", "atualizar iFood Pago e Ton", "puxar vendas da Ton"
  ou dentro da Fase 1 de conferir-caixa-diario.
---

# Extratos e Vendas Mobile (iFood Pago + Ton Lourdes + Ton Galego)

## Regras de Ouro (Invioláveis)

1. **NUNCA usar "Exportar por e-mail"** no iFood Pago ou na Ton: o e-mail cadastrado é o pessoal do Leonardo (`*alfoni@gmail.com`), que o agente não acessa. Ler **sempre direto da tela** via `device_open` + `02 - Recursos\scripts\coletar_mobile_t3.py`.
2. **Prova Matemática de Saldo Diário obrigatória (`R$ 0,00` de erro):** nunca importar se `Saldo[dia] - Saldo[dia_anterior] != Soma(movs[dia])`. O `coletar_mobile_t3.py` barra a importação automaticamente se houver divergência.
3. **Backup prévio obrigatório** na VPS (`/var/backups/gestaocerta/pre_mobile_*.db`) antes de gravar qualquer movimento.
4. **Encerramento Imediato de Segurança (Obrigatório ao terminar o último app):** nunca deixar a ponte `agent-device` aberta até o fim da conversa. Ao concluir a leitura do celular, executar:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_mobile_t3.py" --fechar-conexao
   ```
   E chamar na sequência `device_close(hostId="local", deviceId="LZVOOB7HVSKFZDHU", shutdown=false)`, enviando **aviso imediato ao Leonardo** de que a conexão foi fechada e o celular já pode ser desligado/desconectado.

---

## Mapeamento de Contas e Maquininhas no Gestão Certa

| App / Instância no Xiaomi (`LZVOOB7HVSKFZDHU`) | Package / Usuário | Conta Bancária (`fin_contas_bancarias`) | Maquininha (`maquininhas`) | Comando `open` permitido? |
| :--- | :--- | :--- | :--- | :--- |
| **iFood Pago** | `br.com.movilepay.banking.application` (user `0`) | `conta_id = 14` (`Pizzaria Monavi - Ifood`) | *(somente extrato)* | Sim |
| **Cartão de Crédito iFood Pago** | `br.com.movilepay.banking.application` → `Meus cartões → Faturas` | `conta_id = 16` (`Cartão de Crédito - iFood Pago`, `cartao_credito`) | *(fatura mensal individual)* | Sim |
| **Ton Lourdes** (`Maria de Lourdes`) | `br.com.stone.ton` (user `0`) | `conta_id = 6` (`Maria de Lourdes dos Santos Silva`) | `maquininha_id = 2` (`Ton - Lourdes`) | Sim |
| **Ton Galego** (`Francisco José`) | `br.com.stone.ton` (**Dual App XSpace / user `999`**) | `conta_id = 5` (`Francisco José da Silva`) | `maquininha_id = 3` (`Ton - Galego`) | **PROIBIDO** *(sempre abre `user 0`)* |

> **Regra Anti-Duplicidade de Cartões na DRE (`#12` Itaú 8288 e `#16` iFood Pago):**
> - Na conta `cartao_credito` entram **somente os lançamentos individuais** da fatura (validados por `Soma(itens) == Valor da fatura`), cada um na sua categoria da DRE.
> - Na conta corrente (`#10` Itaú / `#14` iFood Pago), o **pagamento da fatura** (`FATURA Itau Empresas VS Int`, `Retenção - Pagamento fatura cartão`, `Dock`) entra **SEMPRE como `transferencia`** (nunca `lancamento`), para não duplicar despesa na DRE.

---

## Passo a Passo Automatizado (`coletar_mobile_t3.py`)

### 0. Conectar no celular e checar datas já importadas
1. Chamar `device_list` → `hostId: "local"`, `deviceId: "LZVOOB7HVSKFZDHU"` (`Xiaomi 2412DPC0AG`).
2. Chamar `device_open(hostId="local", deviceId="LZVOOB7HVSKFZDHU")` (o script `coletar_mobile_t3.py` auto-detecta o `agent-device.cmd` mais recente em `C:\Users\Home\.t3\userdata\device\targets\`).
3. Checar as últimas datas na VPS em `?mode=ro`:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_mobile_t3.py" --checar-datas-vps
   ```

### 1. iFood Pago (`conta_id = 14` — somente extrato)
1. Executar:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_mobile_t3.py" --app ifood_pago --importar
   ```
   - Se o app exibir `Entrar` (sessão travada por inatividade), avisar o Leonardo no checkup único para digitar a senha no aparelho.
   - O script já filtra linhas cortadas no topo (`descricao == ""`), corrige itens `"Retenção"` marcados como `+` quando a prova de saldo exigir débito, valida `R$ 0,00`, cria backup na VPS e importa via `extrato_service.importar_extrato(14, ...)`.

### 2. Ton Lourdes (`conta_id = 6` + `maquininha_id = 2`)
1. Extrato:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_mobile_t3.py" --app ton_lourdes --importar
   ```
2. **Vendas (`Minhas Vendas` — OBRIGATÓRIO para conferir o caixa):** voltar à home (`agent-device.cmd back --settle`), abrir `Minhas Vendas` → `Conferir vendas`, ler sempre as vendas novas do período (o que passou na maquininha antes mesmo de liquidar no extrato), conferir totais e cruzar com pedidos diretos abertos em `?mode=ro` (`maquininha_id = 2`, conciliando apenas matches `1:1` revisados pelo Agente Principal).

### 3. Ton Galego (`conta_id = 5` + `maquininha_id = 3` — Dual App XSpace)
1. **TRAVA CRÍTICA ANTI-DUAL-APP:** **NUNCA** chamar `agent-device.cmd open br.com.stone.ton`!
   - Pedir ao Leonardo para abrir na tela do celular a conta duplicada (**Ton Galego / Francisco José da Silva**) e confirmar `ok`.
2. Rodar:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_mobile_t3.py" --app ton_galego --importar
   ```
   - O script valida que `"Maria de Lourdes"` **não** está na tela (aborta imediatamente caso contrário), lê o extrato a partir de `MAX(data_movimento)` da VPS, valida saldo `R$ 0,00` e importa na `conta #5`.
3. **Vendas (`Minhas Vendas` — OBRIGATÓRIO para conferir o caixa):** usar `back --settle` → `snapshot -i` → `press` em `Minhas Vendas` para sempre puxar as vendas passadas na maquininha (se saldo e `Vendas a receber` estiverem `R$ 0,00` e o extrato sem lançamentos novos, registrar que não houve vendas novas; se `Sua sessão expirou`, incluir no aviso se houver pendência de cartão no dia).

### 4. Encerramento Imediato de Segurança (Obrigatório!)
Assim que terminar a leitura dos apps móveis (antes mesmo de seguir para os portais web):
1. Rodar `python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_mobile_t3.py" --fechar-conexao`.
2. Chamar `device_close(hostId="local", deviceId="LZVOOB7HVSKFZDHU", shutdown=false)`.
3. Avisar o Leonardo imediatamente no chat: *"Conexão com o celular encerrada com segurança — já pode desconectar/desligar o celular."*

---

## Verificação antes de encerrar

- [ ] Todos os 3 extratos (`conta_id` `14`, `6`, `5`) importados com **`0` duplicados** e **prova matemática de saldo diário = `R$ 0,00`**.
- [ ] Backup do banco salvo na VPS antes da escrita.
- [ ] Conexão do dispositivo fechada (`agent-device.cmd close` + `device_close`) e Leonardo avisado para desligar o aparelho.
