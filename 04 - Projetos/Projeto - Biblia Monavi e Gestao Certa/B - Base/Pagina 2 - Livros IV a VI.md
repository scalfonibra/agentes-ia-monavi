---
tags: projeto, bmgc, pagina-2, livros-4-6
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-07
connects_to:
  - {doc: 'README', why: 'Pertence a base do projeto BMGC'}
  - {doc: 'Indice - Arvore Biblica Monavi', why: 'Indice mestre das paginas'}
  - {doc: 'Pagina 1 - Livros I a III', why: 'Pagina anterior da arvore'}
  - {doc: 'Pagina 3 - Livros VII a IX', why: 'Proxima pagina da arvore'}
---

SE consultando ou atualizando entregas e pendencias de Entregas, Equipe/Folha/Fiados ou Caixa/Conciliador:
  ler ou marcar o versiculo correspondente abaixo (`[✓]` ou `[ ]`) e refletir o status no `Indice - Arvore Biblica Monavi.md`
SENAO:
  nenhuma acao necessaria

> Escopo: Pagina 2 da Arvore Biblica (Livros IV, V e VI — Logistica de Entregas, Equipe/Folha e Caixa/Portais) | nao inclui Infra/Cardapio nem Pluggy/DRE/Fruta Baixa (ver Paginas 1 e 3)

# Pagina 2 — Livros IV a VI (Entregas, Equipe/Folha & Caixa/Portais)

- Navegacao: [Indice](Indice%20-%20Arvore%20Biblica%20Monavi.md) · [Pagina 1](Pagina%201%20-%20Livros%20I%20a%20III.md) · **Pagina 2** · [Pagina 3](Pagina%203%20-%20Livros%20VII%20a%20IX.md)
- Totais desta pagina: **3 Livros · 7 Capitulos · 27 Versiculos (`22 [✓]` · `5 [ ]`)**

---

## LIVRO IV — NUMEROS: KDS, Despacho, Rotas & App do Entregador (`v0.4–v0.9`, `v1.4–v2.1`, `v2.22–v2.34`, `v2.42`, `v2.48–v2.53.9`)

### Capitulo 1 — KDS Cozinha/Forno, Mapa & Despacho (`v0.4–v0.7`, `v2.22`, `v2.25–v2.31`, `v2.37`, `v2.44.0–v2.44.2`, `v2.53.8–v2.53.9`)
- `1:1` `[✓]` KDS Cozinha (`/kds-rotas`, onde o acesso foi unificado na `v2.37`) e Despacho (`/kds-despacho`) em 3 etapas com login proprio, etapa forno e fila por antiguidade (`v0.7`, `v2.25–v2.28`, `v2.37`).
- `1:2` `[✓]` Mapa OSRM 5 cores, agrupamento direcional `30°`/`500m`, despacho automatico, juncao na loja e raios `20m`/`250m` (`v0.5–v0.6`, `v2.22`, `v2.28–v2.31`, `v2.37`, `v2.44.0`).
- `1:3` `[✓]` Regra do dinheiro (`entrega_sem_finalizar` ate conferencia no caixa) e botao **Recriar entrega** para reenvio com taxa ao 2o entregador (`v2.44.2`).
- `1:4` `[✓]` Aba **Conferencia** dentro de Entregas (acessivel ao perfil `balcao`/Aleksandra, sincronizada com o Fechamento de Caixa, c/ botao **Dividir Pagamento** em 2–4 formas) + **trava vermelha no despacho** quando entregador tem dinheiro pendente (`v2.53.8–v2.53.9`).
- `1:5` `[✓]` **Alertas bidirecionais Loja ⇄ Entregador:** aba **Alertas** em Entregas (5 modelos padrao de 1 clique, envio individual ou para todos em rota, popup com som/vibracao e `Ciente` no `/entregador`) + botao `🚨 Alerta` no `/entregador` (5 atalhos + texto livre, pulando em vermelho com som no painel da loja e no KDS Despacho/Cozinha ate clicar em `Visualizei`) + remocao da Area de Teste (`v2.53.9–v2.53.13`).
- `1:6` `[ ]` **Falta:** Observar na operacao se reentrega parcial exige algum ajuste fino de motivo/relatorio no fechamento.

### Capitulo 2 — App do Entregador (`/entregador`) & Seguranca na Rua (`v0.8`, `v2.0–v2.1`, `v2.23`, `v2.29`, `v2.44.1`, `v2.53.3–v2.53.4`)
- `2:1` `[✓]` PWA + APK `/entregador`, login fechado Google/PIN, GPS `10s` com fila offline e WhatsApp de chegada (`v0.8`, `v2.0–v2.1`, `v2.22–v2.23`, `v2.29`).
- `2:2` `[✓]` Confirmacao de codigo 99Food/iFood na Etapa 1 (localizador limpo) + modal com nome esperado do cliente e copia segura (`v2.1`, `v2.44.1`, `v2.53.3`).
- `2:3` `[✓]` Remocao automatica de pedido cancelado da rota ativa + alerta sonoro/modal imediato no celular do entregador (`v2.53.4`).
- `2:4` `[ ]` **Falta (opcional):** Recompilar APK Android apenas se mudar permissao nativa de GPS em segundo plano (telas web atualizam sozinhas via `no-store`).

### Capitulo 3 — Isolamento `E##`, Abas de Ganhos & Ranking Ao Vivo 20 min (`v1.8`, `v2.42`, `v2.48.0–v2.49.1`, `v2.52.4`)
- `3:1` `[✓]` Codigo unico `E##`, fim de fusoes indevidas de entregadores e reparo historico Tales × Igor (`v2.42–v2.42.1`).
- `3:2` `[✓]` Abas *Entregues*, *Ranking ao vivo* (50% GPS, relogio de 20 min ate 02h) e *Relatorio de Ganhos* no app (`v1.8`, `v2.48.0–v2.49.1`).
- `3:3` `[✓]` Filtro ignorando pedidos proprios ainda em aberto/em rota no calculo ao vivo do ranking (`v2.52.4`) + ranking por pontos puros sem alertas/bloqueios de parada grave (`v2.53.14–v2.53.15`).

---

## LIVRO V — DEUTERONOMIO: Equipe, Colaboradores, Folha & Fiados (`v2.20–v2.21`, `v2.36–v2.37`, `v2.52.5`, `v2.53.0`)

### Capitulo 1 — Equipe, Escala, Lanche vs Fiado & Folha Semanal (`v2.20–v2.21`, `v2.36–v2.37`, `v2.52.5`)
- `1:1` `[✓]` Modulo Equipe & Colaboradores separado de Entregas, com escala, Pix, vales e opcao de adiar descontos (`v2.20–v2.21`, `v2.37`).
- `1:2` `[✓]` Separacao Lanche gratuito da equipe (`Pizzaria Monavi`, so CMV) vs Pizza comprada no fiado pelo colaborador (venda + desconto em folha).
- `1:3` `[✓]` Preservacao de ajustes manuais da folha fechada no Inicio e modal de pagamento parcial com desconto (`v2.52.5`).

### Capitulo 2 — Cruzamento Extrato Pluggy ⇄ Folha & Baixa de Fiados (`v2.53.0`)
- `2:1` `[✓]` **Fase 1 — Entregadores (`v2.53.0`):** CPF bancario (`6` entregadores), etiquetas `Diarista`/`Semanal`/`Quinzenal`, DRE `6.4`, coluna `Extrato` (`✓`/`!`/`✗`), filtro por entregador no modo *Por dia* e alerta de Pix sem folha.
- `2:2` `[✓]` Baixa automatica idempotente na aba **Fiados** do Gestao Certa ao pagar folha de entregador com desconto (e estorno se reverter).
- `2:3` `[✓]` **Fase 2 — Colaboradores/Cozinha/Atendimento (`f6a2d31`, `2026-12-07`):** replicado vinculo `cpf_pagamento` + `titular_banco` + `frequencia_pagamento`, motor `equipe_extrato_service.py` (`✓ Extrato` na Folha, DRE `6.1` sem duplicidade) e baixa automatica/reversao de `fiados_baixas` para **Colaboradores**.
- `2:4` `[ ]` **Falta operacional externa:** Baixar no portal CardapioWeb os fiados marcados `status_cw='pendente'` pelo Gestao Certa (API CW e somente leitura para fiado).

---

## LIVRO VI — REIS: Fechamento de Caixa, Maquininhas & Extensao Conciliador (`G05`, `G08`, `v2.14–v2.19`, `v2.38–v2.44.20`)

### Capitulo 1 — Auditoria de Canais & Caixa Lado a Lado (`G05`, `v2.19`, `v2.24`, `v2.44.11–v2.44.20`)
- `1:1` `[✓]` Auditoria `G05` (`390` pedidos fechados): `0` erros de calculo em CW, CMV, iFood, 99Food, Foody e Rede.
- `1:2` `[✓]` Auto-conferencia Pix online/QR, descarte de tentativas canceladas e Caixa lado a lado: **CardapioWeb × Apps (iFood/99Food)** (`v2.19`, `v2.24`, `v2.44.16`).
- `1:3` `[✓]` `So pendentes` ativo por padrao + tags `#XXXX ↗` clicaveis abrindo pedido no iFood e historico na 99Food (`v2.44.17–v2.44.20`); Conferencia de Caixa limpa com seletor de mes e todas as datas do mes em ordem crescente, sem botao Fechar caixa (`v2.53.19`).

### Capitulo 2 — Conciliador Automatico de Portais & Maquininhas (`G08`, `v2.38–v2.43.0`, Extensao `v2.3.5`)
- `2:1` `[✓]` Conciliacao fina de **Rede**, **Tuna Pagamentos** (split liquido + taxa composta), **Pluxee** (MPAL/Sodexo c/ iFood e 99Food) e **Fatura 99Food** (`v2.38–v2.42.4`).
- `2:2` `[✓]` Botao **Consolidar** limpo no topo do Inicio (`v2.53.16–v2.53.18`) + abandono da extensao Chrome pelo consolidador sob demanda `consolidar_planilhas.py` / `Consolidar_Agora.bat` via API `importar-universal` e botao **Consolidar pasta do PC** via protocolo `monaviconsolidar://` com status ao vivo no modal para Muse/Brave (`v2.53.20–v2.53.21`).
- `2:3` `[ ]` **Falta operacional:** Quitar conferencias de caixas retroativos pendentes (Outubro/Novembro) usando Caixa lado a lado + Extensao.
- `2:4` `[ ]` **Falta (opcional / legado `8.6`):** Mapear cliques Rede/iFood/Tuna no Coletor Desktop (`gestaocerta://`) so se quiser aposentar a extensao Chrome.
