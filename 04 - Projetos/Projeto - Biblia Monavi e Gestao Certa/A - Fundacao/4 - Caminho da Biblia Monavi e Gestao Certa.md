---
tags: projeto, fundacao, bmgc, caminho
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do projeto BMGC'}
  - {doc: '3 - Gaps da Biblia Monavi e Gestao Certa', why: 'Documento anterior da fundacao'}
  - {doc: '5 - Sequencia da Biblia Monavi e Gestao Certa', why: 'Proximo documento da fundacao'}
---

SE avaliando como fechar qualquer gap de `BG01` a `BG07`:
  seguir a rota definida abaixo, reaproveitando as pecas existentes no ERP e no workspace
SENAO:
  nenhuma acao necessaria

> Escopo: responde "qual caminho" para manter a Arvore Biblica viva e fechar os gaps de `BG01` a `BG07` | nao ordena execucao (ver `5 - Sequencia`)

# 4 - Caminho da Biblia Monavi e Gestao Certa

Status: rascunho proposto em `2026-12-03` para validacao do Leonardo.

## Rota 1 — Manutencao da Arvore Biblica Unica (`BG01`, `BG02`)
- **O que o destino pede:** arvore unica paginada (`Livro -> Capitulo -> Versiculo`), com pouco texto e estado binario (`[✓]` vs `[ ]`), evitando perda de contexto entre threads.
- **O que ja existe e se aproveita:** `01 - Sistema/Estado.json`, `Diario/`, `03 - Crescimento/` e `Projeto - Engenheiro de Cardapio Monavi`.
- **O que muda:** criacao de `Pagina 1` (Livros I–III), `Pagina 2` (Livros IV–VI) e `Pagina 3` (Livros VII–IX) em `B - Base/`, espelhadas pelo indice em `Indice - Arvore Biblica Monavi.md`; futuras atualizacoes editam o versiculo correspondente antes de fechar a sessao.
- **Quem faz / quem confere:** Operador Principal atualiza; subagente independente valida na criacao e Leonardo aprova ajustes de direcao.
- **Pronto quando:** `03 - Crescimento/` e `B - Base/Pagina 1..3` refletirem o mesmo estado atual sem duplicidade.
- **Quem usa e quando:** Leonardo e o Operador Principal no inicio e fechamento de sessoes ou entregas.

## Rota 2 — Fechamento Financeiro e Folha (`BG03`, `BG04`)
- **O que o destino pede:** conciliar Colaboradores no Pluggy (como Entregadores), tratar fatura do cartao Itau Empresas e fechar caixas/extratos pendentes para liberar a DRE mensal real.
- **O que ja existe e se aproveita:** `backend/pluggy_service.py`, `backend/extrato_service.py`, `backend/entregadores_service.py` (padrao da Fase 1 `v2.53.0`), `backend/equipe_service.py` e Extensao Conciliador `v2.3.5`.
- **O que muda:** replicar motor de CPF/frequencia/coluna `✓ Extrato` e baixa de fiado para Colaboradores (DRE `6.1`), investigar API Pluggy de cartoes de credito vs interface de rateio de fatura, e mutirao assistido no Caixa/Extrato para zerar pendencias de Out/Nov.
- **Quem faz / quem confere:** Operador Principal codifica localmente e testa em copia isolada; subagente independente audita; Leonardo confere valores no ERP e valida em producao fora da janela `18h–01h`.
- **Pronto quando:** Fase 2 no ar (`HTTP 200`), fatura do cartao classificavel por categoria/item e 1o fechamento completo de DRE mensal validado.
- **Quem usa e quando:** Leonardo no fechamento semanal de folha e fechamento mensal do financeiro.

## Rota 3 — Cardapio, Portais, Retencao e Governanca (`BG05`, `BG06`, `BG07`)
- **O que o destino pede:** acompanhar resultados reais `7/15/30d`, completar ajustes nos portais, estruturar retencao de clientes e ativar rotinas proativas seguras apenas apos liberacao.
- **O que ja existe e se aproveita:** modulo `Fruta Baixa + Engenheiro de Cardapio` (`v2.53.5`), tarefa agendada `09/12`, `.claude/skills/` e `02 - Recursos/scripts/sincronizar_backups.ps1`.
- **O que muda:** executar ajustes pontuais de portais conforme estoque/decisao, rodar reavaliacao `7/15/30d`, especificar modulo/regua de retencao (`Etapa 5`), agendar backup off-site no Windows e importar acervo da mentoria mediante liberacao.
- **Quem faz / quem confere:** Operador Principal + Subagente independente (codigo e relatorios) + Leonardo (decisoes comerciais e portais).
- **Pronto quando:** ciclo `7/15/30d` acompanhado, backup off-site automatizado e rotinas da Fase 3 aprovadas em operacao.
- **Quem usa e quando:** Leonardo semanalmente na gestao de cardapio e analise gerencial.

## Decisoes
- Manter **9 Livros agrupados em 3 Paginas** (3 Livros por Pagina) para caber confortavelmente na leitura do celular/web e crescer por novos versiculos ou Pagina 4 futura sem quebrar o historico.

## Pontos soltos
- Confirmar com o Leonardo se o cartao `Itau Empresas Visa final 8288` esta conectado para leitura de itens na conta do Meu Pluggy ou se a melhor rota imediata e criar o modal de rateio multi-categoria no pagamento da fatura (`Livro VII 1:3`).
- Confirmar qual versiculo `[ ]` ele quer priorizar apos revisar as 3 Paginas.
