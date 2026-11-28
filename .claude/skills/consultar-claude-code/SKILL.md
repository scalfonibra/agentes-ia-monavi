---
name: consultar-claude-code
description: Ative quando o humano perguntar "como funciona X no Claude Code", "consulta a documentacao", "o que a doc diz sobre", "qual o padrao do Claude Code pra isso", e ANTES de alterar, configurar ou criar qualquer peca da plataforma: CLAUDE.md e memoria, skills, subagentes, hooks, output styles, slash commands, plugins, servidores MCP, permissoes, settings, flags do CLI, Agent SDK. Roteia para a pagina certa da documentacao oficial. Nao ative para duvidas sobre o seu proprio sistema de trabalho nem para pesquisa geral fora do Claude Code.
---

# Consultar Claude Code

> Nota T3: esta skill so vale para pecas do Claude Code. No T3 Code/Antigravity, para duvidas sobre skills, rules, MCP e customizacoes, usar a skill `antigravity-guide` e `search_web`. Nao aplicar o roteador abaixo ao Antigravity.

A plataforma muda rapido. Implementar so com conhecimento previo gera peca que nao funciona ou usa recurso antigo. Esta skill diz qual pagina da documentacao oficial ler antes de construir.

```
SE vai criar ou alterar peca da plataforma (skill, agente, hook, rule, output style, memoria, settings, plugin, MCP):
  achar o topico abaixo
  ler a documentacao indicada com WebFetch antes de implementar
  SE a URL redirecionar -> seguir o redirecionamento; a pagina nova vale
  SE a pagina nao responder -> dizer ao humano e nao implementar de memoria
SENAO:
  nenhuma acao necessaria
```

Índice de roteamento granular para a documentação oficial do Claude Code.

**Regra:** Antes de alterar qualquer componente do sistema, consulte o tópico correspondente abaixo. Use a ferramenta WebFetch na URL indicada para ler a documentação completa antes de implementar.

---

## Memória e Contexto

### CLAUDE.md (Memory Files)
- **Quando consultar:** Criar/editar CLAUDE.md, configurar imports com `@`, entender hierarquia de memory files, managed memory organizacional
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/memory

### Auto Memory
- **Quando consultar:** Configurar memória automática, `CLAUDE_CODE_DISABLE_AUTO_MEMORY`, estrutura `~/.claude/projects/<project>/memory/`, MEMORY.md como index
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/memory

---

## Personalização de Comportamento

### Skills
- **Quando consultar:** Criar/editar skills em `.claude/skills/`, frontmatter YAML, descrições, allowed-tools, budget de caracteres
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/skills

### Output Styles
- **Quando consultar:** Mudar estilo de output (`/output-style`), criar estilos customizados, entender diferença entre output styles vs CLAUDE.md vs `--append-system-prompt`
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/output-styles

### Subagents (Custom Agents)
- **Quando consultar:** Criar/editar agentes em `.claude/agents/`, configurar tools por agente, `/agents` command, delegação de tarefas, frontmatter com name/description/tools
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/sub-agents

### Slash Commands (Custom)
- **Quando consultar:** Criar comandos em `.claude/commands/`, comandos globais em `~/.claude/commands/`, uso de `$ARGUMENTS`
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/tutorials

---

## Automação e Controle

### Hooks
- **Quando consultar:** Criar hooks (PreToolUse, PostToolUse, SessionStart, Stop, etc.), matchers, configuração em settings, segurança de hooks
- **Guia prático:** https://docs.anthropic.com/en/docs/claude-code/hooks-guide
- **Referência completa:** https://docs.anthropic.com/en/docs/claude-code/hooks

### GitHub Actions (CI/CD)
- **Quando consultar:** Automatizar code review, triage de issues, criar PRs automaticamente via GitHub Actions
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/github-actions

### GitLab CI/CD
- **Quando consultar:** Integrar Claude Code com pipelines GitLab
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/gitlab-ci

---

## Integrações

### MCP (Model Context Protocol)
- **Quando consultar:** Configurar MCP servers, adicionar ferramentas externas, integrar APIs via MCP
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/mcp

### Plugins
- **Quando consultar:** Instalar/criar plugins, marketplace, distribuir subagents/skills/hooks via plugins
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/plugins

---

## Agent SDK (Uso Programático)

### SDK Overview
- **Quando consultar:** Entender o que é possível programaticamente, comparar SDK vs CLI vs Claude.ai
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/sdk

### SDK TypeScript
- **Quando consultar:** Implementar agentes em TypeScript, query(), hooks programáticos, permissions, streaming, tools
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/sdk/sdk-typescript

### SDK Python
- **Quando consultar:** Implementar agentes em Python, query(), ClaudeAgentOptions, allowed_tools
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/sdk/sdk-python

### Headless Mode
- **Quando consultar:** Rodar Claude Code sem interface interativa, `-p` flag, automação em scripts
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/headless

### Subagents no SDK
- **Quando consultar:** Definir subagents programaticamente via SDK (diferente de filesystem-based)
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/sdk/subagents

### Skills no SDK
- **Quando consultar:** Usar skills via Agent SDK
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/sdk/skills

---

## Configuração e Infraestrutura

### Settings
- **Quando consultar:** Configurar `settings.json`, `settings.local.json`, entender hierarquia de settings (user > project > local)
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/settings

### Permissões
- **Quando consultar:** Permission modes (default, acceptEdits, bypassPermissions, plan), regras de permissão, allowlist
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/permissions

### Model Configuration
- **Quando consultar:** Trocar modelo, configurar modelo por agente, variáveis de ambiente de modelo
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/model-configuration

### Terminal Configuration
- **Quando consultar:** Configurar aparência do terminal, temas, status line
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/terminal-configuration

---

## Setup e Referência

### Instalação e Setup
- **Quando consultar:** Instalar, atualizar, autenticar, requisitos de sistema, native binary, npm
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/setup

### CLI Reference
- **Quando consultar:** Flags, argumentos, comandos do terminal, `--resume`, `--add-dir`, `--permission-mode`, `--tools`
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/cli-reference

### Interactive Mode / Slash Commands
- **Quando consultar:** Comandos built-in (`/memory`, `/config`, `/agents`, `/output-style`, `/context`, `/hooks`, etc.)
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/interactive-mode

### Troubleshooting
- **Quando consultar:** Erros, problemas de conexão, debug, `claude doctor`
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/troubleshooting

---

## Enterprise e Deploy

### Amazon Bedrock
- **Quando consultar:** Configurar Claude Code com AWS Bedrock
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/bedrock

### Google Vertex AI
- **Quando consultar:** Configurar Claude Code com Google Cloud Vertex
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/vertex

### Network / Proxy
- **Quando consultar:** Proxy corporativo, mTLS, configuração de rede
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/network

### LLM Gateway
- **Quando consultar:** Configurar gateway customizado entre Claude Code e API
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/llm-gateway

### Dev Containers
- **Quando consultar:** Rodar Claude Code em containers de desenvolvimento
- **Doc:** https://docs.anthropic.com/en/docs/claude-code/dev-containers

### IAM / Security
- **Quando consultar:** Identity management, segurança, data usage, monitoramento
- **Doc principal:** https://docs.anthropic.com/en/docs/claude-code/security

---

## Changelog
- **Quando consultar:** Verificar features novas, breaking changes, bugfixes recentes
- **Doc:** https://docs.anthropic.com/en/release-notes/claude-code

---

## Como usar este roteador

1. Identifique **o que** você vai alterar (ex: "preciso criar um novo subagent")
2. Encontre o tópico correspondente acima
3. Use a ferramenta WebFetch na URL indicada para ler a documentação completa
4. Só então implemente a alteração

**Nunca implemente alterações em componentes do Claude Code baseado apenas em conhecimento prévio. Sempre consulte a documentação oficial primeiro.**
