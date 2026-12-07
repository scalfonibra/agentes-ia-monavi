# Plugin DellOS v3

> Escopo: guia de instalacao e uso do Plugin DellOS v2. Cobre como carregar o pacote, instalar em um projeto e iniciar a primeira personalizacao. Nao ensina Claude Code do zero.

Este pacote e um kit de partida para criar um sistema de trabalho com agentes. Ele instala uma base operacional: output style principal, veiculos de delegacao, skills essenciais, rules, memoria inicial, estrutura de pastas e um motor de crescimento por ciclos.

Ele nao entrega o DellOS do Della. Ele entrega uma base generica para o aluno construir o proprio sistema.

## O que vem no pacote

- `.claude-plugin/plugin.json`: manifesto oficial do plugin Claude Code.
- `output-styles/operador-sistema.md`: identidade principal do agente, aplicada pelo plugin com `force-for-plugin: true`.
- `agents/`: tres veiculos genericos de delegacao (`agente-sonnet`, `agente-haiku`, `agente-opus`).
- `skills/`: processos essenciais para sessao, fechamento, memoria, projeto, trabalho curto, skill nova, decisao, conhecimento e resolucao definitiva.
- Novas na versao 3 (temporada do Club, 26/10/2026): `conduzir-trabalho` (ideia solta vira projeto com etapas ate ficar pronto) e `executar-fotorad` (FotoRAD completa: foto comum do prato vira foto pronta para cardapio e anuncio).
- `bin/dellos-bootstrap.py`: cria a estrutura inicial do sistema sem sobrescrever arquivos existentes.
- `templates/CLAUDE.md`: contrato operacional para instalacao permanente no projeto.
- `templates/settings.json`: configura `outputStyle` no modo standalone.
- `templates/rules/`: rules genericas de execucao, seguranca, memoria, documentos, nomenclatura, constituicao operacional e localizar antes de criar.
- `scripts/instalar-standalone.py`: copia a base para dentro de um projeto.

## Modo 1 - usar como plugin do Claude Code

Na pasta onde o zip foi baixado:

```bash
claude --plugin-dir ./plugin-dellos-v2.zip
```

Ou, se ja estiver descompactado:

```bash
claude --plugin-dir "./Plugin DellOS v2"
```

Depois de abrir, diga:

```text
iniciar sessao
```

O plugin deve aplicar o output style `Operador de Sistema`, carregar a skill `iniciar-sessao`, criar a estrutura base se ela ainda nao existir e conduzir a pesquisa inicial para personalizar o sistema.

## Modo 2 - instalar dentro de um projeto

Use quando quiser deixar a base permanente em um projeto especifico.

```bash
python3 "Plugin DellOS v2/scripts/instalar-standalone.py" /caminho/do/projeto
```

O instalador:

- cria `CLAUDE.md` se nao existir;
- instala `.claude/output-styles/operador-sistema.md`;
- cria `.claude/settings.json` com `outputStyle: "Operador de Sistema"` quando nao houver settings;
- cria `.claude/agents/`, `.claude/skills/`, `.claude/rules/` e `.claude/memory/`;
- copia apenas o que ainda nao existe;
- cria a estrutura inicial `01 - Sistema`, `02 - Recursos`, `04 - Arquivados`, `05 - Crescimento`, `06 - Projetos` e `08 - Trabalho`;
- preserva arquivos existentes.

Se o projeto ja tiver `CLAUDE.md` ou `.claude/settings.json`, o instalador cria arquivos `.plugin-v2` para revisao manual, sem sobrescrever.

## Primeiro uso recomendado

1. Abra Claude Code na raiz do projeto.
2. Diga: `iniciar sessao`.
3. Responda a pesquisa inicial sobre humano, sistema, visao, estrategia, ciclo ativo e taticas.
4. Peca para o agente finalizar a personalizacao do `CLAUDE.md` quando a fundacao estiver clara.
5. Ao terminar o trabalho do dia, diga: `fechar sessao`.

## Principio do pacote

Sistema de agentes nao nasce de uma lista de prompts. Nasce de quatro camadas:

- identidade operacional clara no output style;
- contrato local no `CLAUDE.md`;
- memoria, estado e diario para continuidade;
- skills para processos que se repetem.

Comece simples. Faca funcionar. Depois evolua por ciclos.
