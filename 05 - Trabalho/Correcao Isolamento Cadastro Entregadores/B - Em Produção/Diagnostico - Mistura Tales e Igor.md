# Diagnóstico — Mistura de Cadastros entre Tales Dimitri (`id=3`) e Igor Rafael (`id=70`)

Data da investigação: `2026-11-29`  
Fontes: inspeção somente leitura em `/var/lib/gestaocerta/db/monavi_novo.db`, backups `/var/lib/gestaocerta/backups/app_2026-11-28_*.db.gz` e `app_2026-11-29_*.db.gz`, snapshots `/opt/gestaocerta/backups/monavi_novo.db.bak.*`, logs `journalctl -u gestaocerta` e código-fonte `v2.41` (`ff026fd`).

## 1. Linha do tempo real comprovada

1. **`2026-11-27 19:07`:** O cadastro histórico do **Tales Dimitri** (`id=3`, `codigo='E03'`, `cw_cliente_id='43204080'`, `apelidos_json='["Thales Dimitri", "Thales/Tales Dimitri"]'`) estava marcado como `ativo=0` (inativo).
2. **`2026-11-27 19:10`:** O entregador **Tales** entrou pelo aplicativo usando sua conta Google (`thalesdimitri@gmail.com`, `google_sub='117159241532594403790'`), que criou o cadastro **`id=69`**, `codigo='E20'`, `nome='Thales Dimitri'`, aprovado pelo botão **"Aprovar como novo"** (`POST /api/v1/entregas/entregadores/69/aprovar-google`). Em `27/11`, Tales rodou 14 entregas no `id=69` (`monavi_novo.db.bak.fiados-20261128-002011`).
3. **`2026-11-28 00:39` (disparo via `POST /api/v1/entregas/apurar`):** O processo `apurar()` chama `garantir_base()` -> `_reparar_cadastro()`. Como `"Thales Dimitri"` já constava em `apelidos_json` do `id=3`, `_reparar_cadastro()` chamou `_fundir_entregador(con, keeper_id=3, dropped=id_69)`:
   - Fundiu `id=69` dentro de `id=3` e **deletou `id=69` (`E20`)** da tabela `entregadores`.
   - Como `_apelidos_de(row)` incluía **`row["codigo"]`**, a fusão gravou **`"E20"`** dentro de `apelidos_json` do **Tales (`id=3`)**: `["Tales Dimitri", "E03", "Thales Dimitri", "Thales/Tales Dimitri", "E20"]` (comprovado em `app_2026-11-28_061501.db.gz`).
4. **`2026-11-28 18:28`:** O entregador novo **Igor Rafael** (`igorrafael20255@gmail.com`) entrou pelo Google no app e foi aprovado como novo (`POST /api/v1/entregas/entregadores/70/aprovar-google` às `18:30:39`).
   - Como `db._proximo_codigo_entregador_con()` calculava o próximo código olhando apenas `SELECT codigo FROM entregadores` (sem contador monotônico persistente), como `id=69` havia sido deletado, **reutilizou o código `"E20"` para o Igor (`id=70`)**!
5. **`2026-11-28 22:19`:** Foi registrado no CardápioWeb o pedido `#55` (`cw_order_id='313007600'`, valor `R$ 76,00`, `debt_book` fiado) para o cliente **Thales Dimitri** (`customer.id='43204080'`, telefone `'82996371697'`). O cruzamento automático lançou corretamente o desconto `-7600` (`entregadores_lancamentos id=58`) para **`entregador_id=3` (`Tales Dimitri`)**.
6. **`2026-11-29 01:06`–`01:08`:** Na madrugada, ao abrir/rodar `apurar()` (`garantir_base()` -> `_reparar_cadastro()`):
   - `_apelidos_de(Igor id=70)` retornou `"E20"` (porque `codigo='E20'`).
   - `_apelidos_de(Tales id=3)` também retornou `"E20"` (herdado em `apelidos_json` do antigo `id=69`!).
   - Como `_reparar_cadastro()` ordenava `id=3` antes de `id=70`, **fundiu automaticamente o Igor (`id=70`) dentro do Tales (`id=3`)**, apagou `id=70`, gravou `"Igor Rafael"` dentro de `apelidos_json` do Tales e moveu todas as `21` entregas, viagens, GPS e folha de `28/11` do Igor para o Tales (`monavi_novo.db.bak.igor-tales-20261129-024320`).
7. **`2026-11-29 02:45` (intervenção direta na VPS):** Uma correção emergencial feita diretamente na VPS recriou `id=70` (`codigo='E21'`, `Igor Rafael`, `google_sub=None`, `email_google='igorrafael20255@gmail.com'`) e moveu entregas, viagens, GPS e folha de `28/11` de volta para `id=70`. Porém ficaram **3 sequelas**:
   - **(a) Desconto de R$ 76,00 no entregador errado:** moveu também `entregadores_lancamentos id=58` (`-7600` do pedido `#55` do Thales Dimitri) de `id=3` para **`id=70` (`Igor Rafael`)**, deixando a folha de `28/11` do Igor em **`R$ 42,00`** (`70 + 48 - 76`) em vez de **`R$ 118,00`**.
   - **(b) Ranking semanal `2026-11-23` desatualizado:** recalculou o ranking diário de `28/11`, mas não rodou `_gravar_ranking_semana`, deixando **Tales Dimitri** na semana `2026-11-23` com **`56` entregas / `4` dias** (soma de `35` dele + `21` do Igor) e **Igor Rafael** ausente do ranking semanal.
   - **(c) Código de proteção perdido nos deploys seguintes:** as edições manuais feitas direto na VPS em `db.py` e `entregadores_service.py` foram sobrescritas minutos depois pelos deploys `v2.40` (`02:57`) e `v2.41` (`03:22`) vindos do PC (`0` diferenças entre `monavi_novo.db.bak.igor-tales-20261129-024540` backups de código e o `v2.41`).

## 2. Estado atual na VPS (medido em `2026-11-29`)

- `entregadores`:
  - `id=3`: `codigo='E03'`, `nome='Tales Dimitri'`, `cw_cliente_id='43204080'`, `google_sub='117159241532594403790'`, `email_google='thalesdimitri@gmail.com'`, `apelidos_json='["Tales Dimitri", "Thales Dimitri", "Thales/Tales Dimitri"]'`.
  - `id=70`: `codigo='E21'`, `nome='Igor Rafael'`, `telefone='82996792944'`, `google_sub=None`, `email_google='igorrafael20255@gmail.com'` (quando Igor logar novamente com esse Gmail, `_aplicar_identidade_google_con` preencherá `google_sub` automaticamente pois está `None` e o e-mail já é único).
- `entregadores_lancamentos id=58`: está em `entregador_id=70` (`Igor Rafael`), `-7600`, `cw_order_id='313007600'`.
- `entregadores_folha_dia` (`2026-11-28`):
  - `id=1283`: `Igor Rafael (id=70)` com `desconto_cw_centavos=-7600` e `total_centavos=4200` (`R$ 42,00`).
  - `Tales Dimitri (id=3)`: sem linha em `28/11`.
- `entregas_ranking` (`semana` / `2026-11-23`):
  - `Tales Dimitri (id=3)`: `56` entregas, `4` dias, `90.2` pts.
  - `Igor Rafael (id=70)`: ausente.

## 3. Correções implementadas na `v2.42` (no PC, aguardando deploy autorizado)

1. **Contador monotônico `entregador_codigo_seq` em `despacho_config` + índice único `idx_entregadores_emp_codigo` (`backend/db.py`):** códigos `E##` nunca mais são reutilizados, mesmo que o entregador seja recusado, vinculado ou apagado. Pendentes do login Google já nascem com código `E##` reservado (`backend/despacho_service.py`).
2. **Fim das fusões e exclusões automáticas (`backend/entregadores_service.py`):** `_reparar_cadastro()` não funde nem apaga mais cadastros (apenas limpa códigos `E##` eventualmente gravados em `apelidos_json`). `_apelidos_de()`, `_parse_apelidos_lista()`, `_importar_entregadores()` e `_carregar_candidatos_fiado_con()` (`backend/equipe_service.py`) nunca mais tratam código `E##` como apelido. `_fundir_entregador()` bloqueia (`Erro 409`) qualquer tentativa de unir contas com `google_sub`, `email_google`, `cw_cliente_id` ou telefones distintos, ou cadastros de teste/pendentes.
3. **Proteção na edição e no vínculo Google (`backend/entregadores_service.py`, `backend/despacho_service.py`, `frontend/entregadores.js`):**
   - Fallback por `email_google` no login Google nunca sobrescreve `google_sub` diferente já preenchido.
   - `gerenciar_aprovacao_google(acao='vincular')` bloqueia vincular sobre entregador que já tenha outra conta Google; a tela só lista entregadores sem Gmail vinculado.
   - `criar_entregador()` e `atualizar_entregador()` validam unicidade de `codigo` e `cw_cliente_id`, registram código no contador monotônico e, ao trocar `email_google` ou inativar, zeram `google_sub` e revogam sessões ativas.
4. **Script de reparo dos dados (`reparar_dados_tales_igor.py`):** validado em cópia temporária isolada do backup real `app_2026-11-29_061501.db.gz`, devolvendo o lançamento `#58` (`-R$ 76,00`) para `Tales Dimitri (id=3)`, recalculando a folha de `28/11` (Igor `R$ 118,00`, Tales `-R$ 76,00`), recalculando o ranking semanal `2026-11-23` (Tales `35/3`, Igor `21/1`) e travando o contador em `E21` (próximo novo será `E22`).
