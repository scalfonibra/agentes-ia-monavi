---
tags: club, skill, whatsapp, mensagem, formatacao, instalacao, aluno
Data de Criacao: 2026-11-23
Ultima Atualizacao: 2026-11-23
connects_to:
  - {doc: 'SKILL.md', why: 'Define o processo que o agente segue depois de instalado'}
  - {doc: 'references/configuracao.md', why: 'Traz as perguntas que montam o seu perfil'}
---

SE instalar a skill Escrever WhatsApp no seu agente, OU quiser mudar o seu jeito de escrever depois:
  ler este guia antes de usar a skill
SENÃO:
  nenhuma ação necessária

> Escopo: instalação e uso da skill Escrever WhatsApp para alunos do Club | não cobre o envio automático de mensagens nem a conexão do agente com o WhatsApp.

# Escrever WhatsApp

Essa skill faz o seu agente escrever mensagens de WhatsApp com a **sua cara**, já formatadas para o celular: negrito no que importa, listas, respiro entre as ideias e uma ação clara para quem lê.

Na primeira vez, o agente faz umas perguntas rápidas sobre você e o seu negócio. Com as respostas, ele monta o seu perfil. A partir daí, cada mensagem sai no seu tom, com o seu tratamento, os seus emojis e as suas regras.

## O que ela faz

- escreve mensagem para cliente, equipe, fornecedor, grupo ou qualquer pessoa, no tom certo para cada um;
- formata do jeito que o WhatsApp mostra bem: negrito, itálico, lista, citação e quebra de linha;
- lê a conversa antes de escrever, para não repetir saudação nem o que já foi combinado (se o agente não enxerga a conversa, ele pede para você colar as últimas mensagens);
- guarda o seu jeito de escrever em um arquivo (`perfil.md`) que você pode ajustar quando quiser;
- entrega a mensagem pronta numa caixa de texto com botão de copiar, para você colar direto no WhatsApp.

## O que ela não faz

Ela **não envia** nada sozinha. Toda mensagem passa por você antes de sair. Por que: mensagem enviada não tem desfazer.

## Como instalar

1. Descompacte o arquivo `.zip` que você baixou. Aparece a pasta `escrever-whatsapp`.
2. Abra o seu agente (Claude, Codex ou outro) no seu computador ou na sua VPS.
3. Copie e cole este pedido:

   `Instale a pasta escrever-whatsapp, que está em [CAMINHO DA PASTA], na pasta de skills do meu agente. Depois leia o SKILL.md e o references/configuracao.md dela e faça a configuração comigo: me faça as perguntas, no máximo 3 por vez, e crie o meu perfil.md. Não envie nenhuma mensagem sem eu aprovar.`

4. Troque `[CAMINHO DA PASTA]` pelo lugar onde a pasta está. Por exemplo, a pasta Downloads fica em `/Users/seunome/Downloads` no Mac e em `C:\Users\seunome\Downloads` no Windows.
5. O agente pode pedir permissão para copiar a pasta. Clique em **Permitir**.
6. Responda às perguntas. Se não souber uma resposta, diga "pode ser" e ele usa a sugestão.

Se você não souber qual é a pasta de skills do seu agente, não tente adivinhar. O pedido acima já manda o próprio agente escolher o lugar certo.

Se, depois de instalada, o agente não reconhecer a skill, feche o agente e abra de novo.

## Como usar

Depois da configuração, é só pedir. Por exemplo:

- `Escreve uma mensagem para a Paula avisando que o pedido saiu para entrega.`
- `Responde esse cliente que reclamou do atraso. A conversa está aqui: [cole].`
- `Avisa a equipe que a reunião de amanhã mudou para as 15h.`
- `Faz 3 mensagens de cobrança para fornecedores que atrasaram a entrega.`

## Como mudar o seu perfil

Diga uma destas frases:

- `Ajusta meu perfil de WhatsApp.`
- `Refaz as perguntas da skill de WhatsApp.`
- `Guarda isso no meu perfil.` (depois de você corrigir uma mensagem do jeito que sempre quer)

Você também pode abrir o arquivo `perfil.md`, dentro da pasta da skill, e editar na mão. É um texto simples.

## O que você precisa

- um agente de IA instalado e funcionando no seu computador ou VPS;
- nada mais. Não precisa de chave, senha nem conexão com o WhatsApp.

> A skill não guarda senha, token nem chave. O seu perfil fica só na pasta da skill, no computador ou na VPS onde o seu agente roda. Se você atualizar a skill com uma versão nova, guarde o `perfil.md` antes e coloque de volta depois.

---

*Construída para o Club. by Dellamarque.*
