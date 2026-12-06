---
tags: projeto, fundacao, bmgc, sequencia
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do projeto BMGC'}
  - {doc: '4 - Caminho da Biblia Monavi e Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: 'Indice - Arvore Biblica Monavi', why: 'Lista navegavel dos 9 Livros e suas 3 Paginas'}
---

SE escolhendo a ordem dos proximos trabalhos a partir do Projeto Mestre:
  consultar a tabela abaixo e confirmar a prioridade com o Leonardo
SENAO:
  nenhuma acao necessaria

> Escopo: responde "em que ordem" organizar a Arvore Biblica e atacar os versiculos `[ ]` abertos | nao detalha o passo a passo de codigo

# 5 - Sequencia da Biblia Monavi e Gestao Certa

Status: rascunho inicial de `2026-12-03`.

## 1. Onde paramos

- **Marco estrutural `BG01` concluido hoje (`2026-12-03`):** Arvore Biblica completa montada em 3 Paginas (`Pagina 1: Livros I–III`, `Pagina 2: Livros IV–VI`, `Pagina 3: Livros VII–IX`), cobrindo do `v0.1` ate a producao atual `v2.53.5` (`050cd5d`).
- **Marco automatico ativo (`Livro VIII 2:2`):** Reavaliacao de 7 dias do Cardapio (`Marco 02/12 -> 09/12`) agendada para `09/12/2026` as `10:00`.

## 2. O tamanho real

- **Fase de montagem da Arvore (`Trabalho 01`):** 1 sessao (`2026-12-03`), executado pelo Operador Principal e conferido por subagente independente.
- **Proximos blocos de execucao (`Trabalhos 02 a 06`):** sequenciados por impacto no financeiro, caixa e vendas, a partir da escolha do Leonardo.

## 3. As regras da Sequencia

- Fechar antes de abrir: concluir um trabalho ou grupo de versiculos antes de abrir frente paralela nao relacionada.
- Alteracao no codigo do ERP exige desenvolvimento local, testes isolados, conferencia por agente separado e deploy via `02 - Recursos/scripts/deploy_gestaocerta_vps.ps1` fora do horario `18h–01h` (salvo autorizacao expressa do Leonardo).
- Portais externos (`iFood`, `99Food`, `CardapioWeb`) seguem somente leitura por padrao, salvo instrucao direta do Leonardo por item.

## 4. A ordem

| # | Trabalho (Referencia Biblica) | O que entrega | Gaps que fecha | Quem faz | Quem confere | Depende de | Pronto quando | Risco |
|---|---|---|---|---|---|---|---|---|
| 01 | Montar Arvore Biblica Paginas 1 a 3 (`BMGC`) [CONCLUIDO 2026-12-03] | Fundacao completa + `Indice` + `Pagina 1..3` com `[✓]` e `[ ]` | BG01 | Operador T3 | Subagente independente + Leonardo | nenhum | 3 Paginas cobrindo `v0.1`–`v2.53.5` validadas localmente e por conferente | Baixo |
| 02 | Alinhar governanca macro & backup off-site (`Livro I 2:5, 3:3`) | Reconciliar `03 - Crescimento/` para `v2.53.5` + agendar `sincronizar_backups.ps1` no Windows | BG02, BG07 | Operador T3 | Subagente independente | Trabalho 01 | `03 - Crescimento/` atualizado + tarefa Windows testada puxando 1 backup | Baixo |
| 03 | Cartao Itau no Pluggy & Zerar Pendencias Caixa/Extrato (`Livro VI 2:3`, `Livro VII 1:3, 2:4, 3:3`) | Suporte a itens/rateio de fatura de cartao + fechamento de pendencias Out/Nov + 1a DRE mensal auditada | BG04 | Operador T3 + Leonardo | Subagente independente | Decisao do Leonardo (Pluggy vs rateio) | Fatura classificavel + `0` criticos abertos no mes fechado + DRE Nov fechada | Medio |
| 04 | Fase 2 — Pluggy ⇄ Folha de Colaboradores & Fiados (`Livro V 2:3`) | CPF bancario, frequencia, coluna `✓ Extrato`, DRE `6.1` e baixa de fiados p/ equipe fixa | BG03 | Operador T3 | Subagente independente | Trabalho 01 + aprovacao | Testes locais OK + auditoria aprovada + deploy VPS `HTTP 200` | Medio |
| 05 | Acompanhamento `7/15/30d`, Portais & Retencao (`Livro III 2:4, 2:5, 3:3`, `Livro VIII 2:3`) | Execucao das janelas `09/12`, `17/12`, `01/01`, foto/sabores nos portais e desenho de retencao (`Etapa 5`) | BG05, BG06 | Operador T3 + Leonardo | Subagente independente | Marco `09/12` / decisao | Relatorios de impacto gerados e acoes escolhidas registradas | Baixo |
| 06 | Fase 3 — Mentoria Dellamarque & Rotinas Proativas (`Livro IX 1:2, 1:3, 2:1`) | Importar acervo `G07` em `02 - Recursos/` e ativar alertas recorrentes + rotina de insumos | BG07 | Operador T3 + Leonardo | Subagente independente | Trabalhos 03 e 04 + liberacao explicita | Acervo em `02 - Recursos/` + `>= 1` rotina aprovada operando | Medio |

## 5. Decisoes sobre pontos soltos

- Ordem exata entre `Trabalho 02`, `Trabalho 03` e `Trabalho 04` fica sujeita a prioridade que o Leonardo apontar apos ler as 3 Paginas.

## 6. O que sobe ao humano

- Confirmar se a divisao em 3 Paginas e 9 Livros atende a leitura desejada.
- Escolher qual versiculo `[ ]` atacar primeiro.
- Fornecer eventual acervo restante da mentoria (`Livro IX 1:2`) e confirmar preferencia para fatura do cartao Itau (`Livro VII 1:3`).
