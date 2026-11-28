---
tags: crescimento, fundacao, gaps
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-28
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

Status: vigente (Fase 1 `G01`–`G04` fechada em `2026-11-28`; abertos `G05`, `G06` e `G07`). Validacao: `[usuario]`.

Uma entrada por gap. Se o gap nao tem medida, ele ainda e uma tarefa disfarcada: reescrever.

| Id | Distancia (o que separa o destino do retrato) | Destino (secao do documento 1) | Hoje (secao do documento 2) | Medida (como se mede) |
|---|---|---|---|---|
| G01 [FECHADO 2026-11-28] | Fechado: 12/12 pastas de agentes do OpenBot triadas (regras consolidadas em `.claude/rules/regras-monavi.md`, skills migradas para `.claude/skills/`, scripts/manuais salvos em `02 - Recursos/` e backup completo arquivado em `06 - Arquivados/openbot-legado-2026-11-28.tar.gz`); servico `openbot.service` e auxiliares parados e desabilitados na VPS (`0` processos OpenBot rodando) e Gestao Certa operando normalmente (`HTTP 200`), aprovado por auditor independente. | A vontade; Nao negociaveis (Soberania local e Nucleo unico); Criterio de fim #1 | O retrato (0 processos OpenBot na VPS; nucleo unico local no T3) | Processo OpenBot desativado na VPS (`sim`) e `12/12` pastas de agentes triadas (`sim`). |
| G02 [FECHADO 2026-11-27] | Fechado: celular ja esta conectado e funcionando com o T3 no PC de casa, e as 2 contas Google dedicadas (`grupoalagoas` e `pizzariamonavi`) atendem esta fase. E-mail principal mantido desconectado por seguranca; Grok sem token; GPT sem token e reservado para projeto separado do curso do Dellamarque `[usuario]`. | A vontade; Nao negociaveis (Custo enxuto e Protecao das contas Google); Criterio de fim #1 | O retrato (Acesso pelo celular ativo; 2 contas Google dedicadas conectadas) | Celular conectado funcionando (`sim`) e 2 contas Google dedicadas ativas no T3 (`sim`). |
| G03 [FECHADO 2026-11-28] | Fechado: repositorio GitHub privado `https://github.com/scalfonibra/monavi-app-web.git` reconciliado e sincronizado no commit `0b191f0` (tag `v2.36`) no PC (`E:\Banco de Dados Monavi\app` e `backup-vps/gestaocerta`), na VPS (`/opt/gestaocerta/app`) e no GitHub (`origin/main`) com `0` segredos; ERP validado rodando localmente no PC (`23/23` modulos e `HTTP 200` em 7 rotas) e 1 ciclo completo de deploy seguro (`deploy_gestaocerta_vps.ps1`) validado e aprovado por auditor independente com `0` queda. | Nao negociaveis (Nao quebrar producao); Criterio de fim #1 e #2 | O retrato (Git v2.36 ativo no PC, VPS e GitHub) | Repositorio GitHub privado conectado ao PC e a VPS (`sim`) e `1` ciclo completo de validacao local -> deploy na VPS concluido com 0 minutos de indisponibilidade (`sim`). |
| G04 [FECHADO 2026-11-28] | Fechado: auditoria 100% concluida, permissoes 750/640 aplicadas na VPS, backup diario ampliado cobrindo monavi_novo.db, master.db e empresas/*.db com PRAGMA integrity_check e cron 06:15 validado sem erro, SSH com autenticacao por senha desabilitada e copias off-site sincronizadas no PC (18 backups). Restauracao testada com PRAGMA integrity_check = ok em 3 bases por auditor independente. | A vontade; Nao negociaveis (Protecao de dados sensiveis); Criterio de fim #4 | O retrato (Bancos protegidos em 640/750, cron 06:15 ativo, backups off-site) | Checklist 100% auditado (`sim`), backup automatico rodando (`sim`) e restauracao testada com `PRAGMA integrity_check = ok` (`sim`). |
| G05 [FECHADO 2026-11-28] | Fechado: auditoria formal concluida na janela de 8 dias fechados (`17/11` a `25/11`, `390` pedidos validos) com `0` erros de calculo em CardapioWeb, CMV (`390/390`), iFood (`77/77`), Caixa (`110/110`), Foody (`382` entregas, `0` tempos negativos) e Rede (`42` transacoes, `0` erros de taxa). Relatorio salvo em `05 - Trabalho/Auditoria de Batimento de Canais e Taxas/C - Pronto/Relatorio - Auditoria G05 2026-11-28.md`. Automacoes de download (iFood, 99Food, Rede, Pluxee) e tratamento de gorjeta na maquininha registrados na Etapa 8 (`G08`). | A vontade; Criterio de fim #2 e #3 | O retrato (Motor de calculo do ERP auditado com 0 erros criticos) | Relatorio datado de auditoria de batimento entre iFood, Cardapio Web, 99Food e Rede com `0` divergencias criticas sem explicacao ou correcao (`sim` em 2026-11-28). |
| G06 | Painel do Gestao Certa funciona, mas exibe excesso de informacoes desnecessarias e precisa de ajustes finos de layout/usabilidade no uso diario. | O que muda para quem; Criterio de fim #4 | O que ja existe (Painel ERP); O que nao foi medido (Lista de ajustes de layout) | `100%` dos itens da lista de ajustes de tela priorizados pelo Leonardo aplicados, validados localmente e conferidos por terceiro. |
| G07 | Materiais e skills da mentoria do Dellamarque (ex.: skill de analise semanal do iFood) ainda nao estao em `02 - Recursos/` e controles/alertas proativos (lucro/prejuizo, CMV, cardapio/fotos, oportunidades 99Food) ainda nao rodam (fase futura, apos arrumar a casa). | A vontade; O que muda para quem; Criterio de fim #3 e #4 | O retrato (`0` arquivos de mentoria em `02 - Recursos/`); O que nao foi medido | Acervo priorizado da mentoria importado para `02 - Recursos/` (`sim`/`nao`) e numero de analises/controles proativos priorizados operando na cadencia acordada sem atraso mensal (`>= 1` ciclo validado apos liberacao de rotinas pelo Leonardo). |
| G08 | Download e consolidacao de relatorios (iFood, 99Food, Rede e Pluxee/vouchers) ainda sao manuais, e transacoes de maquininha com diferenca de gorjeta/acrescimo ficam sem vinculo automatico. | A vontade; Criterio de fim #2 e #3 | O retrato (Importacoes feitas manualmente; Pluxee sem taxa automatica) | Fluxo automatizado (somente leitura) de coleta/consolidacao de iFood, 99Food, Rede e Pluxee + tratamento de gorjeta na maquininha validados em producao (`sim`/`nao`, apos liberacao de rotinas). |

## Gaps ainda sem retrato

Gaps confirmados que existem hoje, mas cujo ponto de partida numerico ainda precisa ser medido na execucao:

- **G05 (Batimento de canais e taxas):** ainda nao foi medida a taxa atual de divergencia entre iFood, Cardapio Web, 99Food e maquininha Rede em um periodo fechado.
- **G06 (Ajustes de layout):** ainda nao existe a lista fechada de campos/blocos que sobram em cada tela do ERP.
- **G07 (Horas manuais e acervo da mentoria):** ainda nao foram medidas as horas semanais gastas nas tarefas manuais nem catalogados os arquivos/skills da mentoria do Dellamarque (explicitamente deixado pelo Leonardo para fase futura, apos arrumar a casa).
