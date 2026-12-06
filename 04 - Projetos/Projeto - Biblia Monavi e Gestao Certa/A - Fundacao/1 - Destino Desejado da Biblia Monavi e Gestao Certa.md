---
tags: projeto, fundacao, bmgc, destino-desejado
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do projeto BMGC'}
  - {doc: '03 - Crescimento/1 - Destino Desejado', why: 'Alinha a arvore de tarefas ao destino maior da Monavi'}
  - {doc: '2 - Situacao Atual da Biblia Monavi e Gestao Certa', why: 'Proximo documento da fundacao do BMGC'}
---

SE tomando decisao de escopo ou reorganizando os livros e paginas do Projeto Mestre:
  consultar este documento para confirmar a vontade original do Leonardo
SENAO:
  nenhuma acao necessaria

> Escopo: responde "o que eu quero" para a organizacao mestre de todo o historico da Monavi e do Gestao Certa | nao lista versiculos detalhados nem substitui `03 - Crescimento/1 - Destino Desejado.md`

# 1 - Destino Desejado da Biblia Monavi e Gestao Certa

Status: rascunho fiel ao pedido do usuario em `2026-12-03` (aguarda confirmacao final do Leonardo).

## 1. A vontade

Organizar toda a conversa e tudo o que foi construido desde o inicio — desde a importacao do Gestao Certa, implementacao do financeiro, construcao da operacao de entrega, cardapio, infraestrutura e automacoes — em um grande projeto unico para que nem o dono nem o agente se percam. Mostrar claramente o que ja foi concluido e o que ficou faltando em cada etapa desde o comeco. Estruturar esse projeto com pouco texto, no formato de arvore de tarefas usando a referencia da Biblia (**Livro → Capitulo → Versiculo**), separado por **Pagina 1, Pagina 2, Pagina 3** e assim por diante conforme o volume de frentes. `[usuario, 2026-12-03]`

## 2. O que muda para quem

- **Para o Leonardo (dono):** enxerga em segundos, sem textos longos, tudo o que ja existe pronto na operacao e exatamente qual versiculo falta fechar em cada setor. `[usuario]`
- **Para os agentes e threads no T3 Code:** passam a consultar uma unica referencia canonica (Livro, Capitulo e Versiculo) em vez de depender de memoria fragmentada entre sessoes ou criar numeracoes paralelas.
- **Para o ERP Gestao Certa e portais:** reduz o risco de perder ajustes cirurgicos, esquecer fases complementares (como Colaboradores na conciliacao Pluggy ou itens pendentes nos portais) ou duplicar trabalho ja entregue.

## 3. Nao negociaveis

```
SE adicionando ou editando entradas nas paginas da Arvore Biblica:
  manter cada versiculo em 1 linha curta no formato [✓] (concluido) ou [ ] Falta (pendente), sem paragrafos longos
SENAO:
  nenhuma acao necessaria

SE classificando algo como concluido ([✓]) ou pendente ([ ]):
  registrar apenas fatos verificados no codigo, banco, logs de git, diarios ou portais
SENAO:
  nenhuma acao necessaria

SE alterando ou organizando documentacao enquanto a pizzaria opera ou fora do horario:
  nao reiniciar a VPS nem alterar codigo de producao fora de um versiculo explicitamente autorizado pelo Leonardo
SENAO:
  nenhuma acao necessaria

SE delegando revisao ou conferencia de documentos do projeto:
  disparar no maximo 1 subagente Google por vez (execucao sequencial) e atribuir a conferencia a agente diferente de quem redigiu
SENAO:
  nenhuma acao necessaria
```

## 4. Criterio de fim

Este projeto estrutural cumpre o objetivo quando:
1. Toda a linha do tempo real de entregas e pendencias (da importacao inicial `v0.1` ate `v2.53.5`, mais operacao e governanca) estiver mapeada nas 3 Paginas em formato `Livro -> Capitulo -> Versiculo`.
2. Cada versiculo pendente `[ ]` tiver dono claro e proximo passo acionavel ou criterio objetivo de fechamento.
3. Os registros vivos do workspace (`01 - Sistema/Estado.json`, diarios e threads futuras) apontarem para esta arvore quando houver novas entregas ou escolha de proxima frente.
