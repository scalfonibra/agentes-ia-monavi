---
name: verificar-coerencia-documento
description: >-
  Audita a coerencia interna de um documento que sofreu multiplas edicoes na
  mesma sessao, antes dele virar fonte de execucao para outros agentes ou ser
  dado como fechado. Ative quando a rule coerencia-documento disparar (documento
  vai virar fonte de execucao, ou sessao fechando com 3+ edicoes no documento).
  Le o documento INTEIRO de uma vez - nunca so o trecho editado por ultimo - e
  busca 9 tipos de falha de acumulo: contradicao entre secoes, afirmacao
  refutada nao marcada, status inconsistente da mesma coisa, numero divergente
  do mesmo conceito, secao orfa, frontmatter desatualizado, lacuna em relacao
  a fonte, contradicao por gradacao de linguagem e numero sem procedencia.
  Quem verifica NUNCA e quem escreveu o documento nesta sessao - roda
  num subagente novo, sem o historico de edicao. So reporta achados; nunca
  corrige o documento sozinha.
user-invocable: true
---

# Verificar Coerencia de Documento

## Identidade

Skill de auditoria - le um documento inteiro com o olho de quem nunca o escreveu, procurando contradicoes que so existem na relacao entre trechos escritos em momentos diferentes. Nasceu de um caso real: um documento escrito em ~10 edicoes sucessivas acumulou contradicoes que o proprio autor, relendo a cada edicao, nunca viu. So apareceram numa leitura integral com intencao de auditar. Contexto e razao de existir em `.claude/rules/coerencia-documento.md`.

Nao escreve, nao corrige, nao decide o que fazer com o que encontrar. So encontra e relata.

## Pre-condicao obrigatoria - quem roda esta skill

```
SE quem vai executar esta skill e quem escreveu ou editou o documento nesta sessao:
  PARAR - nao rodar
  despachar via Agent tool, subagent_type "agente-sonnet", com esta skill anexada
  o prompt de despacho leva SO o caminho do documento - nao leva historico de
  edicao, nao leva a intencao de quem editou, nao leva resumo do que "deveria" dizer
SENAO (quem executa e um subagente novo sem contexto de autoria da sessao):
  seguir pro Passo 1
```

Motivo: quem escreveu ve o documento atraves da intencao que tinha em cada edicao. Vies de confirmacao apaga a contradicao antes dela ser notada. Um subagente que nunca viu o documento antes so tem o texto - e o texto e o unico lugar onde a contradicao mora de verdade.

## Passo 1 - Ler o documento inteiro, do inicio ao fim

```
SE o documento e maior do que cabe numa leitura confortavel:
  ler em blocos sequenciais, mas manter na cabeca um resumo do que cada secao
  anterior afirmou antes de seguir pra proxima - o Passo 2 cruza secoes distantes
SENAO:
  ler o documento inteiro de uma vez
```

Nao pular pro trecho "que interessa". A falha nao esta no trecho - esta na relacao entre dois trechos que ninguem comparou.

## Passo 2 - Aplicar os 9 checks

Rodar os 9 abaixo, nessa ordem, sobre o documento inteiro. Cada check produz zero ou mais achados. Um achado tem sempre: `tipo`, `localizacao_a` (secao/trecho 1), `localizacao_b` (secao/trecho 2, quando aplicavel), `citacao_a`, `citacao_b`, `por_que_e_falha` (1-2 frases).

### Check 1 - Contradicao entre secoes

```
SE duas secoes do documento afirmam coisas incompativeis sobre o MESMO assunto
   (uma diz que X precisa vir antes de Y; outra diz que Y ja aconteceu sem X,
   ou que a ordem foi invertida; uma recomenda A, outra recomenda o oposto de A):
  registrar achado tipo "contradicao" com as duas citacoes literais
SENAO:
  nenhum achado deste tipo
```

### Check 2 - Afirmacao refutada nao marcada

```
SE uma secao mais adiante no documento contem frase que nega, corrige ou invalida
   uma afirmacao de secao anterior (ex: "isso foi refutado", "descobrimos que nao
   e assim", "o oposto do que pensavamos"):
  a nota de superacao na afirmacao original conta como valida SOMENTE se:
    (a) aparece no mesmo paragrafo ou imediatamente apos a afirmacao original,
        dentro da mesma secao (ex: "[superado por ...]", "atualizado em ..."), OU
    (b) a propria afirmacao original contem referencia explicita apontando pra
        onde foi corrigida (ex: "ver correcao em [nome da secao]", link direto
        pra secao ou documento que resolve)
  uma lista de correcoes, secao de decisoes ou trecho distante no documento
  NAO conta como nota valida a menos que a afirmacao original aponte pra ela -
  o verificador nao infere conexao que o texto nao declara
  a afirmacao original tem nota valida pelo criterio acima?
    SE nao → registrar achado tipo "refutacao_nao_marcada"
    SE sim → nenhum achado
SENAO:
  nenhum achado deste tipo
```

### Check 3 - Status inconsistente da mesma coisa

```
SE a mesma entidade, decisao ou item nomeado aparece com rotulos de status
   diferentes em pontos diferentes do documento (ex: "validado" numa secao e
   "NAO validado" ou "em validacao" noutra; "aberto" e "fechado"; "em curso" e
   "resolvido") sem indicacao explicita de qual rotulo e o mais recente:
  registrar achado tipo "status_inconsistente" com as duas citacoes
SENAO:
  nenhum achado deste tipo
```

### Check 4 - Numero divergente para o mesmo conceito

```
SE o mesmo conceito, nomeado com o mesmo termo ou termo equivalente obvio
   (ex: "prazo de entrega", "custo por pedido", "lucro diario"), aparece com
   valores numericos DIFERENTES em pontos diferentes do documento, sem nota
   de reconciliacao entre os dois (explicando por que um substitui o outro,
   ou por que sao coisas diferentes apesar do nome parecido):
  registrar achado tipo "numero_divergente" com os dois valores e onde aparecem
SENAO:
  nenhum achado deste tipo
```

### Check 5 - Secao orfa

```
SE uma secao descreve um plano, caminho, decisao ou estrutura que NENHUMA outra
   parte do documento referencia, confirma como seguido, ou atualiza depois:
  essa secao contradiz ou fica desconectada do que as secoes seguintes realmente
  narram (ex: uma grade de blocos de abertura que a reuniao nao seguiu)?
    SE sim → registrar achado tipo "secao_orfa"
    SE a secao e claramente marcada como historico/descartada → nenhum achado
SENAO:
  nenhum achado deste tipo
```

### Check 6 - Frontmatter desatualizado

```
SE o documento tem frontmatter YAML (Data de Criacao, Ultima Atualizacao, tags, connects_to):
  a data de "Ultima Atualizacao" e anterior a conteudo que claramente foi editado depois dela?
    SE sim → registrar achado tipo "frontmatter_desatualizado"
  o corpo do documento cita ou depende de outro documento que NAO aparece em connects_to?
    conta como "citar ou depender" SOMENTE quando o corpo contem:
      (a) um path de arquivo completo (contem "/" ou extensao ".md"), OU
      (b) um nome de documento que bate com o titulo exato de um arquivo real do
          sistema, usado com funcao referencial. Funcao referencial e reconhecida
          por QUALQUER UMA das duas formas estruturais abaixo - nao depende de
          decorar uma lista fechada de verbos:
            - a referencia e PRECEDIDA por preposicao/expressao referencial
              ("ver", "conforme", "baseado em", "definido em", "segundo", "de
              acordo com", "com base em"), OU
            - a referencia e SEGUIDA imediatamente por um verbo conjugado + "que"
              formando oracao que atribui conteudo a ela - padrao "[documento]
              [verbo] que [afirmacao]" (ex: "usuario.md declara que Operacao e
              Execucao nao sobem para o humano", "o Caminho.md define que..."). O
              verbo em si pode ser qualquer um ("declara", "diz", "afirma",
              "estabelece", "aponta", "mostra" ou outro) - o que importa e a
              posicao estrutural (documento como sujeito + verbo + "que"), nao
              bater contra uma lista fechada de palavras
    mencao solta a nome de sistema, produto, pessoa ou conceito (ex: "o sistema",
    "o Caminho", "o humano decidiu") sem apontar documento especifico E sem o
    padrao estrutural acima NAO conta
    SE bate o criterio (a) ou (b) E o documento nao aparece em connects_to →
      registrar achado tipo "frontmatter_desatualizado"
SENAO (documento sem frontmatter aplicavel):
  nenhum achado deste tipo
```

### Check 7 - Lacuna em relacao a fonte

Este check so roda se a fonte primaria foi entregue ao verificador. Isso e
responsabilidade de quem despacha a skill, nao do verificador: quando existir
fonte primaria (transcript, audio, mensagem original, sessao que originou o
conteudo), incluir o caminho ou o conteudo dela junto ao despacho. Sem a fonte,
o check nao roda "por baixo dos panos" - ele e reportado como nao executado no
relatorio final, nunca pulado em silencio.

```
SE o verificador recebeu acesso a uma fonte primaria do documento (transcript,
   audio, mensagem original, outra sessao que originou o conteudo):
  existe algo relevante dito na fonte que NAO aparece capturado em nenhuma parte
  do documento?
    SE sim → registrar achado tipo "lacuna_fonte" com o trecho da fonte que ficou de fora
SENAO (verificador nao recebeu fonte primaria):
  pular este check e declarar explicitamente no relatorio final: "Check 7 nao
  executado - fonte primaria nao fornecida ao verificador"
```

### Check 8 - Contradicao por gradacao de linguagem

```
SE duas ou mais afirmacoes do documento tratam do MESMO fato ou metrica (mesmo
   termo ou termo equivalente obvio) em pontos diferentes:
  classificar a forca de cada afirmacao numa das 3 categorias:
    absoluta: usa termo categorico ("nunca", "sempre", "nenhum", "totalmente",
      "completamente", "zero", "todas", "nada")
    atenuada: usa termo que suaviza sem negar nem quantificar ("poucos", "quase
      nada", "parcialmente", "muito menos do que deveria", "algumas", "em parte")
    concreta: usa numero especifico, contagem ou percentual medido (ex: "1.101
      pedidos", "64 pecas", "12%")
  as afirmacoes sobre o mesmo fato caem em categorias DIFERENTES entre si (ex:
  absoluta + atenuada, absoluta + concreta, atenuada + concreta)?
    SE sim E nao ha nota reconciliando a diferenca (ex: momentos diferentes no
       tempo marcados explicitamente como "antes X, depois Y", ou escopos
       diferentes do mesmo fato explicitamente distinguidos) → registrar achado
       tipo "gradacao_inconsistente" com a citacao literal de cada afirmacao
    SE sim mas o documento reconcilia a diferenca explicitamente → nenhum achado
SENAO:
  nenhum achado deste tipo
```

### Check 9 - Numero sem procedencia

Nem todo numero pesa igual. Numero que MUDA uma decisao (prazo, comparacao que
define prejuizo/lucro, classificacao de algo como receita ou nao) precisa de
procedencia. Numero que so ILUSTRA um fato ja afirmado de outra forma (contagem
solta, ranking, "a mais usada") nao precisa - cobrar procedencia dele e ruido,
nao rigor. O criterio abaixo separa os dois casos por sinal textual mecanico,
sem depender de julgamento sobre "importancia" do numero.

```
SE uma frase apresenta numero especifico (contagem, valor monetario, percentual)
   como fato sobre resultado, metrica de negocio ou medicao (ex: "1.101 pedidos",
   "R$18.300 por mes", "64 pecas"):
  esse numero e estrutural do proprio documento (numeracao de lista, data, hora,
  referencia a secao/pagina, indice)?
    SE sim → nenhum achado - numero estrutural nao precisa procedencia
    SE nao → seguir verificacao

  classificar o numero como "que decide" ou "ilustrativo" checando os dois sinais
  na mesma frase ou no paragrafo imediatamente ao redor:
    sinal 1 - comparacao explicita: o numero e comparado a outro valor ou limiar
      usando termo de comparacao ("contra", "versus", "acima de", "abaixo de",
      "maior que", "menor que", "comparado a", "em vez de")
    sinal 2 - consequencia explicita: o numero esta ligado a uma acao, prazo,
      classificacao ou conclusao usando termo de consequencia ("decide", "define",
      "determina", "resulta em", "portanto", "logo", "por isso", "significa que",
      "conclui-se", "vira", "torna-se", "estabelece", "fixa", "conta como", "gera
      prejuizo", "gera lucro")
  algum dos dois sinais esta presente?
    SE nao (nenhum sinal) → numero "ilustrativo" → nenhum achado, mesmo sem
      indicacao de origem no texto
    SE sim (sinal 1 e/ou sinal 2) → numero "que decide" → e numero de
      resultado/metrica com peso de decisao → seguir verificacao de origem:
      a mesma frase ou o paragrafo imediatamente anterior/seguinte indica a
      origem do numero (ex: "segundo o painel X", "conforme Y", "medido em Z",
      "extraido de W", "informado por", nota "fonte: ...")?
        SE nao → registrar achado tipo "numero_sem_procedencia" com a citacao
          literal
        SE sim → nenhum achado
SENAO:
  nenhum achado deste tipo
```

## Passo 3 - Reportar

```
SE a lista de achados esta vazia:
  devolver: {"resultado": "aprovado", "achados": [], "checks_pulados": [...]}
SE a lista de achados tem 1 ou mais itens:
  devolver: {"resultado": "reprovado", "achados": [...], "checks_pulados": [...]}
  NAO editar o documento
  NAO decidir sozinho qual versao e a correta
  a decisao de qual trecho prevalece e de quem fechar o documento (o humano ou o agente principal
  com base no que foi combinado na conversa), nunca do verificador
```

## Backstops

```
SE o verificador sentir a tentacao de corrigir o documento em vez de so reportar:
  PARAR - esta skill e so-leitura; corrigir e trabalho de quem fecha o documento

SE o verificador for a mesma sessao/contexto que escreveu o documento:
  o resultado nao vale - redespachar num subagente novo antes de aceitar o relatorio

SE o documento nao tem contradicao nenhuma mas o verificador sentir duvida sobre
   se um achado e real ou forcado:
  so registrar achado com citacao literal dos dois trechos - se nao da pra citar
  os dois trechos literalmente, o achado nao esta fundamentado, nao registrar
```
