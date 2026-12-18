SE operando dentro do T3 Code (via Antigravity ou outro provedor: Gemini, Grok, GPT):
  tratar esta rule como a tradução das peças do plugin DellOS, que nasceram para o Claude Code
SENAO:
  nenhuma acao necessaria

> Escopo: equivalencias entre o vocabulario do plugin (Claude Code) e as ferramentas reais do T3 Code | nao redefine nenhuma skill nem rule

# Ambiente T3 Code

## Equivalencias

| No plugin (Claude Code) | No T3 Code / Antigravity |
|---|---|
| `CLAUDE.md` | Continua sendo o contrato. `AGENTS.md` e `GEMINI.md` na raiz apontam para ele e sao carregados automaticamente. |
| `.claude/skills/<nome>/SKILL.md` | Conectadas nativamente ao Antigravity/T3 Code via `.agents/skills.json` (excluindo as 3 skills obsoletas: `fechamento-diario-monavi`, `conciliacao-pedidos-monavi` e `atendimento-ifood-99`). Em provedores sem descoberta `.agents/`, ler o `SKILL.md` sob demanda quando o humano pedir. |
| `.claude/rules/*.md` | Conectadas nativamente ao Antigravity/T3 Code via `.agents/rules.json`. |
| Output style `Operador de Sistema` | Nao existe. Ler `.claude/output-styles/operador-sistema.md` no inicio da sessao e seguir o tom. |
| `.claude/settings.json` | Sem efeito aqui. Ignorar. |
| Veiculos `agente-sonnet`, `agente-haiku`, `agente-opus` | Papeis, nao arquivos executaveis. Ver tabela de delegacao abaixo. |
| Ferramenta `Agent` | `invoke_subagent` (mesmo provedor) ou `delegate_task` (outro provedor ou checkout separado). |
| `WebFetch` / `WebSearch` | `search_web` e `read_file`/`run_command` para baixar paginas. |
| Hooks, plugins, `/output-style` | Nao existem. Nao prometer comportamento automatico que dependa deles. |

## Delegacao

**Regra permanente e obrigatoria (2026-12-14) para TODOS os agentes e provedores no T3 Code (Claude, Gemini, Antigravity, Codex, Grok, GPT):** SEMPRE delegar para subagentes pesquisa/auditoria extensa, implementacao de codigo, edicoes em lote, scripts/comandos pesados, bateria de testes e revisao independente ("quem faz nao confere"), mantendo a thread principal enxuta como orquestradora. Respeitar os tetos de paralelismo (ate 2 subagentes Google/Antigravity simultaneos; multiplos Codex simultaneos via `delegate_task`), que **subagente nunca cria subagente**, e abrir excecao apenas para acoes triviais de 1 leitura/resposta direta ou ferramentas restritas a thread principal (`preview_*` e `device_*`).

| Papel do plugin | Quando | Como no T3 |
|---|---|---|
| `agente-sonnet` (padrao) | pesquisa, analise, escrita, verificacao | `invoke_subagent` tipo `self` ou `research`, com briefing completo |
| `agente-haiku` (trivial) | varredura e troca mecanica | `invoke_subagent` com modelo `flash` ou `flash_lite` |
| `agente-opus` (profundo) | decisao estrutural, auditoria adversarial; so se o humano pedir | `invoke_subagent` com modelo `pro` |
| Conferencia ou execucao em paralelo via Codex | varios subagentes simultaneos ou "quem fez nao confere" | `delegate_task` com Codex (apos `orchestrator_capabilities`), podendo rodar varios Codex simultaneos desde que o briefing seja claro e executavel e o operador confira o resultado |
| Paralelismo com contas Google/Antigravity | subagentes nativos Google | `invoke_subagent`, respeitando o teto de ate **2 subagentes Google/Antigravity simultaneos** |

SE o provedor ou o modelo pedido nao estiver disponivel:
  dizer ao humano e nao trocar por conta propria
SENAO:
  seguir

## Limites

- Subagente nao cria subagente.
- Segredos (API keys do Gemini, Grok, GPT, tokens, senhas) nunca vao para arquivo versionado nem para o chat: pedir por `request_secret`.
- Acao irreversivel na VPS ou no GitHub segue a rule `seguranca.md`: mostrar e esperar confirmacao.
