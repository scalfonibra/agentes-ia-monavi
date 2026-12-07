---
tags: projeto, bmgc, pagina-3, livros-7-9
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-07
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
- Totais desta pagina: **3 Livros · 7 Capitulos · 22 Versiculos (`20 [✓]` · `2 [ ]`)**

---

## LIVRO VII — PROVERBIOS: Open Finance Pluggy, Extratos & DRE Gerencial (`G09`, `v1.0–v1.2`, `v2.45–v2.47.4`)

### Capitulo 1 — Conexao Bancaria Pluggy & Saldos Reais (`G09`, `v1.2`, `v2.45`, `v2.47`)
- `1:1` `[✓]` Open Finance Pluggy ativo (`Stone Empresas`, `Itau Empresas`, `Itau Pessoal`), Connect Widget, webhook e saldo real do banco sem duplicidade (`v2.45.4`).
- `1:2` `[✓]` Sincronizacao **mes a mes** (`Jan..Dez/2026` + janelas rapidas) e enriquecimento `Para:/De:` + CPF/CNPJ pelo historico (`v2.47.3–v2.47.4`).
- `1:3` `[✓]` **Cartao Pluggy `8288` & Rateio Multi-Categoria (`f6a2d31`, `2026-12-07`):** habilitado sync de contas `CREDIT`/`CREDIT_CARD` em `pluggy_service.py` (auto-vinculo `cartao_credito`), regra anti-duplicidade para pagamento de fatura na DRE e modal **Ratear** (`fin_extrato_rateio_lancamentos`) com reflexo na DRE e reversao limpa em `desfazer`.

### Capitulo 2 — Conciliacao Inteligente de Extrato & Regras Aprendidas (`v2.45–v2.47`)
- `2:1` `[✓]` Auto-classificacao de repasses (iFood, 99Food, Rede, Tuna, Pluxee) e transferencias entre contas proprias (`feat(extrato)` `12fab0f`).
- `2:2` `[✓]` Casamento automatico de Pix presenciais do Caixa pelo extrato Pluggy com selo `Venda Pix · Caixa` (`bc884ee`, `6e06fb2`).
- `2:3` `[✓]` Regras aprendidas por favorecido/fornecedor (`fin_extrato_regras`) + rateio Empresa × Pessoal (`c3a1f5c`).
- `2:4` `[ ]` **Falta operacional:** Zerar a fila de lancamentos `Pendentes` de Out/Nov/Dez na tela **Extratos** para consolidar regras aprendidas e DRE.

### Capitulo 3 — DRE Gerencial Oficial de Pizzaria Delivery (`v1.0–v1.1`, `62cc68c`, `v2.47.2`)
- `3:1` `[✓]` DRE de 10 degraus + 19 categorias agrupadas, analise vertical (`% s/ Bruta` e `% s/ Liquida`), 5 alertas de benchmark e `Geracao Liquida de Caixa` (`62cc68c`).
- `3:2` `[✓]` Categorias de **Compras de Estoque / Fornecedores** fora da secao 4 da DRE (entram no Caixa sem duplicar CMV teorico — `v2.47.2`).
- `3:3` `[✓]` **Concluído (`07/12`):** 1ª auditoria mensal ponta a ponta da DRE de **Novembro/2026** concluída (`Receita Bruta R$ 119.045,94`, `Líquida R$ 75.299,87`, `Lucro Líquido R$ 19.746,81` / `16,6%`), com cruzamento `CMV Teórico R$ 34.171,11` × `Compras Reais R$ 30.921,96` (`-9,5%`), mapeamento das despesas/provisões `1/12` ainda zeradas (`DAS`, `GLP`, `Aluguel`, `6.2 Provisões 1/12`, `fin_despesas_recorrentes = 0`) e impacto residual de `R$ 753,88` dos `15` débitos pendentes em [Relatorio - Auditoria DRE Ponta a Ponta 2026-11.md](../../../../05%20-%20Trabalho/Fechamento%20Financeiro%20e%20DRE/C%20-%20Pronto/Relatorio%20-%20Auditoria%20DRE%20Ponta%20a%20Ponta%202026-11.md).

---

## LIVRO VIII — ECLESIASTES / SABEDORIA: Fruta Baixa & Engenheiro de Cardapio (`ECM Etapas 1–6`, `v2.44.0–v2.44.10`, `v2.49.0–v2.53.5`)

### Capitulo 1 — Metodo & Modulo Unificado 3 Canais (`ECM Etapas 1–5`, `v2.44.0–v2.44.10`, `v2.49.0–v2.52.3`)
- `1:1` `[✓]` Base Delivery (NotebookLM + guias CW/iFood/99Food) e metodo **Kasavana & Smith + 4 Pilares dos Mestres** (`ECM Etapas 1–4`).
- `1:2` `[✓]` Modulo `C2` unificado no ar: Fruta Baixa 3 canais (`CW` API + `iFood` + `99Food`), Campanha Inteligente c/ CMV real e Top 5 promocoes (`v2.44.4–v2.44.10`, `v2.49.0–v2.52.3`).
- `1:3` `[✓]` Matriz Kasavana & Smith por Produto e **por Sabores** (rateio proporcional `n_f`, CMV medio e forma combo/meio-a-meio/inteira — `v2.50.0`).
- `1:4` `[✓]` Radar Top 10 Concorrentes de Maceio limpo (iFood + 99Food via USB) e botao *Analisar c/ Agente* sem exigir API key paga (`v2.49.4`, `v2.52.0`).

### Capitulo 2 — Historico de Mudancas, Snapshots & Medicao 7/15/30d (`Etapa 4.2–4.3`, `v2.52.0`, `v2.53.5`)
- `2:1` `[✓]` Campo de observacao por acao (`✓ Fiz` / `Salvar obs.`), snapshots automaticos do cardapio e envio a IA publicados em producao (`v2.53.5`, Marco Inicial `02/12` com 27 produtos).
- `2:2` `[✓]` Reavaliacao automatica de **7 dias** (`Marco 02/12 → 09/12`) agendada no T3 para **`09/12/2026 as 10:00`** (`Etapa 4.3`).
- `2:3` `[ ]` **Falta (em curso):** Revisar o relatorio automatico de **7 dias em `09/12`**, seguido das janelas de **15 dias (`17/12`)** e **30 dias (`01/01`)**, mantendo a rotina semanal de subir planilhas iFood/99Food e marcar `✓ Fiz`.

---

## LIVRO IX — APOCALIPSE (VISAO & ESCALA): Mentoria, Retencao & Governanca Continua (`Fase 3 · G07`, `Etapas 5 e 7`)

### Capitulo 1 — Acervo da Mentoria & Inteligencia Proativa (`G07`)
- `1:1` `[✓]` `8` skills operacionais da Monavi ativas em `.claude/skills/` (`28` skills totais no workspace cobrindo iFood, cardapio, caixa e conciliacao).
- `1:2` `[✓]` **Concluído (`07/12`):** Acervo completo disponível da Mentoria Dellamarque / FoodGrowth importado para `02 - Recursos/mentoria-dellamarque/` (`27` aulas, FotoRAD/CopyRAD, `11` pacotes + skills instaladas em `.claude/skills/`, `MAPA-GERAL-MENTORIA.md`, `RELATORIO-TRIAGEM-SKILLS.md`) e `7/7` fontes indexadas no NotebookLM (`9971f657-601c-458a-856e-6c7ad45e414f`, interface web oficial).
- `1:3` `[✓]` **Concluído (`07/12`):** Motor determinístico `02 - Recursos/scripts/alerta_proativo_monavi.py` + skill `alerta-proativo-monavi` validados em 1º ciclo real sobre a VPS (`05 - Trabalho/Inteligencia Proativa Monavi/C - Pronto/Relatorio - Alerta Proativo 2026-12-07.md`), rotina semanal no T3 (`scheduled-task:7e59010c-9455-40e5-a6d4-c5bef44f874b`, segundas `10:00`) atualizada e régua `7/15/30d` (`09/12`, `17/12`, `01/01`) completa.

### Capitulo 2 — Governanca Continua & Insumos (`Etapa 7`)
- `2:1` `[✓]` **Concluído (`07/12`):** Criada skill `atualizar-insumos-monavi` e integrado o Bloco 2 do motor `alerta_proativo_monavi.py` cruzando idade de cotações (`insumo_precos`), pagamentos a fornecedores (`fin_extrato_movimentos`) e fichas com pressão de CMV (cozinha separada de bebidas).
- `2:2` `[✓]` **Concluído (`07/12`):** Projeto `BMGC` (Livros I a IX) atualizado com as entregas da Etapa 7 (`G07`) como árvore oficial única de tarefas entre sessões.
