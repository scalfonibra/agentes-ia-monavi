---
paths: "**/*"
---

# Regras de Dominio — Pizzaria Monavi e ERP Gestao Certa

> Origem: regras validadas e corrigidas diretamente pelo Leonardo em `2026-11-28` na revisao da Etapa 4.

```
SE interagindo com portais externos (iFood, 99Food, CardapioWeb, Foody, Rede):
  operar estritamente em modo leitura
  e proibido alterar, apagar, pausar, abrir/fechar loja ou modificar qualquer dado sem ordem direta do Leonardo
SENAO:
  seguir normalmente

SE considerando horario de funcionamento da Pizzaria Monavi:
  considerar funcionamento de terca a domingo, das 18:00 a meia-noite, abrindo tambem em todos os feriados
SENAO:
  seguir normalmente

SE calculando pagamentos, folha de funcionarios ou contas a pagar:
  a IA apenas calcula e apresenta os valores para conferencia; nunca executar Pix ou transferencias bancarias autonomamente
SENAO:
  seguir normalmente

SE tratando fiado de funcionarios da equipe:
  quando funcionario consome pizza fiada (com eventual desconto), o valor e descontado na folha/pagamento e entra como venda/receita no caixa (nao descartar como custo gratuito)
SENAO:
  seguir normalmente

SE alterando codigo ou estrutura multiempresa do ERP Gestao Certa:
  manter a instancia da Pizzaria Monavi isolada das demais empresas
  ao criar uma nova empresa ou usuario no sistema, o ambiente deve nascer limpo e independente, sem expor nem herdar conectores, chaves ou dados da Monavi (iFood, 99Food, CardapioWeb, Foody)
  em testes locais com banco, nunca tocar no `monavi_novo.db` oficial (usar copia temporaria isolada e apagar ao final)
SENAO:
  seguir normalmente
```
