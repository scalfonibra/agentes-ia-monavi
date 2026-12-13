---
name: conferir-caixa-diario
description: >-
  Executa o fechamento e a conciliação diária de caixa da Pizzaria Monavi no
  Gestão Certa em 5 fases (Pré-voo Único de Logins -> Coleta Mobile com
  Fechamento Imediato de Segurança -> 5 Portais Web Sem Popup -> Subagente flash
  + Revisão pelo Principal -> Auditoria Independente e Relatório Somente de
  Exceções). Baixa D-1 (+ madrugada de D) nos 5 portais (99Food, iFood, Rede,
  Pluxee e Tuna), lê iFood Pago, Ton Lourdes e Ton Galego no celular quando
  conectado, valida o gate fail-closed via API/VPS e entrega apenas o que exige
  decisão humana. Use sempre que o Leonardo pedir "iniciar fechamento",
  "iniciar conferencia", "iniciar consolidação", "iniciar relatórios do dia",
  "puxar relatório do dia", "conferir caixa" ou "fechar caixa".
---

# Conferir Caixa Diário — Protocolo Maestro Unificado (5 Fases)

## Quando usar (e quando não usar)

- **Ativa quando:** o Leonardo pedir **"iniciar fechamento"**, **"iniciar conferencia"**, **"iniciar consolidação"**, **"iniciar relatórios do dia"**, **"puxar relatório do dia"**, **"conferir caixa"**, **"fechar caixa"** ou conciliar pagamentos do dia.
- **Não ativa quando:** o pedido for apenas apurar ranking de GPS / folha de entregadores / CMV técnico (usar `fechamento-diario-monavi`) ou auditar estrutura de campos/itens entre CardápioWeb e portais (usar `conciliacao-pedidos-monavi`).
- **Pluggy e Gmail pessoal fora da automação:** nunca abrir, acessar ou solicitar login no Pluggy nem no Gmail pessoal do Leonardo (`*alfoni@gmail.com`). O próprio Leonardo aciona **Sincronizar** direto em `Financeiro -> Extrato` no Gestão Certa quando precisar atualizar Itaú/Stone/Cartão 8288. *(Exceção única para download web do iFood: conta operacional da loja `pizzariamonavi@gmail.com` já logada no perfil `default` do navegador T3.)*

---

## Modelo Recomendado e Divisão de Trabalho (Subagentes Baratos + Revisão Principal)

| Etapa | Quem executa | Modelo recomendado | Regra |
| :--- | :--- | :--- | :--- |
| **Conversa Principal / Revisão Final** | **Agente Principal (Maestro)** | **`Orchestrator (Argon)`** *(ou `Claude Sonnet 5.5`)* | Revisa todo vínculo financeiro antes de gravar em produção e responde ao Leonardo. |
| **Navegação Web e Mobile** | Sessão principal compartilhada | Executor do `Orchestrator (Argon)` | Ferramentas `preview_*` e `device_*` pertencem apenas à thread principal. |
| **Coleta e Cálculos Determinísticos** | Scripts Python (`coletar_mobile_t3.py`, `coletar_downloads_t3.py`, `verificar_consolidacao_dia.py`, `auditar_vinculos_caixa.py`) | **Zero Tokens (Python)** | Exige prova matemática `R$ 0,00` e exit code `0`. |
| **Triagem de Vínculos & Cruzamento Despacho** | Subagente (`invoke_subagent(TypeName="research", Model="flash")`) | **`flash`** (rápido e barato) | Lê JSONs de divergências e propõe vínculos somente em `?mode=ro`. |
| **Auditoria Independente Pós-Escrita** | Subagente (`invoke_subagent(TypeName="research", Model="flash")`) | **`flash`** | **"Quem faz não confere":** revalida gate e saldos em `?mode=ro` após escrita. |

---

## Regra de Ouro do Corte Operacional (`18:00` às `06:00`) e Janela D-2 + D-1

A Pizzaria Monavi abre às `18:00` e encerra o `dia_operacional` às **`06:00` da manhã seguinte**. Pedidos feitos às `23:30` frequentemente são entregues e cobrados na maquininha entre `00:00` e `01:30` do dia civil seguinte (`D`).

```
SE baixando relatórios ou auditando fechamento no dia D (ex.: hoje é dia 10):
  executar sempre a janela D-2 e D-1 (revisa D-2 onde caem liquidações D+1/D+2 de Pluxee/iFood e fecha D-1)
  incluir D nos filtros por data civil (99Food, Rede, Pluxee e Tuna) para cobrir entregas pós-00h
SENAO:
  risco de perder vendas passadas na maquininha ou liquidações D+1/D+2
```

### Regras Contábeis do Leonardo para Auditoria Completa (`auditar_vinculos_caixa.py` v2.0)
1. **Troca de pagamento e divisão no Caixa:** checar sempre `despacho_paradas.forma_pagamento_cobrada`, `despacho_pedido_ajustes.forma_pagamento_cobrada` e `caixa_pedido_pagamentos_override` via `caixa_service._montar_fatias_dia(con, dia)`.
2. **Fiados (`debt_book`):** o sistema já joga automaticamente para o desconto semanal da folha (`fiados_service.py` / `equipe_service.py`). **Nunca** listar fiado como pendência humana — marcar `conferido = 1` automaticamente.
3. **Filtro estrito na Rede:** considerar venda solta apenas quando efetivamente paga/aprovada (`LOWER(status_venda) NOT IN ('negada','desfeita','expirado','cancelada','estornada')`). Se foi paga na Rede, existe pedido ou avulsa a investigar; `negada`/`expirado` nunca são cobrados.
4. **Cruzamento completo de Pix & Compostos:**
   - Parear `PIX QRS` da conta `#10` com a venda Pix da Rede pelo `DD/MM` (e vincular o espelho em `maquininha_vendas` ao pedido).
   - Cruzar Pix recebidos nas contas `#9/#10/#11` tanto com fatias abertas (incluindo complementos `idx >= 1` de `dinheiro+pix`/`rede+pix`) quanto com pedidos Pix conferidos manualmente sem `[ext:...]`.
   - Levantar em `[SUGESTOES_COMPOSTAS_OU_DIFERENCA]`: `1 venda == soma de 2 pedidos` (mesmo cliente), `2 vendas seguidas (<= 3 min) == 1 pedido`, `2 Pix == 1 pedido` e diferenças de valor cobrado na entrega (`<= R$ 5,00`).

---

## Execução Mestra Contínua em 5 Fases

> **Regra de Continuidade:** Após o Leonardo responder `"ok"` no único checkpoint da Fase 0, execute **Fases 1 -> 2 -> 3 -> 4 direto até o fim sem paradas intermediárias** — exceto o aviso rápido obrigatório de encerramento de segurança logo ao concluir o celular na Fase 1.

### Fase 0 — Checkup Único de Pré-Voo (30 segundos)
Antes de baixar qualquer coisa, verificar tudo de uma só vez:
1. Verificar `preview_status` e abrir de uma só vez as 5 abas (`profileId="default"`, `reuseExistingTab=false`, **SEMPRE com `open=true`** para o painel Browser aparecer aberto para o Leonardo), checando imediatamente o login de cada uma via `preview_evaluate` e deixando **por último com `open=true` a primeira aba que precisar de login**:
   - `99Food`: `https://merchant.99app.com/pt-BR/manager/report`
   - `iFood`: `https://portal.ifood.com.br/orders`
   - `Rede`: `https://meu.userede.com.br/i/relatorio/vendas/#/`
   - `Pluxee`: `https://estabelecimentos.pluxee.com.br/merchant/frontend-portal-merchant/estabelecimentos/area-logada/extratos/extrato-de-pagamentos`
   - `Tuna`: `https://console.tuna.uy/cardapio-web/cardapio-web/14642/settings/reports`
2. Rodar em modo `?mode=ro` para checar o último `ultimo_sync_em` do Pluggy:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\auditar_vinculos_caixa.py" --dias <D-2>,<D-1>
   ```
3. Chamar `device_list`: se o celular Android (`Xiaomi LZVOOB7HVSKFZDHU`) estiver conectado, chamar `device_open(hostId="local", deviceId="LZVOOB7HVSKFZDHU")` e checar se **iFood Pago** / **Ton** estão desbloqueados.
4. Enviar **UMA ÚNICA mensagem ultra-curta** (máximo 4 linhas) dizendo apenas o que ele precisa fazer agora (ex.: *"Abri as 5 abas no Browser. Falta você: 1) logar em iFood, Rede e Tuna; 2) sincronizar Pluggy; 3) conectar o celular — e mandar `ok`."*). Sem texto longo.

### Fase 1 — Coleta Mobile + Fechamento Imediato de Segurança
*(Executar imediatamente quando o celular estiver conectado, seguindo detalhes de `.claude/skills/extratos-vendas-mobile/SKILL.md`.)*
1. Usar **`02 - Recursos\scripts\coletar_mobile_t3.py`**:
   - **`iFood Pago` (`conta #14`):** `python "...\coletar_mobile_t3.py" --app ifood_pago --importar` (lê da tela, valida saldo `R$ 0,00`, trata `"Retenção"` e importa via backup prévio).
   - **`Ton Lourdes` (`conta #6`, `maquininha #2`):** `python "...\coletar_mobile_t3.py" --app ton_lourdes --importar` + conferir **`Minhas Vendas`** se houver venda pendente em cartão/Pix.
   - **`Ton Galego` (`conta #5`, `maquininha #3`, Dual App XSpace `user 999`):** pedir rapidamente ao Leonardo para abrir a conta duplicada (`Francisco José da Silva`), validar com `coletar_mobile_t3.py --app ton_galego --importar` (**PROIBIDO** usar `open br.com.stone.ton`) + conferir **`Minhas Vendas`** se aplicável.
2. **FECHAMENTO IMEDIATO DE SEGURANÇA (ANTES DE CONTINUAR PARA A WEB):**
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_mobile_t3.py" --fechar-conexao
   ```
   E chamar na mesma hora `device_close(hostId="local", deviceId="LZVOOB7HVSKFZDHU", shutdown=false)`, enviando aviso curto ao Leonardo: **"Conexão com o celular encerrada com segurança — já pode desconectar/desligar o aparelho. Seguindo para os portais web."**

### Fase 2 — Coleta dos 5 Portais Web (Zero Janela "Salvar Como")
Seguir a ordem otimizada (enfileirar 99Food primeiro por causa da fila de 5–12 min):

1. **99Food (`https://merchant.99app.com/pt-BR/manager/report`) — Passo 1 (Enfileirar):**
   - Aba **Configuração do relatório** → clicar nas coordenadas do radio card **Dados do pedido** (nunca só no texto!).
   - **TRAVA OBRIGATÓRIA DOM (`7001_` vs `6001_`):** confirmar via DOM que `(document.body.innerText || '').includes('ID do pedido')` antes de prosseguir! *(Se não aparecer, está em `Dados da loja` `6001_` que falha com HTTP 400.)*
   - **Selecionar lojas** → marcar `Todas as lojas` (`Pizzaria Monavi`) → **Confirmar**.
   - **Métricas personalizadas** → **Selecionar tudo**.
   - **Selecionar datas (`D-2` a `D-1`)** pelo datepicker Vue (`.pb-date-editor.pb-range-editor` → `.pb-picker-panel__content.is-left` → `td.available`), nunca por digitação simples.
   - Clicar em **Criar tarefa de relatório** → confirmar `"Gerando..."` (**Ver**).
2. **iFood (`https://portal.ifood.com.br/orders` + fallback `pizzariamonavi@gmail.com`):**
   - **Exportar** (`Relatório personalizado`, últimos 30 dias até `D-1`) → **Gerar relatório**.
   - Baixar por `/reports-for-merchant/?tab=1` ou, se retornar `403`/vazio, pegar o link assinado de `naoresponder@ifood.com.br` em `pizzariamonavi@gmail.com` (`relatorios.ifood.com.br/...`) e salvar como **`.xlsx`** *(bytes OOXML diretos; nunca usar `read_only=True` no `openpyxl`)*.
3. **Rede (`https://meu.userede.com.br/i/relatorio/vendas/#/`):**
   - Garantir período cobrindo **`D-1` e `D`** → `a.-Excel` → manter **relatório detalhado** → **gerar arquivo para baixar** → aguardar `green_check.svg` → acionar `document.querySelector('#download-start').click()` no DOM.
4. **Pluxee (`Flutter Web` — Alimentação + Refeição):**
   - Ativar `flt-semantics-placeholder` se oculto; em **Consultar Extrato**, baixar **PLUXEE ALIMENTACAO** e **PLUXEE REFEICAO** (janela 30 dias até `D` → marcar cabeçalho → **Download** → **Arquivos Solicitados** → linha 1 de hoje).
   - `coletar_downloads_t3.py` move automaticamente arquivos `100% ANTECIPADO` sem líquido apurável para `Planilhas Monavi Entrada\Pluxee_Agendados\`.
5. **Tuna Pagamentos (`https://console.tuna.uy/cardapio-web/cardapio-web/14642/settings/reports`):**
   - Filtrar **`D-1` a `D`** (`Status = Finalizado`) e exportar `.csv` ou `.xlsx`.
6. **99Food — Passo 6 (Download Silencioso Sem Popup):**
   - Recarregar `/manager/report` → aba **Baixar relatório** → aguardar status **Concluído** na linha `7001_...`.
   - **NUNCA chamar `origOpen`:** injetar `window.open = (u) => { window.__url99 = u; return null; };` antes de clicar em **Baixar** na linha `7001_...`. Capturar `window.__url99` (`img1.didiglobal.com/static/soda_private_m/...`) sem abrir nenhuma janela do Windows.
7. **Coletar, Importar e Fechar Abas:**
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\coletar_downloads_t3.py" --url-99 "<URL_CAPTURADA>" --minutos 180 --verificar
   ```
   - Verificar `0 erro(s)` nas últimas 30 linhas de `E:\Agentes IA Monavi\Planilhas Monavi Entrada\consolidacao.log`.
   - Fechar **todas** as abas abertas com `t3_preview_close`.
   - Confirmar gate `exit 0`:
     ```powershell
     python "E:\Agentes IA Monavi\02 - Recursos\scripts\verificar_consolidacao_dia.py" --dia-alvo <D-1> --auditar-vps --dias <D-2>,<D-1>
     ```

### Fase 3 — Triagem por Subagente Barato (`flash`) + Revisão e Escrita pelo Agente Principal
1. Rodar auditoria read-only estruturada:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\auditar_vinculos_caixa.py" --dias <D-2>,<D-1> --json
   ```
2. Despachar subagente `invoke_subagent(TypeName="research", Model="flash", Role="Auditor Triagem Caixa")` passando a saída JSON + regras de horário real de entrega (`despacho_paradas` / `[chegou_em - 5 min, entregue_em + 15 min]`) para validar se cada par proposto em `auto_seguros_1a1` tem zero ambiguidade e listar possíveis trocas de modalidade em `exige_decisao_humana`.
3. **Revisão Obrigatória pelo Agente Principal:** o Agente Principal confere item a item os pares `1:1` aprovados na triagem. Somente para os 100% inequívocos (mesmo dia, valor exato, sem dois candidatos), aplica com backup prévio em `/var/backups/gestaocerta/`:
   ```powershell
   python "E:\Agentes IA Monavi\02 - Recursos\scripts\auditar_vinculos_caixa.py" --dias <D-2>,<D-1> --aplicar-seguros --confirmar
   ```
   - **Regra `[2_maq_1_pedido]` (Aprovada pelo Leonardo em `11/12`):** quando `2` vendas seguidas na mesma maquininha (`<= 3 min`) somarem exatamente o valor total de `1` pedido na mesma janela de entrega/entregador, **dividir o pedido (`caixa_pedido_pagamentos_override`) e conciliar automaticamente nas duas vendas** após revisão do Principal — a Rede nunca pode ficar com recebimento em aberto.
   - **Regra `[ton_1a1_direto]` (Aprovada pelo Leonardo em `12/12`):** quando uma venda na **Ton Lourdes** ou **Ton Galego** (`Lista de vendas` / `Extrato`) bater exatamente em data, valor e janela de entrega/entregador com `1` pedido direto em aberto, **dar baixa/conciliar automaticamente sem perguntar** após revisão do Principal.

### Fase 4 — Auditoria Independente ("Quem faz não confere") e Relatório Somente de Exceções
1. Despachar subagente independente `invoke_subagent(TypeName="research", Model="flash", Role="Conferente Independente")` (somente leitura) para confirmar:
   - `verificar_consolidacao_dia.py --dia-alvo <D-1> --auditar-vps --dias <D-2>,<D-1>` retornando **código 0**.
   - Saldos das contas móveis (`#14`, `#6`, `#5`) fechando com **erro `R$ 0,00`** e zero duplicidades.
2. **Fronteira do que NUNCA automatizar sozinho (apresentar ao Leonardo apenas estes itens no retorno final):**
   - **Dinheiro vivo** (`money`) apenas como total informativo de gaveta (`dinheiro_gaveta_informativo`). *(Fiados `debt_book` já são auto-conferidos e entram sozinhos na folha semanal.)*
   - Pedidos em **Cartão** (`credit_card`/`debit_card`/`food_voucher`) ausentes em Rede, Ton Lourdes, Ton Galego, Tuna e Pluxee (informando motoboy, horário e `forma_pagamento_cobrada` do app).
   - **Vendas pagas soltas** na Rede (`aprovada`/`pago`, nunca negadas/expiradas), sugestões compostas (`1:N`, `N:1`, `2 Pix`) e **pares ambíguos / saídas bancárias novas** sem regra aprendida.

---

## Checklist Final Antes de Entregar ao Leonardo

- [ ] Celular desconectado logo após Fase 1 (`agent-device.cmd close` + `device_close`) com aviso explícito enviado.
- [ ] Todos os 5 portais de `D-1` (+ madrugada `D`) importados (`0 erro(s)` no lote atual) e abas fechadas (`t3_preview_close`).
- [ ] `verificar_consolidacao_dia.py --dia-alvo <D-1> --auditar-vps --dias <D-2>,<D-1>` retornou **código 0**.
- [ ] Vínculos `1:1` seguros revisados pelo Agente Principal e aplicados com backup prévio na VPS.
- [ ] Subagente independente (`flash`) aprovou a conferência pós-escrita em `?mode=ro`.
- [ ] Resposta final enxuta mostra **apenas** o resumo validado e os itens que dependem de decisão humana do Leonardo.
