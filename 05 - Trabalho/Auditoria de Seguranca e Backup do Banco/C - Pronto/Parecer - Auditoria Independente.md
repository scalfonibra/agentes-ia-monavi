# Parecer de Auditoria Independente - Trabalho 2 (G04)
**Alvo:** Auditoria de Segurança e Backup do Banco (Gestão Certa / DellOS v4)  
**Auditor:** Subagente Independente DellOS (princípio "Quem fez não confere")  
**Data:** 2026-11-28  

---

## 1. Veredito: **APROVADO**

Todos os critérios de encerramento do Trabalho 2 (G04) definidos na Âncora foram rigorosamente auditados, verificados in loco e comprovados por testes independentes de restauração e inspeção do ambiente de produção.

---

## 2. Tabela de Conferência dos Critérios e dos 4 Achados

| Item / Achado | Critério / Alvo Esperado | Evidência Coletada In Loco | Status |
|---|---|---|:---:|
| **Critério Geral ("Pronto quando")** | Checklist de segurança 100% auditado, backup automático rodando sem erro (incluindo bancos relevantes) e 1 restauração testada com `PRAGMA integrity_check = ok` em cópia isolada | Verificado cron 06:15 sem erro, backups ampliados e sincronizados offsite, 3 bancos restaurados e validados com `integrity_check = ok` em cópia isolada | **CONFORME** |
| **Achado 1: Confiabilidade, Cobertura e Cópia Externa de Backups** | Fim das falhas de `Permission denied`, backup automático cobrindo `monavi_novo.db`, `master.db` e `empresas/*.db` e cópia off-site fora da VPS | • `cron.log` confirmou execução automática em `2026-11-28 06:15:01` sem erros.<br>• `backup_diario.sh` atualizado com integridade pré-compressão e umask `027`.<br>• Script `sincronizar_backups.ps1` executado, com 18 backups íntegros presentes em `E:\Agentes IA Monavi\backups-vps-offsite`. | **CONFORME** |
| **Achado 2: Permissões Locais nos Diretórios e Bancos** | Diretórios em `750` e arquivos `.db` e `.db.gz` em `640` pertencentes a `gestaocerta:gestaocerta` | `ls -ld` e `ls -la` na VPS via SSH confirmaram:<br>• `/var/lib/gestaocerta/db`: `drwxr-x---` (750)<br>• `/var/lib/gestaocerta/db/empresas`: `drwxr-x---` (750)<br>• `/var/lib/gestaocerta/backups`: `drwxr-x---` (750)<br>• Todos os `.db` (`monavi_novo.db`, `master.db`, `empresa_2..5.db`): `-rw-r-----` (640) | **CONFORME** |
| **Achado 3: Criptografia em Repouso no SQLite** | Mitigações aprovadas aplicadas (restrição de leitura a nível de SO, isolamento de usuários, SSH estrito e backups off-site protegidos) sem risco à operação das 18h | Mitigações em profundidade ativas. `gestaocerta.service` ativo sem interrupções. Risco residual documentado e sob controle sem impacto na produção. | **CONFORME** |
| **Achado 4: Hardening de SSH (Desativação de Senha)** | SSH aceitando exclusivamente chave pública (`PasswordAuthentication no` e `PermitRootLogin prohibit-password`) | • `sshd -T` retornou `passwordauthentication no`, `permitrootlogin prohibit-password` e `kbdinteractiveauthentication no`.<br>• Teste real de tentativa de login por senha foi formalmente rejeitado: `root@189.24.7.6: Permission denied (publickey)`.<br>• Conexão por chave `monavi_vps_ed25519` validada. | **CONFORME** |

---

## 3. Teste Independente de Restauração em Cópia Isolada

Executado pelo auditor independente a partir dos arquivos de backup sincronizados off-site em pasta temporária isolada (`tempfile` descartável):

1. **`app_2026-11-28_061501.db.gz` (Backup Automático do Cron das 06:15)**:
   - Tamanho descompactado: `50.40 MB` (`52.850.688` bytes)
   - `PRAGMA integrity_check`: `ok`
   - Total de tabelas: `106` tabelas
   - Amostra de tabelas verificadas: `auth_api_tokens`, `auth_auditoria`, `auth_config`, `auth_sessoes`, `auth_usuarios`
2. **`master_2026-11-28_100045.db.gz`**:
   - Tamanho descompactado: `0.06 MB` (`61.440` bytes)
   - `PRAGMA integrity_check`: `ok`
   - Total de tabelas: `6` tabelas
3. **`empresa_2_2026-11-28_100045.db.gz`**:
   - Tamanho descompactado: `0.90 MB` (`942.080` bytes)
   - `PRAGMA integrity_check`: `ok`
   - Total de tabelas: `82` tabelas
4. **Limpeza do ambiente:** pasta temporária destruída automaticamente ao término do teste, sem resíduos.

---

## 4. Limites Observados e Recomendações Futuras

- **Operação das 18h:** `systemctl is-active gestaocerta.service` retornou `active`. Todas as correções foram implementadas na manhã de 2026-11-28 sem qualquer indisponibilidade de serviço.
- **Risco Residual:** A desativação definitiva do OpenBot na VPS permanece agendada para o Trabalho 4 (`G01`).
- **Recomendação Operacional:** Agendar a execução periódica de `sincronizar_backups.ps1` no PC ou rotina automatizada para manter o repositório off-site sempre atualizado com o cron das 06:15.

**Conclusão:** O Trabalho 2 (G04) está formalmente conferido, validado e apto a ser movido para o status `C - Pronto` / concluído.
