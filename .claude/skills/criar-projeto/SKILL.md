---
name: criar-projeto
description: Ative quando o humano pedir "novo projeto", "cria projeto", "abre um projeto para X", "vamos montar X" ou quando uma frente exigir fundacao propria (os cinco documentos), varias sessoes e varias entregas. Cria a pasta em `04 - Projetos/` com as cinco gavetas (A - Fundacao, B - Base, C - Em Producao, D - Pronto, E - Arquivo), o README e os cinco documentos da fundacao. Converte trabalho de `05 - Trabalho/` em projeto quando o humano decidir. Nao use para trabalho curto (use criar-trabalho) nem para retomar projeto existente.
---

# Criar Projeto

## Por que existe

Projeto nasce quando o trabalho ja nao cabe como conversa solta nem como trabalho com uma ancora: precisa responder as cinco perguntas por conta propria. Esta skill cria a casca e o esqueleto da fundacao. O conteudo da fundacao e do humano e do agente, juntos, na conversa.

Os cinco documentos do projeto sao: `1 - Destino Desejado` (o que eu quero), `2 - Situacao Atual` (onde estamos), `3 - Gaps` (o que falta), `4 - Caminho` (qual caminho) e `5 - Sequencia` (em que ordem). Molde completo em `references/molde-projeto.md`.

## Processo

### Passo 0 - Ancora no nivel acima

Projeto sem ancora nasce solto.

```
SE iniciando criar-projeto:
  perguntar: qual peca do nivel acima este projeto ancora?
    exemplos: um gap de `03 - Crescimento/3 - Gaps.md`, um item da Sequencia da empresa, um pedido direto do humano
  SE nao ha ancora -> parar; usar `alinhar-expectativa` ou recusar o projeto
  SE ha ancora -> seguir
SENAO:
  nenhuma acao necessaria
```

### Passo 1 - Verificar se ja existe, nome e casca

```
SE criando projeto:
  procurar em `04 - Projetos/` e `05 - Trabalho/` por projeto ou trabalho equivalente
  SE projeto equivalente existe -> e retomada: ler o README e `A - Fundacao/`; nao criar
  SE trabalho equivalente existe -> propor promocao (secao "Promocao de trabalho a projeto")
  SE nao existe:
    confirmar o nome definitivo e derivar a sigla (iniciais das palavras principais)
    criar `04 - Projetos/Projeto - Nome/` com:
      - `README.md` (de `references/template-readme-projeto.md`)
      - `A - Fundacao/` (prateleira)
      - `B - Base/` (prateleira)
      - `C - Em Producao/` (esteira)
      - `D - Pronto/` (esteira)
      - `E - Arquivo/` (esteira)
    registrar no README e no Estado: `dono` (quem conduz) e `devolver_para` (quem pediu o projeto)
    SE o projeto ficou sem `dono` ou sem `devolver_para` -> nao seguir para o Passo 2
SENAO:
  nenhuma acao necessaria
```

### Passo 2 - Fundacao: os cinco documentos

```
SE a casca foi criada:
  criar em `A - Fundacao/`, a partir de `references/molde-projeto.md`:
    - `1 - Destino Desejado do <Nome>.md`
    - `2 - Situacao Atual do <Nome>.md`
    - `3 - Gaps do <Nome>.md`
    - `4 - Caminho do <Nome>.md`
    - `5 - Sequencia do <Nome>.md`
    - `Estado.json` (campos da secao 4 do molde)
  o Destino Desejado e do humano: conduzir a conversa e registrar a vontade com `[usuario]`; nunca escrever a vontade por ele
  os outros quatro sao preenchidos pelo agente a partir de fatos medidos, e o humano confere
  a Sequencia nasce como lista de trabalhos, cada um com quem faz, quem confere e pronto quando
SENAO:
  nenhuma acao necessaria
```

Ondas ou fases dentro de um projeto nao ganham nome de camada propria: sao linhas da Sequencia.

### Passo 3 - Finalizar o README

```
SE os cinco documentos existem:
  atualizar o README com links para os cinco documentos e para o Estado
  criar `A - Fundacao/Como Operar.md` a partir de `references/modelo-como-operar.md`: trocar o nome do projeto e preencher so o que e do projeto
  adicionar `connects_to` bidirecional entre o README e os cinco documentos
  preencher "O que este projeto alimenta no macro" a partir da Sequencia do projeto
  atualizar `01 - Sistema/Estado.json` (`projetos.em_andamento`) como indice
  atualizar `01 - Sistema/Mapa Fisico.md` so se o projeto virou destino estrutural
  responder ao humano com o caminho do projeto e o proximo passo
SENAO:
  nenhuma acao necessaria
```

## Promocao de trabalho a projeto

Quando um trabalho de `05 - Trabalho/` passa a exigir os cinco documentos proprios, propor a promocao ao humano. Duracao sozinha nao promove. A conversao preserva o conteudo.

```
SE promovendo trabalho a projeto (com o sim do humano):
  Passo 1 - inventariar os arquivos e gavetas reais antes de mover
  Passo 2 - mover a pasta de `05 - Trabalho/<Nome>/` para `04 - Projetos/Projeto - <Nome>/` (git mv se a pasta esta no git)
  Passo 3 - SE o trabalho usa as gavetas atuais:
    converter `A - Insumos` em `B - Base`, `B - Em Produção` em `C - Em Producao`, `C - Pronto` em `D - Pronto`
    usar nomes temporarios sem colisao e conferir a contagem de arquivos antes e depois
    criar `A - Fundacao/` e `E - Arquivo/`; a ancora da raiz vira a semente da fundacao
  SENAO SE o trabalho usa gavetas antigas (`C - Em Producao` e `D - Pronto`):
    preservar essas gavetas e criar `A - Fundacao/`, `B - Base/` e `E - Arquivo/`
  Passo 4 - rodar os Passos 2 e 3 acima, usando a ancora como insumo
  Passo 5 - registrar no Estado macro que o trabalho virou projeto
SENAO (projeto novo do zero):
  seguir os Passos 0 a 3
```

## Backstops

```
SE nao ha nome claro:
  perguntar nome e proposito antes de criar
SE a pasta do projeto ja existe:
  nao sobrescrever; e retomada
SE o projeto e legado com outros nomes de gaveta:
  nao refatorar; legado fica como esta; so projeto novo nasce com as cinco gavetas
SE o README ficou sem links para os cinco documentos:
  o projeto NAO esta fechado; voltar ao Passo 3
SENAO:
  nenhuma acao necessaria
```

## Limites

Nao cria skill (`criar-skill`), nao fecha projeto (`concluir-projeto`), nao conduz a execucao de um trabalho (`criar-trabalho` e `conduzir-trabalho`) e nao escreve a vontade do humano.

## Politica de revisao

Revisar quando a anatomia de projeto ou o molde dos cinco documentos mudar.
