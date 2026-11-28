# Instruções do projeto

O contrato operacional completo está em `CLAUDE.md` (raiz deste projeto). Leia-o antes de qualquer tarefa e siga-o.

- Regras: `.claude/rules/*.md`
- Skills (processos): `.claude/skills/<nome>/SKILL.md` - quando o usuário pedir algo como 'iniciar sessão', 'fechar sessão', 'abrir trabalho', leia o SKILL.md correspondente e execute.
- Estilo de resposta: `.claude/output-styles/operador-sistema.md`.
- Memória: `.claude/memory/MEMORY.md`.
- Estado: `01 - Sistema/Estado.json`.

- Ambiente T3 Code (Gemini, Grok, GPT, Antigravity): `.claude/rules/ambiente-t3.md` traduz agentes, ferramentas e skills do plugin para o T3.
