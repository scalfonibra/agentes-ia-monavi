# Documentos

> Escopo: padrao minimo para documentos markdown criados pelo agente. Nao cobre skills e agentes, que seguem formato da plataforma.

SE criando documento markdown novo fora de `.claude/`:
  incluir frontmatter simples, escopo e titulo
SENAO:
  seguir

## Formato recomendado

```markdown
---
tags: tipo, tema
Data de Criacao: AAAA-MM-DD
Ultima Atualizacao: AAAA-MM-DD
---

SE [situacao concreta de uso]:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: o que cobre. O que nao cobre.

# Titulo
```

SE editando documento existente:
  preservar a estrutura e atualizar `Ultima Atualizacao` quando o conteudo mudar de verdade
SENAO:
  seguir

