---
tags: usuario, sistema
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-12-18
connects_to:
  - {doc: '1 - Destino Desejado', why: 'alinha as preferencias pessoais do humano com o destino do negocio'}
  - {doc: 'backup-vps/openbot/AGENTS.md', why: 'regras de seguranca herdadas do OpenBot para futura migracao'}
---

SE precisando entender como trabalhar com o humano dono deste projeto:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: preferencias persistentes do humano e relacao de trabalho com IA | nao e diario nem plano do negocio

# Usuario

## Identidade

- Nome: Leonardo, 42 anos, dono da Pizzaria Monavi. `[usuario]`
- Fase atual com IA: iniciou recentemente na jornada de agentes de IA (passou por ferramentas anteriores e pelo OpenBot na VPS; migrando agora para o T3 Code local no PC de casa, ja acessado pelo celular). Faz mentoria de IA com o Dellamarque; opera nesta fase com 2 contas Google dedicadas no T3 (`grupoalagoas` e `pizzariamonavi`), mantendo seu e-mail principal desconectado por seguranca. Grok esta sem tokens no momento; Codex/GPT via `delegate_task` esta liberado para subagentes neste workspace, mantendo apenas projetos do curso do Dellamarque em workspaces separados (sem misturar). `[usuario]`

## Como prefere conversar

- **Quadro "Visao do Projeto Inteiro (Etapas 1 a 7)" sob demanda:** exibir apenas quando o Leonardo pedir (nao incluir em toda resposta). Quando solicitado e houver revisao em curso, detalhar as sub-etapas aninhadas diretamente abaixo da etapa correspondente (nunca em bloco separado no rodape). `[usuario, 2026-12-09]`
- **Respostas curtas, objetivas e sem jargão técnico:** evitar textos longos, rodeios e detalhes internos (hashes, nomes de tabelas, rotas ou comandos) quando não forem pedidos; explicar de forma simples e direta o que mudou na prática e qual o próximo passo. `[usuario, 2026-12-12]`

## Como prefere decidir

- Quer ter controle, dominio e organizacao mental sobre o proprio sistema de agentes de IA, em vez de depender de configuracoes espalhadas que a IA fez sozinha. `[usuario]`

## Como quer que a IA execute

- Basear agentes, arquivos e desenvolvimento localmente no PC, retirando operacoes de agentes da nuvem. `[usuario]`
- Usar a VPS exclusivamente para manter a aplicacao web rodando, sem agentes operando na aplicacao web. `[usuario]`
- Priorizar montagem, organizacao e seguranca antes de criar rotinas automatizadas. `[usuario]`
- Nao criar rotinas automaticas nesta fase inicial. `[usuario]`
- Regra obrigatoria para todos os agentes e provedores (Claude, Gemini, Antigravity, Codex, Grok, GPT): usar subagentes sempre para pesquisa/auditoria extensa, implementacao de codigo, edicoes em lote, scripts/comandos pesados, bateria de testes e revisao independente ("quem faz nao confere"), preservando contexto e cota do orquestrador principal (respeitando ate 2 subagentes Google/Antigravity simultaneos, multiplos Codex simultaneos via `delegate_task`, e que subagente nunca cria subagente; excecao apenas para acoes triviais de 1 leitura/resposta direta ou ferramentas restritas a thread principal como `preview_*` e `device_*`). `[usuario, 2026-12-14]`

## Nao negociaveis pessoais

```
SE executando ou delegando tarefas que usam provedores Google/Antigravity (2 contas dedicadas conectadas no T3: `grupoalagoas` e `pizzariamonavi`):
  operar no maximo ate 2 subagentes Google/Antigravity simultaneos, sem cargas abusivas que firam as diretrizes do Google/Gmail; nunca exigir a conexao do e-mail principal do Leonardo (mantido desconectado por seguranca)
SENAO SE usando subagentes Codex (`delegate_task`):
  pode operar varios subagentes Codex simultaneos sem restricao de quantidade (`[usuario, 2026-12-10]`), desde que o briefing seja claro e dentro de escopo executavel pelo Codex, mantendo conferencia pelo operador principal
SENAO:
  seguir normalmente

SE propondo misturar projetos do curso do Dellamarque neste workspace:
  manter separado em outro workspace e nao misturar sem autorizacao explicita do Leonardo (Codex/GPT via `delegate_task` esta liberado para subagentes neste workspace)
SENAO:
  seguir normalmente

SE definindo onde rodam agentes vs. aplicacao web:
  manter agentes apenas no PC local e restringir a VPS a hospedar a aplicacao web
SENAO:
  seguir normalmente

SE propondo automacoes ou rotinas recorrentes antes da base local estar segura e consolidada:
  recusar a criacao de rotinas e aguardar liberacao explicita do Leonardo
SENAO:
  seguir normalmente
```

Origem dos nao negociaveis acima: `[usuario]`.

## Candidatos a memoria

- Envia mensagens ditadas por voz e prefere passo a passo direto, sem assumir conhecimento previo de paineis ou terminais (inferido da conversa de 2026-11-27; nao confirmado explicitamente).
- Regras da Pizzaria Monavi e do Gestao Certa validadas e refinadas pelo Leonardo em `2026-11-28` em `.claude/rules/regras-monavi.md`: portais estritamente somente leitura; loja abre terca a domingo 18h-00h + todos os feriados, enquanto o `dia_operacional` do Gestao Certa fecha as 06h da manha (capturando entregas finalizadas na madrugada); IA nao faz Pix (so calcula folha/contas); separar sempre **lanche gratuito da equipe** (cliente `Pizzaria Monavi` / `eh_lanche_equipe=1`, baixa CMV e nao entra como venda) de **pizza comprada no fiado pelo colaborador** (em nome proprio, descontada na folha e entra como venda no caixa); nova empresa/usuario no Gestao Certa deve nascer 100% limpa sem conectores da Monavi. `[usuario]`
