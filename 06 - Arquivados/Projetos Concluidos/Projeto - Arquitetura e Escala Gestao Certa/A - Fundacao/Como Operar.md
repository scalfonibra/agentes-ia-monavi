---
tags: projeto, paegc, operacao, fundacao
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Define como operar o Projeto - Arquitetura e Escala Gestao Certa'}
  - {doc: '1 - Destino Desejado da Arquitetura e Escala Gestao Certa', why: 'Materializa as restricoes operacionais e o destino do projeto'}
  - {doc: 'Lista de Descobertas', why: 'Aponta onde registrar descobertas tecnicas durante a execucao'}
---

SE iniciando ou retomando qualquer trabalho do Projeto - Arquitetura e Escala Gestao Certa:
  ler este arquivo e os cinco documentos em A - Fundacao na ordem antes de agir
SENAO:
  nenhuma acao necessaria

> Escopo: regras operacionais especificas do Projeto PAEGC (papeis, estado dos trabalhos, descobertas e limite de horario) | nao substitui as rules em .claude/rules/

# Como operar o projeto Arquitetura e Escala Gestao Certa

## 1. O que o projeto e

Estrutura o Gestao Certa em celulas independentes e banco PostgreSQL 16 multi-schema, eliminando travamentos concorrentes e preparando a base fechada do sistema para multiplas lojas e futura loja web propria, conforme definido em [1 - Destino Desejado](file:///E:/Agentes%20IA%20Monavi/04%20-%20Projetos/Projeto%20-%20Arquitetura%20e%20Escala%20Gestao%20Certa/A%20-%20Fundacao/1%20-%20Destino%20Desejado%20da%20Arquitetura%20e%20Escala%20Gestao%20Certa.md).

## 2. Onde cada coisa mora

- Fundacao (os cinco documentos, `Estado.json` e este arquivo): `A - Fundacao/`.
- Consulta e auditorias que alimentam a producao: `B - Base/`.
- Trabalhos em execucao e lista de descobertas: `C - Em Producao/` e `C - Em Producao/Lista de Descobertas.md`.
- Entregas validadas: `D - Pronto/`. Historico encerrado: `E - Arquivo/`.

## 3. Quem faz o que

- **Dono (conduz):** Operador Principal T3 (executa e testa localmente no PC `E:\Banco de Dados Monavi\app`, em copia temporaria de banco). **Devolve a:** Leonardo.
- **Quem confere:** Subagente Conferente independente (diferente de quem escreveu o codigo) mais aprovacao do Leonardo antes de qualquer deploy na VPS.

## 4. Como um trabalho anda

- Cada trabalho (`T01` a `T06`) tem dono, `pronto quando` escrito e conferente definido na [5 - Sequencia](file:///E:/Agentes%20IA%20Monavi/04%20-%20Projetos/Projeto%20-%20Arquitetura%20e%20Escala%20Gestao%20Certa/A%20-%20Fundacao/5%20-%20Sequencia%20da%20Arquitetura%20e%20Escala%20Gestao%20Certa.md).
- Estados validos na esteira: `sem comecar`, `construindo`, `observando`, `ligado`, `provado` (acompanhado de quem consome, onde foi verificado, numero medido e o que ficou fora) e `fechado` (apenas quando o criterio `pronto quando` bate integralmente).

## 5. Fechar antes de abrir

Quando houver um trabalho aberto em `C - Em Producao/`, novos sub-itens em paralelo entram apenas se ajudarem a fechar o trabalho corrente (ex.: `T04` em paralelo no PC nao altera producao enquanto `T02`/`T03` fecham na VPS).

## 6. Descoberta

Qualquer travamento novo, query divergente ou acoplamento identificado durante a execucao vai para `C - Em Producao/Lista de Descobertas.md` com arquivo/linha e fonte antes de abrir mudanca no codigo.

## 7. O que sobe ao humano

- Confirmacao antes de sobrescrever ou reconciliar arquivos entre VPS e PC (`T01`).
- Autorizacao explicita antes de qualquer deploy na VPS (exclusivamente entre `06:15` e `17:30`), instalacao de servicos (`PostgreSQL 16`, `Caddy`) ou virada de banco (`T05`).
- Decisoes que afetem scripts locais, regras de negocio ou layout visivel para atendentes e entregadores.

## 8. O que ler ao entrar no projeto

Ler `README.md`, os cinco documentos de `A - Fundacao/` na ordem, `A - Fundacao/Estado.json`, `B - Base/Auditoria Inicial VPS vs PC (2026-12-12).md` e `C - Em Producao/Lista de Descobertas.md`.
