---
tags: club, skill, ifood, relatorio, navegador, delivery
Data de Criacao: 2026-08-03
Ultima Atualizacao: 2026-08-03
connects_to:
  - {doc: 'SKILL.md', why: 'Define o processo que esta skill executa'}
  - {doc: 'procedimento-coleta.md', why: 'Traz o caminho detalhado de cada tela do portal do iFood'}
---

SE instalar a skill Coletar Relatorio iFood no seu agente:
  ler este guia antes de usar
SENAO:
  nenhuma acao necessaria

> Escopo: instalacao, uso e adaptacao da skill Coletar Relatorio iFood pelos alunos do Club | nao cobre analise dos numeros nem alteracao de nada dentro do iFood.

# Coletar Relatorio iFood

Essa skill faz o seu agente entrar no portal do iFood pelo seu navegador, escolher a loja, aplicar o periodo e puxar os numeros da operacao — vendas, clientes, conversao, promocoes, anuncios, financeiro e operacao — organizados pra voce.

Voce nao entrega senha pra ninguem. Quem faz o login e voce, no seu navegador. O agente so opera a tela depois que voce ja entrou.

## Como instalar

1. Descompacte este arquivo.
2. Coloque a pasta `coletar-relatorio-ifood/` dentro da pasta de skills do agente que voce usa.
3. Abra o seu agente e peca: `puxa o relatorio do iFood da minha loja`.

Se voce nao souber qual e a pasta de skills, nao tente adivinhar. Peca ao proprio agente pra instalar a pasta descompactada no lugar certo.

## O que voce precisa

- O seu agente conectado ao navegador — e a mesma conexao que a gente montou ao vivo no encontro. Sem ela o agente nao consegue abrir o portal.
- A sua conta do iFood (Portal do Parceiro) e o login feito por voce quando a tela pedir.
- O nome ou o codigo da loja e o periodo que voce quer.

## Como usar

Diga a loja e o periodo. Por exemplo:

- `Puxa o relatorio da loja X de julho.`
- `Fecha o mes passado da minha loja e me mostra faturamento, pedidos e ticket medio.`
- `Quanto eu investi em anuncio no mes e quanto voltou?`
- `Como ficou a conversao do cardapio nos ultimos 30 dias?`

O agente para sozinho quando a tela pedir login, senha ou codigo. Voce entra, ele continua de onde parou.

## O que ela faz

- entra na loja certa e confirma o codigo antes de coletar qualquer numero;
- aplica o periodo em cada area (as telas do iFood nao compartilham o mesmo filtro);
- coleta vendas, novos clientes, conversao do cardapio, operacao, promocoes, anuncios e financeiro;
- calcula o que o painel nao entrega pronto (clientes recorrentes, percentual de novos, percentual investido em anuncio, percentual de repasse);
- avisa o que ficou faltando ou divergente, em vez de arredondar em silencio.

## Adapte pra sua realidade

Essa e a versao base, montada ao vivo com a navegacao real do portal. Cada operacao olha pra um numero diferente — quem vive de anuncio olha retorno por real investido, quem esta apertando margem olha repasse e ticket.

Abra o `SKILL.md` e o `references/procedimento-coleta.md` e mexa a vontade: tire a area que voce nao usa, acrescente o indicador que importa pra voce, mude a ordem da entrega. E o seu agente — a skill e ponto de partida, nao camisa de forca.

> Se o iFood mudar o nome de um botao ou de uma tela, peca ao seu agente pra atualizar o `procedimento-coleta.md` com o caminho novo. E assim que a skill se mantem viva.

---

*Construida ao vivo no Club. by Dellamarque.*
