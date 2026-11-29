SE escrevendo a skill de acompanhamento, ou lendo ou gravando um arquivo de acoes:
  aplicar este documento
SENAO:
  nenhuma acao necessaria

> Escopo: o arquivo `Analise/acoes-<coleta>.json`, campo a campo, e como medir depois | NAO decide quando manter, ampliar ou trocar

# Formato das acoes (versao 1)

## Onde mora

```text
<pasta da loja>/Analise/
├── acoes-<coleta_id>.json                         uma por coleta analisada
├── Relatorio - DD-MM-AAAA - <coleta_id>.md        resumo curto para o dono, refeito a cada gravacao
└── Detalhe - DD-MM-AAAA - <coleta_id>.md          fontes, numeros, cuidados e as 12 perguntas
```

## Topo do arquivo

| Campo | Conteudo |
|---|---|
| `versao_do_formato` | 1 |
| `loja`, `segmento` | da ficha `loja.json` |
| `coleta_id`, `coletado_em` | coleta analisada |
| `rodada_da_regiao`, `regiao_coletada_em`, `sem_regiao_porque` | estudo da regiao usado, ou o motivo de nao haver |
| `avisos[]` | `tipo` (`coleta mais nova completa`, `coleta mais nova incompleta` ou `coleta usada incompleta`), `coleta_id`, `coletado_em`, `faltam[]` (nomes do que a analise le e nao veio), `fechada` (teve conferencia final, ou e formato antigo sem plano) |
| `perguntas[]` | `pergunta` (1 a 12), `texto`, `situacao` (`respondida`, `com ressalva`, `sem dado`), `achados[]`, `falta[]`, `pecas[]`, `erro` (so se o programa nao leu um campo) |
| `perguntas_ao_dono[]` | o que so o dono sabe |
| `acoes[]` | lista abaixo |

## Cada acao

| Campo | Conteudo |
|---|---|
| `id` | `<coleta_id>:<chave>`. Unico |
| `chave` | nome fixo da acao, igual de uma semana para outra. Usar para ligar historicos |
| `numero` | posicao na lista, so para a conversa. Muda entre analises |
| `pergunta` | 1 a 12 |
| `frente` | `promocao`, `primeira compra`, `cliente novo`, `comparacao com benchmark` ou `outra` |
| `area` | funil, cardapio, adicionais, Campanha Inteligente, Hits e Turbo, iFood Ads, horarios, ranking e Super, recuperar cliente, promocoes |
| `nivel` | 1 resultado ja provado que so falta aparecer ou acao abandonada que piorou; 2 disponivel e nao usado; 3 teste ou conserto |
| `fruta_baixa`, `forma_de_fruta_baixa` | verdadeiro so no nivel 1 ou 2 com uma das quatro formas, ou com a excecao do anuncio (`resultado provado que falta exposicao`) |
| `acao`, `motivo` | o que fazer e por que |
| `dado_e_valor[]` | `rotulo`, `valor`, `periodo`, `campo` de onde saiu |
| `periodo` | periodo do achado |
| `peca`, `classe_da_fonte`, `o_que_a_fonte_diz` | fonte principal. Classe: `oficial do iFood`, comeca com `opinião de `, `caderno (base fraca)` ou `sem fonte para a ação` |
| `outras_fontes[]` | mesmos tres campos, inclusive a que discorda |
| `indicador`, `como_calcular`, `unidade` | nome e conta em portugues |
| `calculo` | `{"funcao": ..., "parametros": {...}}` para `scripts/indicadores.py` |
| `fonte_do_indicador` | `coleta` ou `estudo_da_regiao` |
| `valor_de_partida` | numero na coleta analisada |
| `indicadores_de_apoio[]` | `nome`, `como_calcular`, `calculo`, `unidade`, `dias_para_medir`, `valor_de_partida`, `fonte` |
| `dias_para_medir` | dias entre a acao e a primeira medida |
| `data_de_medir`, `data_de_medir_e_prevista` | prevista ate o dono dizer "fiz" com data |
| `regra_de_leitura` | `tipo` (`limite oficial` ou `sem regra na base`), `texto`, `como_comparar` |
| `texto_para_o_dono` | `fazer`, `porque`, `cuidado`, `medir`: frases curtas que o resumo mostra |
| `contrapontos[]` | o que enfraquece o achado. Mostrar junto do resultado |
| `custo_ou_limite`, `falta[]` | custo para o dono e dado que falta |
| `decisao_do_dono` | `null`, `fiz`, `nao fiz` ou `vou fazer` |
| `data_da_acao` | AAAA-MM-DD do feito, ou a data combinada no "vou fazer" |
| `nota_do_dono` | texto livre |
| `registro_de_decisoes[]` | `gravado_em`, `decisao`, `data_da_acao`, `nota`. So cresce |
| `decisoes_em_analises_anteriores[]` | mesma chave decidida antes: `id`, `arquivo`, `decisao_do_dono`, `data_da_acao`, `valor_de_partida` |
| `a_regra_nao_disparou_nesta_rodada` | presente quando a acao ficou no arquivo so porque tinha decisao |

Campos opcionais, so para o resumo (arquivo antigo sem eles continua valendo):

| Campo | Onde | O que e |
|---|---|---|
| `tabelas[]` | em cada acao | `titulo`, `colunas`, `linhas` (texto ja formatado), `nota` |
| `faltas_da_coleta[]` | raiz | frases do que a coleta usada nao trouxe |
| `o_que_esta_saudavel` | raiz | uma tabela, ou `null` |
| `o_que_mudou` | raiz | `coleta_anterior`, `coletado_em_anterior`, `entrou[]`, `saiu[]`, `mudou_de_grupo[]` (`acao`, `motivo`, `numero`); `null` sem analise anterior |

O anuncio com retorno positivo cuja verba acaba antes do fim do jantar na maioria dos dias sai no nivel 1, com forma `resultado provado que falta exposicao`, e vem em primeiro (excecao desta rotina: a prova e o numero do proprio dono da loja; nenhum guia fala do fim da verba). A regra de manter, ampliar ou trocar nao vale para ele.

A chave `subir-item:<nome>` e a acao "dar mais visibilidade ao prato": posicao, foto e descricao, uma acao so, medida junta. A regra de manter, ampliar ou trocar continua valendo para ela. A chave `revisar-item:<nome>` (prato mais visto que converte menos; nivel 3) pede so foto e descricao e fica sem sugestao da regra.

Textos livres vem com acento. Os valores fixos (`frente`, `area`, `situacao`, `forma_de_fruta_baixa`, `decisao_do_dono`, `regra_de_leitura.tipo`, `chave`) ficam sem acento.

Funcoes de `indicadores.py` que recebem lista de nomes: `inscricoes_ci_fora` (`nomes`, opcional), `pedidos_das_promocoes` e `retorno_das_promocoes` (`periodo`, `nomes`). `vendas_por_palavra` recebe `periodo` e `regex`. Em `pedidos_das_promocoes`, zero quer dizer que nenhuma das promocoes citadas apareceu no periodo.

Rodar a analise de novo sobre a mesma coleta nao muda acao que tem decisao.

## Como o acompanhamento mede

```
SE uma acao tem decisao_do_dono "fiz":
  escolher a primeira coleta com coletado_em igual ou depois de data_de_medir
  SE nao existe essa coleta:
    responder "ainda nao da para medir" e a data
  SENAO:
    calcular com indicadores.calcular(calculo, coleta, rodada_da_regiao)
    SE fonte_do_indicador e "estudo_da_regiao": usar uma rodada da regiao feita depois da data_da_acao
    SE o resultado e vazio:
      responder "sem dado"; nao trocar por zero
    SENAO:
      mostrar valor_de_partida, valor novo, os apoios e os contrapontos
      listar as outras acoes com "fiz" no mesmo intervalo; com mais de uma, nao atribuir causa
      aplicar regra_de_leitura; SE o tipo e "sem regra na base": mostrar os numeros e o dono decide
SENAO:
  nao medir
```

Cuidados de medida:

- Periodo de 7 dias termina ontem. Por isso a medida de 7 dias espera 8 dias; a de marketing espera 9; a de anuncio espera 15, porque o iFood recomenda testar por duas ou tres semanas.
- O valor de partida e da coleta, nao do dia da acao. Se a acao aconteceu muito depois, usar como partida a coleta mais proxima antes da acao.
- O periodo de anuncio inclui o dia da coleta, que ainda nao terminou.
- O "% que pediu" pode passar de 100%: venda nem sempre vem de quem abriu o item.
- `item` devolve vazio quando o item nao aparece na lista do periodo. Pode ser nome trocado no cardapio.
- Janelas moveis (Super, perfil de clientes) nao isolam a semana.
