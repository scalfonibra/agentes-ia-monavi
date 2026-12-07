---
tags: crescimento, fundacao, gaps
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-12-03
connects_to:
  - {doc: '1 - Destino Desejado', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '2 - Situacao Atual', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '4 - Caminho', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '5 - Sequencia', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
---

SE decidindo o que fazer a seguir, ou avaliando se uma proposta fecha algum gap:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: responde a pergunta "o que falta" (a distancia entre o destino e o retrato) | nao responde as outras quatro; cada uma tem o seu documento em `03 - Crescimento/`

# 3 - Gaps

Status: vigente (`G01`–`G09` fechados; pendências operacionais detalhadas na Árvore Bíblica `BMGC`). Validação: `[usuario]`.

Uma entrada por gap. Se o gap nao tem medida, ele ainda e uma tarefa disfarcada: reescrever.

| Id | Distancia (o que separa o destino do retrato) | Destino (secao do documento 1) | Hoje (secao do documento 2) | Medida (como se mede) |
|---|---|---|---|---|
| G01 [FECHADO 2026-11-28] | Fechado: 12/12 pastas de agentes do OpenBot triadas (regras consolidadas em `.claude/rules/regras-monavi.md`, skills migradas para `.claude/skills/`, scripts/manuais salvos em `02 - Recursos/` e backup completo arquivado em `06 - Arquivados/openbot-legado-2026-11-28.tar.gz`); servico `openbot.service` e auxiliares parados e desabilitados na VPS (`0` processos OpenBot rodando) e Gestao Certa operando normalmente (`HTTP 200`), aprovado por auditor independente. | A vontade; Nao negociaveis (Soberania local e Nucleo unico); Criterio de fim #1 | O retrato (0 processos OpenBot na VPS; nucleo unico local no T3) | Processo OpenBot desativado na VPS (`sim`) e `12/12` pastas de agentes triadas (`sim`). |
| G02 [FECHADO 2026-11-27] | Fechado: celular ja esta conectado e funcionando com o T3 no PC de casa, e as 2 contas Google dedicadas (`grupoalagoas` e `pizzariamonavi`) atendem esta fase. E-mail principal mantido desconectado por seguranca; Grok sem token; GPT sem token e reservado para projeto separado do curso do Dellamarque `[usuario]`. | A vontade; Nao negociaveis (Custo enxuto e Protecao das contas Google); Criterio de fim #1 | O retrato (Acesso pelo celular ativo; 2 contas Google dedicadas conectadas) | Celular conectado funcionando (`sim`) e 2 contas Google dedicadas ativas no T3 (`sim`). |
| G03 [FECHADO 2026-11-28] | Fechado: repositorio GitHub privado `https://github.com/scalfonibra/monavi-app-web.git` reconciliado e sincronizado no commit `0b191f0` (tag `v2.36`) no PC (`E:\Banco de Dados Monavi\app` e `backup-vps/gestaocerta`), na VPS (`/opt/gestaocerta/app`) e no GitHub (`origin/main`) com `0` segredos; ERP validado rodando localmente no PC (`23/23` modulos e `HTTP 200` em 7 rotas) e 1 ciclo completo de deploy seguro (`deploy_gestaocerta_vps.ps1`) validado e aprovado por auditor independente com `0` queda. | Nao negociaveis (Nao quebrar producao); Criterio de fim #1 e #2 | O retrato (Git v2.36 ativo no PC, VPS e GitHub) | Repositorio GitHub privado conectado ao PC e a VPS (`sim`) e `1` ciclo completo de validacao local -> deploy na VPS concluido com 0 minutos de indisponibilidade (`sim`). |
| G04 [FECHADO 2026-11-28] | Fechado: auditoria 100% concluida, permissoes 750/640 aplicadas na VPS, backup diario ampliado cobrindo monavi_novo.db, master.db e empresas/*.db com PRAGMA integrity_check e cron 06:15 validado sem erro, SSH com autenticacao por senha desabilitada e copias off-site sincronizadas no PC (18 backups). Restauracao testada com PRAGMA integrity_check = ok em 3 bases por auditor independente. | A vontade; Nao negociaveis (Protecao de dados sensiveis); Criterio de fim #4 | O retrato (Bancos protegidos em 640/750, cron 06:15 ativo, backups off-site) | Checklist 100% auditado (`sim`), backup automatico rodando (`sim`) e restauracao testada com `PRAGMA integrity_check = ok` (`sim`). |
| G05 [FECHADO 2026-11-28] | Fechado: auditoria formal concluida na janela de 8 dias fechados (`17/11` a `25/11`, `390` pedidos validos) com `0` erros de calculo em CardapioWeb, CMV (`390/390`), iFood (`77/77`), Caixa (`110/110`), Foody (`382` entregas, `0` tempos negativos) e Rede (`42` transacoes, `0` erros de taxa). Relatorio salvo em `05 - Trabalho/Auditoria de Batimento de Canais e Taxas/C - Pronto/Relatorio - Auditoria G05 2026-11-28.md`. Automacoes de download (iFood, 99Food, Rede, Pluxee) e tratamento de gorjeta na maquininha registrados na Etapa 8 (`G08`). | A vontade; Criterio de fim #2 e #3 | O retrato (Motor de calculo do ERP auditado com 0 erros criticos) | Relatorio datado de auditoria de batimento entre iFood, Cardapio Web, 99Food e Rede com `0` divergencias criticas sem explicacao ou correcao (`sim` em 2026-11-28). |
| G06 [FECHADO 2026-12-03] | Fechado integralmente da `v2.37` ate a `v2.53.7` (limpeza visual do painel, Inicio 80/20, separacao Entregas x Equipe e Dashboard Executivo em Resumo & Canais com tooltips flutuantes, encerrando `Livro II 2:4` do `BMGC`). | O que muda para quem; Criterio de fim #4 | O retrato (Painel ERP `v2.53.7` em producao) | `100%` dos itens priorizados publicados em producao (`sim` em 2026-12-03). |
| G07 [FECHADO 2026-12-07] | Fechado: acervo FoodGrowth importado e deduplicado em `02 - Recursos/mentoria-dellamarque/` (`27` aulas, manuais FotoRAD/CopyRAD, `11` pacotes + `10+` skills instaladas, `7` fontes indexadas no caderno oficial do NotebookLM `9971f657-601c-458a-856e-6c7ad45e414f`); criadas 2 skills proativas (`alerta-proativo-monavi` e `atualizar-insumos-monavi`) ligadas ao motor determinístico `02 - Recursos/scripts/alerta_proativo_monavi.py`; 1º ciclo real executado sobre a VPS (`05 - Trabalho/Inteligencia Proativa Monavi/C - Pronto/Relatorio - Alerta Proativo 2026-12-07.md`); e rotinas semanais/régua `7/15/30d` ativadas no T3 Code (Windows backup off-site ativo em `AtLogOn`), aprovado por auditor independente. | A vontade; O que muda para quem; Criterio de fim #3 e #4 | O retrato (Acervo em `02 - Recursos/mentoria-dellamarque/`, NotebookLM indexado e 1º ciclo proativo aprovado em `2026-12-07`) | Acervo priorizado da mentoria importado para `02 - Recursos/` (`sim`) e controles proativos operando com `>= 1` ciclo real validado após liberação explícita do Leonardo (`sim` em 2026-12-07). |
| G08 [FECHADO 2026-12-01] | Fechado: Conciliador Monavi automatico ativo para iFood, 99Food, Rede, Tuna e Pluxee + Fechamento de Caixa lado a lado (CardapioWeb x Apps) com tags clicaveis e `So pendentes` padrao (`v2.44.20`, commit `1fb3cd5`). | A vontade; Criterio de fim #2 e #3 | O retrato (Conciliacao automatizada via extensao e ERP `v2.44.20`) | Fluxo automatizado de coleta/consolidacao validado em producao (`sim` em 2026-12-01). |
| G09 [FECHADO 2026-12-01] | Fechado: integracao Open Finance Pluggy (`backend/pluggy_service.py`, `v2.45.4`, commit `36bf76b`) ativa em producao com credenciais protegidas em `/etc/gestaocerta/app.env` (`640`), widget Pluggy Connect + webhook `/api/v1/webhooks/pluggy` e 1a sincronizacao real validada com `505` movimentacoes novas (`0` duplicadas) de Stone Empresas, Itau Empresas e Itau Pessoal. | A vontade; Criterio de fim #2 e #3 | O retrato (Extratos bancarios sincronizando automaticamente via Open Finance Pluggy) | Credenciais Pluggy protegidas no backend (`sim`) e sincronizacao real validada sem duplicidade (`sim` em 2026-12-01). |

## Gaps ainda sem retrato

Gaps confirmados que existem hoje, mas cujo ponto de partida numerico ainda precisa ser medido na execucao:

- **G07 [FECHADO 2026-12-07]:** acervo FoodGrowth catalogado (`MAPA-GERAL-MENTORIA.md` / `RELATORIO-TRIAGEM-SKILLS.md`), vinculado ao NotebookLM e coberto pelas rotinas proativas semanais e de insumos (`Livro IX 1:2–2:2`).
- **Pendencias operacionais detalhadas (`BMGC`):** fila de caixas/extratos Out–Nov e compras detalhadas do Cartao Itau Empresas final `8288` (`04 - Projetos/Projeto - Biblia Monavi e Gestao Certa/A - Fundacao/3 - Gaps da Biblia Monavi e Gestao Certa.md`).
