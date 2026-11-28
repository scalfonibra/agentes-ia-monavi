---
tags: crescimento, fundacao, situacao-atual
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-28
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

Status: vigente (atualizado apos conclusao 100% da Fase 1 em `2026-11-28`).

## Resumo em uma tela

O ERP Gestao Certa **v2.36** (`0b191f0`) esta rodando estavel em producao na VPS Hostinger (`app.gestaocerta.io`) e tambem validado rodando localmente no PC. A **Fase 1 ("Arrumar a casa") foi 100% concluida em 28/11/2026**: o celular Android e as 2 contas Google dedicadas operam no T3 Code (`G02`); a VPS esta protegida com permissoes `750`/`640`, SSH apenas por chave privada, backup diario cobrindo todos os bancos com `cron 06:15` validado e copia off-site sincronizada no PC (`G04`); o codigo do ERP foi reconciliado no repositorio GitHub privado `scalfonibra/monavi-app-web` com fluxo seguro de deploy Local -> VPS (`G03`); e as 12 pastas do OpenBot foram triadas, tendo regras/skills/scripts migrados para o nucleo unico local e o servico OpenBot desligado da VPS (`G01`). Agora o sistema esta pronto para iniciar a **Fase 2** (auditoria de batimento de canais/taxas `G05` e limpeza visual do ERP `G06`).

## O retrato

Todos os numeros abaixo foram medidos em `2026-11-28`, com fonte registrada:

- **Versao do ERP em producao e Git:** `2.36` (commit `0b191f0`, tag `v2.36`) — sincronizado entre `E:\Banco de Dados Monavi\app`, `E:\Agentes IA Monavi\backup-vps\gestaocerta`, `/opt/gestaocerta/app` e `https://github.com/scalfonibra/monavi-app-web.git` (`0` segredos em `git ls-files`) — fonte: `git log` / auditoria `G03`, 2026-11-28.
- **Servidor VPS:** Hostinger `srv2187616` (`189.24.7.6`), Ubuntu 26.04.1 LTS, Caddy HTTPS (`80`/`443`) com proxy para `127.0.0.1:8770` (`gestaocerta.service` `active`), UFW (`22/80/443`), Fail2ban ativo (`sshd`), SSH com `PermitRootLogin prohibit-password` e `PasswordAuthentication no`, uso de RAM em `914 MB` de `7.7 GB` e disco com `10%` de uso (`87 GB` livres) — fonte: auditoria SSH, 2026-11-28.
- **Bancos de dados e backups na VPS e PC:** `/var/lib/gestaocerta/db` (`750`) contendo `monavi_novo.db` (`~50.4 MB`, `640`, `106` tabelas), `master.db` (`61 KB`, `640`, `6` tabelas) e `4` bancos em `empresas/empresa_2.db`..`empresa_5.db` (`942 KB` cada, `640`, `82` tabelas em `empresa_2.db`). Script `/opt/gestaocerta/app/deploy/backup_diario.sh` cobre todos os `6` bancos com `PRAGMA integrity_check`; `cron 06:15` rodou em `2026-11-28` sem erros; `18` backups sincronizados off-site em `E:\Agentes IA Monavi\backups-vps-offsite` via `02 - Recursos/scripts/sincronizar_backups.ps1` — fonte: auditorias `G04`, 2026-11-28.
- **OpenBot na VPS:** **desativado** (`openbot.service`, `openbot-update.timer` e `openbot-update-request.path` `disabled` / `inactive`; `0` processos rodando). Todas as `12` pastas de agentes e o acervo `Shared/Monavi` foram triados no PC e compactados em `06 - Arquivados/openbot-legado-2026-11-28.tar.gz` (`17.4 MB`) — fonte: auditoria `G01`, 2026-11-28.
- **Workspace DellOS v4 local (`E:\Agentes IA Monavi`):** conectado e versionado via SSH no repositorio GitHub privado `git@github.com:scalfonibra/agentes-ia-monavi.git` (`0` segredos em `git ls-files`); `.claude/rules/regras-monavi.md` criada; skills `conciliacao-pedidos-monavi` e `fechamento-diario-monavi` migradas; `02 - Recursos/` populado com `scripts-reconciliacao-legado/`, `acervo-monavi-legado/`, `email_service_legado_v219.py` e `scripts/` operacionais (`0` arquivos de mentoria Dellamarque importados ainda) — fonte: inspecao local PC + GitHub SSH, 2026-11-28.
- **Provedores de IA e acesso remoto no T3 Code:** `2` contas Google dedicadas conectadas (`grupoalagoas` e `pizzariamonavi`) operando sequencialmente; e-mail principal mantido desconectado por seguranca; `Grok` e `GPT` fora desta fase; celular Android ativo e conectado ao T3 no PC de casa — fonte: `[usuario]` + `orchestrator_capabilities`, 2026-11-27/28.

## O que ja existe

| Peca | Estado hoje | Quem usa |
|---|---|---|
| Painel ERP Gestao Certa `v2.36` (`app.gestaocerta.io` e `E:\Banco de Dados Monavi\app`) | Funcionando estavel em producao e testado localmente (`HTTP 200`); consolidacao ativa; pendente auditoria formal de batimento (`G05`) e limpeza visual (`G06`) | Leonardo, equipe de despacho e entregadores |
| Fluxo seguro GitHub + Deploy (`02 - Recursos/scripts/deploy_gestaocerta_vps.ps1`) | Ativo e validado via chave SSH permanente (`git@github.com:scalfonibra/monavi-app-web.git`, tag `v2.36`) | Leonardo e operador T3 |
| Seguranca da VPS + Backups off-site (`02 - Recursos/scripts/sincronizar_backups.ps1`) | Permissoes `750`/`640`, SSH apenas por chave, `18` arquivos `.db.gz` sincronizados no PC e integridade testada | Leonardo e operador T3 |
| Nucleo unico DellOS v4 + Skills e Regras Monavi (`E:\Agentes IA Monavi`) | Base local ativa, `12/12` pastas OpenBot triadas e acervo legado salvo em `02 - Recursos/` e `06 - Arquivados/` | Leonardo e operador principal T3 |

## O que nao foi medido

- **Primeiro disparo automatico do novo `backup_diario.sh` ampliado (`06:15` de `2026-11-29`):** o cron das `06:15` ja rodou sem erro hoje (`app_*.db.gz`), e o script ampliado (`6` bancos) passou no teste manual como `gestaocerta`; falta confirmar o primeiro disparo automatico noturno do novo script em `2026-11-29`. `[externo: cron VPS 2026-11-28]`
- **Batimento auditado de canais e taxas (`G05`):** ainda nao ha auditoria datada comparando iFood, Cardapio Web, 99Food, tempos e taxas de maquininha (Rede) em periodo fechado. `[usuario]`
- **Lista completa de ajustes finos de layout (`G06`):** ainda nao levantada tela por tela com o Leonardo. `[usuario]`
- **Horas semanais gastas em tarefas manuais e acervo da mentoria (`G07`):** pendente para a Fase 3, apos liberacao do Leonardo. `[usuario]`
