---
tags: projeto, bmgc, pagina-1, livros-1-3
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-14
connects_to:
  - {doc: 'README', why: 'Pertence a base do projeto BMGC'}
  - {doc: 'Indice - Arvore Biblica Monavi', why: 'Indice mestre das paginas'}
  - {doc: 'Pagina 2 - Livros IV a VI', why: 'Proxima pagina da arvore'}
---

SE consultando ou atualizando entregas e pendencias de Infraestrutura, Nucleo ERP, Pedidos, Cardapio, Atendimento ou Clientes:
  ler ou marcar o versiculo correspondente abaixo (`[✓]` ou `[ ]`) e refletir o status no `Indice - Arvore Biblica Monavi.md`
SENAO:
  nenhuma acao necessaria

> Escopo: Pagina 1 da Arvore Biblica (Livros I, II e III — Fundacao, Nucleo ERP, Cardapio/Clientes e Atendimento/GPM) | nao inclui Entregas, Folha, Financeiro ou Fruta Baixa (ver Paginas 2 e 3)

# Pagina 1 — Livros I a III (Fundacao, Nucleo ERP, Cardapio/Clientes & Atendimento)

- Navegacao: [Indice](Indice%20-%20Arvore%20Biblica%20Monavi.md) · **Pagina 1** · [Pagina 2](Pagina%202%20-%20Livros%20IV%20a%20VI.md) · [Pagina 3](Pagina%203%20-%20Livros%20VII%20a%20IX.md)
- Totais desta pagina: **3 Livros · 9 Capitulos · 42 Versiculos (`37 [✓]` · `5 [ ]`)**

---

## LIVRO I — GENESIS: Soberania Local, VPS & Seguranca (`Fase 1 · G01–G04 · PAEGC`)

### Capitulo 1 — Ambiente Soberano & Contas (`G02`)
- `1:1` `[✓]` T3 Code local no PC + acesso remoto pelo celular Android operando.
- `1:2` `[✓]` 2 contas Google dedicadas (`grupoalagoas`, `pizzariamonavi`) em uso sequencial; e-mail pessoal isolado.
- `1:3` `[✓]` Separacao ativa: sem misturar GPT/curso Dellamarque e sem assinaturas caras (Grok descartado por exigir creditos pagos).

### Capitulo 2 — Blindagem da VPS, Backups, PAEGC & Deploy Seguro (`G03`, `G04`, `v2.2`, `v2.36`, `PAEGC`)
- `2:1` `[✓]` VPS `189.24.7.6` exclusiva do ERP (`systemd` + Caddy HTTPS `app.gestaocerta.io` + fail-closed — `v2.2`).
- `2:2` `[✓]` Hardening SSH (so chave, sem senha) e bancos blindados em `640`/`750` (`G04`).
- `2:3` `[✓]` Backup diario `06:15` (`monavi_novo.db`, `master.db`, `empresas/*.db`) c/ `integrity_check` e restauracao testada (`G04`, `v2.36`).
- `2:4` `[✓]` GitHub privado (`monavi-app-web` + `agentes-ia-monavi`) e `deploy_gestaocerta_vps.ps1` com trava `18h–01h` (`G03`).
- `2:5` `[✓]` Tarefa `Monavi - Sincronizar Backups VPS` agendada no Windows diariamente as `06:30` (com `StartWhenAvailable`) puxando backups off-site da VPS (copias em `backups-vps-offsite/` sincronizadas ate `app_2026-12-14_020309.db.gz`).
- `2:6` `[✓]` **PAEGC — PostgreSQL Schema-por-Empresa + Citadel 4 Servicos + Backup Espelho (`12–13/12`, `paegc/t01-t06` `2e3e95b` → `6594c35`):** projeto arquitetado em PostgreSQL 16 e implantado na VPS em **PostgreSQL 18.7** (`public` + `emp_1..5`, `501.800` linhas em `emp_1` com `0` divergencias), **4 servicos Citadel** (`gc-core:8770`, `gc-atendimento:8771`, `gc-worker-ia`, `gc-worker-integracoes` sob `Caddyfile.citadel` + Swap `2 GB`), fila `SKIP LOCKED`, SSE `postgres_listen`, `/api/v1/health` reportando `db: "postgres"` (`6594c35`) e `backup_diario.sh` validado no PG 18.7 (`pg_*.dump` + espelho `.db.gz` `440.502` linhas, `integridade=ok` em `13/12` `943d805`; projeto arquivado em `06 - Arquivados/`).
- `2:7` `[✓]` **Governanca Git (`PAEGC` & `GPM v1`, `2026-12-14`):** merge fast-forward `c01589c..ff2cd5a` de `gpm/release-v1-unificado` (incluindo `paegc/t01-t06`, GPM v1, hotfixes da madrugada, `f236e28`, protecao Pix/CPF e `lock_timeout=30s`) em `main` de `monavi-app-web.git` e `git push origin main` concluidos (`45093f2..ff2cd5a`), com `refs/remotes/local_source/main` atualizado em `backup-vps/gestaocerta` (manter conferencia rotineira dos ciclos `06:15` + `sincronizar_backups.ps1`).

### Capitulo 3 — Fim do OpenBot & Governanca DellOS v4 (`G01`)
- `3:1` `[✓]` `12/12` pastas do OpenBot triadas, backup em `06 - Arquivados/` e `openbot.service` desligado na VPS (`0` processos).
- `3:2` `[✓]` Contrato `CLAUDE.md`, `01 - Sistema/`, `03 - Crescimento/` e `regras-monavi.md` ativos.
- `3:3` `[✓]` Retratos de `03 - Crescimento/` (`2 - Situacao Atual`, `3 - Gaps`, `5 - Sequencia`) atualizados para `v2.53.5`+ e ligados ao `BMGC`.

---

## LIVRO II — EXODO: Importacao Inicial, Acesso, Multiempresa & Tela Inicio (`v0.1–v2.7`, `v2.12`, `v2.35–v2.37`)

### Capitulo 1 — Importacao do Gestao Certa, Seguranca, Multiempresa & Historico Consumer (`v0.1–v0.3`, `v1.3`, `v2.3–v2.7`, `v2.15`, `Consumer`)
- `1:1` `[✓]` Importacao base (`v0.1–v0.3`): Ficha Tecnica, planilha/API CardapioWeb, Foody, Caixa e DRE inicial.
- `1:2` `[✓]` Login individual, perfis por funcao, planos por modulo e bloqueio de autocadastro publico (`v1.3`, `v2.3–v2.5`, `v2.15`).
- `1:3` `[✓]` Isolamento fisico multiempresa (`master.db` + `empresa_2..5.db`, hoje schemas `emp_1..5`) e Painel Master (`v2.6–v2.7`).
- `1:4` `[✓]` Blindagem multiempresa completa aplicada em `caixa_service.py`, `fruta_baixa_service.py` e `canal_financeiro_service.py` (`v2.53.7`, auditada e publicada em `03/12`).
- `1:5` `[✓]` **Importar Backup Consumer (`12–13/12`, trabalho fechado):** carga idempotente validada no schema privado `consumer_historico` (`03/02/2021`–`07/03/2024`: **`10.956`** pedidos validos = `R$ 434.519,12`, `2.401` cancelados, `34.811` itens, `2.074` cadastros, `256` produtos, `43` fornecedores, `2.295` contas a pagar; `0` linhas na reexecucao, sem tocar `cw_pedidos`/cadastros vivos).

### Capitulo 2 — Tela Inicio Gerencial 80/20 & Limpeza Visual (`G06`, `v1.5–v1.9`, `v2.12`, `v2.37`, `v2.42`, `13/12`)
- `2:1` `[✓]` Topo escuro de KPIs, ocultar valores por padrao e layout mobile (`v1.7`, `v1.9`, `v2.12`).
- `2:2` `[✓]` Inicio 80/20 + Raio-X + Kasavana 3 niveis + alertas `sem_pedido` vs clientes (`v2.37`, `v2.42`, `v2.44.13`).
- `2:3` `[✓]` Corte oficial do `dia_operacional` as `06:00` (`18:00–05:59`) aplicado em todo o ERP.
- `2:4` `[✓]` Dashboard Executivo com tooltips flutuantes explicativos, evolucao diaria/anual, dias da semana, avaliacao de clientes, cancelados e decomposicao 100% fechada em **Financeiro -> Resumo & Canais**, preservando a Escada DRE intacta (`v2.53.7`, `03/12`).
- `2:5` `[✓]` **Tema Noite, Limpeza & Graficos 6 Meses (`08–13/12`, `fa9314c`..`a151be0`):** Tema Noite global + Configuracoes em pagina dedicada (`fa9314c`), enxugamento da sidebar/Inicio (`layout-menos-e-mais`), grafico diario **6 meses + previsao pontilhada de domingo** no Inicio e **Pulso Semanal — Ultimos 6 Meses** em Resumo & Canais (`13/12`).

---

## LIVRO III — LEVITICO: Pedidos Ao Vivo, Cardapio, Clientes, GPM & Atendimento (`v2.8–v2.18`, `v2.53.1–v2.53.3`, `PAM`, `GPM v1`)

### Capitulo 1 — Pedidos Ao Vivo, Integracao & Gestao de Pedidos Monavi (`v2.9.1`, `v2.10`, `v2.23`, `v2.33`, `GPM T01–T05`)
- `1:1` `[✓]` Sync ao vivo CardapioWeb (`30s`/`2min`) + Webhook em tempo real (`X-Webhook-Token` — `v2.9.1`, `v2.10`).
- `1:2` `[✓]` Envio ao CW, troca de pagamento, filtro de cancelados e tela de Pedidos enxuta (`v2.23`, `v2.33`, `v2.35`).
- `1:3` `[✓]` Direcao definida (`02/12`): CW via API direta; iFood e 99Food via extensao/planilha (API direta e Delivery OS descartados).
- `1:4` `[✓]` **GPM v1 (`T01`–`T05`) pronto localmente (`13/12`, `gpm/release-v1-unificado` `a425923`, `148/148` testes SQLite+PG OK):** base unificada de catalogo (`multipla_com_rep` / `em_falta` / preco *"A partir de"*), Gestor de Pedidos ao vivo + Retirada Balcao + KDS (`T02`), impressao termica **Epson TM-T20** ESC/POS + agente Windows (`T03`), **PDV Completo + 15 poligonos de entrega** preservando repasse por km (`T04`) e **Caixa Operacional do Dia** integrado a gaveta/rota (`T05`); **`T06` (Site Proprio) dispensada** pelo Leonardo (CardapioWeb mantido como vitrine/cupons e ponte).
- `1:5` `[✓]` **GPM v1 (`ff2cd5a`) publicado na VPS Citadel (`2026-12-14`):** `https://app.gestaocerta.io/` respondendo `HTTP 200 OK`, `6` servicos `active`, `8/8` smoke tests OK em `emp_1`, `backup_diario.sh` pos-deploy `pg_2026-12-14_041648.dump` + `app_2026-12-14_041648.db.gz` validado (`143` tabelas, `474.673` linhas e `integridade: ok`) e zero HTTP 500/tracebacks desde a subida dos servicos as `04:12:00` *(com `cherry-pick f236e28`, protecao Pix/CPF e `lock_timeout=30s`)*.
- `1:6` `[ ]` **Falta operacional fisica:** instalar e testar o agente Windows da **Epson TM-T20** (`Impressora_Monavi.zip`, `5` arquivos validados na VPS em `/opt/gestaocerta/app/backend/impressao_windows/`) diretamente no PC fisico do caixa na loja.

### Capitulo 2 — Catalogo, Ficha Tecnica, CMV & Alinhamento 1:1 dos 3 Portais (`v2.8–v2.9`, `v2.53.1–v2.53.2`, `Etapa 4.1`)
- `2:1` `[✓]` Modulo Cardapio completo (categorias, produtos, combos, complementos, opcoes) ligado a Ficha Tecnica e CMV (`v2.8–v2.9`).
- `2:2` `[✓]` Espelhamento de itens/opcoes removidos do CW, `0` itens ativos sem Codigo PDV e `1.491/1.491` pedidos Nov+Dez com CMV completo (`v2.53.1–v2.53.2`).
- `2:3` `[✓]` Alinhamento 1:1 nos 3 portais (`03/12`): `Kuat 2l` (`1615364`) no iFood, `Calabresa c/ Cheddar` (`1693454`), novos sabores Pizza P no iFood (`3629932`/`3629933`) e categoria `Bom & Barato` (Pizza P + 23 sabores c/ PDV) na 99Food.
- `2:4` `[ ]` **Falta no portal 99Food:** Subir foto do item `Pizza Pequena (4 Fatias) - Sabor Unico` e decidir se ativa o grupo opcional *Turbine sua Pizza!* no combo `2778251`.
- `2:5` `[ ]` **Falta no portal iFood (quando voltar estoque):** Cadastrar sabores doces `3629930` (*Dois Amores*) e `3629931` (*Ninho c/ Avela*).

### Capitulo 3 — Area de Clientes, Multi-Enderecos, Deduplicacao & Retencao (`v2.13`, `v2.17–v2.18`, `v2.21`, `v2.53.3`, `14/12`)
- `3:1` `[✓]` Area de Clientes, multiplos enderecos, multiplos telefones nomeados e avaliacao 1–5 estrelas (`v2.13`, `v2.17–v2.18`, `v2.21`).
- `3:2` `[✓]` Bloqueio definitivo de telefones proxy `0800`/`0300`/ramais 99Food e separacao dos cadastros misturados (`v2.53.3`).
- `3:3` `[✓]` **Etapa 5 — Retencao Comercial (`2026-12-07` · 2o ciclo `2026-12-14`):** criadas [Ancora - Retencao Comercial Monavi](../../../05%20-%20Trabalho/Retencao%20Comercial%20Monavi/Ancora%20-%20Retencao%20Comercial%20Monavi.md), skill `retencao-comercial-monavi`, script somente-leitura `02 - Recursos/scripts/radar_retencao_monavi.py` (`?mode=ro`, zero envio automatico) e relatorios reais em `07/12` (`261`/`1.648`/`20`) e **`14/12`** sobre `app_2026-12-14_020309.db.gz` (**`265`** VIPs sumidos >21d, **`1.712`** migracao Marketplace → CW e **`18`** pos-venda 1a compra 7d para envio humano assistido).
- `3:4` `[✓]` **Saneamento de Deduplicacao de Clientes & Avaliacoes (`11–14/12`, `fb2b540` / `a151be0`):** `clientes_service.sugerir_duplicados` corrigido para respeitar unidade (`bloco`/`apto`/`torre`/`casa`/`quadra`/`lote` e condominios, `14` testes em `test_clientes_duplicados_unidade.py`) preservando pedidos e `cliente_avaliacoes`; auditoria read-only `emp_1` em [Auditoria_Clientes_Duplicados_2026-12-14.md](../../../05%20-%20Trabalho/Auditoria_Clientes_Duplicados_2026-12-14.md) mapeou `69` grupos (`3` Lote A mesma pessoa + `66` Lote B revisao humana), sem mesclagens automaticas.
- `3:5` `[ ]` **Falta revisao/mesclagem humana de duplicados (`2026-12-14`):** apos os `3` merges Lote A executados em `emp_1` (`5968←1936` Erickson Lins, `8078←1742` Beatriz Viana, `5411←7073` Wendell Passos, com `426/426` avaliacoes preservadas e `0` orfas/inativos), restam **`66` grupos** do Lote B para revisao humana do Leonardo (`12` `alta_confianca` + `54` `familia`, detalhados em [Auditoria_Clientes_Duplicados_2026-12-14.md](../../../05%20-%20Trabalho/Auditoria_Clientes_Duplicados_2026-12-14.md)).

### Capitulo 4 — Central de Atendimento IA: iFood, 99Food & WhatsApp (`PAM · T01–T03`, `08–14/12`)
- `4:1` `[✓]` **Pontes iFood/99Food (`T01`, `08/12` `be86513`) & Chat/Atenção (`T02`, `09–13/12` `452f24c`..`0919ee7`):** robôs separados estabilizados ao vivo (checkup 3 camadas 99Food, `49/49` msgs sem erro em `09/12`), Chat Entregador WhatsApp, Raio-X da rota real, contorno empático `<=2` linhas, abas limpas (`Na loja`, `Em entrega`, `Concluídos`, `Histórico` 12h), tradução de marcadores chineses 99Food e **aba ⚠️ Atenção / Troco (`atencao_especial`, `0919ee7` / `943d805`)**.
- `4:2` `[✓]` **WhatsApp Evolution (3 camadas), Método Monavi v1.0 (`20` regras) & Proativos Escalonados (`T03`, `10–14/12`, `c18379c`..`943d805`, `f236e28`):** conector WhatsApp c/ áudio/foto (`15d`) e `@lid`, prompt em **3 camadas** ampliado (`6k -> 24k`, `15.861` chars regras + fatos + instruções), `cw_lancar_pedido_ia=0` (pré-pedido p/ atendente), proativos escalonados (**follow-up 3 min** blindado `00h–06h`/bairros bloqueados/pré-pedido, **agradecimento pós-pedido**, **proativo 50 min universal** e protocolo **cliente na porta** `problema_na_porta`), previsão dinâmica (`5–10 min` preparo + fila/90 min), recado ao entregador e hotfix `14/12` (`f236e28`: `Chã da Jaqueira`, Troco Pix, Cheddar/Borda, anti-repetição `900s`, condomínio).
- `4:3` `[ ]` **Falta em Atendimento (`PAM`):** concluir catálogo/preço diário V1 no WhatsApp (`T03`), validar no expediente ao vivo o Método Monavi v1.0 + hotfix `f236e28` e inserir link curto oficial do Google Maps da loja (`Rua São João, 4A`) se desejado *(recuperação de cancelados `T04` congelada em `11/12`)*.
