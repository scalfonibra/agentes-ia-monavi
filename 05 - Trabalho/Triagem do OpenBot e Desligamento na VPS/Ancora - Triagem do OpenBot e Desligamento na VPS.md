---
tags: dellos, trabalho, tor, openbot, migracao, g01
Data de Criacao: 2026-11-28
Ultima Atualizacao: 2026-11-28
connects_to:
  - {doc: '01 - Sistema/Arquitetura.md', why: 'Define a anatomia deste trabalho'}
  - {doc: '03 - Crescimento/3 - Gaps.md', why: 'Endereca o gap G01 (triagem do OpenBot e desligamento na VPS)'}
  - {doc: '03 - Crescimento/5 - Sequencia.md', why: 'Trabalho 4 da sequencia aprovada na Fase 1'}
---

SE retomando o trabalho Triagem do OpenBot e Desligamento na VPS:
  ler esta ancora, C - Pronto e B - Em Produção antes de agir
SENAO:
  nenhuma acao necessaria

> Escopo: triagem das 12 pastas de agentes e acervo OpenBot/Shared, migracao do util para o nucleo unico local e desligamento seguro do OpenBot na VPS | nao apaga backups locais nem altera o ERP Gestao Certa

# Ancora - Triagem do OpenBot e Desligamento na VPS

## Objetivo

Triar as 12 pastas de agentes e o acervo do OpenBot, consolidar o que for util no nucleo unico local, arquivar o legado e desativar com seguranca o servico OpenBot na VPS (fecha G01).

- **Para quem:** Leonardo (dono da Pizzaria Monavi) e Operador principal T3.
- **Pronto quando:** 12/12 pastas triadas com destino registrado, 0 processos OpenBot rodando na VPS e ERP Gestao Certa operando normalmente, conferido por subagente independente.

## Contexto e fontes

- **Origem:** `03 - Crescimento/5 - Sequencia.md` (Trabalho 4, fecha G01) e confirmacao do Leonardo em `2026-11-28`.
- **Medida de partida (`2026-11-28`):**
  - Na VPS (`189.24.7.6`): `openbot.service` ativo (`running`), acompanhado de `openbot-update.timer` e `openbot-update-request.path` (Electron + 2x Xvfb + `cua-driver`, consumindo ~700 MB+ de RAM). `0` crontabs de usuario `openbot`.
  - No PC (`backup-vps/openbot/Agents/`): `12` pastas de agentes triadas integralmente (`7` clones genericos de regras base + `5` com ativos especificos: `agent-5dd210e2`, `agent-ae22e5c8`, `agent-af171ddc`, `agent-d508b2b7` e o Gerente `agent-ff562381`), alem do acervo `backup-vps/openbot-shared/Monavi/`.

## O que falta

| Lacuna | Hoje | Alvo | Medida |
|---|---|---|---|
| Triagem e consolidacao das 12 pastas | `12/12` pastas inventariadas; regras, skills e scripts migrados para `.claude/rules/regras-monavi.md`, `.claude/skills/` e `02 - Recursos/` | Relatorio de triagem fechado em `B - Em Produção/` / `C - Pronto/` | `12/12` pastas com destino registrado (`migrado` ou `arquivado`) |
| Servico OpenBot ainda ativo na VPS | `openbot.service`, `openbot-update.timer` e `openbot-update-request.path` ativos na VPS | Servicos parados e desabilitados na VPS apos `sim` explicito do Leonardo (`0` processos OpenBot) | `ps aux \| grep openbot` vazio e `gestaocerta.service` `active` + `HTTP 200` |

## Caminho

1. Inventariar e registrar o destino de cada uma das 12 pastas do OpenBot.
2. Consolidar regras de negocio em `.claude/rules/regras-monavi.md`, skills uteis em `.claude/skills/` e scripts/manuais de referencia em `02 - Recursos/`.
3. Aguardar confirmacao explicita do Leonardo para executar `systemctl disable --now openbot.service openbot-update.timer openbot-update-request.path` na VPS (sem apagar os backups locais nem dados do ERP).
4. Conferir por subagente independente `0` processos OpenBot e `gestaocerta.service` `active` + `HTTP 200`.

## Tamanho combinado

- **Janela:** 1 dia.
- **Espera de fora:** confirmacao explicita do Leonardo para desligar o OpenBot na VPS.
- **Pronto quando:** 12/12 pastas triadas com destino registrado, 0 processos OpenBot rodando na VPS e ERP Gestao Certa operando normalmente.

## Entregaveis esperados

| # | Peca | Tipo | Acao | Alvo (caminho) | Pronto quando | Quem usa e quando |
|---|---|---|---|---|---|---|
| 1 | Mapa de triagem das 12 pastas e migracao local | documento/regras/skills | cria | `.claude/rules/regras-monavi.md`, `.claude/skills/`, `02 - Recursos/` e `B - Em Produção/Relatorio - Triagem OpenBot.md` | `12/12` pastas mapeadas e ativos uteis consolidados no nucleo unico | Operador T3 em todas as sessoes futuras |
| 2 | Desligamento do OpenBot na VPS + conferencia | operacao/verificacao | altera/cria | VPS `189.24.7.6` e `C - Pronto/` | `0` processos OpenBot na VPS, `gestaocerta.service` `active` e parecer APROVADO | Leonardo para fechar a Fase 1 |

## Fora desta rodada

- Apagar a pasta `/var/lib/openbot` do disco da VPS imediatamente (mantida em repouso ou arquivada sem servico rodando ate segunda ordem, garantindo rollback seguro).
- Executar fechamento financeiro ou batimento de canais (escopo da Fase 2 / `G05`).

## Responsaveis

- **Dono:** Leonardo
- **Executa:** Operador principal T3
- **Confere:** Subagente independente (execucao sequencial; nunca quem executou)
- **Devolver para:** Leonardo

## Conclusao e Fechamento

- **Status:** **fechado** em `2026-11-28`.
- **Conferente:** Subagente Independente DellOS (`ae12a4c1-850e-41c3-bde9-73eadddb1430`).
- **Veredito:** **APROVADO** (criterio "Pronto quando" 100% satisfeito).
- **Entregas em `C - Pronto/`:**
  - `Relatorio - Triagem OpenBot.md`: inventario completo das 12 pastas, ativos migrados e desligamento na VPS.
  - `Parecer - Auditoria Independente G01.md`: laudo de conferencia independente no PC e via SSH.
- **Provas:** `12/12` pastas triadas, backup salvo em `06 - Arquivados/openbot-legado-2026-11-28.tar.gz` (`17.4 MB`), `0` processos OpenBot rodando na VPS (`disabled`/`inactive`) e `gestaocerta.service` `active` com `HTTP 200` em `https://app.gestaocerta.io/`.

