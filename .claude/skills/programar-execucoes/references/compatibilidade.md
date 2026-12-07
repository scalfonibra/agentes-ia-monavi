# Compatibilidade dos Adaptadores

> Escopo: comandos, autenticação local e limites dos adaptadores da Skill Programar Execuções. Não cobre a conversa com o aluno nem a definição dos descritores.

## Agentes

- **Codex:** `codex exec` roda sem TUI e reutiliza a autenticação salva do CLI. O adaptador usa sandbox explícito e diretório de trabalho da execução. Fonte: manual oficial do Codex, seção Non-interactive mode.
- **Claude:** `claude -p "<prompt>"` roda em modo não interativo e pode usar login local Pro/Max. Ferramentas que pedem aprovação precisam de política específica; o adaptador não usa bypass de permissões como padrão. Fonte: [CLI usage](https://code.claude.com/docs/en/cli-usage).
- **Gemini:** `gemini -p "<prompt>"` roda em modo não interativo e usa OAuth local em cache. Sem credencial prévia, o modo headless não consegue iniciar login. Fonte: [authentication](https://github.com/google-gemini/gemini-cli/blob/main/docs/get-started/authentication.mdx).
- **Antigravity:** `agy -p "<prompt>"` roda sem abrir TUI e reutiliza token local do keyring. O adaptador captura saída e código de retorno; formato estruturado ainda precisa de validação por ambiente. Fonte: [instalação](https://antigravity.google/docs/cli/install).

## Sistemas operacionais

- **Linux/VPS:** timer de usuário do systemd é o caminho principal. O instalador gera service e timer; se esse ambiente não expuser systemd de usuário, a skill interrompe e oferece o adaptador de compatibilidade antes de instalar.
- **Windows:** o instalador gera PowerShell para Task Scheduler e roda sob o usuário que possui as credenciais do agente, nunca SYSTEM.
- **Mac:** o instalador gera LaunchAgent, mantendo acesso ao Keychain do usuário. `launchd` é o agendador nativo recomendado pela Apple.

## Prova de compatibilidade

SE um adaptador for usado pela primeira vez em uma instalação:
  executar smoke test inofensivo do CLI e validar o agendador local antes de programar ação externa
SENÃO:
  usar o adaptador já validado nessa instalação
