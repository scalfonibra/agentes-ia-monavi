---
tags: crescimento, fundacao, caminho
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-28
connects_to:
  - {doc: '1 - Destino Desejado', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '2 - Situacao Atual', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '3 - Gaps', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '5 - Sequencia', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
---

SE decidindo como fechar um gap, ou abrindo projeto ou trabalho:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: responde a pergunta "qual caminho" (como cada gap fecha) | nao responde as outras quatro; cada uma tem o seu documento em `03 - Crescimento/`

# 4 - Caminho

Status: preenchido e aprovado na pesquisa inicial em 2026-11-27 (`[usuario]`).

## Rota 1 [CONCLUIDA em 2026-11-27] - Provedores no T3 e acesso pelo celular Android (fechou G02)

- **O que o destino pede:** operar o sistema local no menor custo viavel via T3 Code, respeitando a protecao das contas Google, e permitir conversar com o operador pelo celular com seguranca.
- **O que ja existia e foi aproveitado:** T3 Code local no PC de casa e as 2 contas Google dedicadas (`grupoalagoas` e `pizzariamonavi`) conectadas.
- **O que mudou (concluido):** acesso pelo celular ja ativo e conectado ao T3 rodando no PC de casa; operacao definida com as 2 contas Google dedicadas (`grupoalagoas` e `pizzariamonavi`), mantendo o e-mail principal desconectado por seguranca; Grok (sem token) e GPT (sem token e reservado para projeto separado do curso do Dellamarque) deixados fora desta fase.
- **Quem fez e quem conferiu:** Leonardo configurou e validou o uso pelo celular e as contas dedicadas; operador principal registrou em `orchestrator_capabilities`.
- **Pronto quando:** celular funcionando com o T3 no PC de casa (`sim`) e 2 contas Google dedicadas ativas no T3 (`sim`) — atingido em `2026-11-27`.
- **Quem usa a peca e em que momento:** Leonardo, diariamente pelo PC de casa e pelo celular sempre que acionar o operador principal no T3.

## Rota 2 [CONCLUIDA em 2026-11-28] - Seguranca do banco e fluxo GitHub/Deploy seguro do ERP (fechou G04 e G03)

- **O que o destino pede:** manter dados sensiveis de clientes protegidos e com backup comprovado, e desenvolver/testar o ERP Gestao Certa localmente no PC antes de publicar na VPS sem interromper a operacao diaria (abertura as 18h).
- **O que ja existe e se aproveita:** VPS Hostinger `189.24.7.6` com chave SSH dedicada (`monavi_vps_ed25519`), Gestao Certa v2.36 (`0b191f0`) rodando estavel via `gestaocerta.service` e Caddy HTTPS, script `deploy/backup_diario.sh` ampliado e copia local em `E:\Banco de Dados Monavi\app` + `backup-vps/gestaocerta`.
- **O que muda:** auditadas permissoes (`750`/`640`), firewall, protecao de `/var/lib/gestaocerta/db/monavi_novo.db` (`master.db` e `empresas/*.db`) e `/etc/gestaocerta/app.env`; confirmado cron `06:15` do `backup_diario.sh` com restauracao testada em copia isolada; conectado repositorio GitHub privado `scalfonibra/monavi-app-web` ao PC e a VPS; validado o ERP rodando localmente e executado deploy controlado via `02 - Recursos/scripts/deploy_gestaocerta_vps.ps1`.
- **Quem faz e quem confere:** operador principal T3 realiza a auditoria e prepara o fluxo Git/deploy (com confirmacao explicita do Leonardo antes de qualquer escrita ou restart na VPS); conferencia por subagente independente (que nao executou a alteracao) + validacao do Leonardo em `app.gestaocerta.io`.
- **Pronto quando:** auditoria de seguranca concluida, backup automatico rodando com restauracao comprovada em copia isolada, repositorio GitHub privado conectado e 1 ciclo local -> VPS concluido com 0 queda na abertura das 18h.
- **Quem usa a peca e em que momento:** Leonardo e operador principal T3 em toda manutencao, correcao ou evolucao do ERP Gestao Certa.

## Rota 3 [CONCLUIDA em 2026-11-28] - Consolidacao no nucleo unico e desligamento do OpenBot (fechou G01)

- **O que o destino pede:** aposentar o OpenBot (licenca nao comercial), sair da proliferacao de agentes isolados, manter VPS exclusiva para a aplicacao web e consolidar todo conhecimento util localmente sob 1 operador principal portavel.
- **O que ja existe e se aproveita:** backup completo de `/var/lib/openbot/AGENTS.md` e das 12 pastas de agentes salvo em `backup-vps/openbot/`, alem da estrutura local `.claude/rules/`, `.claude/skills/`, `02 - Recursos/` e `06 - Arquivados/`.
- **O que muda:** triar as 12 pastas de agentes no backup local; migrar apenas regras, scripts ou prompts realmente uteis para o nucleo local; arquivar o legado nao aproveitado em `06 - Arquivados/`; apos confirmacao explicita do Leonardo, parar e desabilitar o servico OpenBot na VPS (sem apagar os backups locais).
- **Quem faz e quem confere:** subagente de leitura faz o inventario das 12 pastas; operador principal propoe o destino de cada item e desliga o OpenBot apos autorizacao explicita do Leonardo; conferencia independente verifica `0` processos OpenBot na VPS e estabilidade do `gestaocerta.service`.
- **Pronto quando:** `12/12` pastas triadas com destino registrado, `0` processos OpenBot rodando na VPS e ERP Gestao Certa respondendo normalmente.
- **Quem usa a peca e em que momento:** Leonardo e operador principal T3 em todas as sessoes locais, mantendo a VPS dedicada exclusivamente ao ERP.

## Rota 4 - Conferencia de canais/taxas e limpeza visual do ERP (Fase 2 - fecha G05 e G06)

- **O que o destino pede:** garantir confiabilidade dos numeros consolidados (iFood, Cardapio Web, 99Food, tempos e taxas da maquininha Rede) e remover excessos de informacao nas telas diarias do ERP.
- **O que ja existe e se aproveita:** servicos ja prontos no Gestao Certa v2.36 (`cw_service.py`, `foody_service.py`, `maquininha_import_service.py`, `canal_financeiro_service.py`, `dre_service.py`, `caixa_service.py`), frontend atual, skill `conciliacao-pedidos-monavi` e scripts de reconciliacao em `02 - Recursos/scripts-reconciliacao-legado/`.
- **O que muda:** executar conferencia formal de um periodo fechado comparando os canais e taxas e gerar relatorio datado; levantar com Leonardo o que sai ou melhora em cada tela; aplicar ajustes localmente e subir via fluxo Git validado na Rota 2.
- **Quem faz e quem confere:** operador principal T3 executa a auditoria de dados e os ajustes locais; subagente independente confere relatorio/codigo e Leonardo valida as telas antes do deploy.
- **Pronto quando:** relatorio de batimento datado registra `0` divergencias criticas sem explicacao/correcao e `100%` dos ajustes de tela priorizados pelo Leonardo estao validados em producao.
- **Quem usa a peca e em que momento:** Leonardo nas conferencias financeiras e na gestao diaria do painel ERP.

## Rota 5 (Fase futura) - Mentoria Dellamarque e inteligencia proativa (fecha G07)

- **O que o destino pede:** incorporar skills da mentoria (ex.: analise semanal do iFood) e ativar alertas proativos de lucro/prejuizo, CMV, cardapio/fotos e oportunidades na 99Food, somente depois de arrumar a casa e com liberacao explicita para rotinas.
- **O que ja existe e se aproveita:** pasta `02 - Recursos/`, sistema de skills em `.claude/skills/` e base de dados consolidada no Gestao Certa.
- **O que muda:** importar materiais da mentoria para `02 - Recursos/` e transformar processos recorrentes em skills do nucleo unico; ativar cadencias/alertas somente apos autorizacao explicita do Leonardo.
- **Quem faz e quem confere:** Leonardo fornece o material da mentoria e libera a fase; operador principal integra as skills; subagente independente confere a primeira execucao real antes de entrar na rotina.
- **Pronto quando:** acervo priorizado da mentoria esta em `02 - Recursos/` e pelo menos `1` analise/controle proativo roda validado no ciclo acordado sem atraso mensal.
- **Quem usa a peca e em que momento:** Leonardo, em revisoes semanais e mensais de gestao da Pizzaria Monavi, somente apos conclusao da Fase 1 e liberacao de rotinas.

## Rota 6 (Passo 9) - Extrato bancario automatico via API Pluggy / Open Finance (fecha G09)

- **O que o destino pede:** puxar automaticamente no Gestao Certa (aba **Financeiro -> Extratos**) os extratos e saldos das contas bancarias cadastradas no `meu.pluggy.ai/connections`, eliminando exportacao manual de OFX/CSV e evitando depender de app de banco no celular.
- **O que ja existe e se aproveita:** modulo `backend/extrato_service.py` (contas, lancamentos de extrato, deduplicacao e classificacao de repasses/despesas) e aba **Financeiro -> Extratos** no frontend.
- **O que muda:** criar modulo `backend/pluggy_service.py` (somente server-side, credenciais `PLUGGY_CLIENT_ID` / `PLUGGY_CLIENT_SECRET` protegidas em `.secrets/` e `/etc/gestaocerta/app.env`), autenticar em `POST https://api.pluggy.ai/auth`, listar contas (`GET /accounts`) e puxar transacoes (`GET /transactions?accountId=...&from=...&to=...`) com deduplicacao pelo `id` da transacao Pluggy, vinculando cada conta Pluggy a uma conta bancaria do Gestao Certa com botao **Sincronizar Pluggy** na aba **Extratos**.
- **Quem faz e quem confere:** Leonardo fornece `clientId`, `clientSecret` (via `dashboard.pluggy.ai`) e `itemId`(s) das conexoes em `meu.pluggy.ai/connections`; operador principal T3 implementa e testa localmente em banco isolado; subagente independente audita seguranca (zero vazamento de segredos) antes do deploy na VPS.
- **Pronto quando:** 100% das contas bancarias conectadas no Meu Pluggy sincronizam extrato na aba **Financeiro -> Extratos** do Gestao Certa sem duplicar lancamentos e com `clientSecret` protegido apenas no backend.
- **Quem usa e em que momento:** Leonardo, na conferencia bancaria e fechamento financeiro diario/mensal no Gestao Certa.

## Decisoes

- Prioridade aprovada em `2026-11-27`: concluir primeiro a Fase 1 ("Arrumar a casa": `G02`, `G04`, `G03`, `G01`), depois Fase 2 (`G05`, `G06`), deixando Fase 3 (`G07` - mentoria e automacoes) para depois. `[usuario]`
- Politica de conferencia segura: respeitar o limite de 1 agente Google por vez (`01 - Sistema/Usuario.md`); assim que o Grok estiver ativo no T3 (`G02`), priorizar o Grok ou execucoes sequenciais como conferente independente ("quem fez nao confere").
- Decisao de 2026-11-27 (`G02` fechado): operar esta fase com as 2 contas Google dedicadas (sem conectar o e-mail principal por seguranca, sem depender de Grok/GPT agora); conferencias independentes ("quem fez nao confere") rodam de forma **sequencial** (nunca agentes Google simultaneos). `[usuario]`

## Pontos soltos

- **Prazo-alvo da Fase 2 (`G05` e `G06`):** definir se necessario com o Leonardo.
