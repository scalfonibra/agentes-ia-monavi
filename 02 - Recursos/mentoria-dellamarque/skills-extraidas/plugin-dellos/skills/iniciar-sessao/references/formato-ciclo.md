# Formato - Ciclo

SE criando, revisando ou fechando ciclo:
  aplicar esta estrutura
SENAO:
  nenhuma acao necessaria

> Escopo: camada Ciclo do crescimento. Define unidade temporal finita com criterio binario.

## Regra

Existe um ciclo ativo por vez. O ciclo transforma Estrategia em foco temporal.

## Campos obrigatorios

- ID: `ciclo-N`.
- Nome: humano e memoravel.
- Status: ativo, previsto ou concluido.
- Marco binario: resultado verdadeiro/falso.
- Banda temporal: estimativa, alarme e tolerancia.
- Acoes macro herdadas: o que vem da Estrategia.
- Contexto externo critico: fatos externos que podem afetar o ciclo.

## Fechamento

Um ciclo fecha quando:

- marco binario foi atingido;
- banda temporal estourou e a tese precisa ser revisada;
- decisao humana muda a direcao.

## Teste de fechamento

SE o marco nao for binario:
  reescrever ate virar sim/nao
SENAO SE nao houver banda temporal:
  pedir banda temporal ao humano
SENAO:
  ciclo pode alimentar Tatica
