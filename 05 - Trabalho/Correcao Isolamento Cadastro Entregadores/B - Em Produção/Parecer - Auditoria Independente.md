# Parecer — Auditoria Independente (`v2.42` + `v2.42.1`)

- **Data:** `2026-11-29`
- **Veredito:** **`VEREDITO: APROVADO`**
- **Auditor independente:** Subagente somente leitura (`48a44f09-1e20-4e3d-8ee9-2a810ac57461`, princípio "quem fez não confere")
- **Escopo auditado:**
  - Commits em `E:\Banco de Dados Monavi\app`: `625ee89` (`v2.42: isolamento de entregadores, codigo E## monotonico unico e fim de fusoes automaticas`) e `b7e4a25` (`v2.42.1: blinda mapa de nomes Foody, vinculo Google parcial e unicidade de nome`).
  - Observação de árvore Git: `625ee89` já está contido em `origin/main` como ancestral de `45143b1` (deploy da Etapa 8 realizado na outra janela), enquanto `b7e4a25` (`v2.42.1`) está 1 commit à frente de `origin/main` aguardando autorização do Leonardo para publicação na VPS.
  - Script de reparo: `reparar_dados_tales_igor.py`
  - Suíte de testes: `test_isolamento_entregadores.py` (`11/11` cenários em banco novo + cópia isolada do backup real `app_2026-11-29_061501.db.gz`).

---

## 1. Pontos verificados com evidência

1. **Unicidade e monotonicidade do código `E##` (inclusive empresas novas e pendentes Google)**
   - `backend/db.py:1700-1767`, `2204-2219`, `2366-2388`: piso monotônico `entregador_codigo_seq` em `despacho_config` + índice único parcial `idx_entregadores_emp_codigo` sobre `(empresa_id, UPPER(TRIM(codigo)))`, executados dentro de `db.transacao()` (`BEGIN IMMEDIATE`). Códigos excluídos, recusados ou vinculados não são reutilizados.
   - `backend/despacho_service.py:11388-11398`: cadastros pendentes do login Google já nascem com código `E##` reservado.
   - Isolamento multiempresa: cada empresa em `empresas/empresa_*.db` usa banco SQLite próprio via `db.usar_empresa()` (`backend/db.py:93-114`), iniciando `entregador_codigo_seq` em `0` (`TESTE`) e alocando `E01` para o primeiro entregador real da empresa 2, sem enxergar dados da empresa 1.

2. **Eliminação de fusões/exclusões automáticas e proteção de aliases (`E##` / `eh_teste`)**
   - `backend/entregadores_service.py:2441-2469`: `_reparar_cadastro` apenas remove códigos `E##` de `apelidos_json`, nunca funde nem apaga entregadores; `_fundir_entregador` (`L2363-2438`) não tem chamadores automáticos e bloqueia conflitos com `Erro(409)`.
   - `backend/foody_service.py:310-360`: `_eh_codigo_entregador_norm` e `mapa_nomes_entregadores` filtram `empresa_id=1 AND ativo=1 AND COALESCE(eh_teste, 0)=0`, ignoram `(sem entregador)`, removem `codigo` e descartam qualquer `E##` em `nome`, `nome_foody`, `apelidos_json` e `entregadores_cadastro`.
   - `backend/equipe_service.py:722-737`: `_carregar_candidatos_fiado_con` não usa `codigo` nem `E##` para casar fiados.

3. **Proteção de vínculo Google, unicidade de nome e revogação de sessões**
   - `backend/entregadores_service.py:3211-3239` (`criar_entregador`) e `3267-3369` (`atualizar_entregador`): validam unicidade de `LOWER(nome)`, `codigo`, `cw_cliente_id` e `email_google` (`Erro(409)`), avançam `entregador_codigo_seq` em código manual e zeram `google_sub` + revogam sessões ao trocar `email_google` ou inativar.
   - `backend/entregadores_service.py:3459-3575` (`gerenciar_aprovacao_google`): bloqueia vínculo sobre destino com `google_sub` ou `email_google` incompatível (inclusive em cadastros parciais), preserva credenciais existentes no `UPDATE`, revoga sessões na recusa e preserva o código `E##`.
   - `backend/despacho_service.py:10658-10768` (`atualizar_entregador_despacho`) e `11347-11386` (`_aplicar_identidade_google_con`): bloqueiam nome/código duplicado (`409`), nunca sobrescrevem `google_sub` divergente e revogam sessões ao trocar Gmail ou desativar.

4. **Validação local e ensaio em cópia isolada do backup real**
   - Sintaxe validada: `PY_COMPILE OK: 23` arquivos Python do ERP, `JS SYNTAX OK` em `frontend/entregadores.js` e `AST_OK: 8` pelo auditor independente.
   - **Suíte A (`11/11` cenários em banco novo + `empresa_2.db`):** aprovada tanto na execução principal quanto na reexecução independente (`python -B`).
   - **Suíte B (cópia temporária isolada de `app_2026-11-29_061501.db.gz` + `reparar_dados_tales_igor.py --aplicar`):** aprovada com `PRAGMA integrity_check = ok`, devolvendo lançamento `#58` (`-R$ 76,00`, pedido `#55`) para `Tales Dimitri (id=3)`, folha `2026-11-28` do `Igor Rafael (id=70)` em `R$ 118,00` (`0` desconto), `Tales Dimitri` em `-R$ 76,00` (`R$ 252,00` na semana `2026-11-23..29`), ranking semanal `2026-11-23` (`Tales 35/3`, `Igor 21/1`), `entregador_codigo_seq = 21` e próximos códigos simulados `E22` -> `E23`.

---

## 2. Observações menores (não bloqueiam o deploy)

- `entregadores_service.salvar_config` (`backend/entregadores_service.py:3114-3145`) mantém um upsert legado para a chave opcional `body["entregadores"]`, que o frontend atual não envia.
- `frontend/entregadores.js:2538` filtra visualmente por `!email_google` sem checar `google_sub`, mas o backend (`entregadores_service.py:3524-3529`) já bloqueia com `409` qualquer destino com `google_sub` sem e-mail.
- Comparações `LOWER(nome)=LOWER(?)` no SQLite usam case-folding ASCII (padrão uniforme do sistema).
