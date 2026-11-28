---
tags: openbot, triagem, migracao, trabalho, g01
Data de Criacao: 2026-11-28
Ultima Atualizacao: 2026-11-28
connects_to:
  - {doc: 'Ancora - Triagem do OpenBot e Desligamento na VPS', why: 'Ancora do trabalho G01'}
---

# Relatorio - Triagem das 12 Pastas do OpenBot e Migracao para o Nucleo Unico

## 1. Mapa de Triagem das 12 Pastas (`backup-vps/openbot/Agents/`)

| # | Pasta do Agente | Papel / Conteudo Encontrado | Destino no Nucleo Unico / Acao |
|---|---|---|---|
| 1 | `agent-04ae760b-24c4-4180-804f-cc49ad72dc74` | Clone padrao (Lei 1 Google + regras basicas Monavi/Gestao Certa + 3 skills nativas OpenBot) | **Consolidado/Arquivado:** regras incorporadas em `.claude/rules/regras-monavi.md`; clone legado mantido em `backup-vps/openbot/`. |
| 2 | `agent-5dd210e2-9ae8-4224-8659-2be655d0e293` | Papel de Delegacao + skills `extrair-conhecimento-util`, `priorizar-fila-de-tarefas`, `tensionar-decisao` | **Consolidado/Arquivado:** todas as skills equivalentes ja existem nativas no DellOS v4 em `.claude/skills/`. |
| 3 | `agent-637cc3b4-c202-410d-a4e8-4c34fafc82f2` | Clone padrao + screenshots temporarios (`browser-screenshots`) | **Arquivado** em `backup-vps/openbot/` (nada exclusivo a migrar). |
| 4 | `agent-71487ed9-1bec-402c-8ba1-6e8491eccd51` | Clone padrao (Lei 1 + regras basicas + 3 skills nativas OpenBot) | **Arquivado** em `backup-vps/openbot/`. |
| 5 | `agent-831b2266-5a86-45a7-99cc-1e218cb4ed74` | Clone padrao (Lei 1 + regras basicas + 3 skills nativas OpenBot) | **Arquivado** em `backup-vps/openbot/`. |
| 6 | `agent-9fbaf567-11b3-4c3c-bd61-aee3a31de8dd` | Clone padrao (Lei 1 + regras basicas + 3 skills nativas OpenBot) | **Arquivado** em `backup-vps/openbot/`. |
| 7 | `agent-ae22e5c8-869a-4360-95a9-78d1ff0a9bfa` | Skills exclusivas `conciliacao-de-pedidos-monavi` e `plano-de-correcao-do-banco-monavi` | **Migrado:** `conciliacao-pedidos-monavi/SKILL.md` copiada para `.claude/skills/conciliacao-pedidos-monavi/SKILL.md`. |
| 8 | `agent-af171ddc-c82d-4df0-a68a-a614fe3831e2` | Scripts de reconciliacao (`reconcile.py`, `reconcile_engine.py`, `inspect_days.py`, etc.) + skill `diagnostico-de-chave-de-api` | **Migrado:** scripts copiados para `02 - Recursos/scripts-reconciliacao-legado/` para apoio na Fase 2 (`G05`). |
| 9 | `agent-be48ffa9-2e08-45f9-80b6-e27de36b8802` | Clone padrao (Lei 1 + regras basicas + 3 skills nativas OpenBot) | **Arquivado** em `backup-vps/openbot/`. |
| 10 | `agent-d508b2b7-d9f9-4253-9529-73d4c35187bb` | Scripts pontuais da etapa 2c do ERP (`apply_stage2c_*.py`, `test_stage2c_http.py`, ja incorporados na v2.35/v2.36) | **Arquivado** em `backup-vps/openbot/` (codigo ja esta no Git `v2.36`). |
| 11 | `agent-e2fbc559-e3ea-429a-8557-f017cf0c2d17` | Clone padrao (Lei 1 + regras basicas + 3 skills nativas OpenBot) | **Arquivado** em `backup-vps/openbot/`. |
| 12 | `agent-ff562381-9e3b-44fa-bd19-9afddab02e1a` | **Gerente/Orquestrador:** `AGENTS.md` completo (portais, horarios, DRE, precificacao, produto comercial) + skill `fechamento-diario-monavi` | **Migrado:** regras de negocio consolidadas em `.claude/rules/regras-monavi.md`; skill copiada para `.claude/skills/fechamento-diario-monavi/SKILL.md`. |

## 2. Acervo `OpenBot/Shared/Monavi/` Aproveitado em `02 - Recursos/`

- `02 - Recursos/acervo-monavi-legado/Manual_Monavi_v6.0.md`
- `02 - Recursos/acervo-monavi-legado/Equipe_de_Agentes_Monavi.md`
- `02 - Recursos/acervo-monavi-legado/auditoria_consolidacao_etapa1_2026-11-27.md`
- `02 - Recursos/acervo-monavi-legado/auditoria_consolidacao_etapa2_financeiro_2026-11-27.md`
- `02 - Recursos/scripts-reconciliacao-legado/consolidar_pedidos.py` e scripts de reconciliacao de `agent-af171ddc`.

## 3. Backup e Desligamento do OpenBot na VPS (Concluido em 2026-11-28)

Apos autorizacao explicita do Leonardo (`2026-11-28 10:40`):
1. **Backup compacto local salvo:** criado o arquivo `06 - Arquivados/openbot-legado-2026-11-28.tar.gz` (`17.4 MB`) contendo todas as 12 pastas de agentes (`backup-vps/openbot/`) e o acervo compartilhado (`backup-vps/openbot-shared/`), preservando o acesso a qualquer agente legado quando necessario.
2. **Desligamento na VPS (`189.24.7.6`):** executado `systemctl disable --now openbot.service openbot-update.timer openbot-update-request.path`.
3. **Verificacao pos-desligamento:**
   - `systemctl is-enabled openbot.service`: `disabled`
   - `systemctl is-active openbot.service`: `inactive`
   - `ps aux | grep -i openbot`: `0` processos rodando
   - `systemctl is-active gestaocerta.service`: `active` (memoria da VPS livre em `6.9Gi` de `7.7Gi`)
   - `https://app.gestaocerta.io/`: `HTTP 200 OK`

