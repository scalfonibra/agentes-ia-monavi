SE otimizando um cliente e precisando conferir a tabela de decisao por tipo ou o modelo de entrada do historico:
  consultar este arquivo
SENAO:
  nenhuma acao necessaria

> Escopo: tabela de decisao por tipo e modelo de entrada no `historico.md` da skill `otimizar-campanha-meta-ads` | NAO traz numero de regra (ver `../../operar-meta-ads/references/regras-de-trafego.md` e o `dados.json` do cliente).

# Decisoes por tipo e modelo de historico

## Tabela de decisao

Os numeros (10%, 20%, 7 dias, 5 por real, frequencia 3, queda de CTR 30%) vem do `dados.json` do cliente ou de `regras-de-trafego.md`. Aqui so aparece qual regra vale para qual tipo.

| Regra | Compra | Mensagem | Seguidor | Engajamento |
|---|---|---|---|---|
| Mede por | custo por compra e retorno | custo por conversa | custo por visita ao perfil | saturado |
| Pausa por custo acima da faixa de pausa | sim | sim | sim | NAO |
| Pausa sem conversao (7 dias, gastou o minimo: 90% ou mais do piso, M34) | sim | sim | sim | NAO se aplica |
| Sem gasto minimo (menos de 90% do piso, 7 dias): sobe ate o piso uma vez, depois pausa | sim | sim | NAO (conjunto unico) | NAO (conjunto unico) |
| O que se pausa | anuncio e conjunto | anuncio e conjunto | o anuncio; o conjunto so se era o ultimo ligado | o anuncio; o conjunto so se era o ultimo ligado |
| Fim da semana: aumenta e estica, estica, ou sai | sim | sim | NAO se aplica (diario, sem fim) | NAO se aplica (diario, sem fim) |
| Sem classificacao (tipo sem media e sem custo aceitavel; seguidor com pouco gasto no conjunto) | mantem e registra | mantem e registra | mantem e registra | NAO se aplica |
| Pausa por saturado [padrao Claudio, delegado pelo Della, M33 e M29] | NAO | NAO | NAO | sim (regra principal) |
| Pausa por data vencida (`sazonal_ate`) | sim | sim | sim | sim |
| Sobrevida (uma vez, quem ja funcionou) | sim | sim | sim | NAO (nao se mede por custo) |
| Aumenta verba (so crescimento, dentro do teto mensal) | retorno a partir do `retorno_libera_verba` | dentro da media e do custo aceitavel (sem custo aceitavel: so se crescimento e dentro da media) | idem mensagem | NAO |
| Redistribui (crescimento e eficiencia, total nao muda) | sim | sim | sim | NAO |

Engajamento nao tem media de custo, sobrevida, aumento nem redistribuicao [M9]. So sai por saturado ou data vencida. Aumento e redistribuicao recebidos por um conjunto somam no maximo 20% por semana [M38]; a Otimizar le e grava `anuncios[].ultimo_aumento`.

## Ordem de execucao

1. Pausar. 2. Sobrevida. 3. Manter. 4. Gasto minimo (subir ate o piso ou pausar). 5. Aumentar. 6. Redistribuir. 7. Decidir a semana dos conjuntos de venda (esticar) e acertar ao caso.

Pausar vem antes da verba. Por que: o dinheiro novo nao pode cair em anuncio que vai ser pausado.

## Modelo de entrada no `historico.md`

```
## AAAA-MM-DD - Otimizacao

Analise usada: analises/AAAA-MM-DD.md
Objetivo do cliente: eficiencia | crescimento

- Pausei <descricao curta do post> (<tipo>): <motivo em uma frase>.
- Dei sobrevida a <descricao curta> (<tipo>): <motivo em uma frase>.
- Mantive <descricao curta> (<tipo>): <dentro da media | observacao>.
- Aumentei a verba do conjunto de <descricao curta> (<tipo>) de R$ X para R$ Y por dia: <motivo>.
- Redistribui R$ X por dia da campanha <A> para a campanha <B> (<tipo>): <motivo>.
- Subi ate o piso o conjunto de <descricao curta> (<tipo>): sem gasto minimo (subida ate o piso, uma vez).
- Mantive sem classificacao <descricao curta> (<tipo>): <motivo>.
- Estiquei a venda de <descricao curta> (<tipo>) ate AAAA-MM-DD: total R$ X, R$ Y por dia.
- Nao estiquei a venda de <descricao curta> (<tipo>): <pausada | conta nao apta | parada ha mais de 2 dias, religar so a pedido>.
- Nao aumentei <descricao curta> (<tipo>): <passaria do teto mensal | sem dado de gasto do mes | ja aumentou nesta semana | passaria de 20% na semana | custo aceitavel nao definido>.
- Aviso ao dono: <anuncio reprovado, limitado ou sem entrega, com o motivo da Meta>.
- Erro: <codigo e mensagem da Meta>, na mudanca <qual>.

Pausados no ciclo: compra N, mensagem N, seguidor N, engajamento N
```

Regras do modelo:

```
SE o cliente nao roda um tipo:
  nao escrever a linha desse tipo em "Pausados no ciclo"
SE uma mudanca ficou sem conferir por leitura:
  escrever "NAO CONFERIDO" na linha dela
SE nenhuma decisao mudou a conta:
  escrever "Semana sem mudanca: tudo dentro da media" e manter a linha de pausados com 0
```

Nenhum nome de cliente, id de conta ou token entra neste arquivo.
