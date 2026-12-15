---
paths: "**/*"
---

# Regras de Dominio — Pizzaria Monavi e ERP Gestao Certa

> Origem: regras validadas e refinadas diretamente pelo Leonardo em `2026-11-28` na revisao da Etapa 4 e reconciliadas com o codigo do ERP Gestao Certa.

```
SE interagindo com portais externos (iFood, 99Food, CardapioWeb, Foody, Rede):
  operar estritamente em modo leitura
  e proibido alterar, apagar, pausar, abrir/fechar loja ou modificar qualquer dado sem ordem direta do Leonardo
SENAO:
  seguir normalmente

SE considerando horario de funcionamento vs. corte de dia operacional no Gestao Certa:
  considerar o horario de funcionamento ao publico de terca a domingo, das 18:00 a meia-noite, abrindo tambem em todos os feriados
  nas rotinas, entregas, caixa e apuracoes do ERP Gestao Certa, respeitar o corte do `dia_operacional` as 06:00 da manha (`18:00` ate `05:59:59`), pois entregas, taxas e pagamentos finalizados na madrugada (ex.: 01h-02h) pertencem a mesma noite operacional
SENAO:
  seguir normalmente

SE calculando pagamentos, folha de funcionarios ou contas a pagar:
  a IA apenas calcula e apresenta os valores para conferencia; nunca executar Pix ou transferencias bancarias autonomamente
SENAO:
  seguir normalmente

SE distinguindo lanche gratuito da equipe vs. pizza comprada/fiada por colaborador:
  separar sempre os dois casos:
  1. Lanche da equipe (lancado no cliente `Pizzaria Monavi` / `eh_lanche_equipe = 1` para entregadores e equipe): consumo interno gratuito da casa — contabiliza baixa de insumos/CMV (`cmv_status = 'equipe'`), mas nao entra como venda no caixa nem gera desconto individual em folha
  2. Pizza comprada no fiado por colaborador ou entregador (em nome do proprio funcionario, `eh_lanche_equipe = 0`, `debt_book`, com ou sem desconto): venda normal em fiado — o valor e descontado na folha/pagamento dele e entra no caixa como venda/receita
SENAO:
  seguir normalmente

SE alterando codigo ou estrutura multiempresa do ERP Gestao Certa:
  manter a instancia da Pizzaria Monavi isolada das demais empresas
  ao criar uma nova empresa ou usuario no sistema, o ambiente deve nascer limpo e independente, sem expor nem herdar conectores, chaves ou dados da Monavi (iFood, 99Food, CardapioWeb, Foody)
  em testes locais com banco, nunca tocar no `monavi_novo.db` oficial (usar copia temporaria isolada e apagar ao final)
SENAO:
  seguir normalmente

SE qualquer agente ou provedor (Claude, Gemini, Antigravity, Codex, Grok, GPT) executar tarefa com pesquisa/auditoria extensa, implementacao de codigo, edicoes em lote, scripts/comandos pesados, bateria de testes ou revisao independente ("quem faz nao confere"):
  delegar obrigatoriamente a subagentes, mantendo a thread principal enxuta como orquestradora
  respeitar o teto de ate 2 subagentes Google/Antigravity simultaneos, multiplos Codex simultaneos permitidos via `delegate_task`, e a proibicao de subagente criar subagente
  abrir excecao apenas para acoes triviais de 1 leitura/resposta direta ou ferramentas restritas a thread principal (`preview_*` e `device_*`)
SENAO:
  seguir normalmente
```
