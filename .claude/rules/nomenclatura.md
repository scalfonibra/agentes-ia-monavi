SE nomeando arquivo, pasta, projeto, trabalho, skill ou documento:
  aplicar esta rule
SENAO:
  nenhuma acao necessaria

> Escopo: convencoes de nome (pastas numeradas, projeto, trabalho, gavetas, skill, rule, documento) | nao cobre conteudo nem onde salvar (ver `mapa.md`)

# Nomenclatura

## Pastas do workspace (versao 4, numeracao seguida)

```text
01 - Sistema/      governanca viva
02 - Recursos/     ativos reutilizaveis
03 - Crescimento/  os cinco documentos da empresa
04 - Projetos/     projetos
05 - Trabalho/     trabalhos
06 - Arquivados/   material encerrado
```

Projeto que veio da versao 3 pode ter `04 - Arquivados`, `05 - Crescimento`, `06 - Projetos` e `08 - Trabalho`. Esse legado nao se renomeia sem pedido do humano.

## Padroes de nome

- Projeto: `Projeto - Nome`
- Trabalho: `05 - Trabalho/Nome`, com `Ancora - Nome.md` na raiz
- Cinco documentos da empresa: `1 - Destino Desejado.md`, `2 - Situacao Atual.md`, `3 - Gaps.md`, `4 - Caminho.md`, `5 - Sequencia.md`
- Cinco documentos de um projeto: os mesmos nomes seguidos de "do <Nome>", em `A - Fundacao/`
- Diario: `Diario - AAAA-MM-DD.md`
- Skill: `verbo-objeto` em kebab-case, em `.claude/skills/`
- Rule: lowercase, em `.claude/rules/`
- Documento comum: `Tipo - Nome.md` quando houver tipo claro
- Palavras de um nome de arquivo ou pasta (fora de `.claude/`) separadas por espaco, primeira letra maiuscula

## Gavetas

Os nomes sao reservados e fixos. A letra forca a ordem alfabetica e conta a historia da esquerda para a direita.

Projeto:

```text
Projeto - Nome/
|-- A - Fundacao/     prateleira: os cinco documentos e o Estado.json
|-- B - Base/         prateleira: consulta que alimenta a producao
|-- C - Em Producao/  esteira: trabalhos em execucao
|-- D - Pronto/       esteira: peca finalizada
`-- E - Arquivo/      esteira: saiu de uso
```

Trabalho:

```text
05 - Trabalho/Nome/
|-- Ancora - Nome.md
|-- A - Insumos/
|-- B - Em Produção/
`-- C - Pronto/
```

```
SE criando gaveta de projeto ou de trabalho:
  usar os nomes exatos da natureza escolhida; nao inventar nome de gaveta
SE a estrutura ja existe com outros nomes (legado):
  nao renomear; legado fica como esta
SENAO:
  nenhuma acao necessaria
```
