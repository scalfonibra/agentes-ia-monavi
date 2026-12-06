---
tags: modelo, como-operar, projeto
Data de Criacao: 2026-11-21
Ultima Atualizacao: 2026-11-21
connects_to:
  - {doc: 'molde-projeto', why: 'o molde diz que A - Fundacao guarda o Como Operar; este e o modelo geral dele'}
---

SE a skill `criar-projeto` esta no Passo 3 e vai criar `A - Fundacao/Como Operar.md` do projeto novo:
  copiar este modelo, trocar o nome do projeto e preencher so o que esta entre [colchetes]
SENAO:
  nenhuma acao necessaria

> Escopo: modelo geral do Como Operar de um projeto novo (quem faz o que, como um trabalho anda, o que sobe ao humano) | nao substitui as rules do sistema

# Como operar o projeto Engenheiro de Cardapio Monavi

## 1. O que o projeto e
Este projeto materializa o pedido de Leonardo para melhorar o desempenho do cardapio da Monavi. Ver `1 - Destino Desejado do Engenheiro de Cardapio Monavi.md`.

## 2. Onde cada coisa mora
- Fundacao (os cinco documentos, o `Estado.json` e este arquivo): `A - Fundacao/`.
- Consulta que alimenta a producao: `B - Base/`. Trabalhos em execucao, um por casa `<id> - <Nome>/`: `C - Em Producao/`. Validado: `D - Pronto/`. Saiu de uso: `E - Arquivo/`.
- Fila de descobertas do projeto: `C - Em Producao/Lista de Descobertas.md` (criar quando houver uma descoberta que precise de fila).

## 3. Quem faz o que
- Dono (conduz): Codex (conduz e executa). Devolve a: Leonardo.
- Quem confere: Codex (conduz e executa). Nunca quem executou o trabalho.

## 4. Como um trabalho anda
- Cada trabalho tem um dono so, um "pronto quando" escrito e quem confere (outro que o executor), todos na Sequencia (`5 - Sequencia`).
- So quatro palavras de estado, e `construindo` ou `sem comecar` para o que ainda nao rodou: `observando`, `ligado`, `provado`, `fechado`. "Provado" leva junto quem consome, onde foi verificado, o numero medido e o que ficou fora.
- "Fechado" so quando bate o "pronto quando" palavra por palavra.

## 5. Fechar antes de abrir
Ha uma entrega aberta: so abre outra em paralelo se ajuda a fechar a que existe. Se a entrega espera um resultado que nao sai agora, avanca a proxima da Sequencia. Cliente ou dinheiro em risco agora nao esperam.

## 6. Descoberta
Defeito, furo, risco ou dado errado achado na execucao: escrever na fila de descobertas (secao 2) com o que e, quem achou e a fonte. Quem conduz decide: entra num trabalho que existe ou vira trabalho novo.

## 7. O que sobe ao humano
So decisao de direcao, dinheiro, cliente, seguranca ou algo sem volta. Sobe com a decisao pronta e a recomendacao, uma pergunta por vez. O resto o agente resolve, documenta e conta depois.

## 8. O que ler ao entrar no projeto
O README, depois os cinco documentos na ordem, depois a Sequencia e o `Estado.json`. Comecar pela Sequencia e pelo mapa de fontes em `B - Base/Mapa de Fontes.md`; usar o NotebookLM para consultar o material reunido. Nao construir a ferramenta antes de Leonardo escolher o formato.
