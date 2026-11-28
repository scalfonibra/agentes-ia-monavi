---
tags: molde, projeto, cinco-documentos
Data de Criacao: 2026-11-21
Ultima Atualizacao: 2026-11-21
connects_to:
  - {doc: 'molde-ancora-trabalho', why: 'o outro molde: o projeto nasce com os cinco documentos e o trabalho com uma ancora'}
---

SE criando um projeto novo com `criar-projeto`, ou conferindo se um projeto novo tem a fundacao certa:
  seguir este molde: a pasta, o README e os cinco documentos em `A - Fundacao/`
SENAO:
  nenhuma acao necessaria

> Escopo: o molde de um projeto novo (pasta, README, cinco documentos numerados e `Estado.json`) | nao e o molde do trabalho (ver `criar-trabalho/references/molde-ancora-trabalho.md`) e nao escreve o conteudo dos documentos

# Molde - Projeto

Por que: tudo, em todo nivel, se resume a cinco perguntas: o que eu quero; onde estamos; o que falta; qual caminho; em que ordem. O projeto responde com **cinco documentos numerados** em `A - Fundacao/`.

## 1. A pasta

```
04 - Projetos/Projeto - <Nome>/
  README.md
  A - Fundacao/     os cinco documentos, o Estado.json e o Como Operar
  B - Base/         o que alimenta a producao: referencias, consultas
  C - Em Producao/  os trabalhos do projeto, um por casa: <id> - <Nome>/
  D - Pronto/       o validado
  E - Arquivo/      o que saiu
```

O trabalho dentro do projeto tem as suas gavetas: `A - Insumos`, `B - Em Produção`, `C - Pronto`.

O Estado do projeto mora em `A - Fundacao/Estado.json`. Projeto antigo pode ter o Estado na raiz do projeto; nenhum arquivo existente se move por causa do molde.

## 2. Os cinco documentos (A - Fundacao/)

Cada um comeca pelo frontmatter e pelo escopo prescritivo e descritivo (regra `documentos.md`). Cada um responde **uma** pergunta e cita o anterior.

| # | Arquivo | Pergunta | Quem escreve | Quem aprova |
|---|---|---|---|---|
| 1 | `1 - Destino Desejado do <Nome>.md` | O que eu quero | o humano, com o agente conduzindo a conversa | o humano |
| 2 | `2 - Situacao Atual do <Nome>.md` | Onde estamos | o agente, com numero medido e fonte | quem conduz o projeto |
| 3 | `3 - Gaps do <Nome>.md` | O que falta | o agente | quem conduz; conferencia de outro agente |
| 4 | `4 - Caminho do <Nome>.md` | Qual caminho | o agente propoe | quem conduz; mudanca de direcao sobe ao humano |
| 5 | `5 - Sequencia do <Nome>.md` | Em que ordem | o agente | quem conduz |

### Documento 1 - Destino Desejado (o que eu quero)

Secoes: **1. A vontade** (o resultado que o humano quer, nas palavras dele, com a fonte `[usuario]`); **2. O que muda para quem**; **3. Nao negociaveis** (o que nao se troca por nada); **4. Criterio de fim** (o projeto acaba quando os Gaps ficarem vazios; o que conta como "vazio"). Falha comum: o agente escrever a vontade pelo humano.

### Documento 2 - Situacao Atual (onde estamos)

Secoes: **1. Resumo em uma tela**; **2. O retrato** (cada numero com a fonte e a data de medida); **3. O que ja existe** (as pecas e quem as usa); **4. O que nao foi medido**. Falha comum: numero sem fonte, ou retrato de outro dia. O resultado dos trabalhos volta para ca.

### Documento 3 - Gaps (o que falta)

Uma entrada por gap: **Id** (G01...), **Distancia**, **Destino** (secao do documento 1), **Hoje** (secao do documento 2), **Medida**. Termina com a lista de gaps sem retrato. Falha comum: gap que e tarefa disfarcada (se nao tem medida, nao e gap).

### Documento 4 - Caminho (qual caminho)

Uma **rota** por grupo de gaps: o que o destino pede; o que ja existe e se aproveita; o que muda (cria, altera, remove); quem faz e quem confere; pronto quando; quem usa a peca e quando. Termina com **decisoes** e **pontos soltos** com responsavel. Falha comum: desenhar peca nova sem procurar a existente.

### Documento 5 - Sequencia (em que ordem)

Secoes: **1. Onde paramos**; **2. O tamanho real** (numero de trabalhos, dias, quem faz o que); **3. As regras da Sequencia**; **4. A ordem** (cada trabalho com `depende de`); **5. Decisoes sobre pontos soltos**; **6. O que sobe ao humano**. Cada trabalho tem: id, nome, o que entrega, gaps que fecha, quem faz, quem confere, depende de, pronto quando, risco.

## 3. O README do projeto

Frontmatter da regra `documentos.md`; escopo; depois: **Identificacao** (nome, sigla, o que materializa no nivel acima, dono, devolver para, status); **Fundacao** (links para os cinco documentos); **O que este projeto alimenta no macro**; **Pessoas e agentes**. Cada documento da fundacao aponta de volta ao README (`connects_to` bidirecional).

## 4. O Estado.json (em `A - Fundacao/`)

Campos:
- `projeto` e `sigla`
- `dono` e `devolver_para`
- `fundacao`: status de cada um dos cinco documentos (`rascunho` ou `vigente`)
- `entregas` e `trabalhos`: o que foi entregue e quais trabalhos existem, para o `concluir-projeto` saber se tudo fechou

Exemplo minimo:

```json
{
  "projeto": "Nome",
  "sigla": "NM",
  "dono": "quem conduz",
  "devolver_para": "quem pediu",
  "fundacao": {"destino_desejado": "rascunho", "situacao_atual": "rascunho", "gaps": "rascunho", "caminho": "rascunho", "sequencia": "rascunho"},
  "entregas": [],
  "trabalhos": []
}
```

## 5. A conferencia do projeto novo

O projeto nasceu certo se: (1) existem os cinco arquivos numerados e o `Estado.json` em `A - Fundacao/`; (2) o Destino Desejado tem a vontade com `[usuario]`, os Nao negociaveis e o criterio de fim; (3) todo gap tem medida; (4) toda rota do Caminho diz quem usa a peca; (5) todo trabalho da Sequencia tem quem faz, quem confere (outro que quem faz) e pronto quando.
