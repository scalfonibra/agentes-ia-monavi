---
tags: crescimento, fundacao, sequencia
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-27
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

Pesquisa inicial concluida em `2026-11-27`, Trabalho 1 (`G02` - Provedores no T3 + Celular) **concluido em 2026-11-27**, Trabalho 2 (`G04` - Auditoria de Seguranca e Backup do Banco) **concluido em 2026-11-28** e Trabalho 3 (`G03` - GitHub privado + Fluxo seguro Local -> VPS) **concluido e aprovado por auditor independente em 2026-11-28** (`scalfonibra/monavi-app-web` sincronizado na `v2.36` / `0b191f0`, ERP testado localmente no PC e script `deploy_gestaocerta_vps.ps1` validado com `HTTP 200`). Proximo trabalho imediato (ultimo da Fase 1): **Trabalho 4 — Triagem do OpenBot + Desligamento seguro na VPS (`G01`)**.

## O Marco

- **Marco ativo (Fase 1):** Arrumar a casa e concluir a soberania local (`G02` fechado; restam `G04`, `G03` e `G01`). `[usuario]`
- **Criterio de sim ou nao:** (1) `[CONCLUIDO em 2026-11-27]` T3 acessivel pelo celular com as 2 contas Google dedicadas ativas; (2) seguranca e permissoes de `/var/lib/gestaocerta/db/app.db` e `/etc/gestaocerta/app.env` auditadas com backup automatico rodando e restauracao testada em copia isolada; (3) codigo do Gestao Certa em repositorio GitHub privado com 1 ciclo completo local -> VPS validado sem queda na abertura das 18h; (4) `12/12` pastas do OpenBot triadas e OpenBot desativado na VPS.
- **Prazo:** Pendente de definicao pelo Leonardo (`[usuario]`).

## A ordem

Ordem aprovada pelo Leonardo em `2026-11-27` (`[usuario]`). Trabalhos `1` a `4` compoem o Marco ativo (Fase 1); `5` e `6` compoem a Fase 2; `7` fica reservado para a Fase 3 (futura, apos casa arrumada e liberacao de rotinas).

| # | Trabalho | O que entrega | Gaps que fecha | Quem faz | Quem confere | Depende de | Pronto quando |
|---|---|---|---|---|---|---|---|
| 1 | Provedores no T3 + Celular Android [CONCLUIDO 2026-11-27] | 2 contas Google dedicadas (`grupoalagoas` e `pizzariamonavi`) ativas no T3 e celular conectado ao T3 no PC de casa (e-mail principal protegido fora do T3; Grok/GPT fora desta fase) | G02 | Leonardo (instalacao/login) + Operador T3 (registro) | Validado em uso real pelo Leonardo (celular + PC) e `orchestrator_capabilities` | nenhum | Celular conectado funcionando com o T3 no PC de casa e 2 contas Google dedicadas ativas (`sim` em 2026-11-27) |
| 2 | Auditoria de Seguranca e Backup do Banco [CONCLUIDO 2026-11-28] | Relatorio de seguranca de bancos/app.env/VPS + agendamento comprovado de backup_diario.sh + teste de restauracao em copia isolada + hardening SSH | G04 | Operador T3 (auditoria e correcoes aprovadas) | Subagente independente (aprovado em 2026-11-28) | nenhum | Checklist de seguranca 100% auditado, backup automatico confirmado rodando e 1 restauracao testada com PRAGMA integrity_check = ok (`sim` em 2026-11-28) |
| 3 | GitHub privado + Fluxo seguro Local -> VPS [CONCLUIDO 2026-11-28] | Repositorio GitHub privado (`scalfonibra/monavi-app-web`) conectado ao PC e a VPS (`v2.36` / `0b191f0`) + Gestao Certa rodando local + `deploy_gestaocerta_vps.ps1` validado | G03 | Operador T3 + Leonardo | Subagente independente (aprovado em 2026-11-28) | Trabalho 2 (backup validado antes de mexer na VPS) | Repo privado ativo sem segredos, ERP testado local e 1 deploy na VPS concluido com 0 queda (`sim` em 2026-11-28) |
| 4 | Triagem do OpenBot + Desligamento seguro na VPS | Mapa das 12 pastas de agentes, migracao do util para o nucleo unico local, arquivamento do resto e desligamento do servico OpenBot na VPS | G01 | Subagente de leitura (triagem) + Operador T3 (migracao e desligamento apos "sim" do Leonardo) | Subagente independente (verifica `0` processos OpenBot e `gestaocerta.service` ativo) | Trabalhos 2 e 3 (Trabalho 1 concluido) | `12/12` pastas triadas, OpenBot desativado na VPS e Gestao Certa operando normalmente |
| 5 | Auditoria de batimento de canais e taxas (Fase 2) | Relatorio datado comparando iFood, Cardapio Web, 99Food, tempos e taxas da maquininha Rede | G05 | Operador T3 | Subagente independente (revisao de calculo/evidencias) + validacao do Leonardo | Trabalho 3 (ambiente local e Git prontos) | Relatorio fechado com `0` divergencias criticas sem explicacao ou correcao |
| 6 | Limpeza visual e ajustes finos do ERP (Fase 2) | Lista priorizada de limpeza de telas aplicada localmente e publicada na VPS | G06 | Operador T3 (implementacao local) + Leonardo (lista de ajustes) | Subagente independente (revisao de codigo/layout) + validacao visual do Leonardo | Trabalho 3 (fluxo local -> VPS pronto) | `100%` dos ajustes priorizados pelo Leonardo aplicados, conferidos e ativos em producao |
| 7 | Acervo da mentoria e inteligencia proativa (Fase 3 - Futura) | Materiais/skills da mentoria Dellamarque em `02 - Recursos/` e primeiras analises proativas (ex.: analise iFood, lucro/prejuizo, cardapio/fotos, 99Food) | G07 | Operador T3 (integracao) + Leonardo (fornecimento de materiais e liberacao de rotinas) | Subagente independente (auditoria da primeira execucao real) | Fase 1 concluida + liberacao explicita do Leonardo para rotinas | Acervo priorizado importado e `>= 1` analise proativa validada rodando sem atraso mensal |

## Regras da Sequencia

- Fechar antes de abrir: se ha trabalho aberto, a proxima abertura ajuda a fechar o que existe.
- Toda peca nova tem quem a use e quando; peca sem chamador nao entra.
- Quem fez nao confere (respeitando a regra de `01 - Sistema/Usuario.md`: nunca disparar multiplos agentes Google simultaneamente; usar execucao sequencial ou Grok quando disponivel).
- Acao irreversivel ou alteracao na VPS/producao exige confirmacao explicita do Leonardo e preservacao da abertura diaria as 18h.
