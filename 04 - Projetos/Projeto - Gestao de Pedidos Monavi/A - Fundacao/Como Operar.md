---
tags: como-operar, projeto, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: 'README', why: 'Orienta quem entra para operar o GPM'}
---

SE iniciando, conferindo ou encerrando um trabalho do GPM:
  aplicar a rotina abaixo e registrar a evidência na fundação e no estado do projeto
SENAO:
  nenhuma ação necessária

> Escopo: rotina do GPM, responsáveis, estados do trabalho, descobertas e decisões que sobem ao humano | as regras gerais estão no contrato do sistema.

# Como operar o projeto Gestão de Pedidos Monavi

## 1. O que o projeto é

Materializa o pedido de Leonardo de trazer o Gestor, o PDV, a impressão e o Caixa do Dia para o Gestão Certa, com site próprio e fidelidade na Etapa 6. [1 - Destino Desejado](1%20-%20Destino%20Desejado%20do%20Gestao%20de%20Pedidos%20Monavi.md)

## 2. Onde cada coisa mora

- `A - Fundacao/` guarda os cinco documentos, o `Estado.json` e este arquivo.
- `B - Base/` guarda as referências de consulta. `C - Em Producao/` guarda os trabalhos em execução, cada um em `<id> - <Nome>/`. `D - Pronto/` recebe o que foi validado e `E - Arquivo/` recebe o que saiu de uso.
- A fila de descobertas fica em `C - Em Producao/`. [Lista de Descobertas](../C%20-%20Em%20Producao/Lista%20de%20Descobertas.md)

## 3. Quem faz o que

- **Dono e conferente** — Operador Principal T3. Conduz os trabalhos, confere as evidências e devolve o projeto a Leonardo.
- **Executor** — Subagente GPT (Codex).

## 4. Como um trabalho anda

- Cada trabalho tem um dono, um pronto quando e um conferente diferente do executor na Sequência. [5 - Sequência](5%20-%20Sequencia%20do%20Gestao%20de%20Pedidos%20Monavi.md)
- Os estados de avanço são `observando`, `ligado`, `provado` e `fechado`. Antes desse avanço, usar `construindo` ou `sem comecar`.
- `provado` registra quem consome a entrega, onde foi verificada, o número medido e o que ficou fora. `fechado` exige que o pronto quando esteja integralmente atendido.

## 5. Fechar antes de abrir

Conduzir uma entrega aberta. Abrir outra em paralelo quando ela ajudar a fechar a atual. Se a entrega aguarda um resultado indisponível no momento, avançar o próximo trabalho que tenha as dependências satisfeitas. Risco imediato para cliente ou dinheiro tem prioridade.

## 6. Descoberta

Registrar defeito, furo, risco ou dado incorreto na Lista de Descobertas com o que ocorreu, quem encontrou e a fonte. O Operador Principal T3 decide em qual trabalho tratar ou se abre um novo.

## 7. O que sobe ao humano

Subir a Leonardo decisões de direção, dinheiro, cliente, segurança ou ações irreversíveis, com recomendação e uma pergunta por vez. O operador resolve, documenta e relata as decisões operacionais restantes.

## 8. O que ler ao entrar no projeto

Ler o README, os cinco documentos na ordem e, para decidir o próximo passo, consultar a Sequência e o estado do trabalho. Na Etapa 1, consultar também o mapa técnico e a Lista de Descobertas. [README](../README.md) · [Estado](Estado.json) · [Mapa CardápioWeb](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md)
