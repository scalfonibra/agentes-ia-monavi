---
tags: club, meta-ads, mcp, api, conexao, guia, aluno
Data de Criacao: 2026-11-23
Ultima Atualizacao: 2026-11-30
connects_to:
  - {doc: 'LEIA-ME.md', why: 'O guia geral do pacote'}
---

SE conectar o seu agente à Meta antes de usar o pacote Trafego IA:
  seguir este guia
SENÃO:
  nenhuma ação necessária

> Escopo: como conectar o agente à conta de anúncios pelo MCP oficial da Meta (caminho principal) ou pela API (reserva) | não cobre o uso das skills (ver LEIA-ME).

# Conectar o seu agente à Meta

Existem dois caminhos. Use o **MCP oficial da Meta**: é mais simples, não precisa de token e foi o que testamos.

## Caminho 1: MCP oficial da Meta (recomendado)

A própria Meta oferece esse conector, no endereço `https://mcp.facebook.com/ads`.

### No Claude Code (testado)

1. No terminal, rode:

```bash
claude mcp add --transport http --scope user meta-ads-oficial https://mcp.facebook.com/ads
```

   O `--scope user` faz a conexão valer em qualquer pasta, e as rotinas precisam disso. Nosso teste usou `--scope local`; a opção `user` ainda não foi testada por nós. Se você já conectou antes, rode este comando e faça o login de novo.

2. Confira. O status deve aparecer como "Needs authentication":

```bash
claude mcp list
```

3. Faça o login:
   - Computador com navegador: `claude mcp login meta-ads-oficial`. O navegador abre sozinho.
   - VPS ou servidor sem navegador: `claude mcp login --no-browser meta-ads-oficial`.

4. Abra o link que aparecer, entre com o Facebook que tem acesso aos anúncios e aprove.
5. Só na VPS: no fim, o navegador mostra uma página de erro. É normal. Copie o endereço inteiro da barra do navegador (começa com `http://127.0.0.1:` e tem `?code=`) e cole no terminal, na linha "Or paste the redirect URL here". Aperte Enter.
6. Deve aparecer `Authenticated with "meta-ads-oficial"`. Confira com `claude mcp list`: o status deve ser "Connected".
7. **Feche o agente e abra de novo.** Sessão que já estava aberta não enxerga a conexão nova.
8. Teste só de leitura. Peça ao agente: `Use o meta-ads-oficial e liste minhas contas de anúncio. Não crie nem altere nada.`

### No Codex (não testado)

```bash
codex mcp add meta-ads --url https://mcp.facebook.com/ads
```

Se o login não abrir sozinho: `codex mcp login meta-ads`.

### No Claude Desktop (não testado)

Settings, Connectors, Add custom connector. Nome: `Meta Ads`. Endereço: `https://mcp.facebook.com/ads`. Clique em Connect e entre com o Facebook.

## Cuidados

- A tela de login da Meta pede permissões amplas, inclusive para criar e editar anúncios. Isso é normal: é o que permite o agente subir campanha.
- O agente enxerga **todas** as contas que o seu login enxerga. Se a Meta deixar escolher as contas no login, marque só as que você vai usar.
- O link de login e o endereço de retorno valem uma vez e dão acesso à conta. Não mande para ninguém nem cole em grupo.

## Se der erro

| Erro | O que significa | O que fazer |
|---|---|---|
| "not enabled for the Ads MCP" | A Meta ainda não liberou a sua conta para o MCP | Esperar, ou usar o Caminho 2 |
| Código vencido ao colar o endereço | O código vale pouco tempo | Rodar o login de novo |
| Ferramentas não aparecem | A sessão foi aberta antes da conexão | Fechar e abrir o agente |
| Anúncio de mensagem recusado | A página não tem WhatsApp Business ligado | Ligar o WhatsApp Business à página no Facebook |

## Caminho 2: API (reserva)

Use só se a Meta não liberar o MCP para a sua conta.

1. No Gerenciador de Negócios, vá em Configurações, Usuários do sistema, e crie um usuário do sistema.
2. Dê a ele acesso à conta de anúncios do cliente.
3. Gere um token com as permissões `ads_read` e `ads_management`, sem data para expirar. O token aparece uma vez só: guarde num lugar seguro.
4. Coloque o token numa variável chamada `META_ACCESS_TOKEN` no computador ou VPS do agente. Nunca dentro de um arquivo do pacote.
5. Na primeira vez que rodar a skill `iniciar-trabalho-de-trafego`, diga que a conexão é por API.
