---
tags: projeto, bmgc, pagina-2, livros-4-6
Data de Criacao: 2026-12-03
Ultima Atualizacao: 2026-12-14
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
- Totais desta pagina: **3 Livros · 7 Capitulos · 31 Versiculos (`26 [✓]` · `5 [ ]`)**

---

## LIVRO IV — NUMEROS: KDS, Despacho, Rotas & App do Entregador (`v0.4–v0.9`, `v1.4–v2.1`, `v2.22–v2.34`, `v2.42`, `v2.48–v2.53.29`, `13/12`)

### Capitulo 1 — KDS Cozinha/Forno, Mapa & Despacho (`v0.4–v0.7`, `v2.22`, `v2.25–v2.31`, `v2.37`, `v2.44.0–v2.44.2`, `v2.53.8–v2.53.13`, `13/12`)
- `1:1` `[✓]` KDS Cozinha (`/kds-rotas`, onde o acesso foi unificado na `v2.37`) e Despacho (`/kds-despacho`) em 3 etapas com login proprio, etapa forno e fila por antiguidade (`v0.7`, `v2.25–v2.28`, `v2.37`).
- `1:2` `[✓]` Mapa OSRM 5 cores, agrupamento direcional `30°`/`500m`, despacho automatico, juncao na loja e raios `20m`/`250m` (`v0.5–v0.6`, `v2.22`, `v2.28–v2.31`, `v2.37`, `v2.44.0`).
- `1:3` `[✓]` Regra do dinheiro (`entrega_sem_finalizar` ate conferencia no caixa) e botao **Recriar entrega** para reenvio com taxa ao 2o entregador (`v2.44.2`).
- `1:4` `[✓]` Aba **Conferencia** dentro de Entregas (acessivel ao perfil `balcao`/Aleksandra, sincronizada com o Fechamento de Caixa, c/ botao **Dividir Pagamento** em 2–4 formas) + **trava vermelha no despacho** quando entregador tem dinheiro pendente (`v2.53.8–v2.53.9`).
- `1:5` `[✓]` **Alertas bidirecionais Loja ⇄ Entregador:** aba **Alertas** em Entregas (5 modelos padrao de 1 clique, envio individual ou para todos em rota, popup com som/vibracao e `Ciente` no `/entregador`) + botao `🚨 Alerta` no `/entregador` (5 atalhos + texto livre, pulando em vermelho com som no painel da loja e no KDS Despacho/Cozinha ate clicar em `Visualizei`) + remocao da Area de Teste (`v2.53.9–v2.53.13`).
- `1:6` `[ ]` **Falta:** Observar na operacao se reentrega parcial exige algum ajuste fino de motivo/relatorio no fechamento.
- `1:7` `[✓]` **Reordenacao de Rotas & Auditoria PG Despacho (`06–13/12`, `ff9434d`, `a151be0`, `a425923`):** botoes **↑** e **↓** em Rotas Agrupadas e Viagens Abertas/Em Rota (`reordenar_rota_agrupada` / `reordenar_paradas_viagem`), hotfix `a151be0` na VPS (`HTTP 200` em `/api/v1/despacho/painel`), e correcao local de deadlock na retirada no PG + blindagem `local:*` em `gpm/release-v1-unificado` (`a425923`).

### Capitulo 2 — App do Entregador (`/entregador`) & Seguranca na Rua (`v0.8`, `v2.0–v2.1`, `v2.23`, `v2.29`, `v2.44.1`, `v2.53.3–v2.53.4`, `13/12`)
- `2:1` `[✓]` PWA + APK `/entregador`, login fechado Google/PIN, GPS `10s` com fila offline e WhatsApp de chegada (`v0.8`, `v2.0–v2.1`, `v2.22–v2.23`, `v2.29`).
- `2:2` `[✓]` Confirmacao de codigo 99Food/iFood na Etapa 1 (localizador limpo) + modal com nome esperado do cliente e copia segura (`v2.1`, `v2.44.1`, `v2.53.3`).
- `2:3` `[✓]` Remocao automatica de pedido cancelado da rota ativa + alerta sonoro/modal imediato no celular do entregador (`v2.53.4`).
- `2:4` `[ ]` **Falta (opcional):** Recompilar APK Android apenas se mudar permissao nativa de GPS em segundo plano (`APK v1.0.3` mantido inalterado; telas web atualizam sozinhas via `no-store`).
- `2:5` `[✓]` **Card Modelo A, Ordenacao de Rota, Trava de Pino & Privacidade Familiar (`09–13/12`, `2ed30a5`, `d85692b`, `3166b9c`, `a151be0`):** card compacto **Modelo A (Tudo em 1 Tela)**, somador de bebidas iguais no topo (`Map`), ordenacao de paradas pendentes (`ordenarParadasPendentes`), lembrete de 1 toque pos-portal (`1d9a3ec`), trava contra correcao de pino a `< 80 m` da pizzaria + autoaprendizado GPS + reversao ao original CW (`3166b9c`) e **privacidade de telefones da familia** no app (`_paradas_entregador_con`, `a151be0`).

### Capitulo 3 — Isolamento `E##`, Abas de Ganhos & Ranking Ao Vivo 20 min (`v1.8`, `v2.42`, `v2.48.0–v2.49.1`, `v2.52.4`, `v2.53.23–v2.53.29`)
- `3:1` `[✓]` Codigo unico `E##`, fim de fusoes indevidas de entregadores e reparo historico Tales × Igor (`v2.42–v2.42.1`).
- `3:2` `[✓]` Abas *Entregues*, *Ranking ao vivo* (50% GPS, relogio de 20 min ate 02h) e *Relatorio de Ganhos* no app (`v1.8`, `v2.48.0–v2.49.1`).
- `3:3` `[✓]` Filtro ignorando pedidos proprios ainda em aberto/em rota no calculo ao vivo do ranking (`v2.52.4`) + ranking por pontos puros sem alertas/bloqueios de parada grave (`v2.53.14–v2.53.15`).
- `3:4` `[✓]` **Ranking Relativo da Noite, Rota Livre & Blindagem de Sessao (`v2.53.23–v2.53.29`, `04–05/12`):** abas **Ontem/Hoje/Semana**, calculo comparativo relativo da noite (`_aplicar_comparativo_noite`), botao discreto **Nao consegui entregar**, sessao deslizante de `168h` (7d) e regra de baixa externa GPS (`< 1 min` sem desconto).

---

## LIVRO V — DEUTERONOMIO: Equipe, Colaboradores, Folha & Fiados (`v2.20–v2.21`, `v2.36–v2.37`, `v2.52.5`, `v2.53.0`)

### Capitulo 1 — Equipe, Escala, Lanche vs Fiado & Folha Semanal (`v2.20–v2.21`, `v2.36–v2.37`, `v2.52.5`, `8b2d290`)
- `1:1` `[✓]` Modulo Equipe & Colaboradores separado de Entregas, com escala, Pix, vales e opcao de adiar descontos (`v2.20–v2.21`, `v2.37`).
- `1:2` `[✓]` Separacao Lanche gratuito da equipe (`Pizzaria Monavi`, so CMV) vs Pizza comprada no fiado pelo colaborador (venda + desconto em folha).
- `1:3` `[✓]` Preservacao de ajustes manuais da folha fechada no Inicio, modal de pagamento parcial com desconto (`v2.52.5`) e **Custo do Dia** somando cozinha + diarias/taxas/gratificacoes com saldo devedor claro na Folha (`8b2d290`, `09/12`).

### Capitulo 2 — Cruzamento Extrato Pluggy ⇄ Folha & Baixa de Fiados (`v2.53.0`, `f6a2d31`, `08/12`)
- `2:1` `[✓]` **Fase 1 — Entregadores (`v2.53.0`):** CPF bancario (`6` entregadores), etiquetas `Diarista`/`Semanal`/`Quinzenal`, DRE `6.4`, coluna `Extrato` (`✓`/`!`/`✗`), filtro por entregador no modo *Por dia* e alerta de Pix sem folha.
- `2:2` `[✓]` Baixa automatica idempotente na aba **Fiados** do Gestao Certa ao pagar folha de entregador com desconto (e estorno se reverter).
- `2:3` `[✓]` **Fase 2 — Colaboradores/Cozinha/Atendimento (`f6a2d31`, `2026-12-07`):** replicado vinculo `cpf_pagamento` + `titular_banco` + `frequencia_pagamento`, motor `equipe_extrato_service.py` (`✓ Extrato` na Folha, DRE `6.1` sem duplicidade) e baixa automatica/reversao de `fiados_baixas` para **Colaboradores**.
- `2:4` `[ ]` **Falta operacional externa:** Baixar no portal CardapioWeb os fiados marcados `status_cw='pendente'` pelo Gestao Certa (em `08/12` foi feita leitura do portal CW `/fiado/controle` e ajuste no GC de `R$ 9.537,61 → R$ 1.651,00` em `16` clientes via `conferir_saldo_cw`, mas API CW segue somente leitura para fiado e novas baixas de folha/caixa continuam exigindo quitacao manual no portal CW).

---

## LIVRO VI — REIS: Fechamento de Caixa, Maquininhas & Conciliador (`G05`, `G08`, `v2.14–v2.19`, `v2.38–v2.44.20`, `08–13/12`)

### Capitulo 1 — Auditoria de Canais & Caixa Lado a Lado (`G05`, `v2.19`, `v2.24`, `v2.44.11–v2.44.20`, `08–13/12`)
- `1:1` `[✓]` Auditoria `G05` (`390` pedidos fechados): `0` erros de calculo em CW, CMV, iFood, 99Food, Foody e Rede.
- `1:2` `[✓]` Auto-conferencia Pix online/QR, descarte de tentativas canceladas e Caixa lado a lado: **CardapioWeb × Apps (iFood/99Food)** (`v2.19`, `v2.24`, `v2.44.16`).
- `1:3` `[✓]` `So pendentes` ativo por padrao + tags `#XXXX ↗` clicaveis abrindo pedido no iFood e historico na 99Food (`v2.44.17–v2.44.20`); Conferencia de Caixa limpa com seletor de mes e todas as datas do mes em ordem crescente, sem botao Fechar caixa (`v2.53.19`).
- `1:4` `[✓]` **Esteira Unificada de Fechamento & Coleta Mobile (`07–13/12`, `auditor v2.0` + `coletar_mobile_t3.py`):** rotina permanente `conferir-caixa-diario` + `extratos-vendas-mobile` (janela `D-2 + D-1`, `auditar_vinculos_caixa.py v2.0` c/ auto-conferencia `fiado` `debt_book`, filtro estrito Rede e `Lista de vendas` Ton `[ton_1a1_direto]`), plugin **Muse `v1.2`** (`02 - Recursos/pacotes-muse/`) e coleta mobile c/ prova `R$ 0,00` (**iFood Pago `#14`**, **Ton Lourdes `#6`** e **Ton Galego `#5`** Dual App). Caixa fechado ate `10/12` e conciliado em `11–12/12` (restam excecoes pontuais `#11` `09/12` R$ 63 Pedro Bueno, `#91` 99Food `12/12` e Pluxee `#22/#53`).

### Capitulo 2 — Conciliador Automatico de Portais & Maquininhas (`G08`, `v2.38–v2.43.0`, `v2.53.20–v2.53.26`)
- `2:1` `[✓]` Conciliacao fina de **Rede**, **Tuna Pagamentos** (split liquido + taxa composta), **Pluxee** (MPAL/Sodexo c/ iFood e 99Food) e **Fatura 99Food** (`v2.38–v2.42.4`).
- `2:2` `[✓]` Botao **Consolidar** limpo no topo do Inicio (`v2.53.16–v2.53.18`) + abandono da extensao Chrome pelo consolidador sob demanda `consolidar_planilhas.py` / `Consolidar_Agora.bat` via API `importar-universal` (c/ `.zip` e aviso `OK`) e botao **Consolidar pasta do PC** via protocolo `monaviconsolidar://` (`v2.53.20–v2.53.26`).
- `2:3` `[ ]` **Falta operacional:** Quitar conferencias de caixas retroativos pendentes (Outubro/Novembro) usando Caixa lado a lado + `auditar_vinculos_caixa.py v2.0` *(em `10/12` foram auto-conferidos `37` fiados `debt_book` desde `01/10` + `11` Pix `1:1` + `2` espelhos Rede, mas Out/Nov ainda nao foram zerados)*.
- `2:4` `[ ]` **Falta (opcional / legado `8.6`):** Mapear cliques Rede/iFood/Tuna no Coletor Desktop (`gestaocerta://`) so se quiser reativar coleta local fora do fluxo T3/Muse + `monaviconsolidar://`.
