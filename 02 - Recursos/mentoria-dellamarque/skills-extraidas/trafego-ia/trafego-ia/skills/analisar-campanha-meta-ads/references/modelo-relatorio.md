# Modelo do relatorio da semana (`analises/AAAA-MM-DD.md`)

Linguagem simples. Sem sigla. Um paragrafo curto por assunto. Sem nome de cliente real neste modelo: o relatorio real leva o nome do proprio cliente.

```
# Analise da semana - <Cliente> - AAAA-MM-DD

Janela: de AAAA-MM-DD a AAAA-MM-DD (7 dias fechados, horario de Brasilia).
Conexao usada: mcp ou api.
Como a media foi calculada: gasto total / resultado total dos anuncios elegiveis do tipo na semana (media ponderada).

## No topo
(so quando houver) venda que termina antes da proxima segunda, com a data; venda parada por fim de prazo; recarga e saldo.

## Resumo
<3 a 5 frases: o que esta bom, o que merece atencao, o que a Otimizar precisa fazer.>

## Compra
Media do tipo: custo por compra R$ X | retorno Y | anuncios que entraram: N
Meta do caso: retorno minimo A (meta padrao / do caso) | libera verba a partir de B (meta padrao / do caso)

| ad_id | Anuncio | Gasto | Compras | Custo | Retorno | CTR | Frequencia | Entrega | Classe | Alerta |
|---|---|---|---|---|---|---|---|---|---|---|

## Mensagem
(mesma forma, com `ad_id`; sem coluna Retorno; custo por conversa; meta: custo aceitavel do caso)

## Seguidor
(mesma forma; os anuncios dividem um conjunto, e o custo e por anuncio; custo por visita ao perfil. Se a Meta nao trouxe a visita e o resultado foi medido por cliques no link, escrever "resultado por proxy: cliques no link" na linha do tipo. Se nem os cliques vieram: "resultado nao lido")

## Engajamento
(sem media de custo; varios anuncios por conjunto, pouca entrega de um deles nao e ruim; mostra gasto, resultado, CTR e frequencia. Com 7 dias de entrega a classe e dentro. Alertas so por saturado ou sazonal vencido. Saturado: frequencia acima de 3 ou queda de CTR acima de 30% contra a primeira semana [padrao Claudio, delegado pelo Della, M33])

## Fora da media
Anuncios reprovados, sem entrega, sem gasto minimo ou em teste, com o motivo que a Meta deu. Marcar "avisar o dono" quando couber.

## Fora do caso
Anuncios na conta que nao estao no dados.json. Sem classificar.

## Por material

So quando ha material repetido. Por tipo: material | anuncios que usam | gasto | resultados | custo | retorno | dias no ar. Somas antes da divisao.

## Custo aceitavel sugerido
(so quando `metas.origem_metas` e `historico_da_conta` ou `primeiro_ciclo`. Uma linha por tipo com media: custo medio da semana e quantos anuncios entraram; tipo sem media: "sem media". E proposta: a skill iniciar-trabalho-de-trafego grava, no modo atualizar, se o integrante confirmar)

## Contra a meta e o prazo
<Frases simples: onde o resultado esta contra a meta, quanto falta, quantos dias restam ate o fim do prazo. Sem projecao.>

A coluna `ad_id` e obrigatoria em todas as tabelas por tipo (compra, mensagem, seguidor, engajamento) e em "Fora da media": a Otimizar age pelo `ad_id`, nao pela descricao do post. A coluna Anuncio traz a descricao curta so para leitura humana.

## O que a Otimizar deve ler
Lista curta, uma linha por anuncio, comecando pelo `ad_id`, com recomendacao: pausar | sobrevida | pausar e trocar (saturado) | pausar por sazonal vencido | sem gasto minimo | libera verba. A Analisar so recomenda; nao executa. Anuncio com estado pausado no caso nao entra no relatorio.

## Faltas e avisos
LACUNA: ... | "a Meta nao trouxe ..." | meta padrao usada em: ...
```

Valores possiveis da coluna Classe: dentro, observacao, pausar, sem conversao, sobrevida, teste, fora da media, sem gasto minimo, sem classificacao (tipo sem media, ou seguidor com pouco gasto no conjunto unico). Alertas que se somam: saturado, sazonal vencido, retorno abaixo do minimo, libera verba.
