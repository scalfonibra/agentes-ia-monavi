---
name: iniciar-sessao
description: Ative quando o humano disser "iniciar sessao", "retoma", "vamos trabalhar", "onde paramos", "continua o sistema" ou quiser comecar ou retomar trabalho estruturado com IA. Cria a estrutura base se faltar, le onde o negocio, o projeto ou o trabalho esta pelos cinco documentos, conduz a pesquisa inicial na primeira vez e passa o trabalho para a skill certa.
---

# Iniciar Sessao

## Por que existe

Sessao sem estado vira conversa solta. Esta skill faz o sistema lembrar onde esta, o que falta e qual o proximo passo.

Tudo, em todo nivel, se resume a cinco perguntas. Cada uma tem um documento:

| Pergunta | Documento |
|---|---|
| O que eu quero | `1 - Destino Desejado` |
| Onde estamos | `2 - Situacao Atual` |
| O que falta | `3 - Gaps` |
| Qual o caminho | `4 - Caminho` |
| Em que ordem | `5 - Sequencia` |

A empresa tem os cinco em `03 - Crescimento/`. Cada projeto tem os seus em `A - Fundacao/`. Um trabalho responde as cinco dentro da `Ancora - <Nome>.md`, como secoes.

A skill le o que existe, diz onde estamos, aponta o proximo trabalho e passa para a skill certa. Ela nao cria peca nova (para isso existem `criar-projeto`, `criar-trabalho` e `criar-skill`) e nao decide a fundacao: quem decide o que o negocio quer e o humano.

## Processo

### Passo 1 - Situar no tempo e garantir a estrutura

```
SE a skill foi ativada:
  rodar `date`
  identificar a raiz do projeto atual
  ler `01 - Sistema/Estado.json`, campo `estrutura.pastas`, se existir: ele diz os nomes reais das pastas
  verificar se existem as pastas base (01 - Sistema, 02 - Recursos, 03 - Crescimento, 04 - Projetos, 05 - Trabalho, 06 - Arquivados; projeto da versao 3 usa 04 - Arquivados, 05 - Crescimento, 06 - Projetos e 08 - Trabalho)
SENAO:
  nenhuma acao necessaria

SE a estrutura base nao existir:
  tentar, nesta ordem:
    1. `python3 .claude/bin/dellos-bootstrap.py .` quando instalado dentro do projeto
    2. `dellos-bootstrap.py .` quando o plugin estiver carregado e `bin/` estiver no PATH
    3. criar manualmente, sem sobrescrever, o que o Mapa Fisico (`01 - Sistema/Mapa Fisico.md`) lista
SENAO:
  seguir
```

### Passo 2 - Achar a posicao

```
SE o pedido fala do negocio ou de direcao geral:
  nivel = empresa -> `03 - Crescimento/` (os cinco documentos)
SENAO SE fala de um projeto:
  nivel = projeto -> README e `A - Fundacao/` (os cinco documentos e o Estado.json)
SENAO SE fala de um trabalho que ja tem casa em `05 - Trabalho/` (ou em `C - Em Producao/` de um projeto):
  nivel = trabalho -> a Ancora e o `estado.json`; quem conduz e a skill `conduzir-trabalho`
SENAO SE nao ha casa para o pedido:
  dizer isso; ver se e trabalho novo (`criar-trabalho`) ou projeto novo (`criar-projeto`)
SENAO:
  perguntar uma vez, com as opcoes que existem, e seguir a resposta
```

### Passo 3 - Ler o estado real

```
SE o nivel foi achado:
  ler, nesta ordem:
    1. README (projeto) ou Ancora (trabalho)
    2. `5 - Sequencia`: qual e o proximo trabalho e o que ele espera
    3. `3 - Gaps`: o que falta, com a medida
    4. `2 - Situacao Atual`: o numero de hoje
    5. `1 - Destino Desejado` e `4 - Caminho`, so se a decisao toca a direcao
    6. `Estado.json`, para ver a data da ultima atualizacao e o que esta aberto
  ler tambem o diario do dia e `01 - Sistema/Usuario.md`, se existirem
SENAO:
  voltar ao Passo 2

SE o Estado e o disco divergirem:
  tratar o Estado como indice possivelmente defasado
  confiar no documento mais especifico, reconciliar e avisar a incerteza
SENAO:
  seguir
```

### Passo 4 - Pesquisa inicial, se a base ainda esta pendente

A pesquisa inicial preenche os cinco documentos com o humano, na ordem das perguntas. Formato de cada um: `references/formato-cinco-documentos.md`.

```
SE `personalizacao.status == "pendente"` OU os cinco documentos ainda sao rascunho:
  conduzir a pesquisa inicial em blocos curtos, uma pergunta por vez, na ordem:
    1. Usuario (`01 - Sistema/Usuario.md`): quem e o humano e como prefere trabalhar
    2. Destino Desejado: o que ele quer e por que
    3. Situacao Atual: o retrato de hoje, com numero e fonte
    4. Gaps: o que falta, cada um com medida
    5. Caminho e Sequencia: como fechar e em que ordem; qual o Marco
  preencher apenas o que o humano confirmar ou o que estiver evidente em arquivos
  marcar a lacuna como pendente, nao inventar
SENAO:
  seguir para a retomada normal

SE o humano nao tem clareza para responder:
  acionar `alinhar-expectativa`
  separar confirmado, inferido e aberto
  fazer no maximo 3 perguntas por rodada
SENAO:
  seguir
```

### Passo 5 - Projeto da versao 3

```
SE a pasta de crescimento tem os arquivos de fundacao da versao 3 (nomes listados em `references/migrar-fundacao-v3.md`) E nao tem os cinco documentos numerados:
  e um projeto da versao 3: a fundacao antiga continua valendo e voce le esses arquivos no lugar dos cinco
  oferecer UMA vez a migracao, sem insistir e sem migrar sozinho:
    "Sua fundacao e a da versao 3. Quer migrar para os cinco documentos? O conteudo se aproveita e o antigo vai para a pasta de arquivados."
  SE o humano aceitar -> seguir `references/migrar-fundacao-v3.md`
  SE recusar ou nao responder -> nao tocar na fundacao antiga e seguir o trabalho
SENAO:
  seguir
```

### Passo 6 - Aplicar os gates e passar para a skill certa

```
SE concluiu ou alterou um dos cinco documentos, um projeto ou um trabalho:
  rodar `references/gates-transicao.md`
SE o gate bloquear:
  parar o avanco, explicar o bloqueio em linguagem simples e resolver ou pedir decisao ao humano
SENAO:
  avancar

SE a proxima acao e:
  projeto novo -> `criar-projeto`
  trabalho novo -> `criar-trabalho`
  trabalho que ja existe -> `conduzir-trabalho`
  decisao de direcao, irreversivel ou que toca fundamento -> `tensionar-decisao`
  varredura densa nos arquivos -> `buscar-contexto-profundo`
  gap fora do plano -> `resolver-definitivo`
  encerrar a sessao -> `fechar-sessao`
SENAO:
  executar inline com registro proporcional
```

### Passo 7 - Responder

```
SE encontrou o proximo passo:
  dizer em ate tres frases: onde estamos, qual o proximo trabalho, e o que precisa de decisao do humano
  atualizar `01 - Sistema/Estado.json` como indice do agora (`sessao_corrente`), conforme `references/estado-json.md`
SENAO:
  fazer no maximo tres perguntas para destravar a direcao
```

## References

- `references/formato-cinco-documentos.md`: o que cada um dos cinco documentos contem e como se confere.
- `references/gates-transicao.md`: gates entre os documentos e as pecas.
- `references/estado-json.md`: papel do Estado como indice, nao copia.
- `references/migrar-fundacao-v3.md`: como migrar a fundacao antiga, quando o humano quiser.

## Backstops

```
SE o humano pedir para pular a fundacao e executar direto:
  executar se for tarefa pequena, clara e reversivel
  registrar que a fundacao ficou pendente
SENAO:
  seguir o fluxo normal

SE uma etapa passar de duas rodadas sem convergir:
  suspeitar de falha na pergunta anterior (o que falta depende do que se quer)
  voltar uma pergunta em vez de insistir no detalhe
SENAO:
  seguir

SE o documento lido esta velho ou contradiz o que o humano disse na conversa:
  prevalece o humano; corrigir o documento no mesmo turno e registrar no diario
SENAO:
  seguir
```

## Limites

Esta skill inicia e retoma. Nao substitui `criar-projeto`, `criar-trabalho`, `conduzir-trabalho`, `resolver-definitivo`, `tensionar-decisao` nem `fechar-sessao`: ela aciona essas skills quando forem a ferramenta certa.

## Politica de revisao

Revisar quando os cinco documentos, o Estado ou a plataforma de plugins mudarem.
