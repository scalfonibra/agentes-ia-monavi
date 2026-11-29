---
tags: crescimento, fundacao, sequencia
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-29
connects_to:
  - {doc: '1 - Destino Desejado', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '2 - Situacao Atual', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '3 - Gaps', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '4 - Caminho', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
---

SE abrindo sessao, escolhendo o proximo trabalho ou citando o Marco:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: responde a pergunta "em que ordem" (a ordem dos trabalhos e o Marco) | nao responde as outras quatro; cada uma tem o seu documento em `03 - Crescimento/`

# 5 - Sequencia

Status: preenchido e aprovado na pesquisa inicial em 2026-11-27 (`[usuario]`).

## Onde paramos

**Fase 1 ("Arrumar a casa") 100% CONCLUIDA em 2026-11-28:** Trabalho 1 (`G02` - Provedores/Celular), Trabalho 2 (`G04` - Seguranca e Backup), Trabalho 3 (`G03` - GitHub Privado e Deploy Seguro) e Trabalho 4 (`G01` - Triagem do OpenBot e Desligamento na VPS) todos concluidos e aprovados por auditores independentes. Proximo marco a iniciar (Fase 2): **Trabalho 5 — Auditoria de batimento de canais e taxas (`G05`)**.

## O Marco

- **Marco anterior (Fase 1 - CONCLUIDA em 2026-11-28):** Arrumar a casa e concluir a soberania local (`G02`, `G04`, `G03` e `G01` todos fechados). `[usuario]`
- **Marco ativo agora (Fase 2 — Conferencia e Ajustes do ERP):** Garantir dados 100% confiaveis entre iFood, Cardapio Web, 99Food e maquininha Rede (`G05`) e limpar as telas do Gestao Certa (`G06`).
- **Criterio de sim ou nao (Fase 2):** (1) Relatorio datado de batimento entre canais e taxas com `0` divergencias criticas sem explicacao ou correcao; (2) `100%` dos ajustes visuais priorizados pelo Leonardo aplicados localmente, publicados via `02 - Recursos/scripts/deploy_gestaocerta_vps.ps1` e validados em producao.
- **Prazo:** A combinar com o Leonardo conforme necessidade da operacao.

## A ordem

Ordem aprovada pelo Leonardo em `2026-11-27` (`[usuario]`). Trabalhos `1` a `4` compuseram a Fase 1 (concluida em `2026-11-28`); `5` e `6` compoem o Marco ativo agora (Fase 2); `7` fica reservado para a Fase 3 (futura, apos liberacao de rotinas).

| # | Trabalho | O que entrega | Gaps que fecha | Quem faz | Quem confere | Depende de | Pronto quando |
|---|---|---|---|---|---|---|---|
| 1 | Provedores no T3 + Celular Android [CONCLUIDO 2026-11-27] | 2 contas Google dedicadas (`grupoalagoas` e `pizzariamonavi`) ativas no T3 e celular conectado ao T3 no PC de casa (e-mail principal protegido fora do T3; Grok/GPT fora desta fase) | G02 | Leonardo (instalacao/login) + Operador T3 (registro) | Validado em uso real pelo Leonardo (celular + PC) e `orchestrator_capabilities` | nenhum | Celular conectado funcionando com o T3 no PC de casa e 2 contas Google dedicadas ativas (`sim` em 2026-11-27) |
| 2 | Auditoria de Seguranca e Backup do Banco [CONCLUIDO 2026-11-28] | Relatorio de seguranca de bancos/app.env/VPS + agendamento comprovado de backup_diario.sh + teste de restauracao em copia isolada + hardening SSH | G04 | Operador T3 (auditoria e correcoes aprovadas) | Subagente independente (aprovado em 2026-11-28) | nenhum | Checklist de seguranca 100% auditado, backup automatico confirmado rodando e 1 restauracao testada com PRAGMA integrity_check = ok (`sim` em 2026-11-28) |
| 3 | GitHub privado + Fluxo seguro Local -> VPS [CONCLUIDO 2026-11-28] | Repositorio GitHub privado (`scalfonibra/monavi-app-web`) conectado ao PC e a VPS (`v2.36` / `0b191f0`) + Gestao Certa rodando local + `deploy_gestaocerta_vps.ps1` validado | G03 | Operador T3 + Leonardo | Subagente independente (aprovado em 2026-11-28) | Trabalho 2 (backup validado antes de mexer na VPS) | Repo privado ativo sem segredos, ERP testado local e 1 deploy na VPS concluido com 0 queda (`sim` em 2026-11-28) |
| 4 | Triagem do OpenBot + Desligamento seguro na VPS [CONCLUIDO 2026-11-28] | Mapa das 12 pastas de agentes, migracao de regras/skills/scripts para o nucleo unico local, backup compacto em `06 - Arquivados/` e desligamento do servico OpenBot na VPS | G01 | Subagente de leitura + Operador T3 (desligamento apos "sim" do Leonardo) | Subagente independente (aprovado em 2026-11-28: `0` processos OpenBot e `gestaocerta.service` ativo) | Trabalhos 2 e 3 (Trabalho 1 concluido) | `12/12` pastas triadas, OpenBot desativado na VPS e Gestao Certa operando normalmente (`sim` em 2026-11-28) |
| 5 | Auditoria de batimento de canais e taxas (Fase 2) [CONCLUIDO 2026-11-28] | Relatorio datado comparando iFood, Cardapio Web, 99Food, tempos e taxas da maquininha Rede (`0` erros de calculo) | G05 | Operador T3 | Validado pelo Leonardo em 2026-11-28 | Trabalho 3 (ambiente local e Git prontos) | Relatorio fechado com `0` divergencias criticas sem explicacao ou correcao (`sim` em 2026-11-28) |
| 6 | Limpeza visual e ajustes finos do ERP (Fase 2) [CONCLUIDO 2026-11-28] | Lista priorizada de limpeza de telas aplicada localmente e publicada na VPS (`v2.37`) | G06 | Operador T3 (implementacao local) + Leonardo (lista de ajustes) | Subagente independente (revisao de codigo/layout) + validacao visual do Leonardo | Trabalho 3 (fluxo local -> VPS pronto) | `100%` dos ajustes priorizados pelo Leonardo aplicados, conferidos e ativos em producao |
| 7 | Acervo da mentoria e inteligencia proativa (Fase 3 - EM ANDAMENTO) | `7.1`, `7.2`, `7.3` (`58/60`) e `7.5` (`9` acoes) concluidas; faltando `7.4` (estudo da regiao) e `7.6` (acompanhamento) | G07 | Operador T3 (integracao) + Leonardo (fornecimento de materiais e liberacao de rotinas) | Subagente independente (auditoria da primeira execucao real) | Fase 1 concluida + liberacao explicita do Leonardo para rotinas | Acervo priorizado importado e `>= 1` analise proativa validada rodando sem atraso mensal |
| 8 | Automacao de relatorios de portais e conciliacao fina (`REFAZER DEPOIS` — escopo ajustado pelo Leonardo) | Coleta automatizada (somente leitura) dos portais (Tuna, 99Food, Rede, iFood, Pluxee) + batimento pedido a pedido para fechamento de caixa (quem pagou, repasse real, divergencias); reestruturar depois da Etapa 7 | G08 | Operador T3 | Subagente independente + validacao do Leonardo | Etapa 7 + liberacao explicita de rotinas | Download automatico dos portais + conferencia pedido a pedido validados no fechamento de caixa |

## Regras da Sequencia

- Fechar antes de abrir: se ha trabalho aberto, a proxima abertura ajuda a fechar o que existe.
- Toda peca nova tem quem a use e quando; peca sem chamador nao entra.
- Quem fez nao confere (respeitando a regra de `01 - Sistema/Usuario.md`: nunca disparar multiplos agentes Google simultaneamente; usar execucao sequencial ou Grok quando disponivel).
- Acao irreversivel ou alteracao na VPS/producao exige confirmacao explicita do Leonardo e preservacao da abertura diaria as 18h.
