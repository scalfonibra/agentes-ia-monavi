---
tags: crescimento, fundacao, situacao-atual
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-12-04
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

Status: vigente (atualizado em `2026-12-04` para `v2.53.26`).

## Resumo em uma tela

O ERP Gestao Certa **v2.53.26** (`4dbd3ef`, `159` commits) esta rodando estavel em producao na VPS Hostinger (`app.gestaocerta.io`, `HTTP 200 OK`) e validado localmente no PC. **Fase 1 (`G01`–`G04`), Fase 2 (`G05`–`G06`, incluindo Dashboard Executivo Financeiro c/ tooltips flutuantes na `v2.53.7`), Etapa 8 (`G08` Conciliador `v2.3.5`) e Etapa 9 (`G09` Open Finance Pluggy)** foram concluidas e publicadas, junto com **DRE Gerencial 10 degraus**, **App `/entregador` ao vivo 100% proprio sem opcoes/polling Foody, com Ranking comparativo relativo a noite ("Quem foi o melhor da noite?") + Ontem/Hoje/Semana + `?` exclusivo positivo + rota livre + botao pequeno `Nao consegui entregar` (`v2.53.22–v2.53.24`)**, **aba Conferencia em Entregas (acessivel ao perfil `balcao`/Aleksandra) + trava vermelha para dinheiro pendente + Dividir Pagamento (`v2.53.8–v2.53.9`)**, **Alertas bidirecionais Loja ⇄ Entregador (inclusive KDS Despacho/Cozinha) (`v2.53.9–v2.53.13`)**, **Ranking por pontos puros sem alertas/bloqueios de parada grave (`v2.53.14–v2.53.15`)**, **botao Consolidar limpo no topo do Inicio (`v2.53.16–v2.53.18`)**, **Conferencia de Caixa limpa com datas organizadas por mes sem botao Fechar caixa (`v2.53.19`)**, **API universal (`importar-universal`, com suporte automatico a `.zip`) + modal Consolidar Planilhas com aviso de confirmacao `OK` e botao Consolidar pasta do PC via protocolo Windows `monaviconsolidar://` com log detalhado para o Muse (`v2.53.20–v2.53.21, v2.53.25–v2.53.26`)**, **Fase 1 Pluggy × Folha de Entregadores (`v2.53.0`)**, **Engenheiro de Cardapio `C2` + Fruta Baixa (`v2.53.5`)**, **Blindagem Multiempresa (`v2.53.7`)** e **Alinhamento 1:1 nos 3 portais** (com reavaliacao de 7 dias agendada para `09/12/2026 10:00`). Todo o historico e as `17` pendencias restantes estao consolidados no Projeto Mestre [Projeto - Biblia Monavi e Gestao Certa](file:///E:/Agentes%20IA%20Monavi/04%20-%20Projetos/Projeto%20-%20Biblia%20Monavi%20e%20Gestao%20Certa/README.md) (`BMGC`).

## O retrato

Todos os numeros abaixo foram atualizados em `2026-12-04`, com fonte registrada:

- **Versao do ERP em producao e Git:** `v2.53.26` (commit `4dbd3ef`, `159` commits desde `v0.1`) — sincronizado entre `E:\Banco de Dados Monavi\app`, `E:\Agentes IA Monavi\backup-vps\gestaocerta`, `/opt/gestaocerta/app` e `https://github.com/scalfonibra/monavi-app-web.git` — fonte: `git log` / deploy `2026-12-04`.
- **Servidor VPS:** Hostinger `srv2187616` (`189.24.7.6`), Ubuntu 26.04.1 LTS, Caddy HTTPS (`80`/`443`) com proxy para `127.0.0.1:8770` (`gestaocerta.service` `active`), UFW (`22/80/443`), Fail2ban ativo (`sshd`), SSH com `PermitRootLogin prohibit-password` e `PasswordAuthentication no`, uso de RAM em `914 MB` de `7.7 GB` e disco com `10%` de uso (`87 GB` livres) — fonte: auditoria SSH, 2026-11-28.
- **Bancos de dados e backups na VPS e PC:** `/var/lib/gestaocerta/db` (`750`) contendo `monavi_novo.db` (`~50.4 MB`, `640`, `106` tabelas), `master.db` (`61 KB`, `640`, `6` tabelas) e `4` bancos em `empresas/empresa_2.db`..`empresa_5.db` (`942 KB` cada, `640`, `82` tabelas em `empresa_2.db`). Script `/opt/gestaocerta/app/deploy/backup_diario.sh` cobre todos os `6` bancos com `PRAGMA integrity_check`; `cron 06:15` rodou em `2026-11-28` sem erros; `18` backups sincronizados off-site em `E:\Agentes IA Monavi\backups-vps-offsite` via `02 - Recursos/scripts/sincronizar_backups.ps1` — fonte: auditorias `G04`, 2026-11-28.
- **OpenBot na VPS:** **desativado** (`openbot.service`, `openbot-update.timer` e `openbot-update-request.path` `disabled` / `inactive`; `0` processos rodando). Todas as `12` pastas de agentes e o acervo `Shared/Monavi` foram triados no PC e compactados em `06 - Arquivados/openbot-legado-2026-11-28.tar.gz` (`17.4 MB`) — fonte: auditoria `G01`, 2026-11-28.
- **Workspace DellOS v4 local (`E:\Agentes IA Monavi`):** conectado e versionado via SSH no repositorio GitHub privado `git@github.com:scalfonibra/agentes-ia-monavi.git` (`0` segredos em `git ls-files`); `.claude/rules/regras-monavi.md` criada; skills `conciliacao-pedidos-monavi` e `fechamento-diario-monavi` migradas; `02 - Recursos/` populado com `scripts-reconciliacao-legado/`, `acervo-monavi-legado/`, `email_service_legado_v219.py` e `scripts/` operacionais (`0` arquivos de mentoria Dellamarque importados ainda) — fonte: inspecao local PC + GitHub SSH, 2026-11-28.
- **Provedores de IA e acesso remoto no T3 Code:** `2` contas Google dedicadas conectadas (`grupoalagoas` e `pizzariamonavi`) operando sequencialmente; e-mail principal mantido desconectado por seguranca; `Grok` e `GPT` fora desta fase; celular Android ativo e conectado ao T3 no PC de casa — fonte: `[usuario]` + `orchestrator_capabilities`, 2026-11-27/28.

## O que ja existe

| Peca | Estado hoje | Quem usa |
|---|---|---|
| Painel ERP Gestao Certa `v2.53.26` (`app.gestaocerta.io` e `E:\Banco de Dados Monavi\app`) | Em producao (`HTTP 200`), cobrindo CardapioWeb ao vivo/webhook, Cardapio/CMV, Clientes, KDS, App `/entregador` 100% proprio com Ranking comparativo relativo a noite, Ontem/Hoje/Semana, `?` positivo e rota livre + "Nao consegui entregar" (`v2.53.22–v2.53.24`), aba Conferencia em Entregas + trava vermelha + Alertas bidirecionais, Equipe/Folha/Pluggy Fase 1, Conferencia de Caixa limpa por mes (`v2.53.19`), modal Consolidar Planilhas / Consolidar pasta do PC com aviso OK e suporte `.zip` (`v2.53.21, v2.53.25–v2.53.26`), Dashboard Executivo Financeiro c/ tooltips, Open Finance Pluggy, DRE 10 degraus e Fruta Baixa + Engenheiro de Cardapio `C2` | Leonardo, Aleksandra (`balcao`), equipe de despacho e entregadores |
| Consolidador sob demanda (`monaviconsolidar://` + `Consolidar_Agora.bat` + `consolidar_planilhas.py`) | Substitui a extensao Chrome para o **Muse** (Brave): ao clicar em **Consolidar pasta do PC** no site, acorda sem deixar processo rodando, envia Rede, Tuna, iFood, 99Food, Pluxee e CardapioWeb (`.xlsx`, `.xls`, `.csv`, `.zip`) para `importar-universal` e exibe aviso detalhado com botao `OK` | Leonardo e agente Muse |
| Fluxo seguro GitHub + Deploy (`02 - Recursos/scripts/deploy_gestaocerta_vps.ps1`) | Ativo e validado via chave SSH permanente (`git@github.com:scalfonibra/monavi-app-web.git`, `v2.53.26`) | Leonardo e operador T3 |
| Seguranca da VPS + Backups off-site (`02 - Recursos/scripts/sincronizar_backups.ps1`) | Permissoes `750`/`640`, SSH apenas por chave, backup diario `06:15` na VPS e tarefa Windows diaria `06:30` puxando copias para o PC | Leonardo e operador T3 |
| Nucleo unico DellOS v4 + Projeto Mestre `BMGC` (`E:\Agentes IA Monavi`) | `28` skills (`8` Monavi), `12` rules, OpenBot desligado e Arvore Biblica (`61 [✓]` · `17 [ ]`) centralizando todo o historico | Leonardo e operador principal T3 |

## O que nao foi medido

- **Fila exata de pendencias retroativas no Extrato Pluggy e Caixas Out/Nov:** ainda sem contagem fechada na base de producao (`Livro VI 2:3` e `Livro VII 2:4`).
- **Itens detalhados do Cartao de Credito Itau Empresas (`final 8288`):** Pluggy importa hoje apenas a conta corrente (`Livro VII 1:3`).
- **Horas semanais gastas em tarefas manuais e acervo restante da mentoria (`G07`):** pendente para a Fase 3, apos liberacao do Leonardo (`Livro IX 1:2–1:3`). `[usuario]`
