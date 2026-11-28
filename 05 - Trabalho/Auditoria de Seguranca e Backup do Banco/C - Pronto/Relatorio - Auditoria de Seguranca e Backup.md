# Relatório de Auditoria de Segurança e Backup - Versão Concluída e Aprovada

O relatório completo auditado, implementado e comprovado está salvo em:
[Relatorio - Auditoria de Seguranca e Backup.md](file:///E:/Agentes%20IA%20Monavi/05%20-%20Trabalho/Auditoria%20de%20Seguranca%20e%20Backup%20do%20Banco/B%20-%20Em%20Produ%C3%A7%C3%A3o/Relatorio%20-%20Auditoria%20de%20Seguranca%20e%20Backup.md)

### Resumo dos Resultados Aprovados (2026-11-28):
1. **Permissões locais:** `/var/lib/gestaocerta/db` (`750`), `/var/lib/gestaocerta/db/empresas` (`750`), `/var/lib/gestaocerta/backups` (`750`) e arquivos `.db` e `.db.gz` em `640` (`gestaocerta:gestaocerta`).
2. **Backup diário ampliado:** `/opt/gestaocerta/app/deploy/backup_diario.sh` atualizado e testado cobrindo `monavi_novo.db`, `master.db` e `empresas/*.db` com `PRAGMA integrity_check = ok` em todos. Cron 06:15 validado sem erro.
3. **Hardening do SSH:** `PasswordAuthentication no` e `PermitRootLogin prohibit-password` aplicados e recarregados. Autenticação por senha rejeitada; chave `monavi_vps_ed25519` validada.
4. **Cópia externa off-site:** script `sincronizar_backups.ps1` executado baixando 18 backups para `E:\Agentes IA Monavi\backups-vps-offsite`.
5. **Teste de restauração isolado:** 3 bancos (`app`, `master`, `empresa_2`) descompactados em `/tmp` na VPS com integridade verificada (`PRAGMA integrity_check = ok`, 106, 6 e 82 tabelas respectivamente) e pasta limpa ao término.
