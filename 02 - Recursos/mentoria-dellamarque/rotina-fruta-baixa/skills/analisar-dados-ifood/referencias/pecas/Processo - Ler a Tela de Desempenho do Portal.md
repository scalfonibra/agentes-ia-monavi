SE a rotina ou a skill vai coletar numero no Portal do Parceiro, citar tela, relatorio ou caminho de menu, ou o aluno pede um dado que o iFood talvez nao publique:
  consultar este documento junto com o Mapa dos Dados do Portal iFood
SENAO:
  nenhuma acao necessaria

> Escopo: ordem de leitura do portal, o que fazer quando o dado nao existe ou as fontes divergem, e o que so a pesquisa web descreve | NAO repete o inventario de telas, os caminhos testados, os periodos nem a lista do que o portal nao mostra: isso mora no Mapa dos Dados do Portal iFood (B - Base do Projeto - Rotina de Fruta Baixa). NAO cobre o diagnostico do funil.

# Processo - Ler a Tela de Desempenho do Portal

**Objetivo:** reunir, com data, os numeros semanais da loja que a analise de fruta baixa usa.

**Fonte de verdade:** o Mapa dos Dados (telas reais de uma conta, 25 e 26-11-2026). Onde pagina do iFood ou pesquisa web divergem da tela, vale a tela. A conta do aluno pode mostrar outra coisa.

## Quem decide

```
SE for coletar dado no portal:
  mostrar ao aluno o que vai coletar -> esperar o sim
  na coleta, so ler
SE for criar, ativar, pausar, apagar ou mudar promocao, cupom, campanha, anuncio, cardapio, preco ou configuracao:
  o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood
SENAO:
  nao tocar em botao que altera a loja ("Pausar", "Criar promocao", "Sempre participar", "Opcoes do anuncio")
```

## Passos

Caminho, dados e periodos de cada linha: secao "Tabela de dados" do Mapa.

1. Escolher a loja certa e o periodo. Guardar o periodo escrito em cada tela junto com o numero, porque o botao do filtro pode mostrar outro.
2. Desempenho > Cardapio: funil "Sua loja", funil "Concorrencia", itens e complementos.
3. Desempenho > Vendas: total, valor, ticket, clientes novos, horarios, dias e pagamentos.
4. Desempenho > Operacao e Negociacoes: cancelamento, chamados, atrasos, tempo aberto, problemas depois da entrega.
5. Desempenho > Marketing: resultado total e por promocao. O retorno e em venda, nao em lucro. Entrar ou sair: Processo - Promocoes e Cupons Entrar Medir e Sair.
6. Desempenho > Clientes: raio de entrega e perfil (contagem, sem nomes). O perfil compara dois dias: anotar os dois. Acao por publico: Processo - Cliente Novo Recorrente e Recuperado.
7. Desempenho > Logistica: filtro proprio. Em loja sem logistica do iFood, pode vir zerada.
8. Conforme a pergunta: Super, Avaliacoes, Todas as promocoes, Minhas promocoes, Anuncios, Acoes preventivas.
9. Guardar a medida da semana com data. SE usar "Exportar" ou exportar relatorio (gera arquivo; formato nao testado): o aluno decide antes.

SE uma queda de rede ou da extensao interromper a leitura: repetir o comando antes de desistir (Mapa, "Bloqueios e captcha").

## Telas que so a pesquisa web descreve (nao afirmar como fato)

| Tela | Onde | O que mostraria | Confirmacao |
|---|---|---|---|
| Central de Crescimento | aba de promocoes do Portal ou menu principal do app (rotas nao reconciliadas) | faturamento, ticket, clientes novos e recorrentes, impacto de campanhas e anuncios, dias e horas de venda, pratos ou combos que puxam pedido, regioes que respondem ao anuncio; evolucao mes a mes com comparacao | parcial (pagina de 27-10-2025, atualizada 28-10-2025). Sem linha no Mapa; as conferencias de 25 e 26-11-2026 escrevem os caminhos "menu Central de Crescimento > Minhas promocoes" e "> Anuncios" |
| Guia Inteligente | tela inicial do Portal | metas por categoria, regiao e habito do cliente, em 5 niveis | descrita (atualizada 07-05-2025) |
| Cris, assistente no WhatsApp | login do Portal dentro do chat | ver Processo - Rotina Semanal e Assistentes do iFood | parcial |

Detalhe de avaliacoes so da web (pagina de 26-05-2025, atualizada 16-07-2026): total de avaliacoes, tags positivas e negativas do pedido e da entrega, campo de resposta sobre entrega; na lista, numero do pedido, data, status "valida ou descartada", contagem de irregulares e nota de 1 a 5 separada para pedido e entrega.

## Relatorios de operacao (campos descritos na web, nao exportados)

Pagina publicada 15-08-2025, atualizada 24-09-2025. Mostram impacto no Super e perda em dinheiro. Agrupamento diario, semanal ou mensal, turno, faixa de 2 horas, dia da semana e comparacao semana a semana.

1. Qualidade da operacao: pedidos totais, valor cancelado, nota media, numero de avaliacoes, tempo online real contra planejado, nivel atual e projetado do Super, variacao semanal em pontos, cancelamentos por faixa de 2 horas e dia.
2. Cancelamentos: uma linha por pedido cancelado, com motivo, origem, valor, itens e contestacao.
3. Negociacao e chamados: uma linha por pedido negociado, com momento, motivo, oferta de reembolso ou cupom, resposta do cliente e o campo "tempo ofertado em atraso" (minutos).

A pagina da web diz que ali nao ha venda por item. A tela real mostra um cartao "Cardapio" em Relatorios com "vendas por item, complementos e funil". Vale a tela.

## Caminhos do caderno contra a tela real

| Caminho dito no caderno | Situacao |
|---|---|
| Promocoes / Central de Crescimento | menus "Todas as promocoes" e "Minhas promocoes" |
| Central de Crescimento > iFood Hits | nao confirmado nem negado |
| Central de Crescimento > Campanha Inteligente > Desempenho e Configuracoes | Todas as promocoes > card "Campanha Inteligente" > "Ver campanha" |
| Marketing / iFood Ads | menu "Anuncios" > Desempenho |
| Promocoes > Cupons > Clientes do Clube | nao confirmado nem negado |
| Desempenho > Concorrencia | no Mapa, "Concorrencia" e alternador do funil na aba Cardapio; a conferencia de 25-11-2026 viu a palavra tambem na barra de abas, sem descrever o que abre. Nenhuma tela vista mostra faixa de gasto |
| Painel de Desempenho do Selo | menu "Super" |
| Financeiro / Repasse | fora do escopo do Mapa |
| Blog iFood para Parceiros | nao e tela do portal |

## Quando o dado nao existe ou as fontes divergem

Para cada dado pedido:

```
SE a tela real entrega o dado:
  usar e citar a tela
SE nao, e uma pagina oficial do iFood descreve:
  dizer "descrito pelo iFood, a conferir no portal" com a data da pagina
SE so um terceiro (Saipos, Reportei, blog) descreve:
  dizer "so terceiro" e mandar conferir na tela
SENAO:
  dizer que nao ha o dado, com a data da busca (25-11-2026), sem inventar
  propor a comparacao disponivel: periodo antes e depois, concorrencia do funil, a propria loja
SE duas paginas do iFood divergem:
  vale a mais nova ou a oficial do tema (exemplo: pagina de 18-09-2026 sobre nivel 2; pagina oficial do Super)
  sem solucao, marcar "nao confirmado" e conferir na tela
```

Ordem de peso (inferencia da extracao): tela real; pagina oficial mais nova; pagina antiga ou generica; terceiro.

## Perguntas que costumam pedir dado inexistente

| Pergunta | Resposta |
|---|---|
| Custo por clique por nicho ou meta de retorno do anuncio | sem benchmark nas fontes (caderno, base fraca) |
| Formula do ranking | proprietaria e fechada; o iFood diz que "nao existe botao unico ou atalho garantido". A ordem das lojas e montada para cada cliente: nao existe posicao unica (inferencia) |
| "Sai de uma acao e piorei?" | nao ha relatorio que aponte isso sozinho; comparar antes e depois |
| Lista de clientes inativos | so contagem (Perfil de clientes) e publico de cupom; sem lista de nomes |
| Ganho da Campanha Inteligente | a pagina da campanha nao mostra percentual de ganho |
| "Campanhas inteligentes" no iFood Ads (grandes marcas) | nome sem pagina oficial achada; nao tratar como caminho validado |
| Vendas por item | esta no portal (aba Cardapio); nao procurar nos tres relatorios de operacao |

## Promocao ativa sem o aluno saber

- A pagina da Campanha Inteligente diz que parceiros podem ser incluidos automaticamente com aviso de 48 horas ou mais. Desconto em Item "entra automatico nas promocoes". A rotina confere as promocoes ativas.
- SE achar promocao ativa que o aluno quer encerrar: o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood.
- Promocao nasce em dois lugares, segundo o Material Oficial: menu "Promocoes" (Campanha Inteligente e pacotes) e "Central de Crescimento" (cupons, entrega gratis, anuncios).

## Quando nao usar

- Ticket, nota, preco ou tempo do concorrente: a comparacao vista existe so no funil.
- Numero que dependa de o aluno lembrar: ler no portal.
- O mapa vem de uma conta so: nao garantir as mesmas telas ao aluno. O iFood muda menu e regra com frequencia; o painel foi redesenhado em 2025.
- Toqan fica fora, por decisao do autor da rotina.

## Conflitos entre fontes

- Criar cupom: "Central de Crescimento > Cupons > Criar novo cupom" (Material Oficial, secao 1); "> Promocoes > Todas as Promocoes > Cupons de Desconto > Novo Cupom" (secao 6; pagina oficial Cupom Flexivel, relida em 26-11-2026); "> Promocoes > Todas as Promocoes > Cupons de Desconto" (Saipos). A tela real nao abriu a criacao.
- Central de Crescimento: "aba de promocoes do Portal" contra "menu principal do app". Nao reconciliado.
- Resolvidos pela tela real: Desempenho tem mais de 3 ou 4 abas; ha aba Logistica com tempo de entrega e preparo (valores nao vistos); concorrencia e "mesma regiao, mesmo segmento e media de pedidos parecida"; "Seus clientes" existe (menu Clientes, BETA).
