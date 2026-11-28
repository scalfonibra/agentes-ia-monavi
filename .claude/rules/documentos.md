SE criando qualquer arquivo .md novo fora de `.claude/`:
  antes de criar: existe arquivo equivalente que pode ser editado?
    SE sim -> editar o existente
    SE nao -> criar com frontmatter, escopo prescritivo, escopo descritivo e titulo
SENAO:
  nenhuma acao necessaria

> Escopo: o que todo documento markdown do sistema precisa ao nascer | nao cobre skills, agentes, rules e output styles, que seguem o formato da plataforma (mas levam `> Escopo:`)

# Documentos

## Formato

```markdown
---
tags: tipo, tema
Data de Criacao: AAAA-MM-DD
Ultima Atualizacao: AAAA-MM-DD
connects_to:
  - {doc: 'Nome do Documento', why: 'razao da conexao em uma frase'}
---

SE [situacao concreta de uso]:
  [ler / consultar / aplicar] este documento
SENAO:
  nenhuma acao necessaria

> Escopo: o que cobre | o que nao cobre

# Titulo
```

- `Data de Criacao` nao muda depois de criada.
- `connects_to` tem pelo menos um item. Se A conecta com B, B conecta com A (os documentos fundacionais, como os cinco de `03 - Crescimento/`, recebem conexoes sem precisar apontar de volta para cada um).

## Gatilho concreto

O gatilho `SE` precisa ser uma situacao que o agente reconhece na hora. "Se necessario" nao ativa nada porque o agente nao sabe avaliar "necessario".

```
SE criando documento e nao consegue formular um SE concreto:
  rever se o documento deve existir; documento sem situacao de uso e documento orfao
SENAO:
  seguir
```

## Edicao

```
SE editando documento existente:
  o conteudo mudou?
    SE sim -> atualizar `Ultima Atualizacao` com a data de hoje
    SE foi so formatacao -> nao atualizar
SENAO:
  nenhuma acao necessaria
```
