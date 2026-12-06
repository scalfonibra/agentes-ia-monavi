---
tags: projeto, bmgc, arvore-biblica, indice-mestre
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: '1 - Destino Desejado da Biblia Monavi e Gestao Certa', why: 'O que o projeto quer'}
  - {doc: '2 - Situacao Atual da Biblia Monavi e Gestao Certa', why: 'Onde o projeto esta'}
  - {doc: '3 - Gaps da Biblia Monavi e Gestao Certa', why: 'O que falta'}
  - {doc: '4 - Caminho da Biblia Monavi e Gestao Certa', why: 'Qual caminho'}
  - {doc: '5 - Sequencia da Biblia Monavi e Gestao Certa', why: 'Em que ordem'}
  - {doc: 'Como Operar', why: 'Regras de operacao e fluxo deste projeto'}
  - {doc: 'Estado', why: 'Estado estruturado deste projeto'}
  - {doc: 'Indice - Arvore Biblica Monavi', why: 'Mapa mestre das 3 paginas e 9 livros'}
  - {doc: 'Pagina 1 - Livros I a III', why: 'Pagina 1 da arvore de tarefas (Fundacao, Base ERP, Pedidos e Cardapio)'}
  - {doc: 'Pagina 2 - Livros IV a VI', why: 'Pagina 2 da arvore de tarefas (Entregas, Equipe/Folha e Caixa/Portais)'}
  - {doc: 'Pagina 3 - Livros VII a IX', why: 'Pagina 3 da arvore de tarefas (Pluggy/DRE, Fruta Baixa e Futuro)'}
  - {doc: 'Lista de Descobertas', why: 'Fila de achados e novos versiculos deste projeto'}
  - {doc: '03 - Crescimento/5 - Sequencia', why: 'Este projeto consolida e organiza a visao historica da empresa e do ERP'}
---

SE retomando a organizacao historica da Monavi ou decidindo o proximo versiculo a executar:
  ler `A - Fundacao/` na ordem e consultar as 3 paginas em `B - Base/`
SENAO:
  nenhuma acao necessaria

> Escopo: README do Projeto Mestre Biblia Monavi e Gestao Certa (`BMGC`) com suas cinco gavetas e ponteiros | nao duplica o conteudo das paginas nem substitui o `Projeto - Engenheiro de Cardapio Monavi`

# Projeto - Biblia Monavi e Gestao Certa

## Identificacao

- **Sigla:** BMGC
- **Ancora no nivel acima:** pedido direto do Leonardo em `2026-12-03` para consolidar todo o historico (`v0.1` ate `v2.53.5` + governanca) em um grande projeto em arvore de tarefas (Livro, Capitulo e Versiculo), paginado e enxuto, mostrando o concluido e o que falta em cada etapa.
- **Dono:** Operador Principal T3 (conduz e mantem atualizado); Leonardo decide direcao e aprova cada pagina.
- **Devolver para:** Leonardo
- **Status:** em execucao (Paginas 1 a 3 geradas em `2026-12-03`; execucao continua dos versiculos pendentes)
- **Contrato de tamanho (estrutura inicial):** 1 sessao (`2026-12-03`); pronto quando as 3 paginas e a fundacao cobrirem `v0.1` a `v2.53.5` + gaps em aberto, com validacao local e conferencia independente aprovada.

## Fundacao

- **1 - Destino Desejado:** `A - Fundacao/1 - Destino Desejado da Biblia Monavi e Gestao Certa.md`
- **2 - Situacao Atual:** `A - Fundacao/2 - Situacao Atual da Biblia Monavi e Gestao Certa.md`
- **3 - Gaps:** `A - Fundacao/3 - Gaps da Biblia Monavi e Gestao Certa.md`
- **4 - Caminho:** `A - Fundacao/4 - Caminho da Biblia Monavi e Gestao Certa.md`
- **5 - Sequencia:** `A - Fundacao/5 - Sequencia da Biblia Monavi e Gestao Certa.md`
- **Como Operar:** `A - Fundacao/Como Operar.md`
- **Estado:** `A - Fundacao/Estado.json`

## Base (Arvore Biblica Paginada)

- **Indice Geral:** `B - Base/Indice - Arvore Biblica Monavi.md`
- **Pagina 1 (Livros I a III):** `B - Base/Pagina 1 - Livros I a III.md`
- **Pagina 2 (Livros IV a VI):** `B - Base/Pagina 2 - Livros IV a VI.md`
- **Pagina 3 (Livros VII a IX):** `B - Base/Pagina 3 - Livros VII a IX.md`

## O que este projeto alimenta no macro

Centraliza a memoria estrutural unica de entregas feitas e pendencias reais da Pizzaria Monavi e do ERP Gestao Certa para `01 - Sistema/Estado.json` e `03 - Crescimento/`, evitando que threads e sessoes diferentes percam o rastro do que ja entrou em producao ou criem listas paralelas.

## Pessoas e agentes

- **Leonardo (dono da Pizzaria Monavi):** define prioridades, valida paginas e autoriza mudancas em producao ou portais.
- **Operador Principal (T3 Code):** mantem a Arvore Biblica sincronizada apos cada entrega e conduz a execucao dos versiculos pendentes.
- **Agente Conferente (subagente independente):** revisa entregas estruturais antes da declaracao de conclusao.
