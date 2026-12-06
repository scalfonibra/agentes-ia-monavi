# Memoria do Agente

> Escopo: indice curto de memoria estatica do agente. Cobre fatos persistentes e ponteiros para topicos. Nao e diario, backlog nem historico de projeto.

## Como usar

Leia este arquivo no inicio da sessao quando precisar de preferencias persistentes, decisoes estaveis ou topicos reutilizaveis.

Mantenha curto. Se um assunto pedir detalhes, crie um topico em `.claude/memory/Topicos/` e deixe aqui apenas o ponteiro.

## Fatos persistentes

- A direcao final pertence ao Leonardo (dono da Pizzaria Monavi: funcionamento ao publico terca a domingo 18h-00h + todos os feriados; corte de `dia_operacional` no Gestao Certa as 06h da manha para entregas finalizadas na madrugada).
- **Formato obrigatorio de retorno apos concluir tarefa:** exibir sempre o quadro "Visao do Projeto Inteiro (Etapas 1 a 7)" marcando onde estamos, com sub-etapas de revisao aninhadas logo abaixo da etapa ativa.
- O agente deve buscar contexto real antes de responder sobre arquivos, projeto ou estado.
- Historico vai para diario (`01 - Sistema/Diario/`). Estado vai para `01 - Sistema/Estado.json`. Preferencias do usuario vao para `01 - Sistema/Usuario.md`.
- **VPS de producao (exclusiva do ERP Gestao Certa):** `root@189.24.7.6` (`srv2187616.hstgr.cloud`), acesso apenas por chave SSH (`C:\Users\Home\.ssh\monavi_vps_ed25519`), dominio `https://app.gestaocerta.io/` (`gestaocerta.service` em `127.0.0.1:8770`). OpenBot desabilitado (`0` processos).
- **Bancos na VPS:** `/var/lib/gestaocerta/db/monavi_novo.db` (principal), `master.db` e `empresas/empresa_2..5.db`, todos com permissao `640` (`gestaocerta:gestaocerta`). Backup diario as `06:15` via `/opt/gestaocerta/app/deploy/backup_diario.sh`.
- **Codigo e Git do ERP + Workspace:** checkout oficial de trabalho do ERP no PC em `E:\Banco de Dados Monavi\app`, espelho em `E:\Agentes IA Monavi\backup-vps\gestaocerta`, producao em `/opt/gestaocerta/app`, repositorio GitHub privado `git@github.com:scalfonibra/monavi-app-web.git` (versao atual `v2.53.27`, commit `7d44be2`). Workspace DellOS (`E:\Agentes IA Monavi`) versionado em `git@github.com:scalfonibra/agentes-ia-monavi.git` via chave SSH dedicada `C:\Users\Home\.ssh\monavi_github_ed25519`.
- **Scripts operacionais no PC:** `02 - Recursos/scripts/deploy_gestaocerta_vps.ps1` (deploy seguro Local -> VPS), `02 - Recursos/scripts/sincronizar_backups.ps1` (copia off-site para `backups-vps-offsite/`) e `02 - Recursos/scripts/consolidar_planilhas.py` (consolidador sob demanda da pasta `Planilhas Monavi Entrada/` acionado pelo botao **Consolidar pasta do PC** no site via protocolo `monaviconsolidar://` ou via `Consolidar_Agora.bat`).
- **Regra contábil do Leonardo (carro/combustível):** todas as despesas do carro (gasolina, manutenção, etc.) são sempre divididas **50% empresa / 50% pessoal** (`valor_empresa_centavos` / `valor_pessoal_centavos` na DRE).

## Topicos

Nenhum topico criado ainda.
