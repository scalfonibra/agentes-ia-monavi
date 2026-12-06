# Configuração do perfil

> Escopo: o roteiro de perguntas que monta o `perfil.md` do dono do agente, e como testar o resultado | não cobre a escrita das mensagens (ver `SKILL.md`) nem a sintaxe do WhatsApp (ver `formatacao-whatsapp.md`).

Este roteiro roda na primeira vez que a skill é usada, e de novo quando o dono pede ajuste. O resultado é o arquivo `perfil.md`, gravado na pasta da skill (a mesma pasta do `SKILL.md`).

Quem responde é o dono do negócio, que muitas vezes não é técnico. Por isso a conversa usa linguagem simples, sem termo de tecnologia.

## Regras da conversa

```
SE conduzindo a configuração:
  fazer no máximo 3 perguntas por mensagem
  em cada pergunta, dar uma sugestão de resposta que o dono pode aceitar com "pode ser"
  SE o dono responder "tanto faz", "não sei" ou "você escolhe" → usar a sugestão e seguir
  SE o dono escrever uma resposta longa que já cobre perguntas seguintes → não perguntar de novo, aproveitar
  não pedir senha, token, chave ou dado de acesso de nada
  não explicar como a skill funciona por dentro; só perguntar e avançar
SENÃO:
  nenhuma ação necessária
```

## Bloco 1: Você e o seu negócio

Perguntar:

1. Com que nome você assina as mensagens? (Nome ou apelido. Exemplo: "Carlos", "Dona Ana".)
2. Qual é o seu negócio, em uma frase? (Exemplo: "hamburgueria com delivery no bairro X".)
3. Como você trata as pessoas: "você", "tu" ou "senhor/senhora"? Sugestão: "você".

## Bloco 2: Quem recebe as suas mensagens

Perguntar:

1. Para quem você mais escreve no WhatsApp? Pode marcar vários: clientes, equipe, fornecedores, parceiros, grupo de clientes, família, outro.
2. Para cada um que você marcou: como é a relação? Mais solta ou mais séria? Sugestão: equipe e família mais solto, cliente e fornecedor mais cordial e direto.

Para cada tipo marcado, o agente define sozinho, com a sugestão do dono, três coisas: o tom, uma abertura típica e um fechamento típico. Depois mostra esse resumo ao dono e pergunta: "Está certo?"

## Bloco 3: O seu jeito de escrever

Esse bloco é o que mais muda o resultado. Mensagem real vale mais que descrição.

Perguntar:

1. Cola aqui de 3 a 5 mensagens que VOCÊ já mandou no WhatsApp e gostou de como ficaram. (Se não quiser colar, tudo bem. Eu pergunto o jeito em palavras.)
2. Você usa emoji? Nunca, poucos ou bastante? Quais?
3. Suas mensagens são curtas e picadas, médias ou longas? Sugestão: curtas e picadas, que é o que funciona melhor no celular.

```
SE o dono colou mensagens reais:
  ler todas e anotar, sem inventar:
    tamanho médio das mensagens
    como começam e como terminam
    expressões que se repetem
    uso de emoji (quais e onde)
    nível de formalidade
    como a pessoa trata o destinatário
  mostrar o que encontrou em 4 ou 5 linhas e perguntar: "Isso é a sua cara?"
SENÃO:
  perguntar em palavras:
    "Cite 3 expressões que você usa muito."
    "Cite 3 palavras ou gírias que você NUNCA usaria."
```

## Bloco 4: Formatação

Perguntar:

1. Você quer negrito para destacar o que é importante, listas quando tiver vários itens e citação para a frase principal? Sugestão: sim, com moderação.
2. Quer que eu evite travessão (—), traço médio (–) e reticências em caractere único (…)? Sugestão: sim. Por que: eles quebram a leitura no celular e fazem o texto parecer feito por máquina.
3. Quer saudação pelo horário (bom dia, boa tarde, boa noite)? Sugestão: sim.

## Bloco 5: Regras do seu negócio (opcional)

Perguntar:

1. Existe algo que você NUNCA quer que eu escreva em uma mensagem? (Exemplos: preço sem confirmar com você, prometer prazo, falar mal de concorrente.)
2. Existe algo que SEMPRE deve aparecer em certas mensagens? (Exemplos: link do cardápio, horário de funcionamento, aviso de "responderemos em até 1 hora".)
3. Quer uma frase final padrão, antes do seu nome? (Exemplo: "Um abraço". O seu nome eu já tenho do Bloco 1.)

## Gravar o perfil

```
SE as respostas dos 5 blocos estão completas (ou o dono aceitou as sugestões):
  ler `references/modelo-de-perfil.md`
  criar o arquivo `perfil.md` na pasta da skill, preenchendo cada campo com a resposta do dono
  SE um campo ficou sem resposta → preencher com a sugestão e marcar "(sugestão, não confirmado)"
  o campo "Tom base" não tem pergunta própria: resumir em uma frase o jeito geral do dono, a partir do Bloco 3, e confirmar no teste final
  o campo "Nível de formalidade" também vem do Bloco 3: classificar como informal, médio ou formal, a partir das mensagens coladas ou da descrição do dono
  não inventar frase, expressão ou regra que o dono não disse
SE já existe um `perfil.md` (modo ajuste):
  copiar o atual para `perfil.anterior.md` na mesma pasta
  alterar só os campos que o dono quis mudar
SENÃO:
  nenhuma ação necessária
```

## Teste final

O perfil só está bom quando o dono se reconhece na primeira mensagem. Por isso a configuração termina com um teste.

```
SE o `perfil.md` foi gravado:
  escolher o tipo de destinatário mais comum do dono
  escrever uma mensagem de exemplo, de um assunto simples do negócio dele (exemplo: avisar um cliente que o pedido saiu para entrega)
  mostrar em bloco de código e perguntar: "Está com a sua cara? O que eu mudo?"
  ENQUANTO o dono pedir ajuste (no máximo 3 rodadas):
    ajustar a mensagem
    SE o ajuste é uma preferência permanente → gravar no `perfil.md`
  ao terminar, dizer em uma frase: "Pronto. Seu perfil está salvo. Agora é só pedir: escreve uma mensagem para [pessoa] sobre [assunto]."
SENÃO:
  nenhuma ação necessária
```
