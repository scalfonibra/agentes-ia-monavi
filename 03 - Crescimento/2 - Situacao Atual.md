---
tags: crescimento, fundacao, situacao-atual
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-27
connects_to:
  - {doc: '1 - Destino Desejado', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '3 - Gaps', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '4 - Caminho', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '5 - Sequencia', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
---

SE precisando saber como o negocio ou o sistema esta hoje:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: responde a pergunta "onde estamos" (o retrato de hoje, medido) | nao responde as outras quatro; cada uma tem o seu documento em `03 - Crescimento/`

# 2 - Situacao Atual

Status: rascunho preenchido na pesquisa inicial (aguardando revisao final dos cinco documentos).

## Resumo em uma tela

O ERP Gestao Certa v2.35 esta rodando em producao na VPS da Hostinger (`app.gestaocerta.io`) e atende bem a operacao diaria (painel ERP, app de entrega e app do entregador funcionando, com consolidacao de canais ja ativa). A transicao de agentes do OpenBot (VPS) para o T3 Code local com DellOS v4 comecou hoje (27/11/2026): o backup de codigo e regras da VPS ja esta no PC, o acesso pelo celular ao T3 no PC de casa e as 2 contas Google dedicadas ja estao funcionando para esta fase, e a auditoria somente leitura dos bancos e seguranca (G04) foi executada com teste isolado de restauracao `ok`; porem o OpenBot ainda roda na VPS, o link e estado do repositorio no GitHub ainda nao foram verificados (sem remote local ou na VPS), ha 4 achados de seguranca/backup para decidir na VPS e o material/skills da mentoria ainda nao foram trazidos para o workspace.

## O retrato

Todos os numeros abaixo foram medidos em `2026-11-27`, com fonte registrada:

- **Versao do ERP em producao:** `2.35` — fonte: `/opt/gestaocerta/app/VERSION` (via backup SSH, 2026-11-27).
- **Arquivos da aplicacao ERP:** `67` arquivos copiados de `/opt/gestaocerta/app`, incluindo `20` arquivos `.py` em `backend/` (caixa, canais financeiros, cardapio, clientes, Cardapio Web, banco, despacho, DRE, entregadores, entregas, equipe, extrato, fichas/CMV, Foody Delivery, inicio, importacao maquininha Rede, master, rastreio, autenticacao e servidor) e frontend web + KDS + PWA do entregador — fonte: inventario SSH/backup local `backup-vps/gestaocerta`, 2026-11-27.
- **Servidor VPS:** Hostinger `srv2187616` (`189.24.7.6`), Ubuntu 26.04.1 LTS, Caddy HTTPS nas portas `80`/`443` fazendo proxy reverso para `127.0.0.1:8770` (`gestaocerta.service`) — fonte: inventario SSH VPS, 2026-11-27.
- **Bancos de dados, seguranca e backups reais na VPS (auditados em 2026-11-27):** banco principal ativo via `DB_PATH` em `/etc/gestaocerta/app.env` (`640`) e `/var/lib/gestaocerta/db/monavi_novo.db` (`45.5 MB`, `640`, SQLite 3.x em WAL, `104` tabelas no teste de restauracao com `PRAGMA integrity_check = ok`), alem de `master.db` (`61 KB`, `644`) e `5` bancos em `empresas/empresa_2.db`..`empresa_6.db` (`942 KB` cada, `644`) dentro de `/var/lib/gestaocerta/db` (`755`). Agendamento `/etc/cron.d/gestaocerta-backup` (`06:15` diario) teve `5` falhas previas de `Permission denied` em `cron.log` e `1` sucesso hoje as `16:15` (`app_2026-11-27_161523.db.gz`, `6.3 MB`); `backup_diario.sh` atualmente esta `-rwxr-xr-x`, mas salva apenas `monavi_novo.db` sem copia off-site (`1.2 GB` acumulados localmente). UFW ativo (`22/80/443`), Fail2ban ativo (`sshd`, `17` falhas / `2` bans), senhas com `PBKDF2-HMAC-SHA256` (`260.000` iteracoes), SSH com `PermitRootLogin yes` e `PasswordAuthentication yes` — fonte: auditoria SSH G04 + `backup-vps/gestaocerta/backend/auth_service.py`, 2026-11-27.
- **Versionamento Git:** `0` repositorios Git configurados em `/opt/gestaocerta/app` na VPS; repositorio local `E:\Agentes IA Monavi` tem `.git` com `0` remotes configurados — fonte: `git remote -v` na VPS e local, 2026-11-27.
- **OpenBot na VPS:** `1` instancia ativa sob usuario `openbot` (`/opt/OpenBot`, dados em `/var/lib/openbot`) com `12` pastas de agentes em `/var/lib/openbot/OpenBot/Agents` — fonte: inventario SSH VPS e `backup-vps/openbot`, 2026-11-27.
- **Provedores de IA no T3 Code local:** `2` contas Google dedicadas conectadas e suficientes para esta fase (`grupoalagoas` e `pizzariamonavi`); e-mail principal mantido desconectado de proposito por seguranca; `Grok` desativado e sem tokens no momento; `GPT` sem tokens e reservado para projeto separado do curso do Dellamarque (nao misturar agora) — fonte: `orchestrator_capabilities` T3 Code + `[usuario]`, 2026-11-27.
- **Acesso remoto pelo celular:** **ativo e funcionando** — Leonardo ja conversa pelo aplicativo no celular conectado ao T3 rodando no PC de casa — fonte: `[usuario]`, 2026-11-27.
- **Workspace DellOS v4 local:** instalado em `E:\Agentes IA Monavi` com `71` arquivos em `.claude/` (incluindo adaptacao `.claude/rules/ambiente-t3.md`), `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` e `0` arquivos de mentoria importados em `02 - Recursos/` — fonte: inspecao local PC, 2026-11-27.
- **Crontabs de usuario verificadas:** `0` tarefas em `crontab -l` de `root`, `openbot` e `gestaocerta` (o cron do backup vive em `/etc/cron.d/gestaocerta-backup`) — fonte: inventario SSH VPS, 2026-11-27.

## O que ja existe

| Peca | Estado hoje | Quem usa |
|---|---|---|
| Painel ERP Gestao Certa v2.35 (`app.gestaocerta.io`) | Funcionando bem em producao, sem estar quebrado; consolidacao de canais ativa com poucos erros encontrados; precisa de limpeza visual/layout (excesso de informacao em tela) `[usuario]` | Leonardo (gestao da Pizzaria Monavi) |
| App de entrega e App do entregador (PWA/KDS do Gestao Certa) | Funcionando bem na operacao diaria `[usuario]` | Equipe de despacho e entregadores da Pizzaria Monavi |
| Acesso pelo celular + 2 contas Google dedicadas no T3 (`grupoalagoas` e `pizzariamonavi`) | Ativo e funcionando no PC de casa e pelo celular `[usuario]` | Leonardo (operacao diaria com o operador T3) |
| Backup inicial da VPS no PC (`backup-vps/`) | Salvo localmente (`gestaocerta` + `openbot/AGENTS.md` + `openbot/Agents`), protegido no `.gitignore` `[externo: backup local 2026-11-27]` | Leonardo e agente T3 (referencia local de migracao) |
| Acesso SSH dedicado PC -> VPS (`monavi_vps_ed25519`) | Configurado e testado com sucesso como `root@189.24.7.6` `[externo: teste SSH 2026-11-27]` | Leonardo e agente T3 (manutencao e deploy futuro) |
| Base operacional DellOS v4 no T3 Code (`E:\Agentes IA Monavi`) | Instalada e adaptada para T3 (`ambiente-t3.md`), `CLAUDE.md` personalizado e Trabalho 2 (`G04`) em `05 - Trabalho/` `[externo: instalacao local 2026-11-27]` | Leonardo e agente principal T3 |
| OpenBot na VPS (`/opt/OpenBot`) | Ainda rodando na VPS, previsto para desligamento apos migracao segura `[usuario]` | Em transicao de saida (uso anterior do Leonardo) |

## O que nao foi medido

- **Execucao automatica futura do cron de backup (`06:15`):** a auditoria de `2026-11-27` concluiu o diagnostico inicial de seguranca e testou restauracao em copia isolada, mas ainda falta observar o proximo disparo automatico das `06:15` sem erro apos os ajustes aprovados pelo Leonardo. `[externo: auditoria G04 2026-11-27]`
- **Batimento auditado de canais e taxas:** embora a consolidacao rode com poucos erros relatados, ainda nao ha auditoria datada confirmando se dados de iFood, Cardapio Web e 99Food, tempos e taxas de maquininha (Rede) batem 100%. `[usuario]`
- **Horas semanais/diarias gastas em tarefas manuais:** nao medido numericamente; relatado qualitativamente como horas por dia e atrasos de 1 a 2 meses em alguns controles. `[usuario]`
- **Repositorio GitHub do Gestao Certa:** link e estado real no GitHub ainda nao foram informados/verificados. `[externo: git local 2026-11-27]`
- **Conteudo das 12 pastas de agentes do OpenBot:** ainda nao foi triado para identificar o que aproveitar (prompts, scripts de reconciliacao, regras) e o que descartar. `[externo: backup local 2026-11-27]`
- **Consumo real de cota/creditos nas 2 contas Google conectadas:** nao medido. `[usuario]`
- **Lista completa de ajustes finos de layout e informacoes desnecessarias no ERP:** ainda nao levantada tela por tela. `[usuario]`
- **Inventario de skills e materiais da mentoria do Dellamarque:** citado que ha materiais e uma skill nova de analise semanal do iFood ainda nao trazidos para `02 - Recursos/`. `[usuario]`
