# Estrutura do trabalho de trafego (pastas, arquivos e modos)

SE uma skill do pacote precisa saber onde mora o trabalho do integrante, qual a forma do `dados.json`, ou como se comportam os modos conversa e rotina:
  ler este arquivo
SENAO:
  nenhuma acao necessaria

Este arquivo e a fonte unica da forma dos arquivos do cliente. As cinco skills apontam para ele. Por que: forma em dois lugares diverge.

## Casa dos clientes

A pasta-base e combinada na primeira vez que a skill `iniciar-trabalho-de-trafego` roda. Sugestao padrao: `<pasta de Recursos do integrante>/Trafego Pago/`.

```
Trafego Pago/
  config.json            { "pasta_base": "<caminho absoluto>", "conexao_padrao": "mcp" | "api", "fuso": "America/Sao_Paulo" }
  clientes.json          indice: [ { "slug", "nome", "status": "em_cadastro" | "ativo" | "pausado", "pasta" } ]
  Clientes/
    <Nome do Cliente>/
      dados.json         o caso do cliente (campos abaixo)
      historico.md       linha do tempo datada: entrevista, subidas, analises, mudancas, erros
      analises/AAAA-MM-DD.md   uma por semana, gerada pela skill de analisar
```

```
SE a skill nao acha config.json:
  modo conversa → chamar iniciar-trabalho-de-trafego
  modo rotina → nao ha onde registrar no cliente: constar no resumo final da rotina, secao "Avisos", e terminar
SENAO:
  seguir
```

## O caso do cliente (`dados.json`)

A skill de iniciar cria. As outras leem e atualizam so o que e delas. Forma em branco: `../../iniciar-trabalho-de-trafego/references/modelo-dados.json`.

```json
{
  "cliente": "Nome", "slug": "nome", "status": "em_cadastro | ativo | pausado",
  "conexao": "mcp",
  "meta": {
    "conta_anuncio_id": "act_...", "pixel_id": 0, "pagina_id": "", "instagram_id": "",
    "whatsapp_numero": "", "url_destino": "", "lista_compradores_publico_id": null
  },
  "negocio": {
    "tipo": "pronta_entrega | encomenda | os_dois",
    "cidade": "", "raio_km": 3, "raio_motivo": "", "latitude": null, "longitude": null,
    "presenca_marca": "tem | pouca",
    "objetivo": "eficiencia | crescimento",
    "horario_anuncio_venda": [ { "dias": [0, 1, 2, 3, 4, 5, 6], "abre": "18:00", "fecha": "00:00" } ]
  },
  "publicos": { "compradores_pixel_180d": [ { "id": "", "nome": "", "tamanho": "", "fonte": "" } ], "engajados_180d": [], "outros": [], "motivo": "", "definido_em": null },
  "verba": {
    "mensal": 0,
    "divisao": { "compra": 0.70, "mensagem": 0.0, "engajamento": 0.20, "seguidor": 0.10 },
    "por_criativo_semana": 50,
    "ciclo_dias": 7
  },
  "metas": {
    "retorno_minimo": 4, "retorno_libera_verba": 5,
    "custo_aceitavel": { "compra": null, "mensagem": null, "seguidor": null, "engajamento": null },
    "origem_metas": "cliente | historico_da_conta | primeiro_ciclo",
    "prazo": { "inicio": "AAAA-MM-DD", "fim": "AAAA-MM-DD" },
    "plano_trimestre": "texto simples"
  },
  "limiares": {
    "dentro_da_media_ate": 0.10, "observacao_ate": 0.20,
    "aumento_maximo_semana": 0.20, "dias_para_provar": 7,
    "saturacao_frequencia": 3, "saturacao_queda_ctr": 0.30
  },
  "campanhas": {
    "compra": [ { "id": "", "leva": "AAAA-MM-DD", "status": "ativa | pausada" } ],
    "mensagem": [], "engajamento": [], "seguidor": []
  },
  "anuncios": [
    { "ad_id": "", "adset_id": "", "campaign_id": "", "leva": "AAAA-MM-DD", "tipo": "compra", "post_id": "", "post_resumo": "",
      "subido_em": "AAAA-MM-DD", "estado": "teste | dentro | observacao | pausado",
      "semanas_na_media": 0, "sobrevida_usada": false, "sazonal_ate": null,
      "ultimo_aumento": null, "diaria_planejada": null }
  ],
  "migracao": { "situacao": "nao_se_aplica | em_andamento | concluida", "campanhas_antigas": [ { "id": "", "nome": "", "tipo": "", "decisao": "", "semana": 0, "concluida": false, "orcamento": "", "fim": null } ], "vencedores": [] },
  "pausa": { "ids": [] },
  "materiais_para_reativar": [],
  "pagamento": { "forma": "pix | cartao | boleto | nao_informado", "dias_do_mes": [], "dias_cobertos": 21, "ultimo_valor": 0, "navegador_autorizado": false,
    "aviso": { "canal": "whatsapp_cliente | so_integrante", "destino": "", "envio_autorizado": false }, "ultimo_aviso": null, "rotina": null, "cobranca": null },
  "rotinas": { "semanal": null },
  "legenda": { "briefing": {}, "base": "", "aprovada_em": null, "fontes": [] },
  "sazonalidade_materiais": [],
  "posts_usados": [],
  "ultima_subida": null, "ultima_analise": null, "ultima_otimizacao": null
}
```

Notas da forma:

- `anuncios[].origem`: "pacote" (a Subir criou; vazio vale "pacote") ou "anterior" (ja rodava; a Iniciar grava no estudo).
- `publicos`, `negocio.raio_km` e `raio_motivo`: a Iniciar levanta e grava no inicio; a Subir usa (regras-de-trafego.md, secao 3d). A lista de compradores segue em `meta.lista_compradores_publico_id`.
- `pagamento`: a Iniciar grava (forma em `recarga.md`); o roteiro de recarga atualiza `ultimo_aviso`, `ultimo_valor` e `cobranca`.
- `pagamento.cobranca`: `null` ou o Pix a receber, com `situacao` aberta, paga ou cancelada (forma em `recarga.md`, "Ciclo do Pix"). So uma por cliente [Della, 30-11-2026].
- `rotinas.semanal`: `null`, ou `{ "nome", "dia", "hora", "criada_em", "verificada_em", "dispensada_em" }` (regras-de-trafego.md, secao 4b).
- `pagamento.rotina`: `null`, ou `{ "nome", "criada_em", "verificada_em", "dispensada_em" }`: o sim (ou a dispensa) da recarga para este cliente (`recarga.md`).
- `status`: "em_cadastro" ate a Iniciar fechar o cadastro; depois "ativo" ou "pausado".
- `legenda.briefing`: o que a Iniciar puxou e perguntou para montar a legenda (forma livre, ver `legenda.md`); `legenda.fontes`: de onde veio cada item.
- Itens de `sazonalidade_materiais[]`: `{ "material", "tipo", "dia_semana", "vale_ate", "confirmado_por" }`.
- Itens de `materiais_para_reativar[]`: `{ "material", "post_id", "creative_id", "tipo", "melhor_periodo", "custo_no_periodo", "parado_desde", "reativado_em", "bloqueado_ate" }`.
- `negocio.horario_anuncio_venda`: a Iniciar grava; a Subir usa em compra e mensagem (regras-de-trafego.md, secao 3b).
- `legenda`: a Iniciar monta e grava (forma em `legenda.md`); a Subir usa e atualiza so com o sim do integrante.
- `sazonalidade_materiais`: a Iniciar e a Subir gravam (forma em regras-de-trafego.md, "Sazonalidade do material").
- `materiais_para_reativar`: a Iniciar grava no estudo e a Otimizar acrescenta ao pausar; a Subir le e marca `reativado_em`.
- `migracao`: a Iniciar escreve o plano; a Subir executa depois do sim do integrante e atualiza `semana`, `concluida` e `situacao`. `pausa.ids`: pecas que a Iniciar pausou ao pausar o cliente.
- `estudo.md`, na pasta do cliente: o estudo da conta que ja anunciava.
- `anuncios[].ultimo_aumento`: `null` ou `{ "data": "AAAA-MM-DD", "percentual": 0.2 }`. Guarda a ultima subida de verba do conjunto do anuncio (aumento ou redistribuicao recebida). Quem grava e a skill de otimizar. Quem le tambem e ela, para aplicar o limite de 20% por semana (M38).
- `verba.ciclo_dias` e 7: a venda dura uma semana (regras-de-trafego.md, secao 3b) [Della, 30-11-2026].
- Em seguidor e engajamento, varios itens de `anuncios[]` tem o mesmo `adset_id` (conjunto unico, secao 3c).
- `verba.por_criativo_semana` e o piso por criativo (padrao 50 reais por semana). A verba planejada de cada criativo e calculada por tipo a cada leva (`regras-de-trafego.md`, secao 8, M32); nao fica gravada aqui.
- `meta.pixel_id` igual a `0`, `null` ou vazio significa sem pixel.
- `anuncios[].campaign_id` e `anuncios[].leva`: a campanha do anuncio e a data da leva dela (a mesma de `campanhas.<tipo>[].leva`) [M44]. A Subir grava os dois. A Otimizar usa o `campaign_id` para ligar o anuncio a campanha: redistribuir verba entre campanhas e pausar campanha que ficou sem anuncio ativo.
- `campanhas.<tipo>` e uma lista, uma entrada por leva semanal.
- Valor no caso do cliente vence; campo vazio usa o padrao de `regras-de-trafego.md`.

Quem escreve cada campo:

| Campo | Quem escreve |
|---|---|
| `cliente`, `slug`, `status`, `conexao`, `meta`, `negocio`, `publicos`, `verba`, `metas`, `limiares` | iniciar-trabalho-de-trafego |
| `campanhas`, `anuncios[]` (criar), `posts_usados`, `ultima_subida` | subir-campanha-meta-ads |
| `rotinas.semanal` | iniciar-trabalho-de-trafego ou subir-campanha-meta-ads (quem criar a rotina ou registrar a dispensa) |
| `pagamento.cobranca`, `pagamento.ultimo_aviso`, `pagamento.ultimo_valor` | roteiro de recarga (`recarga.md`): rotina de recarga, conferencia ou pedido em conversa (a Analisar nao grava) |
| `pagamento` (forma, dias, aviso), `pagamento.rotina` | iniciar-trabalho-de-trafego e roteiro de recarga |
| `rotinas.semanal.verificada_em`, `pagamento.rotina.verificada_em` | a skill em conversa que conferiu a prova |
| `pausa.ids` | iniciar-trabalho-de-trafego |
| `migracao` | iniciar-trabalho-de-trafego (plano); subir-campanha-meta-ads (execucao) |
| `legenda` | iniciar-trabalho-de-trafego; subir-campanha-meta-ads so com o sim |
| `sazonalidade_materiais` | iniciar-trabalho-de-trafego e subir-campanha-meta-ads |
| `materiais_para_reativar` | iniciar-trabalho-de-trafego (estudo), otimizar-campanha-meta-ads (ao pausar), subir-campanha-meta-ads (`reativado_em`) |
| `anuncios[].estado` (`teste`, `dentro`, `observacao`), `anuncios[].semanas_na_media`, `ultima_analise` | analisar-campanha-meta-ads |
| `anuncios[].estado` (`pausado`; a Subir tambem grava, so na migracao), `anuncios[].sobrevida_usada`, `anuncios[].semanas_na_media` (so ao conceder sobrevida), `anuncios[].ultimo_aumento`, `campanhas.<tipo>[].status`, `ultima_otimizacao` | otimizar-campanha-meta-ads |

## Os dois modos de toda skill de campanha

```
SE a skill foi chamada numa conversa com o integrante:
  modo conversa: pode perguntar o que faltar, mostra o que vai fazer, segue
SE a skill foi chamada por rotina (o pedido diz "modo rotina", ou nao ha humano):
  modo rotina: nao pergunta nada
  sem cliente indicado → percorre os clientes com status "ativo" em clientes.json, um por vez
  nas rotinas do pacote so entra cliente com o sim registrado para aquela rotina [padrao Claudio]:
    semanal (subir, analisar, otimizar): rotinas.semanal.criada_em preenchido E dispensada_em vazio
    recarga: pagamento.rotina.criada_em preenchido E dispensada_em vazio
    cliente ativo sem o sim, mesmo indicado no pedido → nao mexer; constar em "Avisos"
    a conferencia do Pix roda so para o cliente do pedido, agendada com o sim
  depois do sim dado na criacao, nenhum passo da rotina pede nova aprovacao [Della, 30-11-2026]
    excecoes: regras-de-trafego.md, secao 4b, "O que ainda depende da pessoa", e recarga.md, "Excecoes"
  erro num cliente → registra no historico dele e segue para o proximo
  termina com um resumo curto por cliente (o que fez, o que pulou, por que)
  todo aviso que em conversa iria ao dono ("avisar o dono") e todo erro sem config.json vao para o resumo final, na secao "Avisos"
```

A secao "Avisos" do resumo final da rotina lista, por cliente: o aviso, o motivo que a Meta deu (quando houver) e o que o integrante precisa fazer. Por que: em rotina nao ha humano na conversa; o resumo e o historico sao onde o aviso fica.

## Rotina que nao rodou

Computador desligado no horario perde a rodada, e ninguem e chamado. Por isso a proxima conversa confere e avisa [Della, 30-11-2026].

```
SE uma skill do pacote comeca em modo conversa E o caso tem rotinas.semanal.criada_em ou pagamento.rotina.criada_em:
  achar a pasta da execucao pela programar-execucoes (listar; fica na pasta de execucoes agendadas dos Recursos do integrante) e ler logs/disparos.jsonl e logs/stdout.log
  rotina nao rodou =
    o historico.md do cliente nao tem a entrada "rodada da rotina ..." do ultimo horario esperado (contar so horarios depois de criada_em)
    OU nao ha linha com status "sucesso" no registro desde esse horario
    a falta de linha ja vale: nao esperar uma linha "perdida" no registro
  SE verificada_em da rotina esta vazio:
    SE o historico.md mostra uma rodada que leu e gravou de verdade, sem bloqueio de permissao → gravar verificada_em = data dessa rodada
    SENAO → avisar "rotina criada, ainda sem prova de que roda sozinha" e o que falta liberar (regras-de-trafego.md, secao 4b)
  codigo de saida "sucesso" nao e prova de que a rotina agiu [padrao Claudio]
  SE nao rodou, ou a rodada registrou bloqueio → dizer qual rotina, a data, o erro (se ha) e o que ficou sem fazer; oferecer rodar agora, com o sim
  SE rodou → mostrar os "Avisos" da ultima rodada que ainda pedem acao
  SE nao deu para ler o registro → dizer "nao consegui conferir se a rotina rodou"
SENAO:
  nenhuma acao necessaria
```

## Conexao: MCP ou API

O campo `conexao` do caso (ou `conexao_padrao` do config) decide. A skill `operar-meta-ads` diz, para cada tarefa, a ferramenta do MCP e o endpoint da API. As skills de campanha descrevem a TAREFA e apontam para a tabela da `operar-meta-ads`; nao repetem chamadas.

- MCP: servidor oficial da Meta `https://mcp.facebook.com/ads`. Lista de ferramentas em `conexao-mcp.md`. A skill manda o agente listar as ferramentas que enxerga antes da primeira chamada.
- API: Graph API (Marketing API), token do proprio integrante numa variavel de ambiente `META_ACCESS_TOKEN`. Nunca escrever o token em arquivo do pacote.
