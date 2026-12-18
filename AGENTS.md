# Instruções do projeto

O contrato operacional completo está em `CLAUDE.md` (raiz deste projeto). Leia-o antes de qualquer tarefa e siga-o.

- **Regra obrigatória para todos os agentes (2026-12-14):** SEMPRE delegar para subagentes toda pesquisa/auditoria extensa, implementação, edições em lote, scripts/testes pesados e conferência independente ("quem faz não confere"), mantendo a thread principal enxuta como orquestradora (teto de 2 subagentes Google/Antigravity simultâneos; múltiplos Codex simultâneos permitidos via `delegate_task`; subagente nunca cria subagente; exceção apenas para respostas diretas/triviais ou ferramentas exclusivas da thread principal como `preview_*` e `device_*`).
- Regras: `.claude/rules/*.md`
- Skills (processos): `.claude/skills/<nome>/SKILL.md` - quando o usuário pedir algo como 'iniciar sessão', 'fechar sessão', 'abrir trabalho', leia o SKILL.md correspondente e execute.
- Estilo de resposta: `.claude/output-styles/operador-sistema.md` (ler na abertura da sessão).
- Memória: `.claude/memory/MEMORY.md` (ler na abertura da sessão).
- Agentes especializados: `.claude/agents/fruta-baixa.md` (ler quando a tarefa envolver cardápio/fruta baixa; os demais papéis `agente-haiku`, `agente-sonnet` e `agente-opus` seguem `.claude/rules/ambiente-t3.md`).
- Estado: `01 - Sistema/Estado.json`.

- Ambiente T3 Code (Gemini, Grok, GPT, Antigravity): `.claude/rules/ambiente-t3.md` traduz agentes, ferramentas e skills do plugin para o T3.
