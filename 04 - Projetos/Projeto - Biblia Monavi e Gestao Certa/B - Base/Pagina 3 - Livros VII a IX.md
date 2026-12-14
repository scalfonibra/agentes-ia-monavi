---
tags: projeto, bmgc, pagina-3, livros-7-9
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-14
connects_to:
  - {doc: 'README', why: 'Pertence a base do projeto BMGC'}
  - {doc: 'Indice - Arvore Biblica Monavi', why: 'Indice mestre das paginas'}
  - {doc: 'Pagina 2 - Livros IV a VI', why: 'Pagina anterior da arvore'}
---

SE consultando ou atualizando entregas e pendencias de Pluggy, DRE, Fruta Baixa/Engenheiro de Cardapio ou Mentoria/Futuro:
  ler ou marcar o versiculo correspondente abaixo (`[✓]` ou `[ ]`) e refletir o status no `Indice - Arvore Biblica Monavi.md`
SENAO:
  nenhuma acao necessaria

> Escopo: Pagina 3 da Arvore Biblica (Livros VII, VIII e IX — Open Finance/DRE, Fruta Baixa/Cardapio e Visao/Mentoria) | nao inclui Base ERP nem Entregas/Caixa (ver Paginas 1 e 2)

# Pagina 3 — Livros VII a IX (Pluggy/DRE, Fruta Baixa & Futuro)

- Navegacao: [Indice](Indice%20-%20Arvore%20Biblica%20Monavi.md) · [Pagina 1](Pagina%201%20-%20Livros%20I%20a%20III.md) · [Pagina 2](Pagina%202%20-%20Livros%20IV%20a%20VI.md) · **Pagina 3**
- Totais desta pagina: **3 Livros · 7 Capitulos · 26 Versiculos (`23 [✓]` · `3 [ ]`)**

---

## LIVRO VII — PROVERBIOS: Open Finance Pluggy, Cartoes, Extratos & DRE Gerencial (`G09`, `v1.0–v1.2`, `v2.45–v2.47.4`, `13/12`)

### Capitulo 1 — Conexao Bancaria Pluggy, Cartoes & Saldos Reais (`G09`, `v1.2`, `v2.45`, `v2.47`, `13/12`)
- `1:1` `[✓]` Open Finance Pluggy ativo (`Stone Empresas`, `Itau Empresas`, `Itau Pessoal`), Connect Widget, webhook e saldo real do banco sem duplicidade (`v2.45.4`; monitor `182e73c`).
- `1:2` `[✓]` Sincronizacao **mes a mes** (`Jan..Dez/2026` + janelas rapidas) e enriquecimento `Para:/De:` + CPF/CNPJ pelo historico (`v2.47.3–v2.47.4`).
- `1:3` `[✓]` **Cartao Pluggy `8288` & Rateio Multi-Categoria (`f6a2d31`, `2026-12-07`):** habilitado sync de contas `CREDIT`/`CREDIT_CARD` em `pluggy_service.py` (auto-vinculo `cartao_credito`), regra anti-duplicidade para pagamento de fatura na DRE e modal **Ratear** (`fin_extrato_rateio_lancamentos`) com reflexo na DRE e reversao limpa em `desfazer`.
- `1:4` `[✓]` **Conta `#16` Cartao iFood Pago & Auditoria Itau `#12` (`13–14/12`):** criada na VPS a conta **`#16` (`Cartao de Credito - iFood Pago`, `tipo='cartao_credito'`, fatura Dez `R$ 4.254,03`, fech. `14/12`, venc. `20/12`, `0` movs ainda)** e auditado o **Cartao Itau (`#12`, `•••• 8288`)**, padronizando `Mov#195` (`01/12`, `-R$ 1.005,47`) como `transferencia` (`entra_dre=0`, regra anti-duplicidade para `#12` e `#16`), conciliando os `2` itens ja puxados via Pluggy (`#8314` `ASAAS *CardapioWeb` `-R$ 177,32` cat `#25` e `#8315` `MP*MELIMAIS` `-R$ 119,80` cat `#22` = **`R$ 297,12`**) e mapeando **`R$ 307,88` faltantes** vs fatura aberta Dez (`R$ 605,00`).
- `1:5` `[ ]` **Falta nos Cartoes (`#12` e `#16`):** importar os lancamentos faltantes da fatura aberta de Dez do Itau `#12` (`R$ 307,88`), importar a fatura fechada do Cartao iFood Pago `#16` (fecha `14/12`) e confirmar se `Mov#7407` (`27/11`, `-R$ 1.782,51` `Dock`) e `transferencia`.

### Capitulo 2 — Conciliacao Inteligente de Extrato & Regras Aprendidas (`v2.45–v2.47`, `08–13/12`)
- `2:1` `[✓]` Auto-classificacao de repasses (iFood, 99Food, Rede, Tuna, Pluxee) e transferencias entre contas proprias (`feat(extrato)` `12fab0f`, ajustada em `af5b444` para nao ocultar Pro-labore).
- `2:2` `[✓]` Casamento automatico de Pix presenciais do Caixa pelo extrato Pluggy com selo `Venda Pix · Caixa` (`bc884ee`, `6e06fb2`).
- `2:3` `[✓]` Regras aprendidas por favorecido/fornecedor (`fin_extrato_regras`) + rateio Empresa × Pessoal (`c3a1f5c`) + **Pro-labore (`14/14` Pix `R$ 4.328,89` em `08/12`)** e regra `CARRODO` (`Mov#8150` em `13/12`).
- `2:4` `[ ]` **Falta operacional:** Zerar a fila de lancamentos `Pendentes` de Out/Nov/Dez na tela **Extratos** *(dos `108` historicos de `07/12`, **`70` ja foram conciliados**; restam **`38` + `13` posteriores = `51` pendentes** em `14/12` — `34` Out, `12` Nov, `5` Dez; `#5` `2`, `#9` `17`, `#10` `17`, `#11` `7`, `#14` `8` — incluindo `Mov#6500`, `#7526`, `#7893`, `#7407` Dock, `#7474` e `#7512`, detalhados em [Auditoria_Financeiro_Cartoes_2026-12-14.md](../../../05%20-%20Trabalho/Auditoria_Financeiro_Cartoes_2026-12-14.md))*.

### Capitulo 3 — DRE Gerencial Oficial & Comparativo Historico (`v1.0–v1.1`, `62cc68c`, `v2.47.2`, `13/12`)
- `3:1` `[✓]` DRE de 10 degraus + 19 categorias agrupadas, analise vertical (`% s/ Bruta` e `% s/ Liquida`), 5 alertas de benchmark e `Geracao Liquida de Caixa` (`62cc68c`).
- `3:2` `[✓]` Categorias de **Compras de Estoque / Fornecedores** fora da secao 4 da DRE (entram no Caixa sem duplicar CMV teorico — `v2.47.2`).
- `3:3` `[✓]` **Concluído (`07/12`):** 1ª auditoria mensal ponta a ponta da DRE de **Novembro/2026** concluída (`Receita Bruta R$ 119.045,94`, `Líquida R$ 75.299,87`, `Lucro Líquido R$ 19.746,81` / `16,6%`), com cruzamento `CMV Teórico R$ 34.171,11` × `Compras Reais R$ 30.921,96` (`-9,5%`), mapeamento das despesas/provisões `1/12` ainda zeradas (`DAS`, `GLP`, `Aluguel`, `6.2 Provisões 1/12`, `fin_despesas_recorrentes = 0`) e impacto residual de `R$ 753,88` dos `15` débitos pendentes em [Relatorio - Auditoria DRE Ponta a Ponta 2026-11.md](../../../05%20-%20Trabalho/Fechamento%20Financeiro%20e%20DRE/C%20-%20Pronto/Relatorio%20-%20Auditoria%20DRE%20Ponta%20a%20Ponta%202026-11.md).
- `3:4` `[✓]` **Comparativo Historico Ano a Ano (`2021–Atual`) & Carga CW Dez/2024 (`13/12`, `9a833c5`):** publicado em **Financeiro → Resumo & Canais** integrando `consumer_historico.pedidos` (`03/02/2021`–`07/03/2024`), `emp_1.cw_pedidos_historico` e `emp_1.cw_pedidos` (`empresa_id == 1`); criado script idempotente `deploy/importar_cw_historico.py` (trava `17:45`) com **Dez/2024 importado (`211` pedidos / `206` validos = `R$ 9.383,19` desde `10/12`, `0` falhas)** e lacuna real Saipos delimitada em `08/03/2024`–`09/12/2024`.
- `3:5` `[✓]` **Carga CW 2025 concluida e validada (`2026-12-14`):** carga de 2025 concluida e validada no comparativo historico de `emp_1` com **`11.583` registros** (`11.362` validos = `R$ 575.978,52`, `0` falhas em `12` meses / `304` dias operados, identico ao comparativo financeiro; somados aos `211` de `2024-12`, total **`11.794`** em `cw_pedidos_historico`). *Obs.: eventual preenchimento da lacuna historica da Saipos (`08/03/2024`–`09/12/2024`) segue apenas opcional se o Leonardo encontrar exportacao antiga.*

---

## LIVRO VIII — ECLESIASTES / SABEDORIA: Fruta Baixa & Engenheiro de Cardapio (`ECM Etapas 1–6`, `v2.44.0–v2.44.10`, `v2.49.0–v2.53.5`)

### Capitulo 1 — Metodo & Modulo Unificado 3 Canais (`ECM Etapas 1–5`, `v2.44.0–v2.44.10`, `v2.49.0–v2.52.3`)
- `1:1` `[✓]` Base Delivery (NotebookLM + guias CW/iFood/99Food) e metodo **Kasavana & Smith + 4 Pilares dos Mestres** (`ECM Etapas 1–4`).
- `1:2` `[✓]` Modulo `C2` unificado no ar: Fruta Baixa 3 canais (`CW` API + `iFood` + `99Food`), Campanha Inteligente c/ CMV real e Top 5 promocoes (`v2.44.4–v2.44.10`, `v2.49.0–v2.52.3`).
- `1:3` `[✓]` Matriz Kasavana & Smith por Produto e **por Sabores** (rateio proporcional `n_f`, CMV medio e forma combo/meio-a-meio/inteira — `v2.50.0`).
- `1:4` `[✓]` Radar Top 10 Concorrentes de Maceio limpo (iFood + 99Food via USB) e botao *Analisar c/ Agente* sem exigir API key paga (`v2.49.4`, `v2.52.0`).

### Capitulo 2 — Historico de Mudancas, Snapshots & Medicao 7/15/30d (`Etapa 4.2–4.3`, `v2.52.0`, `v2.53.5`, `08/12`, `e747f18`)
- `2:1` `[✓]` Campo de observacao por acao (`✓ Fiz` / `Salvar obs.`), snapshots automaticos do cardapio e envio a IA publicados em producao (`v2.53.5`, Marco Inicial `02/12` com 27 produtos na VPS / `24` no JSON local; fix leitura `d.historico_mudancas` em `12/12` `e747f18`).
- `2:2` `[✓]` Previa **5 dias** do Marco `02/12` publicada em `08/12` ([Relatorio - Fruta Baixa Semanal 2026-12-08.md](../../Projeto%20-%20Engenheiro%20de%20Cardapio%20Monavi/D%20-%20Pronto/Relatorio%20-%20Fruta%20Baixa%20Semanal%202026-12-08.md): `322 → 403` pedidos `+25,2%`, `R$ 18.170,09 → R$ 22.778,31` `+25,4%`; Diagnosticos `#7–#9` e Testes `#13–#18` na VPS) + agendamentos `7/15/30d` criados (`09/12`, `17/12`, `01/01`).
- `2:3` `[ ]` **Falta (janela 7d de `09/12` atrasada / em curso):** a reavaliacao de **7 dias (`09/12`)** nao foi executada/registrada nos diarios (`09–13/12`) nem em `fruta_baixa/` (`decisoes.json = {}`, `acoes_atual.json` com `11/11` acoes sem decisao desde `30/11`, `historico_mudancas_cardapio.json` parado em `02/12` e coleta iFood de `28–30/11`); executar analise acumulada na janela de **15 dias (`17/12/2026`)** e **30 dias (`01/01/2027`)**, atualizar coleta iFood/99Food e marcar `✓ Fiz` nas acoes aprovadas.

---

## LIVRO IX — APOCALIPSE (VISAO & ESCALA): Mentoria, Retencao & Governanca Continua (`Fase 3 · G07`, `Etapas 5 e 7`)

### Capitulo 1 — Acervo da Mentoria & Inteligencia Proativa (`G07`)
- `1:1` `[✓]` `8` skills operacionais da Monavi ativas em `.claude/skills/` (`28`+ skills totais no workspace cobrindo iFood, cardapio, caixa, mobile e conciliacao).
- `1:2` `[✓]` **Concluído (`07/12`):** Acervo completo disponível da Mentoria Dellamarque / FoodGrowth importado para `02 - Recursos/mentoria-dellamarque/` (`27` aulas, FotoRAD/CopyRAD, `11` pacotes + skills instaladas em `.claude/skills/`, `MAPA-GERAL-MENTORIA.md`, `RELATORIO-TRIAGEM-SKILLS.md`) e `7/7` fontes indexadas no NotebookLM (`9971f657-601c-458a-856e-6c7ad45e414f`, interface web oficial).
- `1:3` `[✓]` **Concluído (`07/12`):** Motor determinístico `02 - Recursos/scripts/alerta_proativo_monavi.py` + skill `alerta-proativo-monavi` validados em 1º ciclo real sobre a VPS (`05 - Trabalho/Inteligencia Proativa Monavi/C - Pronto/Relatorio - Alerta Proativo 2026-12-07.md`), rotina semanal no T3 (`scheduled-task:7e59010c-9455-40e5-a6d4-c5bef44f874b`, segundas `10:00`) atualizada e régua `7/15/30d` (`09/12`, `17/12`, `01/01`) configurada.

### Capitulo 2 — Governanca Continua & Insumos (`Etapa 7`)
- `2:1` `[✓]` **Concluído (`07/12`):** Criada skill `atualizar-insumos-monavi` e integrado o Bloco 2 do motor `alerta_proativo_monavi.py` cruzando idade de cotações (`insumo_precos`), pagamentos a fornecedores (`fin_extrato_movimentos`) e fichas com pressão de CMV (cozinha separada de bebidas).
- `2:2` `[✓]` **Concluído (`07/12` · auditado `14/12`):** Projeto `BMGC` (Livros I a IX) atualizado com as entregas da Etapa 7 (`G07`) e reconciliado ate `2026-12-14` como árvore oficial única entre sessões.
