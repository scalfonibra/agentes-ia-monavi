SE lendo ou mudando o historico de acompanhamento:
  consultar este documento
SENAO:
  nenhuma acao necessaria

> Escopo: o arquivo `Analise/Acompanhamento/historico-acompanhamento.json` | NAO descreve o arquivo de acoes

# Historico de acompanhamento (versao 1)

Quatro listas. Todas so crescem.

| Lista | Cada registro |
|---|---|
| `rodadas[]` | `gravado_em`, `relatorio`, `hoje`, `coleta_mais_nova`, `regra_da_skill` (versao aprovada ou vazio), `coletas_pela_metade_ignoradas` (datas), `resultados[]`, `a_confirmar[]` |
| `decisoes[]` | `gravado_em`, `chave`, `data_da_acao`, `decisao` (manter, ampliar, trocar, esperar), `nota`, `rodada`, `situacao_na_rodada`, `sugestao_na_rodada` |
| `outras_mudancas[]` | `gravado_em`, `data`, `texto` |
| `regra[]` | `gravado_em`, `versao`, `resposta` (aprovar, recusar), `frase_do_dono`, `texto_mostrado`. Vale a ultima |

Cada resultado traz `chave`, `acao`, `data_da_acao`, `indicador`, `situacao` (`sem data`, `ainda e cedo`, `falta dado depois`, `sem antes`, `medido`), `antes`, `depois`, `semanas_depois[]`, `apoios[]`, `redor[]`, `outras_no_intervalo[]`, `avisos[]`, `cuidados[]`, `sugestao` e `porque_sugestao`.

Cada rodada com resultado diferente gera um relatorio novo. Relatorio antigo nao e regravado. Rodada igual a ultima nao grava nada.
