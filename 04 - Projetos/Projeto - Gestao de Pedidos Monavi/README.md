---
tags: projeto, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: '1 - Destino Desejado do Gestao de Pedidos Monavi', why: 'Registra o que Leonardo quer para a operação de pedidos'}
  - {doc: '2 - Situacao Atual do Gestao de Pedidos Monavi', why: 'Registra a linha de base e as fontes da medição'}
  - {doc: '3 - Gaps do Gestao de Pedidos Monavi', why: 'Define as distâncias e as medidas de fechamento'}
  - {doc: '4 - Caminho do Gestao de Pedidos Monavi', why: 'Registra as rotas e as decisões operacionais'}
  - {doc: '5 - Sequencia do Gestao de Pedidos Monavi', why: 'Ordena os trabalhos e os critérios de aceite'}
  - {doc: 'Como Operar', why: 'Define a rotina de condução e conferência do projeto'}
  - {doc: 'Lista de Descobertas', why: 'Reúne os achados que alimentam os trabalhos'}
---

SE entrando para trabalhar no GPM:
  ler os cinco documentos de `A - Fundacao/` na ordem e consultar o estado do projeto
SENAO:
  nenhuma ação necessária

> Escopo: identificação, fundação e organização do GPM | os critérios de entrega estão nos documentos numerados.

# Projeto - Gestao de Pedidos Monavi

## Identificação

- **Sigla** `GPM`.
- **Âncora no nível acima** — pedido direto do Leonardo em 2026-12-12 para trazer o PDV, o Gestor de Pedidos e o Caixa do Dia para o Gestão Certa, deixando o CardápioWeb apenas como ponte de entrada.
- **Dono** Operador Principal T3.
- **Devolver para** Leonardo.
- **Status** em execucao.

## Fundação

- [1 - Destino Desejado](A%20-%20Fundacao/1%20-%20Destino%20Desejado%20do%20Gestao%20de%20Pedidos%20Monavi.md)
- [2 - Situação Atual](A%20-%20Fundacao/2%20-%20Situacao%20Atual%20do%20Gestao%20de%20Pedidos%20Monavi.md)
- [3 - Gaps](A%20-%20Fundacao/3%20-%20Gaps%20do%20Gestao%20de%20Pedidos%20Monavi.md)
- [4 - Caminho](A%20-%20Fundacao/4%20-%20Caminho%20do%20Gestao%20de%20Pedidos%20Monavi.md)
- [5 - Sequência](A%20-%20Fundacao/5%20-%20Sequencia%20do%20Gestao%20de%20Pedidos%20Monavi.md)
- [Como Operar](A%20-%20Fundacao/Como%20Operar.md)
- [Estado](A%20-%20Fundacao/Estado.json)

`A - Fundacao/` guarda a direção e o estado. `B - Base/` guarda as referências de consulta. Os trabalhos passam por `C - Em Producao/`, `D - Pronto/` e `E - Arquivo/`, conforme sejam executados, validados ou retirados de uso.

## O que este projeto alimenta no macro

T01 deixa o catálogo e a base de pedidos prontos para uso pelos módulos do ERP. T02 a T05 entregam ao atendimento, à cozinha, ao despacho e ao caixa a operação de pedidos no Gestão Certa. T06 entrega os pedidos diretos pelo site próprio com cupons e fidelidade. O Operador Principal T3 registra o avanço e a validação das entregas no estado do sistema.

## Pessoas e agentes

- **Leonardo** aprova a direção e recebe o projeto.
- **Operador Principal T3** conduz, confere os trabalhos e atualiza os estados.
- **Subagente GPT (Codex)** executa os trabalhos da Sequência.

O trabalho ativo é o T01 — Base Unificada & Correções do Catálogo. [Lista de Descobertas](C%20-%20Em%20Producao/Lista%20de%20Descobertas.md)
