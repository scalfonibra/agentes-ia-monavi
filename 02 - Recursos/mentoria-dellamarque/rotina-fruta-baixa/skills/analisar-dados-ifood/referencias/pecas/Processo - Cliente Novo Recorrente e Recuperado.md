SE sugerindo acao para cliente novo, recorrente ou inativo, ou a loja e nova ou esta ganhando volume:
  consultar este documento
SENAO:
  nenhuma acao necessaria

> Escopo: acao por publico, recompra, canal proprio e as fases da loja nova | NAO cobre quadro e numeros de cupom (ver Processo - Promocoes e Cupons Entrar Medir e Sair), configuracao de Campanha Inteligente, Hits e Ads, nem dado individual de cliente final

# Processo - Cliente Novo, Recorrente e Recuperado

**Objetivo:** usar a ferramenta certa para cada publico, sem empilhar desconto. Novo repoe a base (opiniao de Nanni); recorrente se retem por operacao e recuperado exige antes corrigir o erro que o afastou (opiniao de Raphael Silva) [inferido de: A-M16, A-M27].

## Regra de decisao e leitura

```
SE este documento levar a ligar, pausar, criar ou mudar algo no iFood:
  mostrar o passo, o motivo e o custo
  o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood
  SENAO houver o sim dele: nao mudar nada na loja
SENAO (so leitura):
  nenhuma acao necessaria

SE a tela real do portal diverge deste texto:
  vale a tela real (Mapa dos Dados do Portal iFood, uma conta, 25 e 26-11-2026)
SENAO:
  seguir

SE o trecho esta marcado "opiniao de <nome>":
  apresentar como opiniao, com o nome; nao tratar como regra nem meta
SENAO:
  seguir

SE o trecho cita valor em reais:
  nao usar como meta da regiao do aluno; reais sem ano nao valem nem como valor datado
SENAO:
  seguir
```

## Ler a base (so contagem)

- Desempenho > Clientes > "Perfil de clientes": novos (primeiro pedido em 30 dias), frequentes (mais de um pedido em 30 dias), em alerta (sem pedido ha 30 dias ou mais), sumidos (90 dias ou mais), recuperados (voltou depois de 30 dias). Nao usa o filtro de periodo; compara dois dias. Nao ha lista de nomes [MAPA].
- Clientes novos tambem em Desempenho > Vendas; "Clientes com promocao" em Marketing; menu Clientes ("Seus clientes", BETA) traz total em 90 dias, novos, ticket e preferencias em 30 dias [MAPA].
- A rotina conta com contagens e com os publicos de cupom, nunca com lista nominal de inativos [B-M43; MAPA].
- A rotina nao depende de o dono lembrar numeros de cliente [A-M04].
- "Cliente perdido" para o iFood: sem pedir ha mais de 30 dias [B-M13, MO sec 6, 2024/2025].
- O iFood nao publica media de recompra nem divisao novos e recorrentes (L-10): comparar a loja com ela mesma, semana contra semana (P-02).

## Contato com cliente final

```
SE a acao usa chat, cadastro ou CRM de inativos, ou QR code para falar com o cliente final:
  fora do escopo: a rotina nao sugere
SENAO:
  seguir as regras deste documento
```

## Publico e ferramenta

Cada ferramenta abaixo e sugestao: o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood.

### Cliente novo

1. Publico "Novos clientes" (nunca pediram na loja) no Cupom Flexivel ou na Taxa de Entrega Flexivel (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood) [P22, MO sec 5]. "Pedidos de primeira compra" aparece separado na Campanha Inteligente.
2. Cupom de 25% (teto R$ 20) para novos do Clube em loja nova ou publico desqualificado, saindo de todas as outras campanhas (opiniao de Nanni; o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood). Atinge o assinante a partir da 2a renovacao que nunca comprou na loja, nao todo novo cliente; o teto pede pedido de cerca de R$ 80 (opiniao de Israel Sousa e Nanni). Caminho dito no caderno, nao confirmado na tela: Promocoes > Cupons > Clientes do Clube.
3. Frete gratis so na primeira compra, por exemplo ate 4 km (opiniao de Raphael Silva; o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood).
4. Loja nova, **fora do escopo: a rotina nao sugere** (contato com cliente final). Registro: entregar pelo chat os 10 cupons de R$ 10 do iFood com escassez de 3 dias para a segunda compra (opiniao de Nanni) [NT06].
5. Verba por publico (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood): novos recebem frete gratis ou cupom; recorrentes, frete gratis acima do ticket; perdidos, cupom de resgate (opiniao de Raphael Silva).
6. "Seus Clientes" > escolher segmento e cupom (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood): fonte so de terceiro (Saipos, 22/06/2026), segmentos nao confirmados. A tela real nao mostrou criacao de promocao; nao tratar como caminho validado [N5; MAPA].

### Cliente recorrente

7. Reter por entrega rapida, pedido certo, comida boa e embalagem boa antes de desconto (opiniao de Raphael Silva; o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood).
8. Frete gratis so com pedido acima do ticket medio atual, lido no portal (opiniao de Raphael Silva; exemplos em Processo - Promocoes e Cupons Entrar Medir e Sair; o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood).
9. Cupom "Clube iFood Recorrente Livre" dentro da Campanha Inteligente: a loja da R$ 5 de desconto e o iFood paga a diferenca (opiniao de Nanni; reais sem ano; conferir no portal; o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood).
10. Cartao fidelidade oficial para quem ja e fiel (ver quadro de cupons; o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood) [B-M33]. Os artigos de fidelizacao nao trazem metodo de reativacao.

### Cliente recuperado

11. So investir depois de corrigir os erros operacionais (opiniao de Raphael Silva).
12. Opcoes, a escolher (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood):
   - Cupom Flexivel, publico "Clientes perdidos": valor, pedido minimo, cupons por dia, semana e turno; ler gasto maximo e retorno estimado [P18 bloco B, MO sec 6].
   - Cupom de 25% do Clube para quem nao compra ha mais de 30 dias: teto R$ 15, a cada 3 meses ou em queda (opiniao de Nanni); teto R$ 10 ou R$ 15 (opiniao de Raphael Silva).
   - Taxa de Entrega Flexivel, "Recuperar clientes" (30 dias sem pedir): frete entre R$ 5,99 e R$ 12,99 "por conta da loja" (2024/2025; frase ambigua na fonte) [P19].
   - Mensagens de CRM (caderno): **fora do escopo: a rotina nao sugere**.
   - A campanha de reativacao pode ser encerrada a qualquer hora.

### Canal proprio

13. **fora do escopo: a rotina nao sugere**. Registro: QR code na embalagem para pedido no WhatsApp sem comissao (artigo do blog Rei do Delivery, empresa que vende cardapio digital, com fala de Rafael Rocha; nao e video; a conta do artigo usa comissao hipotetica de 25%).
14. Encantar, com embalagem alinhada a expectativa e a praca, para o cliente voltar e depois comprar no canal direto (opiniao de Mello; o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood). A parte de CRM: **fora do escopo: a rotina nao sugere**. Mello: primeiro vender e encantar, so depois pensar no canal em que o cliente vai pedir.

## Loja nova: volume, desmame e margem

Principio "primeiro o progresso, depois a ordem" (opiniao de Mauricio Lima). Cada fase: o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood. O material nao define corte de "loja nova"; nao inventar dias ou pedidos [NM11]. Perguntar se a loja e nova, porque a trilha muda.

1. **Volume inicial** (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood): promocoes, produto isca e alavancas (opiniao de Mauricio Lima). Caso citado: faturamento de mais de R$ 300 mil para mais de R$ 600 mil em uma loja de delivery japones; e faturamento, nunca ticket.
2. **Chegar aos primeiros 100 a 150 pedidos** para entrar nas listas e no Hits (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood; opiniao de Joao Pedro Goncalves): desconto em itens com taxa de entrega simbolica (R$ 3 a R$ 5), somado a cupom de R$ 12 para novos clientes com minimo de R$ 25 (10 por dia, cerca de 15 dias) ou, mais agressivo, cupom de novos do Clube (20 por dia, cerca de 7 dias); Campanha Inteligente e frete gratis por 20 a 30 dias com limite diario (ex.: R$ 200). Regra do Hits: ver Processo - Hits e Turbo.
3. **Desmame** (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood), com alto volume e recompra organica: reduzir aos poucos a Campanha Inteligente ate o minimo ou sair e levar a verba ao iFood Ads com teto de custo por pedido (opiniao de Nanni). Retirar incentivos pesados depois de ranquear; Joao Pedro Goncalves desliga a Campanha Inteligente apos 20 a 30 dias e mantem o frete gratis (opiniao dele).
4. **Ganhar margem** (o aluno decide antes de ligar, pausar, criar ou mudar algo no iFood): sair de algumas alavancas e ajustar logistica, sacola, embalagem e produto (opiniao de Mauricio Lima; custo fica fora do foco; a peca original Originais/Processo - Custo Real Margem e Preco.md ficou fora da base consolidada).
- Opiniao de Mello: usar o marketplace sem medo do zero ate uma faixa de "70, 80" (unidade e periodo nao ditos no trecho), porque o custo so e pago apos a venda; depois, nao basear a operacao em cupom de entrada e frete gratis perpetuos.

## Numeros de referencia

| Metrica | Valor | Fonte e limite |
|---|---|---|
| Mix de clientes novos no mes | 30% a 40% em um video; 20% a 30% em outro (exemplo de 1.000 pedidos) | opiniao de Nanni, nao e do iFood [A-T06] |
| Frequencia do assinante do Clube | cerca de 7 pedidos por mes, "em media" | opiniao de Nanni |
| Recompra apos pedido sem falha operacional | 36% maior | iFood, pagina de 15/08/2025, sem periodo nem metodo [B-M34, N38] |
| Novos em anuncios; novos e recuperados na Campanha Inteligente | ver Processo - iFood Ads e Processo - Campanha Inteligente: sao resultados de campanha, nao a divisao da base [MN-11] | iFood |
| Frequencia do consumidor online | 1 pedido por mes; comprador online pede 55% mais (12 meses ate 2025) | Kantar, metodo nao descrito; nao e recompra de loja [T-45] |
| Pedem uma vez so (app proprio, 18 paises) | cerca de 60% (grafico: 62%); fieis (10 ou mais) 5% a 7% | UpMenu, vende software; nao e iFood nem Brasil [T-46] |
| Produto novo que vira compra regular | 50% (2026) | iFood via Mercado&Consumo 20-07-2026; produto, nao restaurante [T-48] |
| Carrinhos com item nunca comprado | 88% (2026) | mesma fonte [N-T08] |



## Casos citados (autodeclarados, nenhum e meta)

Reais sem ano. Fonte: Originais/Template - Metrica - Portal e Alavancas - Numeros dos Especialistas por Especialista.md.

- Aluno de Fernando Mello: entrou em novembro "faturando cinco por mes" e bateu R$ 100 mil em marco, atribuido a metodologia; no mesmo trecho Mello diz que ele "dobrou o negocio", entao os numeros nao fecham (possivel erro da transcricao) e nao viram percentual [AD2 Mello (3)].
- Delivery proprio na pandemia, nao iFood (Diego Schisler, no video do cardapio lucrativo): mais de 400 pedidos no primeiro dia de uma estrategia no aplicativo proprio; em outro momento, R$ 11.000 em "Vale Burger" no dia de uma live [AD2 Schisler (3)].

## Quando NAO usar

- Nao ativar o cupom de 25% limitado a R$ 10 para novos e perdidos: o assinante ja o tem pago pelo iFood (opiniao de Nanni, que ativa raramente, so em loja com bastante volume).
- Nao ligar o cupom de R$ 12 em loja pequena (opiniao de Nanni): em um video so talvez com 400 a 500 pedidos por dia; em outro, com 100 a 300 pedidos por dia e base do Clube formada.
- Nao embutir o custo do cupom de primeira compra no preco (opiniao de Israel Sousa).
- Cupom recorrente de R$ 10 ou mais fica complexo com ticket baixo e e mais facil de precificar com ticket acima de R$ 80; com ticket ate R$ 25 a R$ 30 fica meio inviavel, e ele usa Campanha Inteligente (ate R$ 5) e taxa gratis (opiniao de Israel Sousa).
- Nao pagar cupom de primeiro pedido para sempre (opiniao de Mello).
- Nao usar Campanha Inteligente de inicio sem base: ver Processo - Campanha Inteligente.

## Erros comuns

- Focar so em novo e ignorar a recorrencia (opiniao de Mello).
- Vender pela decima vez ao mesmo cliente pagando comissao do marketplace (artigo do blog Rei do Delivery; nao e video).
- Achar que o cupom do Clube atinge todo cliente novo.
- Manter cupom e Campanha Inteligente ligados depois de ranquear (opiniao de Joao Pedro Goncalves).
- Avaliar cupom por retorno imediato, segundo a opiniao de Joao Pedro Goncalves.

## Conflitos entre fontes

- Inativo: mais de 30 dias (iFood, Nanni, Raphael Silva) contra 2 a 3 meses (artigo do blog Repediu, que vende CRM; nao e video nem fala atribuida; fora do escopo: a rotina nao sugere). A tela separa 30 e 90 dias. Os 30 valem para as ferramentas do iFood. Nao reconciliado.
- Relatorio de inativos: o caderno cita "Clientes inativos ha > 30 dias"; o Complemento nao achou prova; a tela real so tem contagem. Vale a tela.
- "Seus Clientes" para criar promocao: MO nao achou; Complemento diz "parcial, so terceiro"; a tela mostra o menu sem criacao. Nao confirmado.
- Retencao: qualidade e rapidez (opiniao de Raphael Silva); canal proprio e CRM (opiniao de Mello; CRM fora do escopo: a rotina nao sugere). O material nao traz desempate.
- Marketplace: usar sem medo no inicio (opiniao de Mello) e levar pedido ao WhatsApp (artigo do blog Rei do Delivery; Mello fala em canal direto depois do encantamento; fora do escopo: a rotina nao sugere).
- Cupom de R$ 12, teto do cupom de recuperados, verba de cupom e frete gratis: ver Processo - Promocoes e Cupons Entrar Medir e Sair.
- UpMenu: texto "cerca de 60%", grafico 62%.
- Peso do Clube nos pedidos: 60%, 50% do transacionado, cerca de 40%; datas e escopos diferentes.

## Siglas de fonte

MO = Material Oficial do iFood. BM = Benchmarks. CP = Benchmarks - Complemento (nas pecas de cliente e campanha, tambem "Complemento"). BAS = Base de Fontes (titulo e descricao de video; video nao assistido). EXT = resposta do NotebookLM com so 5 fontes processadas (base fraca; "caderno"). D e D2 = respostas do NotebookLM por especialista (resumo, nao necessariamente fala literal; afirmacoes de video desta peca conferidas contra as transcricoes em 26-11-2026). MAPA = Mapa dos Dados do Portal iFood. "Derivado" = conta ja feita nas pecas de origem. Ids (A-, B-, T-, P, N, NT) apontam para o rastro da extracao.
