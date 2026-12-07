---
tags: projeto, bmgc, pagina-1, livros-1-3
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-07
connects_to:
  - {doc: 'README', why: 'Pertence a base do projeto BMGC'}
  - {doc: 'Indice - Arvore Biblica Monavi', why: 'Indice mestre das paginas'}
  - {doc: 'Pagina 2 - Livros IV a VI', why: 'Proxima pagina da arvore'}
---

SE consultando ou atualizando entregas e pendencias de Infraestrutura, Nucleo ERP, Pedidos, Cardapio ou Clientes:
  ler ou marcar o versiculo correspondente abaixo (`[✓]` ou `[ ]`) e refletir o status no `Indice - Arvore Biblica Monavi.md`
SENAO:
  nenhuma acao necessaria

> Escopo: Pagina 1 da Arvore Biblica (Livros I, II e III — Fundacao, Nucleo ERP e Cardapio/Clientes) | nao inclui Entregas, Folha, Financeiro ou Fruta Baixa (ver Paginas 2 e 3)

# Pagina 1 — Livros I a III (Fundacao, Nucleo ERP & Cardapio/Clientes)

- Navegacao: [Indice](Indice%20-%20Arvore%20Biblica%20Monavi.md) · **Pagina 1** · [Pagina 2](Pagina%202%20-%20Livros%20IV%20a%20VI.md) · [Pagina 3](Pagina%203%20-%20Livros%20VII%20a%20IX.md)
- Totais desta pagina: **3 Livros · 8 Capitulos · 30 Versiculos (`28 [✓]` · `2 [ ]`)**

---

## LIVRO I — GENESIS: Soberania Local, VPS & Seguranca (`Fase 1 · G01–G04`)

### Capitulo 1 — Ambiente Soberano & Contas (`G02`)
- `1:1` `[✓]` T3 Code local no PC + acesso remoto pelo celular Android operando.
- `1:2` `[✓]` 2 contas Google dedicadas (`grupoalagoas`, `pizzariamonavi`) em uso sequencial; e-mail pessoal isolado.
- `1:3` `[✓]` Separacao ativa: sem misturar GPT/curso Dellamarque e sem assinaturas caras (Grok descartado por exigir creditos pagos).

### Capitulo 2 — Blindagem da VPS, Backups & Deploy Seguro (`G03`, `G04`, `v2.2`, `v2.36`)
- `2:1` `[✓]` VPS `189.24.7.6` exclusiva do ERP (`systemd` + Caddy HTTPS `app.gestaocerta.io` + fail-closed — `v2.2`).
- `2:2` `[✓]` Hardening SSH (so chave, sem senha) e bancos blindados em `640`/`750` (`G04`).
- `2:3` `[✓]` Backup diario `06:15` (`monavi_novo.db`, `master.db`, `empresas/*.db`) c/ `integrity_check` e restauracao testada (`G04`, `v2.36`).
- `2:4` `[✓]` GitHub privado (`monavi-app-web` + `agentes-ia-monavi`) e `deploy_gestaocerta_vps.ps1` com trava `18h–01h` (`G03`).
- `2:5` `[✓]` Tarefa `Monavi - Sincronizar Backups VPS` agendada no Windows diariamente as `06:30` (com `StartWhenAvailable`) puxando backups off-site da VPS.

### Capitulo 3 — Fim do OpenBot & Governanca DellOS v4 (`G01`)
- `3:1` `[✓]` `12/12` pastas do OpenBot triadas, backup em `06 - Arquivados/` e `openbot.service` desligado na VPS (`0` processos).
- `3:2` `[✓]` Contrato `CLAUDE.md`, `01 - Sistema/`, `03 - Crescimento/` e `regras-monavi.md` ativos.
- `3:3` `[✓]` Retratos de `03 - Crescimento/` (`2 - Situacao Atual`, `3 - Gaps`, `5 - Sequencia`) atualizados para `v2.53.5` e ligados ao `BMGC`.

---

## LIVRO II — EXODO: Importacao Inicial, Acesso, Multiempresa & Tela Inicio (`v0.1–v2.7`, `v2.12`, `v2.35–v2.37`)

### Capitulo 1 — Importacao do Gestao Certa, Seguranca & Multiempresa (`v0.1–v0.3`, `v1.3`, `v2.3–v2.7`, `v2.15`)
- `1:1` `[✓]` Importacao base (`v0.1–v0.3`): Ficha Tecnica, planilha/API CardapioWeb, Foody, Caixa e DRE inicial.
- `1:2` `[✓]` Login individual, perfis por funcao, planos por modulo e bloqueio de autocadastro publico (`v1.3`, `v2.3–v2.5`, `v2.15`).
- `1:3` `[✓]` Isolamento fisico multiempresa (`master.db` + `empresa_2..5.db`) e Painel Master (`v2.6–v2.7`).
- `1:4` `[✓]` Blindagem multiempresa completa aplicada em `caixa_service.py`, `fruta_baixa_service.py` e `canal_financeiro_service.py` (`v2.53.7`, auditada e publicada em `03/12`).

### Capitulo 2 — Tela Inicio Gerencial 80/20 & Limpeza Visual (`G06`, `v1.5–v1.9`, `v2.12`, `v2.37`, `v2.42`)
- `2:1` `[✓]` Topo escuro de KPIs, ocultar valores por padrao e layout mobile (`v1.7`, `v1.9`, `v2.12`).
- `2:2` `[✓]` Inicio 80/20 + Raio-X + Kasavana 3 niveis + alertas `sem_pedido` vs clientes (`v2.37`, `v2.42`, `v2.44.13`).
- `2:3` `[✓]` Corte oficial do `dia_operacional` as `06:00` (`18:00–05:59`) aplicado em todo o ERP.
- `2:4` `[✓]` Dashboard Executivo com tooltips flutuantes explicativos, evolucao diaria/anual, dias da semana, avaliacao de clientes, cancelados e decomposicao 100% fechada em **Financeiro -> Resumo & Canais**, preservando a Escada DRE intacta (`v2.53.7`, `03/12`).

---

## LIVRO III — LEVITICO: Pedidos Ao Vivo, Cardapio, CMV & Clientes (`v2.8–v2.18`, `v2.53.1–v2.53.3`)

### Capitulo 1 — Pedidos Ao Vivo & Integracao de Canais (`v2.9.1`, `v2.10`, `v2.23`, `v2.33`)
- `1:1` `[✓]` Sync ao vivo CardapioWeb (`30s`/`2min`) + Webhook em tempo real (`X-Webhook-Token` — `v2.9.1`, `v2.10`).
- `1:2` `[✓]` Envio ao CW, troca de pagamento, filtro de cancelados e tela de Pedidos enxuta (`v2.23`, `v2.33`, `v2.35`).
- `1:3` `[✓]` Direcao definida (`02/12`): CW via API direta; iFood e 99Food via extensao/planilha (API direta e Delivery OS descartados).

### Capitulo 2 — Catalogo, Ficha Tecnica, CMV & Alinhamento 1:1 dos 3 Portais (`v2.8–v2.9`, `v2.53.1–v2.53.2`, `Etapa 4.1`)
- `2:1` `[✓]` Modulo Cardapio completo (categorias, produtos, combos, complementos, opcoes) ligado a Ficha Tecnica e CMV (`v2.8–v2.9`).
- `2:2` `[✓]` Espelhamento de itens/opcoes removidos do CW, `0` itens ativos sem Codigo PDV e `1.491/1.491` pedidos Nov+Dez com CMV completo (`v2.53.1–v2.53.2`).
- `2:3` `[✓]` Alinhamento 1:1 nos 3 portais (`03/12`): `Kuat 2l` (`1615364`) no iFood, `Calabresa c/ Cheddar` (`1693454`), novos sabores Pizza P no iFood (`3629932`/`3629933`) e categoria `Bom & Barato` (Pizza P + 23 sabores c/ PDV) na 99Food.
- `2:4` `[ ]` **Falta no portal 99Food:** Subir foto do item `Pizza Pequena (4 Fatias) - Sabor Unico` e decidir se ativa o grupo opcional *Turbine sua Pizza!* no combo `2778251`.
- `2:5` `[ ]` **Falta no portal iFood (quando voltar estoque):** Cadastrar sabores doces `3629930` (*Dois Amores*) e `3629931` (*Ninho c/ Avela*).

### Capitulo 3 — Area de Clientes, Multi-Enderecos & Limpeza Proxy (`v2.13`, `v2.17–v2.18`, `v2.21`, `v2.53.3`)
- `3:1` `[✓]` Area de Clientes, multiplos enderecos, multiplos telefones nomeados e avaliacao 1–5 estrelas (`v2.13`, `v2.17–v2.18`, `v2.21`).
- `3:2` `[✓]` Bloqueio definitivo de telefones proxy `0800`/`0300`/ramais 99Food e separacao dos cadastros misturados (`v2.53.3`).
- `3:3` `[✓]` **Etapa 5 — Retencao Comercial (`2026-12-07`):** criadas [Ancora - Retencao Comercial Monavi](../../../05%20-%20Trabalho/Retencao%20Comercial%20Monavi/Ancora%20-%20Retencao%20Comercial%20Monavi.md), skill `retencao-comercial-monavi`, script somente-leitura `02 - Recursos/scripts/radar_retencao_monavi.py` (`?mode=ro`, zero envio automatico) e 1o relatorio real `2026-12-07` (VIPs sumidos >21d, migracao Marketplace → CW e pos-venda 1a compra 7d com textos WhatsApp para envio humano assistido).
