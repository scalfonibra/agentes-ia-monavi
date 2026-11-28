---
name: criar-skill
description: Ative quando o humano quiser transformar um processo repetido em skill, criar skill nova, melhorar skill existente, auditar uma skill, ou quando o agente perceber que um workflow recorrente merece processo reutilizavel.
---

# Criar Skill

## Por que existe

Skill e processo reutilizavel. Quando um trabalho se repete e fica so na memoria da conversa, o sistema nao evolui. Esta skill transforma recorrencia em capacidade.

## Processo

### Passo 1 - Verificar duplicidade

SE prestes a criar skill:
  listar `.claude/skills/`
  procurar skill que ja resolva o problema
  SE existir skill suficiente:
    usar ou melhorar a existente
  SENAO:
    seguir

### Passo 2 - Definir contrato

SE skill nova:
  definir:
    - nome em kebab-case com verbo no infinitivo
    - quando ativa
    - quando nao ativa
    - input esperado
    - output esperado
    - ferramentas necessarias
SENAO:
  ler a skill existente e identificar o que muda

### Passo 3 - Escrever frontmatter

SE escrevendo `SKILL.md`:
  incluir `name` e `description`
  description deve permitir ao agente saber quando abrir a skill
SENAO:
  seguir

### Passo 4 - Escrever processo

SE a skill resolve um fluxo simples:
  escrever passos numerados com criterio de verificacao
SENAO SE tem etapas distintas:
  separar por etapas com input, acao e output
SENAO:
  simplificar ate o processo ficar executavel

Use blocos SE/SENAO para instrucoes e prosa para contexto.

### Passo 5 - Testar

SE a skill foi criada ou alterada:
  testar com pelo menos um caso real ou simulado
  verificar se ativacao, passos e saida funcionam
SENAO:
  nao declarar pronta

## Backstops

SE a skill ficou generica demais:
  voltar ao contrato e especificar gatilhos e saida
SENAO:
  seguir

SE a skill passou de ~500 linhas:
  mover conhecimento denso para `references/`
SENAO:
  manter simples

