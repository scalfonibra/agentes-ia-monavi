# Tipos, posts, estrutura e gravacao (subir-campanha-meta-ads)

Detalhe de apoio ao SKILL.md. Numeros e regras ficam em `../../operar-meta-ads/references/regras-de-trafego.md`. Chamadas e campos ficam em `conexao-mcp.md` e `conexao-api.md` da mesma pasta.

## Posts

```
Origem: midias do Instagram do cliente (meta.instagram_id), da mais nova para a mais antiga.
SE a lista vem paginada → paginar ate juntar candidatos suficientes ou acabar a lista.
SE o post e video curto (reel) com musica protegida e a Meta recusa como anuncio:
  pular, registrar o motivo, pegar o proximo candidato
  (armadilha conhecida; ver armadilhas.md)
post_resumo = o que e, em palavras simples, em portugues, ate ~6 palavras (entra no nome do anuncio; padrao em nomes.md)
post_id = id da midia no Instagram, como a Meta devolve
```

## Divisao de verba: o que cada caso pode ter

```
SE negocio.tipo = encomenda ou os_dois E verba.divisao tem fatia em mensagem:
  compra e mensagem rodam; cada uma com a fatia do caso
SE verba mensal abaixo de 1.000 reais:
  a divisao do caso ja diz o que roda (so mensagem, ou so engajamento e seguidor, na proporcao 67 e 33)
  esta skill nao decide isso: so le o caso
SE a soma das fatias nao fecha 1:
  nao subir; registrar "divisao invalida no caso"
Pixel `0`, `null` ou vazio = sem pixel (compra nao sobe).
```

## Entrada do historico (historico.md)

```
## AAAA-MM-DD - Subida da semana
- Compra: N anuncios (posts: resumo 1, resumo 2, ...). Verba por criativo: R$ X/semana (verba semanal do tipo / 3, nunca abaixo do piso). Total de cada conjunto: R$ Y, ate AAAA-MM-DD (segunda)
- Mensagem: ...
- Seguidor: N anuncios no conjunto <nome> (novo, R$ X por dia | conjunto ativo, verba sem mudanca)
- Engajamento: N anuncios no conjunto <nome> (novo, R$ X por dia | conjunto ativo, verba sem mudanca) (sazonais: resumo ate AAAA-MM-DD)
- Publico, nome e raio: <tipo> - conjunto "<nome>" (id <adset_id>), publicos <nomes>, raio <n> km; por que: <fonte e motivo>
- Nao subiu: <tipo> - <motivo>
- Avisos: <pixel, sem WhatsApp, sem endereco de compra, menos de 3 posts, reprovado com motivo da Meta, lista ausente, reels recusado, teto mensal, seguidor ou mensagem recusados>
```

## Checklist da conferencia por leitura (Passo 7)

Por peca, conferir o que o Passo 6 mandou criar:

- Campanha: nome `<Cliente> | <Tipo> | <DD-MM da leva>` (nomes.md), objetivo do tipo (mensagem: `OUTCOME_ENGAGEMENT` no MCP), status (pausada ou rascunho), sem orcamento de campanha.
- Conjunto: orcamento (centavos; compra e mensagem: um anuncio por conjunto, total = diaria x dias cobertos, data de fim na segunda, horario programado; engajamento e seguidor: conjunto com varios anuncios, diario, sem data de fim), destino e evento de otimizacao, posicionamento (`facebook_reels` no MCP), local e raio (latitude, longitude, raio), publico Advantage, lista de referencia (se existe), pixel (compra), status.
- Anuncio: nome (nomes.md), conjunto certo, post certo, perfil do Instagram, destino, status. SE o caso tem pixel: `tracking_specs` com o pixel em TODO anuncio, dos quatro tipos; sem isso nao ativar. Em compra o pixel esta tambem no conjunto.

SE a leitura de um campo nao esta disponivel pelo caminho escolhido (MCP ou API):
  registrar "LACUNA: campo X nao conferido por leitura" e dizer qual caminho fecharia, em vez de dizer "conferido".
