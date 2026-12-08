---
name: consolidar-portais-monavi
description: >-
  Rotina completa e fail-closed para o Muse baixar os relatórios diários de D-1
  (+ madrugada de D) nos 5 portais da Pizzaria Monavi (99Food, iFood, Rede,
  Pluxee Alimentação/Refeição e Tuna), validar os arquivos em disco, consolidar
  no Gestão Certa (https://app.gestaocerta.io), aprovar o gate obrigatório da
  API (/api/v1/canais/faltantes) e cruzar pagamentos pendentes por horário real
  de entrega. Ative sempre que o usuário pedir "iniciar consolidação",
  "iniciar relatórios do dia", "puxar relatório do dia", "conferir caixa",
  "fechar caixa" ou "consolidar portais".
---

# Consolidar Portais e Conferir Caixa Diário (Pizzaria Monavi — Muse)

## Regras Invioláveis

1. **Autonomia ponta a ponta:** o próprio agente abre os portais, dispara as exportações, baixa os arquivos, valida em disco, consolida via script e confere o gate. **Nunca pedir ao usuário para clicar em botões de download** — só acionar o usuário se uma sessão realmente expirar e exigir senha/2FA.
2. **Pluggy fora da automação:** nunca abrir, acessar nem pedir login no Pluggy ou no Gmail pessoal do Leonardo. *(Exceção única autorizada: a conta operacional da loja `pizzariamonavi@gmail.com` somente como fallback para pegar o link oficial de download do relatório de pedidos do iFood.)*
3. **Banco de produção intocável:** se rodar auditoria na VPS (`--auditar-vps`), usar **sempre** leitura pura (`?mode=ro`). Nunca executar `INSERT`, `UPDATE` ou `DELETE` em `monavi_novo.db`.
4. **Trava fail-closed obrigatória:** **NUNCA** declarar consolidação concluída sem executar `scripts/verificar_consolidacao_dia.py` e confirmar **código de saída `0`** (`dias_faltantes = []` para `ifood`, `food99` e `rede` no dia alvo `D-1`).
5. **Retry automático (até 3x por portal):** se um clique, solicitação ou download falhar ou o arquivo não aparecer em disco, diagnosticar toast/modal/rede e tentar até 3 vezes antes de escalar.
6. **Corte operacional (`18:00` às `06:00`):** pedidos feitos até `23:59` podem ser entregues e cobrados entre `00:00` e `01:30` do dia civil seguinte (`D`). Sempre incluir `D-2`, `D-1` e `D` conforme o mapa de cada portal.
7. **Limpeza:** ao concluir, fechar todas as abas abertas pela automação (deixando aberta apenas alguma aba que precise de relogin humano).

---

## Ordem Otimizada de Execução (5 Portais)

Leia o mapa exato de cada portal em `references/` antes de operar no navegador (funciona em Brave/Chrome, Playwright, browser MCP ou navegador compartilhado do T3):

1. **PRIMEIRO — 99Food** → ler `references/mapa-01-99food.md`
   - *Por que primeiro:* a fila do servidor da 99Food leva **5 a 12 minutos**. Crie a tarefa `Dados do pedido` (`D-2` a `D-1`, loja `Pizzaria Monavi`, **Selecionar tudo** em métricas, datas pelo calendário `.pb-picker-panel`) logo no início para processar em paralelo enquanto você baixa os outros 4 portais.
2. **SEGUNDO — iFood** → ler `references/mapa-02-ifood.md`
   - Solicitar em `https://portal.ifood.com.br/orders` → **Exportar** → **Gerar relatório** (janela 30 dias).
   - Se a Central de Relatórios (`/reports-for-merchant/?tab=1`) der `403` ou tabela vazia, pegar o link assinado no e-mail mais recente de `naoresponder@ifood.com.br` em `pizzariamonavi@gmail.com` e salvar como **`.xlsx`** *(o link termina em `.zip`, mas os bytes são `.xlsx` OOXML direto; sempre validar com `openpyxl` **sem `read_only=True`**)*.
3. **TERCEIRO — Rede** → ler `references/mapa-03-rede.md`
   - Em `https://meu.userede.com.br/i/relatorio/vendas/#/`, garantir período cobrindo `D-1` e `D` → clicar `a.-Excel` → no modal `exportar em Excel`, manter **relatório detalhado** → **gerar arquivo para baixar** → aguardar `green_check.svg` → acionar `<button id="download-start">` (`baixar`) direto no DOM (`document.querySelector('#download-start').click()` se `.backdrop-target` cobrir).
4. **QUARTO — Pluxee (Alimentação + Refeição)** → ler `references/mapa-04-pluxee.md`
   - Aplicação **Flutter Web** (`flt-semantics-placeholder`). Baixar **OS DOIS produtos** (`PLUXEE ALIMENTACAO` e `PLUXEE REFEICAO`, janela 30 dias até `D`) em **Consultar Extrato** → marcar todos → **Download** → aba **Arquivos Solicitados** → baixar linha 1 de hoje.
5. **QUINTO — Tuna** → ler `references/mapa-05-tuna.md`
   - Em `https://console.tuna.uy/cardapio-web/cardapio-web/14642/settings/reports`, exportar `.csv` ou `.xlsx` cobrindo `D-1` a `D` (`Status = Finalizado`).
6. **SEXTO — Voltar na 99Food e baixar `.zip`**
   - Recarregar `https://merchant.99app.com/pt-BR/manager/report` → aba **Baixar relatório** → quando status = **Concluído**, clicar em **Baixar** (ou capturar URL assinada `img1.didiglobal.com/static/soda_private_m/...` e passar em `--url-99`).

---

## Consolidação e Gate Fail-Closed (Zero Tokens)

Com os arquivos baixados (em `Downloads`, na pasta do navegador ou passados via `--pasta-downloads`), rodar o coletor da própria pasta `scripts/` desta skill:

```powershell
python "<PASTA_DESTA_SKILL>\scripts\coletar_downloads_muse.py" --minutos 180 --verificar
```

Se tiver capturado a URL assinada da 99Food:
```powershell
python "<PASTA_DESTA_SKILL>\scripts\coletar_downloads_muse.py" --url-99 "<URL_ASSINADA>" --minutos 180 --verificar
```

### Validação obrigatória após o script
1. Conferir as últimas 25 linhas de `E:\Agentes IA Monavi\Planilhas Monavi Entrada\consolidacao.log`:
   - Confirmar **`[OK]`** para todos os portais baixados e **`0 erro(s)`** no lote atual.
   - Se algum arquivo foi para `Erro\`, ler o `.erro.txt`, corrigir a causa e reprocessar.
2. Conferir o gate final (saída com **código `0`**):
   ```powershell
   python "<PASTA_DESTA_SKILL>\scripts\verificar_consolidacao_dia.py" --dia-alvo <D-1> --auditar-vps --dias <D-2>,<D-1>
   ```
   - Se `dias_faltantes` ainda listar algum portal para `<D-1>`, repetir a etapa daquele portal até zerar (ou informar exatamente qual login humano bloqueou, nunca declarando concluído sem exit `0`).

---

## Cruzamento Fino Pedido a Pedido

Após a importação, seguir `references/mapa-06-cruzamento-caixa.md` para classificar todos os pedidos diretos que ficarem abertos (`conferido != 1`) e vendas soltas de maquininha (`sem_pedido` / `pendente`), cruzando por valor e janela real de entrega (`saida_em` / `chegou_em` / `entregue_em`) antes de apresentar o resumo objetivo ao Leonardo.
