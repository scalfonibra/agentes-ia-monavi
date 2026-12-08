---
tags: projeto, pam, como-operar, fundacao
Data de Criacao: 2026-12-08
Ultima Atualizacao: 2026-12-08
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto - Atendimento Monavi'}
  - {doc: '5 - Sequencia do Atendimento Monavi', why: 'Define os trabalhos T01 a T04 regidos por estas regras'}
  - {doc: 'modelo-como-operar', why: 'Copiado do modelo padrao de operacao de projeto'}
---

SE iniciando ou retomando qualquer trabalho dentro do Projeto - Atendimento Monavi:
  ler e seguir este documento junto com `A - Fundacao/`
SENAO:
  nenhuma acao necessaria

> Escopo: regras praticas de operacao do Projeto - Atendimento Monavi (quem faz o que, como um trabalho anda, o que sobe ao humano) | nao substitui as rules globais do sistema nem os cinco documentos da fundacao

# Como operar o projeto Atendimento Monavi

## 1. O que o projeto e

Este projeto materializa o pedido do Leonardo em `2026-12-08` para estruturar o atendimento e o CRM da Pizzaria Monavi no **WhatsApp, iFood e 99Food** usando o metodo do mentor Dellamarque (`projeto-agente-atendimento.md`), resolvendo falhas de comunicacao com respostas curtas (ate 2 linhas), proatividade anti-frustracao, contorno empatico e passagem humana segura. Ver `1 - Destino Desejado do Atendimento Monavi.md`.

## 2. Onde cada coisa mora

- Fundacao (os cinco documentos, o `Estado.json` e este arquivo): `A - Fundacao/`.
- Consulta que alimenta a producao (metodo Dellamarque, ancora original `CRM iFood e 99`, relatorios ao vivo): `B - Base/`. Trabalhos em execucao, um por casa `<id> - <Nome>/`: `C - Em Producao/`. Validado: `D - Pronto/`. Saiu de uso: `E - Arquivo/`.
- Fila de descobertas do projeto: `C - Em Producao/Lista de Descobertas.md` (criar quando surgir uma descoberta ou erro ao vivo que precise de fila).

## 3. Quem faz o que

- **Dono (conduz):** Operador Principal T3 (conduz a estruturacao e entregas tecnicas). **Devolve a:** Leonardo.
- **Quem confere:** Subagente Conferente independente (para entregas tecnicas/documentais) e Leonardo (aprovacao de textos, regras e validacao ao vivo). Nunca quem executou o trabalho.

## 4. Como um trabalho anda

- Cada trabalho (`T01` a `T04`) tem um dono so, um "pronto quando" escrito e quem confere (outro que o executor), todos na Sequencia (`5 - Sequencia do Atendimento Monavi.md`).
- So quatro palavras de estado, e `construindo` ou `sem comecar` para o que ainda nao rodou: `observando`, `ligado`, `provado`, `fechado`. "Provado" leva junto quem consome, onde foi verificado, o numero medido e o que ficou fora.
- "Fechado" so quando bate o "pronto quando" palavra por palavra.

## 5. Fechar antes de abrir

Ha uma entrega aberta: so abre outra em paralelo se ajuda a fechar a que existe. Enquanto `T01` (teste ao vivo iFood e 99Food no humano) nao for validado, nao se altera codigo de robos nem se ativa resposta automatica da IA. Cliente em risco agora nao espera.

## 6. Descoberta

Defeito, furo de fluxo, erro de seletor ou frase inadequada achada durante os testes: escrever na fila de descobertas (`C - Em Producao/Lista de Descobertas.md`) com o que e, quem achou e a fonte. Quem conduz decide: entra no trabalho aberto ou vira ajuste na Sequencia.

## 7. O que sobe ao humano

So decisao de direcao, dinheiro, cliente, seguranca, escolha de canal/conector, aprovacao de textos para cliente ou algo sem volta. Sobe com a decisao pronta e a recomendacao, **uma pergunta por vez** e respostas curtas. O resto o agente resolve, documenta e conta depois.

## 8. O que ler ao entrar no projeto

O `README.md`, depois os cinco documentos de `A - Fundacao/` na ordem (`1` a `5`), depois o `Estado.json` e o relatorio de licoes aprendidas em `B - Base/Relatorio - O que Deu Certo e Errado (06-12).md`. Consultar `02 - Recursos/mentoria-dellamarque/imersao-e-temporada/projeto-agente-atendimento.md` antes de desenhar qualquer etapa do WhatsApp (`T03`) ou aprendizado supervisionado (`T04`).
