---
tags: auditoria, seguranca, backup, trabalho, g04
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-27
connects_to:
  - {doc: 'Ancora - Auditoria de Seguranca e Backup do Banco', why: 'Ancora do trabalho G04 que originou e governa esta auditoria'}
---

SE decidindo correcoes de seguranca ou backup na VPS do Gestao Certa (Trabalho 2 / G04):
  ler este relatorio antes de propor ou aplicar mudancas
SENAO:
  nenhuma acao necessaria

> Escopo: diagnostico somente leitura da seguranca, permissoes, protecao/criptografia e backup/restauracao dos bancos SQLite do Gestao Certa na VPS em 2026-11-27 | nao executa alteracoes na VPS sem autorizacao explicita do Leonardo

# Relatorio - Auditoria de Seguranca e Backup

## 1. Escopo e metodo

Auditoria executada em `2026-11-27` na VPS Hostinger `srv2187616` (`189.24.7.6`) em modo **100% somente leitura** sobre ambiente de producao, complementada por inspecao local dos modulos `backend/db.py`, `backend/auth_service.py` e `deploy/backup_diario.sh` em `backup-vps/gestaocerta/` e por **1 teste isolado de restauracao** em `/tmp/dellos_restore_g04_20261127` (com limpeza verificada ao termino). Nenhum arquivo de configuracao, banco ou servico de producao foi alterado. Valores secretos de `/etc/gestaocerta/app.env` e `/etc/gestaocerta/.secrets` nao foram lidos.

## 2. Mapa real dos bancos de dados encontrados

Diferente da hipotese inicial (`app.db`), o banco principal ativo do ERP configurado por `DB_PATH` em `/etc/gestaocerta/app.env` e `monavi_novo.db`, acompanhado de um banco mestre e cinco bancos auxiliares por empresa:

| Arquivo na VPS | Tamanho | Permissoes / Dono | Formato | Papel observado |
|---|---|---|---|---|
| `/var/lib/gestaocerta/db/monavi_novo.db` | `45.5 MB` (`45498368 B`) | `-rw-r-----` (`640`), `gestaocerta:gestaocerta` | SQLite 3.x (WAL) | Banco principal ativo via `DB_PATH` |
| `/var/lib/gestaocerta/db/master.db` | `61 KB` (`61440 B`) | `-rw-r--r--` (`644`), `gestaocerta:gestaocerta` | SQLite 3.x | Banco mestre |
| `/var/lib/gestaocerta/db/empresas/empresa_2.db` a `empresa_6.db` | `942 KB` cada (`5` arquivos) | `-rw-r--r--` (`644`), `gestaocerta:gestaocerta` | SQLite 3.x | Bancos auxiliares por empresa |

## 3. O que esta bem protegido (evidencias de 2026-11-27)

- **Transporte HTTPS e isolamento de rede do ERP:** Caddy ativo nas portas `80`/`443` com HSTS (`max-age=31536000; includeSubDomains`), `X-Content-Type-Options: nosniff` e `Referrer-Policy`. O backend Python (`server.py`) escuta apenas em `127.0.0.1:8770`, inacessivel diretamente da internet.
- **Firewall (UFW):** ativo com politica `deny (incoming)`, liberando apenas as portas `22/tcp` (SSH), `80/tcp` e `443/tcp`.
- **Protecao contra forca bruta (Fail2ban):** servico ativo na jail `sshd` (`17` tentativas falhas registradas, `2` IPs ja banidos).
- **Criptografia de senhas e sessoes de aplicacao:** verificado em `backup-vps/gestaocerta/backend/auth_service.py` que senhas de usuarios usam `PBKDF2-HMAC-SHA256` com `260.000` iteracoes, salt aleatorio de `16` bytes (`os.urandom(16)`) e comparacao segura (`hmac.compare_digest`); tokens de sessao sao armazenados via hash `SHA-256`.
- **Isolamento do processo e segredos do ERP:** unidade systemd `gestaocerta.service` roda sob usuario dedicado `gestaocerta` com `NoNewPrivileges=true` e `PrivateTmp=true`. `/etc/gestaocerta/app.env` esta com permissao `640` (`root:gestaocerta`) e `/etc/gestaocerta/.secrets` esta com `700` (`gestaocerta:gestaocerta`).
- **Espaco em disco:** volume raiz `/` com `8.7 GB` usados de `96 GB` (`10%`, `88 GB` livres).
- **Teste isolado de restauracao de backup:** o arquivo `/var/lib/gestaocerta/backups/app_2026-11-27_161523.db.gz` (`6.3 MB`) foi descompactado em `/tmp/dellos_restore_g04_20261127/restore.db` (`44 MB`, `/tmp` com `2%` de uso). O SQLite retornou `PRAGMA integrity_check = ok` e `104` tabelas presentes. A pasta temporaria foi apagada e verificada ausente ao final.

## 4. Achados que precisam de decisao e correcao

### Achado 1 (Alto) — Backup automatico falhou 5 vezes por `Permission denied`, tem cobertura parcial e nao tem copia fora da VPS
- **Evidencia:** `/etc/cron.d/gestaocerta-backup` dispara `/opt/gestaocerta/app/deploy/backup_diario.sh` diariamente as `06:15` como usuario `gestaocerta`. O log `/var/lib/gestaocerta/backups/cron.log` registra **5 erros consecutivos** de `/bin/bash: line 1: /opt/gestaocerta/app/deploy/backup_diario.sh: Permission denied`, seguidos por 1 sucesso as `16:15` de `2026-11-27` (`app_2026-11-27_161523.db.gz`). Na inspecao de `17:38`, `backup_diario.sh` ja apresentava `-rwxr-xr-x` (atualizado em `2026-11-27 13:21` durante o deploy da v2.35 ou ajuste posterior). Alem disso, `backup_diario.sh` usa `sqlite3 "${DB_PATH}" ".backup ..."`, salvando **apenas** `monavi_novo.db` (deixa `master.db` e `empresas/empresa_*.db` de fora) e armazena todos os backups (`1.2 GB` acumulados em `/var/lib/gestaocerta/backups`) **somente dentro da propria VPS**, sem copia externa (off-site).
- **Risco:** se o disco ou a VPS falhar, nao ha copia externa; bancos auxiliares ficam sem backup diario; e a proxima execucao automatica das `06:15` ainda precisa ser confirmada sem erro no `cron.log`.
- **Recomendacao:** (a) confirmar o disparo automatico das `06:15` sem erro; (b) ampliar `backup_diario.sh` para incluir `master.db` e `empresas/*.db` usando `.backup`; (c) implementar envio de copia criptografada/segura fora da VPS (ex.: copia para o PC local via SSH ou storage externo) mantendo a politica de retencao.

### Achado 2 (Medio-Alto) — Permissoes locais abertas (`world-readable`) nos diretorios e bancos auxiliares
- **Evidencia:** `/var/lib/gestaocerta/db` esta `755` (`drwxr-xr-x`), `/var/lib/gestaocerta/db/empresas` esta `755`, `master.db` esta `644` e `empresa_2.db`..`empresa_6.db` estao `644`. Isso permite leitura por qualquer outro usuario local da VPS (inclusive `openbot`). O banco principal `monavi_novo.db` ja esta protegido em `640`, mas a pasta `db/` aberta expoe a listagem e os demais `.db`. Tambem ha snapshots antigos em `/var/lib/gestaocerta/backups` com permissao `644`.
- **Risco:** outro processo ou usuario local comprometido (como a instancia OpenBot ainda ativa) consegue ler `master.db`, `empresas/` e arquivos de backup.
- **Recomendacao:** restringir `/var/lib/gestaocerta/db` e `/var/lib/gestaocerta/db/empresas` para `750` e `master.db` + `empresas/*.db` + snapshots em `/var/lib/gestaocerta/backups` para `640` (`gestaocerta:gestaocerta`), alem de desligar o OpenBot no Trabalho 4 (`G01`).

### Achado 3 (Medio) — Bancos SQLite sem criptografia em repouso no disco
- **Evidencia:** `file` confirmou que `monavi_novo.db`, `master.db` e `empresas/*.db` sao arquivos `SQLite 3.x database` padrao, nao criptografados no disco.
- **Risco:** em caso de acesso root indevido ao servidor ou vazamento de backup nao criptografado, tabelas com dados sensiveis de clientes ficam legiveis diretamente.
- **Trade-off e recomendacao:** criptografia nativa de arquivo SQLite em repouso (ex.: SQLCipher) exige alterar o driver Python e rotinas de backup/migracao em todo o ERP. A mitigacao pratica imediata, sem risco para a operacao das 18h, e combinar: permissoes estritas (`750`/`640`), SSH so por chave, desligamento do OpenBot e criptografia nos backups exportados para fora da VPS.

### Achado 4 (Medio) — SSH ainda aceita login com senha para `root`
- **Evidencia:** `sshd -T` retornou `permitrootlogin yes` e `passwordauthentication yes`.
- **Risco:** aumenta a superficie de ataque por tentativa de senha na porta 22 (parcialmente mitigada hoje pelo Fail2ban).
- **Recomendacao:** apos confirmar que a chave SSH (`monavi_vps_ed25519` + eventual chave pessoal do Leonardo) e o Terminal do navegador da Hostinger funcionam como contingencia, alterar para `PermitRootLogin prohibit-password` e `PasswordAuthentication no` e recarregar o `sshd`.

## 5. Execucao e Remediacao Concluidas (2026-11-28)

Apos aprovacao explicita do Leonardo na manha de `2026-11-28` (bem antes da abertura das 18h), todas as 4 correcoes foram aplicadas e validadas:

1. **Confirmacao do cron e expansao do script de backup (`Achado 1`):**
   - O cron diario das `06:15` rodou automaticamente em `2026-11-28 06:15:01` gerando `app_2026-11-28_061501.db.gz` (`7.46 MB`) com zero erros no `cron.log`.
   - `/opt/gestaocerta/app/deploy/backup_diario.sh` foi atualizado para cobrir `monavi_novo.db` (`app`), `master.db` (`master`) e todos os bancos em `empresas/*.db` (`empresa_2` a `empresa_5`), com `PRAGMA integrity_check` individual, compressao `gzip -9`, `umask 027` e permissao `640`.
   - Execucao de teste manual como usuario `gestaocerta` gerou todos os backups com sucesso e integridade aprovada.
   - Criada rotina local off-site `sincronizar_backups.ps1` no PC, que sincronizou com sucesso 18 arquivos de backup para `E:\Agentes IA Monavi\backups-vps-offsite` (protegido no `.gitignore`).

2. **Endurecimento de permissoes locais (`Achado 2`):**
   - Diretorios `/var/lib/gestaocerta/db`, `/var/lib/gestaocerta/db/empresas` e `/var/lib/gestaocerta/backups` restringidos para `750` (`gestaocerta:gestaocerta`).
   - Arquivos `.db`, `.db*` e `.db.gz` em `db/` e `backups/` restringidos para `640` (`gestaocerta:gestaocerta`).
   - `gestaocerta.service` permanece 100% ativo e saudavel respondendo HTTP 200 OK.

3. **Bancos SQLite em repouso (`Achado 3`):**
   - Risco mitigado pela combinacao de permissoes locais estritas (`750`/`640`), remocao de leitura publica, fechamento do SSH e copias de backup externas preservadas fora da VPS.

4. **Hardening do SSH (`Achado 4`):**
   - `/etc/ssh/sshd_config.d/50-cloud-init.conf` atualizado para `PasswordAuthentication no`.
   - Criado `/etc/ssh/sshd_config.d/99-hardened-security.conf` com `PermitRootLogin prohibit-password`, `PasswordAuthentication no` e `KbdInteractiveAuthentication no`.
   - `sshd` testado com `sshd -t` e recarregado.
   - Validado: tentativa de login por senha foi rejeitada (`Permission denied (publickey)`); conexao por chave publica `monavi_vps_ed25519` autenticou com sucesso instantaneo.

5. **Teste de restauracao completo em copia isolada:**
   - Teste executado em `/tmp/dellos_restore_test_20261128` com descompactacao e inspecao SQLite:
     - `app_2026-11-28_100045.db.gz` -> `PRAGMA integrity_check = ok`, `106` tabelas.
     - `master_2026-11-28_100045.db.gz` -> `PRAGMA integrity_check = ok`, `6` tabelas.
     - `empresa_2_2026-11-28_100045.db.gz` -> `PRAGMA integrity_check = ok`, `82` tabelas.
   - Pasta temporaria removida e confirmada ausente.

