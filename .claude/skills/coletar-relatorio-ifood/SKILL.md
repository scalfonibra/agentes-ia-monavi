---
name: coletar-relatorio-ifood
description: >-
  Ative quando o dono ou gestor da loja pedir os numeros do iFood: relatorio de
  performance, fechamento do mes, faturamento, pedidos, ticket medio, novos
  clientes, conversao do cardapio, promocoes, anuncios, repasse financeiro ou
  disponibilidade da loja. Frases tipicas: "puxa o relatorio do iFood",
  "fecha o mes da loja", "quanto vendi no iFood em julho", "como foi a conversao
  do cardapio", "quanto gastei de anuncio e quanto voltou", "quanto o iFood me
  repassou", "compara com o mes passado". Ative tambem quando outra tarefa
  precisar dos numeros do iFood como base (relatorio pro cliente, analise de
  desempenho, decisao de investimento em anuncio). A skill usa o navegador com a
  conta do proprio usuario, para no login e aguarda a pessoa, seleciona a loja,
  aplica o periodo e coleta area por area. NAO ative para: mexer no cardapio,
  criar promocao ou anuncio, responder avaliacao, alterar qualquer coisa dentro
  do iFood — esta skill so le e organiza numero.
---

# Coletar Relatorio iFood

## Por que existe

Puxar o relatorio do iFood na mao custa meia hora e sai diferente toda vez: cada tela do portal tem filtro proprio, o mesmo indicador aparece com nome diferente em lugares diferentes, e alguns numeros so existem em relatorio exportado. Sem um caminho fixo, o agente redescobre o menu inteiro a cada coleta, erra o periodo em uma das areas e entrega numero que nao fecha.

Esta skill fixa o caminho ja mapeado na navegacao real do portal: qual rota abrir, qual filtro aplicar, qual campo vale e qual calculo e derivado. A loja e o periodo sao parametros — o resto ja esta resolvido.

## Antes de comecar

```
SE o pedido chegou sem loja ou sem periodo definido:
  perguntar antes de abrir o navegador:
    nome ou codigo da loja
    mes ou intervalo de datas
    se e mes fechado ou periodo personalizado
SENAO:
  seguir
```

```
SE o navegador abrir na tela de login, senha, codigo de verificacao ou confirmacao:
  parar e avisar a pessoa que ela precisa entrar
  aguardar sem preencher nada
  retomar so quando o portal mostrar a tela "Escolher loja" ou o painel ja autenticado
SENAO (portal ja autenticado):
  seguir
```

Leia [procedimento-coleta.md](references/procedimento-coleta.md) antes da primeira coleta, e sempre que uma rota, filtro ou nome de campo precisar ser conferido.

## Processo

Ordem otimizada — evita refazer filtro e reabrir menu.

**1. Entrar e escolher a loja.** Abrir `https://portal.ifood.com.br/`, buscar a loja pelo nome ou codigo no campo de busca e confirmar no cabecalho que a loja aberta e a pedida.

```
SE a busca devolver mais de uma loja parecida:
  conferir nome, endereco e codigo antes de escolher
  na duvida, perguntar a pessoa qual e a certa
SENAO:
  seguir
```

**2. Aplicar o periodo.** Em Analise → Desempenho → Vendas, abrir Filtros, escolher mes fechado (ou o intervalo pedido), manter o canal **App e Site iFood** e aplicar.

```
SE mudar de area dentro do portal:
  conferir de novo o periodo aplicado naquela tela
  as telas nao compartilham o mesmo filtro por padrao
SENAO:
  seguir
```

**3. Coletar Vendas.** Faturamento, pedidos, ticket medio, novos clientes e as variacoes exibidas.

**4. Coletar conversao do cardapio.** Exportar o relatorio de funil de conversao com o intervalo do periodo e ler visitas, sacola e taxa de conversao.

**5. Coletar Operacao.** Chamados, cancelamentos e tempo com a loja aberta, com as variacoes.

**6. Coletar Promocoes.** Quanto a loja investiu e quanto voltou.

**7. Coletar Anuncios.** Investimento, retorno por real investido, vendas, pedidos, novos clientes e visitas vindos de anuncio.

**8. Coletar Financeiro.** Valor das vendas, total faturado e o que o iFood repassou no mes.

**9. Verificar alertas.** Conferir as acoes preventivas da loja.

**10. Conferir e entregar.** Rodar o checklist final do procedimento antes de mostrar qualquer numero.

## Regras de coleta

```
SE o campo existe direto no painel do iFood:
  usar o valor do painel
SENAO (o campo so existe como derivado):
  calcular pela formula desta skill e avisar que o numero e calculado

SE o numero do painel divergir do numero do relatorio exportado:
  registrar as duas versoes com a origem de cada uma
  nao escolher uma em silencio
SENAO:
  seguir

SE algum dado nao aparecer no periodo pedido:
  registrar como ausente
  nao preencher com estimativa
SENAO:
  seguir
```

Calculos derivados:

- `clientes recorrentes = pedidos totais - novos clientes`
- `% de novos = novos clientes / (novos clientes + clientes recorrentes) x 100`
- `% investido em anuncios = total investido / vendas via anuncios x 100`
- `% de repasse = total faturamento / valor das vendas x 100`

## Onde cada numero mora

| Area | Endereco no portal |
|---|---|
| Vendas | `/performance-v2/sales?period=MONTH` |
| Operacao | `/performance-v2/operation?period=MONTH` |
| Promocoes | `/performance-v2/marketing?period=MONTH` |
| Conversao do cardapio (exportado) | `/reports-for-merchant` |
| Anuncios | `/ads` |
| Financeiro | `/revenue/billaas/home` |
| Alertas da loja | `/preventive-actions` |

## Entrega

Devolver os numeros organizados por bloco (vendas, clientes, conversao, operacao, promocoes, anuncios, financeiro), com o periodo e o nome da loja no topo, e uma lista curta do que ficou ausente ou divergente. Deixar o navegador na loja e no periodo coletados, caso a conversa continue.

## Limites

**Cobre:** coletar e organizar os indicadores de performance de uma loja no iFood, por periodo, com a conta do proprio usuario.

**NAO cobre:**
- Alterar qualquer coisa no iFood (cardapio, preco, promocao, anuncio, resposta de avaliacao).
- Coleta de varias lojas na mesma rodada — uma loja por vez, cada uma com sua confirmacao.
- Analise estrategica ou decisao de investimento — a skill entrega o numero; a leitura e outro trabalho.
- Outras plataformas de delivery.

## Backstops

```
SE a conta tiver varias lojas:
  nunca assumir a loja que ja estava aberta
  confirmar o codigo da loja no cabecalho antes de coletar o primeiro numero

SE o relatorio exportado ainda estiver processando:
  aguardar o status ficar disponivel antes de baixar
  nao substituir por numero aproximado de outra tela

SE a pessoa pedir um periodo que ainda esta correndo (mes em aberto):
  coletar mesmo assim, mas avisar no topo que o periodo esta incompleto

SE aparecer pedido de senha, codigo ou confirmacao no meio da coleta:
  parar e devolver o controle pra pessoa
  nunca preencher dado de acesso em nome dela
```
