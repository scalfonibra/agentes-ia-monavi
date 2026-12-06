---
tags: projeto, como-operar, bmgc
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: 'README', why: 'Define como operar o projeto Biblia Monavi e Gestao Certa'}
  - {doc: '1 - Destino Desejado da Biblia Monavi e Gestao Certa', why: 'Alinha operacao ao destino do projeto'}
  - {doc: 'Lista de Descobertas', why: 'Fila de descobertas vinculada na secao 6'}
---

SE entrando no projeto BMGC para atualizar versiculos ou iniciar um trabalho pendente:
  ler `README.md`, os cinco documentos de `A - Fundacao/` e a pagina correspondente em `B - Base/` antes de editar
SENAO:
  nenhuma acao necessaria

> Escopo: regras praticas de manutencao e uso da Arvore Biblica `BMGC` | nao substitui as rules gerais em `.claude/rules/`

# Como operar o projeto Biblia Monavi e Gestao Certa

## 1. O que o projeto e
Projeto mestre de organizacao historica e acompanhamento continuo da Pizzaria Monavi e do ERP Gestao Certa em arvore de tarefas paginada (**Livro -> Capitulo -> Versiculo**). Ver [1 - Destino Desejado](1%20-%20Destino%20Desejado%20da%20Biblia%20Monavi%20e%20Gestao%20Certa.md).

## 2. Onde cada coisa mora
- Fundacao (os cinco documentos, o `Estado.json` e este arquivo): `A - Fundacao/`.
- Arvore Biblica paginada e indice: `B - Base/` (`Indice - Arvore Biblica Monavi.md` e `Pagina 1..3`).
- Trabalhos em execucao vinculados a versiculos especificos: `C - Em Producao/`.
- Pecas validadas: `D - Pronto/`. Saiu de uso: `E - Arquivo/`.
- Fila de descobertas do projeto: `C - Em Producao/Lista de Descobertas.md`.

## 3. Quem faz o que
- Dono (conduz): Operador Principal T3. Devolve a: Leonardo.
- Quem confere: outro agente (diferente de quem executou a entrega) + validacao final do Leonardo em producao.

## 4. Como um versiculo e um trabalho andam
- Cada versiculo nas paginas usa marca binaria: `[✓]` quando validado e `[ ]` quando pendente.
- Quando uma entrega e concluida no ERP ou no workspace, atualizar o versiculo correspondente na Pagina (`[ ]` -> `[✓]`) ou adicionar novo versiculo ao final do Capitulo adequado, e atualizar a contagem no `Indice - Arvore Biblica Monavi.md`.
- Novos trabalhos usam os estados padrao: `sem comecar`, `construindo`, `observando`, `ligado`, `provado`, `fechado`. `Provado` registra consumidor, caminho verificado, numero medido e o que ficou fora. `Fechado` exige cumprir o criterio de pronto palavra por palavra.

## 5. Fechar antes de abrir
Manter o foco em fechar um grupo de versiculos aberto por vez. Surgindo urgencia envolvendo dinheiro, seguranca ou cliente na operacao das `18h–00h`, registrar a descoberta e levar a decisao ao Leonardo antes de alterar producao.

## 6. Descoberta
Pendencia, erro ou melhoria achada durante uma execucao entra primeiro em `C - Em Producao/Lista de Descobertas.md` com fonte, data e impacto. Quem conduz decide em qual Livro/Capitulo ela entra como novo versiculo `[ ]`.

## 7. O que sobe ao humano
Decisao de direcao, prioridade entre Livros, dinheiro, alteracao em cardapios/portais externos ou deploy em producao na VPS sobem ao Leonardo em pergunta unica e objetiva com recomendacao clara.

## 8. O que ler ao entrar no projeto
O `README.md`, depois os cinco documentos de `A - Fundacao/`, depois `B - Base/Indice - Arvore Biblica Monavi.md` e `A - Fundacao/Estado.json`.
