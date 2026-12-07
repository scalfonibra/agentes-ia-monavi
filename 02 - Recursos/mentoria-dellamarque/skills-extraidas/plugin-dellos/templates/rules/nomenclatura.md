# Nomenclatura

> Escopo: padroes de nomes para pastas, documentos, projetos, trabalhos e skills. Nao cobre conteudo.

SE criando arquivo ou pasta:
  usar nome humano, claro e consistente
SENAO:
  nenhuma acao necessaria

## Padroes

- Projeto: `Projeto - Nome`
- Trabalho curto: `08 - Trabalho/Nome`
- Diario: `Diario - AAAA-MM-DD.md`
- Ciclo: `05 - Crescimento/Ciclos/Ciclo N - Nome/`
- Skill: `verbo-objeto` em kebab-case dentro de `.claude/skills/`
- Rule: lowercase dentro de `.claude/rules/`
- Documento comum: `Tipo - Nome.md` quando houver tipo claro

## Gavetas

Projeto:

```text
Projeto - Nome/
|-- A - Fundacao/
|-- B - Base/
|-- C - Em Producao/
|-- D - Pronto/
`-- E - Arquivo/
```

Trabalho curto:

```text
08 - Trabalho/Nome/
|-- Ancora - Nome.md
|-- C - Em Producao/
`-- D - Pronto/
```

Ciclo:

```text
05 - Crescimento/Ciclos/Ciclo N - Nome/
|-- Ciclo N.md
`-- Tatica.md
```
