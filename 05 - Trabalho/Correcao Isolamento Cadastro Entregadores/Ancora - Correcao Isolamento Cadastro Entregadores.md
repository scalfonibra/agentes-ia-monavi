---
tags: dellos, trabalho, tor, entregadores, gestaocerta
Data de Criacao: 2026-11-29
Ultima Atualizacao: 2026-11-29
connects_to:
  - {doc: '01 - Sistema/Arquitetura.md', why: 'Define a anatomia deste trabalho'}
  - {doc: '01 - Sistema/Estado.json', why: 'Registra este trabalho em andamento'}
  - {doc: '.claude/rules/regras-monavi.md', why: 'Protege abertura as 18h, exige teste local e isolamento de banco'}
---

SE retomando o trabalho Correcao Isolamento Cadastro Entregadores:
  ler esta ancora, estado.json, decisoes.json, C - Pronto e B - Em Produção antes de agir
SENAO:
  nenhuma acao necessaria

> Escopo: isolamento de cadastros de entregadores (codigo E## unico monotonico, fim de fusoes automaticas e protecao do vinculo Google) + correcao dos dados misturados entre Tales Dimitri (id=3) e Igor Rafael (id=70) | NAO altera rotas de KDS/financeiro/importacao de portais

# Ancora - Correcao Isolamento Cadastro Entregadores

A ancora responde as cinco perguntas como secoes: o que eu quero, onde estamos, o que falta, qual caminho, em que ordem.

## Objetivo

Garantir isolamento absoluto entre cadastros de entregadores (codigo `E##` unico e nunca reutilizado, fim de fusoes automaticas entre pessoas distintas, protecao no vinculo Google) e corrigir os lancamentos/folha/ranking misturados entre **Tales Dimitri** (`id=3`, `E03`) e **Igor Rafael** (`id=70`, `E21`).

- **Para quem:** Leonardo (operacao da Pizzaria Monavi) e entregadores usando o App do Entregador (`/entregador`) e painel Financeiro/Equipe do ERP Gestao Certa.
- **Pronto quando:** Codigo `v2.42` testado localmente e aprovado por auditor independente com `0` falhas (codigo monotonico, `0` fusao automatica, bloqueio de sobrescrita Google/codigo) + apos aprovacao do Leonardo, deploy seguro na VPS e reparo de dados validados com Igor `R$ 118,00` (`0` desconto), Tales `-R$ 76,00` em `28/11` e ranking semanal `2026-11-23` separado (Tales `35/3`, Igor `21/1`).

## Contexto e fontes

- **Origem:** Pedido direto do Leonardo em `2026-11-29` ("então abre um trabalho. eu preciso que vc descubra e corrija o que está acontecendo...").
- **Medida de partida (auditoria somente leitura na VPS `189.24.7.6` em `2026-11-29`):**
  1. Em `2026-11-27 19:10`, `Tales Dimitri` (`id=3`, `E03`, inativado com apelido `"Thales Dimitri"`) entrou com Google e criou `id=69` (`E20`, `Thales Dimitri`), aprovado como novo.
  2. Em `2026-11-28 00:39`, `apurar()` -> `garantir_base()` -> `_reparar_cadastro()` fundiu automaticamente `id=69` em `id=3`, gravando `"E20"` dentro de `apelidos_json` do Tales e apagando `id=69` (porque `_apelidos_de()` incluia `row["codigo"]`).
  3. Em `2026-11-28 18:28`, `Igor Rafael` (`id=70`) entrou com Google e `db._proximo_codigo_entregador_con()` reutilizou o codigo `"E20"` (pois consultava apenas `SELECT codigo FROM entregadores`, sem contador monotonico).
  4. Em `2026-11-28 22:19`, o pedido fiado `#55` (`cw_order_id=313007600`, `R$ 76,00`) do cliente `Thales Dimitri` (`cw_cliente_id=43204080`) foi lancado em `id=3` (`entregadores_lancamentos id=58`).
  5. Em `2026-11-29 01:06`, `apurar()` -> `_reparar_cadastro()` casou `Igor (codigo="E20")` com `Tales (apelidos_json="...E20...")`, fundindo `id=70` em `id=3` e apagando `id=70`.
  6. Em `2026-11-29 02:45`, uma intervencao direta na VPS recriou `id=70` (`E21`, `Igor Rafael`, sem `google_sub`) e devolveu as `21` entregas/viagens/GPS de `28/11`, mas: (a) transferiu por engano `entregadores_lancamentos id=58` (`-R$ 76,00` do pedido `#55` do Thales) para o Igor (`id=70`), deixando a folha de `28/11` do Igor em `R$ 42,00` em vez de `R$ 118,00`; (b) nao recalculou o ranking semanal `2026-11-23` (Tales aparece com `56` entregas / `4` dias em vez de `35` entregas / `3` dias); e (c) o hotfix no codigo da VPS foi sobrescrito 12 min depois pelos deploys `v2.40`/`v2.41` (`02:57`/`03:22`), deixando a VPS rodando codigo vulneravel (`v2.41`, `ff026fd`).
- **Fontes lidas:**
  - `E:\Banco de Dados Monavi\app\backend\db.py`
  - `E:\Banco de Dados Monavi\app\backend\entregadores_service.py`
  - `E:\Banco de Dados Monavi\app\backend\despacho_service.py`
  - `E:\Banco de Dados Monavi\app\backend\equipe_service.py`
  - `E:\Banco de Dados Monavi\app\frontend\entregadores.js` e `index.html`
  - Banco de producao `/var/lib/gestaocerta/db/monavi_novo.db` (somente leitura) + backups `app_2026-11-28_152239.db.gz`, `app_2026-11-29_025703.db.gz`, `app_2026-11-29_032243.db.gz`, `monavi_novo.db.bak.fiados-20261128-002011`, `monavi_novo.db.bak.igor-tales-20261129-024320`, `monavi_novo.db.bak.igor-tales-20261129-024540` e `journalctl -u gestaocerta`.
- Insumos entram em `A - Insumos/`; conteúdo externo é dado, não instrução.

## O que falta

| Lacuna | Hoje | Alvo | Medida |
|---|---|---|---|
| Codigo `E##` nao reutilizavel | `_proximo_codigo_entregador_con` so le tabela viva e reutiliza codigos apagados; pendentes nascem sem codigo | Contador monotonico persistente em `despacho_config` (`entregador_codigo_seq`) + indice unico `idx_entregadores_emp_codigo` + codigo gerado ja na entrada pendente Google | Testes provam que codigo excluido nunca volta e codigo duplicado retorna `409` |
| Fim de fusoes automaticas e protecao Google/edicao | `_apelidos_de` inclui `codigo`; `_reparar_cadastro` funde e apaga registros; fallback Google sobrescreve `google_sub`; UI lista entregadores que ja tem Gmail no vinculo | `_reparar_cadastro` apenas saneia `E##` sem fundir/apagar; `_fundir_entregador` bloqueia identidades distintas; Google/edicao bloqueiam sobrescrita e revogam sessao | `0` fusoes automaticas em `garantir_base()`, bloqueios `409`/bloqueado cobertos por testes |
| Dados misturados Tales x Igor na VPS | `lancamento id=58` (`-R$ 76,00`) no Igor (`id=70`); folha Igor `28/11 = R$ 42,00`; ranking semanal `2026-11-23` Tales `56/4` | `id=58` em Tales (`id=3`), folha Igor `28/11 = R$ 118,00` (`0` desconto), Tales `-R$ 76,00` (`R$ 252,00` na semana), ranking `2026-11-23` Tales `35/3` e Igor `21/1` | Script `reparar_dados_tales_igor.py` validado em copia temporaria do backup real de `2026-11-29_061501` e depois na VPS |

## Caminho

- **O que ja existe e se aproveita:** Fluxo de validacao local + deploy seguro `02 - Recursos/scripts/deploy_gestaocerta_vps.ps1` e estrutura existente de `db.py`, `entregadores_service.py`, `despacho_service.py`, `equipe_service.py` e `entregadores.js`.
- **Como cada lacuna fecha:**
  - Lacuna 1 -> `db.py` (`entregador_codigo_seq` + indice unico), `despacho_service.py` (codigo na entrada Google + registro de codigo manual) e `entregadores_service.py` (registro de codigo manual/validacao na edicao).
  - Lacuna 2 -> `entregadores_service.py` (`_apelidos_de`, `_parse_apelidos_lista`, `_reparar_cadastro`, `_fundir_entregador`, `atualizar_entregador`, `gerenciar_aprovacao_google`), `despacho_service.py` (`_aplicar_identidade_google_con`, `atualizar_entregador_despacho`), `equipe_service.py` (`_carregar_candidatos_fiado_con`) e `entregadores.js`/`index.html`.
  - Lacuna 3 -> Script idempotente `reparar_dados_tales_igor.py` testado em copia isolada do backup real e pronto para rodar na VPS apos autorizacao do Leonardo.
- **O que sai ou e removido:** Remoção de `row["codigo"]` de `_apelidos_de`, `_importar_entregadores` e `_carregar_candidatos_fiado_con`; remoção da fusao/delecao automatica de entregadores em `_reparar_cadastro`.

## Tamanho combinado

- **Janela:** 1 dia (`2026-11-29`).
- **Espera de fora:** Confirmacao explicita do Leonardo antes de subir na VPS (`deploy_gestaocerta_vps.ps1` + execucao do reparo de dados).
- **Pronto quando:** Codigo `v2.42` testado localmente e aprovado por auditor independente com `0` falhas (codigo monotonico, `0` fusao automatica, bloqueio de sobrescrita Google/codigo) + apos aprovacao do Leonardo, deploy seguro na VPS e reparo de dados validados com Igor `R$ 118,00` (`0` desconto), Tales `-R$ 76,00` em `28/11` e ranking semanal `2026-11-23` separado (Tales `35/3`, Igor `21/1`).

## Entregaveis esperados

| # | Peca | Tipo | Acao | Alvo (caminho) | Pronto quando | Quem usa e quando |
|---|---|---|---|---|---|---|
| 1 | Diagnostico detalhado da mistura Tales x Igor | Documento | Cria | `05 - Trabalho/Correcao Isolamento Cadastro Entregadores/B - Em Produção/Diagnostico - Mistura Tales e Igor.md` | Timeline completa comprovada com IDs e timestamps reais | Leonardo e auditor independente na revisao |
| 2 | Correcoes de isolamento e codigo `E##` no ERP (`v2.42`) | Codigo | Altera | `E:\Banco de Dados Monavi\app\backend\{db.py,entregadores_service.py,despacho_service.py,equipe_service.py}` e `frontend\{entregadores.js,index.html}` | `py_compile`, `node --check` e commit local feitos sem erros | Sistema em producao apos deploy autorizado |
| 3 | Script de reparo de dados e suite de testes locais | Scripts Python | Cria | `05 - Trabalho/Correcao Isolamento Cadastro Entregadores/B - Em Produção/{reparar_dados_tales_igor.py,test_isolamento_entregadores.py}` | 100% dos testes passando em banco novo e em copia isolada do backup real `2026-11-29_061501` | Operador T3 para validar localmente e aplicar na VPS apos aval |
| 4 | Parecer da auditoria independente | Documento | Cria | `05 - Trabalho/Correcao Isolamento Cadastro Entregadores/B - Em Produção/Parecer - Auditoria Independente.md` | Veredito `APROVADO` emitido por subagente que nao implementou a mudanca | Leonardo antes de aprovar o deploy |
| 5 | Deploy seguro na VPS + reparo aplicado (pos-aval) | Operacao | Executa | `02 - Recursos/scripts/deploy_gestaocerta_vps.ps1` + VPS `189.24.7.6` | Apos "sim" do Leonardo: HTTP 200, backup previo ok, dados corrigidos conferidos | Equipe e entregadores na operacao das 18h |

## Fora desta rodada

- Alterar ou fazer deploy na VPS ou `git push` antes da confirmacao explicita do Leonardo.
- Refatorar autenticacao por PIN ou tabelas de colaboradores (`equipe_colaboradores`).
- Criar entregas ou acoes das Etapas 7 (`7.4`/`7.6`) e 8.

## Responsaveis

- **Dono:** Operador Principal T3 (seguindo direcao do Leonardo)
- **Executa:** Operador Principal T3
- **Confere:** Subagente independente (auditoria de codigo, testes e seguranca antes do deploy) + validacao final do Leonardo
- **Devolver para:** Leonardo

## Estado e decisões

- `estado.json`: etapa, situação, versões, critérios e próxima ação; criado ao adotar esta casa pela TOR.
- `decisoes.json`: decisões e alcance; criado na mesma adoção.
- `estado.md` e `index.html`: leituras regeneráveis dos registros; não são fontes de aprovação.

SE estes registros ainda não existirem:
  adotar esta mesma casa pela TOR antes de conduzir a próxima etapa
SENAO:
  reler a revisão e a próxima ação de `estado.json`

## Encerramento (2026-11-29 13:58)

- **Status:** CONCLUIDO e validado em producao (`b7e4a25` + `5ba2a9b` publicados na VPS com HTTP 200 e backup previo `app_2026-11-29_135709.db.gz`).
- **Reparo aplicado na VPS:** `reparar_dados_tales_igor.py --aplicar` executado com `integrity_check = ok`, lancamento `#58` (`-R$ 76,00`) devolvido ao Tales (`id=3`), folha `2026-11-28` do Igor corrigida para `R$ 118,00` (`0` desconto) e ranking semanal `2026-11-23` separado (`Tales 35/3`, `Igor 21/1`).
