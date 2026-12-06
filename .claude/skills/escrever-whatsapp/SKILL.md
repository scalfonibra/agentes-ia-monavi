---
name: escrever-whatsapp
description: >-
  Ative quando o dono do agente pedir para escrever, rascunhar, responder ou formatar uma
  mensagem de WhatsApp. Frases típicas: 'escreve uma mensagem pra X', 'responde esse cliente',
  'avisa o time sobre Y', 'cobra o fornecedor', 'formata isso pro WhatsApp', 'manda um aviso
  pro grupo'. Ative também para lotes (várias mensagens em sequência). Ative quando o dono
  pedir para configurar ou ajustar o próprio jeito de escrever: 'configura minha skill de
  WhatsApp', 'ajusta meu perfil de WhatsApp', 'refaz as perguntas'. Na primeira vez, a skill
  faz perguntas curtas e monta o perfil do dono (tom, tratamento, emojis, tipos de destinatário).
  Depois escreve cada mensagem nesse perfil, já formatada para o WhatsApp. NÃO ative para
  e-mail, post de rede social, copy de anúncio ou texto que o dono já escreveu e só quer
  revisar (nesse caso, só ajustar). A skill escreve, não envia.
---

# Escrever WhatsApp

Esta skill escreve mensagens de WhatsApp com a cara do dono do agente, já formatadas para a tela do celular. Cada mensagem tem duas camadas. A primeira é a clareza: o motivo, a conclusão e uma ação concreta. A segunda é a proximidade: calor, energia e abertura para resposta. Só clareza vira mensagem fria. Só proximidade vira mensagem sem direção. As duas juntas fazem a pessoa entender o que fazer e querer fazer.

O que muda de dono para dono mora no arquivo `perfil.md`, nesta mesma pasta. A skill monta esse arquivo na primeira vez, com perguntas, e o lê antes de cada mensagem.

---

## Passo 0: Conferir o perfil

Sem perfil, a mensagem sai com a cara de um texto genérico. Por isso a configuração vem antes de qualquer rascunho.

```
SE o arquivo `perfil.md` NÃO existe nesta pasta:
  PARAR o pedido de mensagem
  avisar o dono em uma frase: "Antes da primeira mensagem, vou te fazer umas perguntas rápidas para escrever do seu jeito."
  ler `references/configuracao.md` e seguir o roteiro até gravar o `perfil.md`
  depois da configuração, voltar ao pedido original e seguir para o Passo 1
SE o dono pediu 'configura', 'ajusta meu perfil' ou 'refaz as perguntas':
  ler `references/configuracao.md` e seguir o roteiro no modo ajuste
  no modo ajuste, mostrar o perfil atual e perguntar só o que o dono quer mudar
SENÃO (perfil existe e o pedido é uma mensagem):
  ler `perfil.md` inteiro
  seguir para o Passo 1
```

---

## Passo 1: Identificar o contexto

Sem contexto, o tom sai errado. Destinatário errado gera tom errado. Objetivo errado gera ação errada. Urgência errada gera peso errado.

```
SE recebeu pedido de mensagem:
  identificar:
    destinatário: quem recebe (nome, função, relação com o dono)
    tipo de destinatário: o tipo do `perfil.md` que mais se parece com essa pessoa
    objetivo: o que a mensagem precisa causar (delegar, cobrar, informar, perguntar, fazer follow-up, avisar, vender, agradecer)
    urgência: imediato, planejamento ou lembrete
  SE o dono não deu algum desses itens e a falta muda a mensagem:
    perguntar só o que falta, em uma pergunta curta
  SENÃO:
    seguir com o que o dono passou
SENÃO:
  nenhuma ação necessária
```

### Passo 1b: Ler a conversa antes do rascunho

Rascunho escrito sem ler a conversa repete saudação, combinado e assunto que já foram ditos. A pessoa estranha e a mensagem perde força.

```
SE a mensagem vai para uma conversa que já existe (pessoa ou grupo):
  SE o agente tem acesso à conversa (conexão com o WhatsApp ou texto que o dono colou):
    ler as últimas 20 a 30 mensagens antes de escrever
  SENÃO:
    pedir ao dono: "Cola aqui as últimas mensagens dessa conversa, para eu não repetir o que já foi dito."
    SE o dono disser que não quer colar → seguir sem a conversa e avisar que a mensagem pode repetir algo
  anotar: o que foi dito por último, o que já foi combinado, a última saudação, pergunta da pessoa ainda sem resposta
  escrever como continuação dessa conversa:
    não repetir saudação, agradecimento ou combinado que já apareceu
    responder primeiro a pergunta pendente da pessoa, se houver
  ao entregar o rascunho, dizer em uma linha onde a conversa parou
SENÃO (primeira mensagem para essa pessoa):
  seguir com o contexto do Passo 1
```

---

## Passo 2: Calibrar o tom

O tom vem do `perfil.md`. A estrutura abaixo é a base. O perfil manda sempre que houver conflito.

```
SE o `perfil.md` tem o tipo de destinatário identificado no Passo 1:
  usar o tom, a abertura e o fechamento descritos nesse tipo
  usar o tratamento do perfil (você, tu, senhor, senhora)
  usar as expressões que o dono costuma usar e evitar as que ele nunca usa
SENÃO SE o destinatário não se encaixa em nenhum tipo do perfil:
  usar o tom base do perfil
  avisar o dono em uma linha: "Não tenho um tipo para essa pessoa. Usei o seu tom base. Quer que eu guarde um tipo novo?"
SENÃO:
  usar tom profissional-próximo: educado, direto, com calor

SE em qualquer tipo de destinatário:
  manter as duas camadas (clareza e proximidade)
  a proximidade vem da energia e da estrutura, não de gíria
  respeitar o nível de emoji do perfil
SENÃO:
  nenhuma ação necessária
```

---

## Passo 3: Estruturar e formatar

Mensagem sem estrutura vira bloco de texto que ninguém lê no celular. A formatação do WhatsApp é ferramenta de clareza. O negrito guia o olho, a quebra de linha dá respiro e a lista organiza vários itens.

```
SE escrevendo a mensagem:
  montar em 3 blocos:

  ABERTURA:
    saudação pessoal, no estilo do tipo de destinatário do perfil
    SE a pessoa já está no meio de uma conversa → não repetir saudação, entrar direto
    SE o perfil pede saudação por horário → usar bom dia, boa tarde ou boa noite conforme a hora local do dono

  CORPO:
    o motivo primeiro (por que está mandando isso)
    a ação ou o pedido em *negrito* (o que precisa acontecer)
    SE tem 2 ou mais itens (datas, valores, o que entrega) → usar lista
    SE tem um dado único que merece saltar → deixar em *negrito*, sem lista de um item só
    SE o objetivo é só informar, sem pedir nada → deixar claro, quando fizer sentido, que a pessoa não precisa fazer nada
    SE tem uma frase de tese ou virada, a frase que carrega o ponto da mensagem → destacar com citação (> texto), no máximo 1 por mensagem
    quebrar linha entre blocos de ideia, não entre toda frase:
      frase curta ligada à anterior fica na mesma linha
      bloco de ideia novo, ou parágrafo longo → pular linha

  FECHAMENTO:
    abertura para dúvidas ou próximo passo, no estilo do tipo de destinatário do perfil
    SE o perfil tem assinatura padrão → usar

  aplicar a formatação do WhatsApp conforme `references/formatacao-whatsapp.md`
  respeitar o tamanho que o perfil pede (curtas e picadas, médias ou longas)

SENÃO:
  nenhuma ação necessária
```

---

## Passo 4: Validar e entregar

```
SE a mensagem está pronta:
  conferir contra o perfil:
    contém palavra ou expressão da lista "nunca uso" do perfil? → reescrever
    contém travessão (—), traço médio (–) ou reticências em caractere único (…) E o perfil manda evitar? → trocar por ponto, dois-pontos, vírgula ou "..." conforme o caso
    o nível de emoji bate com o perfil? → se não, ajustar
    o tom bate com o tipo de destinatário? → se não, reformular
    tem regra do negócio no perfil que se aplica (ex.: não falar preço por mensagem)? → cumprir
  conferir a base:
    português correto, com todos os acentos
    se o objetivo era delegar ou cobrar, a ação está em *negrito*? → se não, adicionar
    o destinatário sabe exatamente o que fazer depois de ler? → se não, ajustar
  entregar a mensagem dentro de um bloco de código (a caixa de texto com fundo cinza e botão de copiar), para o dono copiar e colar direto no WhatsApp
  usar só a formatação que o WhatsApp renderiza: *negrito*, _itálico_, ~tachado~, > citação, - lista, 1. lista numerada
  não usar crases (monoespaço) dentro da mensagem, porque elas quebram o bloco de código da entrega
  SE o dono pediu mais de uma mensagem → entregar todas em sequência, cada uma com o destinatário identificado
  SE o dono ajustar tom ou conteúdo → absorver o ajuste e aplicar nas próximas mensagens da mesma conversa
  SE o ajuste parece uma preferência permanente do dono → perguntar: "Quer que eu guarde isso no seu perfil?" e, se ele disser sim, gravar no `perfil.md`
SENÃO:
  nenhuma ação necessária
```

---

## Regra de segurança: quem envia é o dono

A skill escreve e entrega o texto ao dono. Quem manda é o dono. Toda mensagem passa por ele antes de sair, porque mensagem enviada não tem desfazer.

```
SE a mensagem está pronta:
  mostrar ao dono e esperar a aprovação
  SE o agente tem, por outra skill, uma conexão que envia mensagem de WhatsApp:
    esta skill não usa essa conexão por conta própria
    só enviar se o dono disser, na conversa, que pode enviar
    a aprovação vale para aquela mensagem, não para as próximas
  SE o dono pedir ajuste → ajustar e mostrar de novo
SENÃO:
  seguir
```

---

*Skill do Club. by Dellamarque. Seu perfil fica em `perfil.md`, nesta pasta. Se você atualizar a skill com uma versão nova, guarde o seu `perfil.md` antes e coloque de volta depois.*
