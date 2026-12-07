---
name: gerenciar-campanha-meta-ads
description: >-
  Ative quando o dono do negócio quiser criar, subir, configurar ou alterar uma
  campanha Meta Ads, inclusive nome, objetivo, orçamento, público, localização,
  idade, posicionamento, programação, pixel, criativo, imagem, legenda, link ou
  anúncio; também quando pedir para pausar, reativar, trocar público, aumentar
  verba ou colocar um criativo no tráfego. Frases comuns: "cria uma campanha",
  "sobe esse anúncio", "troca o público", "muda o orçamento", "pausa essa
  campanha", "coloca essa imagem no ar", "usa só Instagram e Reels". Traduz o
  pedido em plano técnico, simula, cria tudo pausado, verifica por leitura e pede
  confirmação financeira separada antes de ativar. Não ative para somente
  analisar desempenho; use analisar-campanha-meta-ads. Não exclui peças.
---

# Gerenciar Campanha Meta Ads

## Por que existe

Na Meta, “trocar o público” significa editar o conjunto; “trocar a imagem” normalmente significa criar outro criativo; e “colocar no ar” pode liberar gasto real imediatamente. A pessoa não precisa conhecer essa hierarquia, mas o agente precisa traduzi-la sem improvisar campos ou esconder o impacto financeiro.

Esta skill conduz criação e edição com duas travas: toda escrita é simulada antes e toda peça nova nasce pausada. Ativação é um ato separado, autorizado depois que a configuração gravada foi consultada novamente.

## Ponto de entrada

```
SE a pessoa quer estrutura nova:
  modo CRIAR
SE quer mudar nome, orçamento, público, idade, posição ou status:
  modo EDITAR
SE quer trocar imagem, vídeo, legenda, link ou rastreamento do criativo:
  modo SUBSTITUIR CRIATIVO
SE quer pausar:
  modo PAUSAR
SE quer ativar, reativar ou "colocar no ar":
  modo ATIVAR
SE quer apenas saber o que deveria fazer:
  usar analisar-campanha-meta-ads; não escrever
```

## Processo

### Passo 1 — Provar conta e permissão

Uma escrita na conta errada é recuperável apenas com trabalho manual e pode gerar gasto. O primeiro retorno precisa provar a identidade e a moeda da conta.

```
SE iniciando qualquer modo:
  executar `python3 scripts/meta_ads_write.py check`
  conferir identidade, ad_account_id, nome, moeda, fuso, status e fonte de pagamento
  SE erro 190 → parar e pedir renovação do token
  SE falta ads_management → parar e indicar permissão ausente
  SE conta está desativada, sem pagamento ou restrita → não criar nem ativar
  SE a pessoa não reconhece a conta → parar
SENAO:
  não preparar escrita
```

### Passo 2 — Resolver a peça atual

Campanha, conjunto, criativo e anúncio possuem IDs diferentes. Alterar o nível errado pode não produzir erro, mas muda outra coisa.

```
SE modo EDITAR, SUBSTITUIR CRIATIVO, PAUSAR ou ATIVAR:
  listar peças e resolver o ID por correspondência exata
  consultar o estado atual com `details`
  mostrar nome + ID + status antes de continuar
  SE houver nomes duplicados ou ambíguos → pedir escolha
SE modo CRIAR:
  executar `assets --type pages|pixels|audiences` para descobrir ativos da conta
  obter a mídia local indicada pela pessoa e validar sua existência antes do upload
```

### Passo 3 — Traduzir o objetivo do negócio

O objetivo técnico governa quais destinos, eventos e campos serão aceitos. Não basta escolher “vendas” porque parece melhor.

```
SE a pessoa quer compra em site:
  objetivo = OUTCOME_SALES
  exigir destino válido e evento de conversão comprovado
SE quer lead por formulário, site ou mensagem:
  objetivo = OUTCOME_LEADS
  registrar onde o lead acontece antes de montar conjunto
SE quer visita ao site ou perfil:
  objetivo = OUTCOME_TRAFFIC
  escolher optimization_goal e destination_type coerentes
SE quer interação com conteúdo ou mensagens:
  objetivo = OUTCOME_ENGAGEMENT
SE quer alcance ou lembrança:
  objetivo = OUTCOME_AWARENESS
SE quer instalação ou evento de aplicativo:
  objetivo = OUTCOME_APP_PROMOTION
SENAO:
  perguntar qual ação concreta uma pessoa deve realizar depois de ver o anúncio
```

Consultar `references/plano-e-objetivos.md` antes de fechar o plano.

### Passo 4 — Fechar o briefing mínimo

Perguntas técnicas demais transferem o trabalho para o aluno. O agente infere o que puder e pergunta apenas o que muda a estrutura.

```
SE modo CRIAR:
  obter ou inferir:
    resultado desejado e destino
    orçamento e se é diário ou total
    data de início/fim
    localização, idade e público
    posicionamento automático ou manual
    identidade Page/Instagram
    evento/pixel quando houver conversão fora da Meta
    mídia, texto, título, botão, link e rastreamento
  fazer uma pergunta por vez somente para campos bloqueantes

SE modo EDITAR:
  obter valor novo e motivo
  preservar todos os campos que não fazem parte do pedido

SE qualquer valor financeiro estiver ambíguo:
  não converter nem assumir; pedir valor e periodicidade
```

### Passo 5 — Montar e mostrar o plano

O plano é a fronteira entre linguagem humana e payload. Ele precisa ser legível pela pessoa e executável pelo cliente local.

```
SE briefing está completo:
  criar JSON seguindo `references/plano-e-objetivos.md`
  manter status=PAUSED em campanha, conjunto e anúncio novos
  mostrar antes da escrita:
    objetivo e destino
    público e posicionamentos
    orçamento na moeda da conta e gasto máximo possível
    programação
    criativo, texto, botão e link
    peças que serão criadas ou alteradas
    campos que não poderão ser editados depois
  pedir confirmação do plano
SENAO:
  não criar arquivo de execução
```

### Passo 6 — Simular a chamada

O cliente local é fail-closed: sem `--execute`, ele só valida e mostra endpoint + payload sem segredo.

```
SE a pessoa confirmou o plano:
  executar o comando correspondente sem `--execute`
  revisar endpoint, conta, campos, unidades monetárias e status
  SE simulação rejeitar o plano → corrigir e mostrar novamente o que mudou
  SE simulação estiver correta → pedir autorização para criar/editar pausado
SENAO:
  não executar simulação de escrita como se fosse autorização
```

Consultar `references/operacoes-graph-api.md` para os comandos.

### Passo 7 — Executar pausado e guardar IDs

IDs ligam campanha → conjunto → criativo → anúncio. Perder um ID ou seguir após erro cria estrutura incompleta.

```
SE a pessoa autorizou a escrita pausada:
  o agente orquestra os comandos isolados; não existe comando único de cascata
  repetir o comando com `--execute`
  guardar cada ID retornado no plano/registro local
  em estrutura nova, executar na ordem:
    campanha → conjunto → upload → criativo → anúncio
  SE uma etapa falhar:
    parar a cascata
    manter tudo que já nasceu PAUSED
    reportar código, subcódigo e etapa
SENAO:
  não chamar a API
```

### Passo 8 — Verificar por leitura

Resposta `success:true` prova que a Meta aceitou a chamada, não que todos os campos ficaram como planejados.

```
SE uma escrita terminou:
  consultar novamente cada peça criada ou alterada
  comparar campo por campo com o plano
  verificar status PAUSED, orçamento, objetivo, targeting, identidade, link e rastreamento
  SE criativo de vídeo não devolver a legenda:
    conferir payload salvo e preview no Ads Manager
  SE qualquer campo divergir:
    manter PAUSED e reportar a divergência
  SE todos os campos verificáveis baterem:
    marcar CONFIGURAÇÃO APROVADA
```

### Passo 9 — Ativar com confirmação financeira separada

Criar pausado não gasta; ativar pode gastar imediatamente. A confirmação anterior não vale para esta etapa.

```
SE modo ATIVAR ou configuração nova foi aprovada:
  mostrar novamente:
    peças que ficarão ACTIVE
    orçamento diário ou total
    data de início/fim
    gasto máximo conhecido
  perguntar explicitamente se pode ativar com esse custo
  SE a pessoa confirmar:
    executar update status=ACTIVE com `--execute --confirm-activation`
    ativar na ordem campanha → conjunto → anúncio
    consultar status e effective_status depois
  SENAO:
    deixar PAUSED
```

### Passo 10 — Tratar edição e substituição

Alguns campos são atualizáveis; outros exigem uma peça nova. Tentar forçar update pode ser aceito sem persistir.

```
SE mudar nome, status, orçamento permitido, público, idade ou posicionamento:
  criar diff entre estado atual e proposto
  simular e atualizar somente os campos do pedido

SE aumentar orçamento:
  mostrar antes/depois e pedir confirmação própria
  usar `--confirm-budget-change` na execução

SE mudar conteúdo do criativo, legenda, imagem, vídeo, link ou url_tags:
  criar novo criativo
  verificar o novo criativo
  reapontar o anúncio para o novo creative_id
  não tentar editar conteúdo do criativo antigo

SE mudar attribution_spec após o conjunto existir e a API rejeitar:
  propor criar novo conjunto pausado; não excluir o atual
```

## Backstops

Ativação sem custo explícito abre gasto real sem consentimento informado.

```
SE não foi mostrado orçamento na moeda da conta:
  bloquear ativação
```

Configuração criada ativa elimina a janela de verificação.

```
SE plano de criação contém status ACTIVE:
  substituir por PAUSED; o cliente também recusará
```

Criativo é imutável no conteúdo.

```
SE pedido altera imagem, vídeo, legenda, link ou rastreamento:
  recriar criativo e reapontar anúncio; não enviar update ao criativo
```

Advantage+ impõe regras próprias de segmentação.

```
SE targeting_automation.advantage_audience = 1:
  exigir age_max=65
```

Posicionamento Reels não pertence ao campo de posições do Facebook.

```
SE facebook_positions contém reels:
  remover e manter reels somente em instagram_positions
```

Campos financeiros têm unidades e significados diferentes.

```
SE moeda não é BRL ou unidade mínima não foi validada:
  não converter orçamento silenciosamente
SE precisar de saldo disponível:
  não usar balance como saldo
```

Exclusão é destrutiva e não faz parte desta versão.

```
SE a pessoa pedir para excluir:
  oferecer pausar ou arquivar no painel
  não chamar DELETE
```

## Limites

### O que esta skill cobre

- Criar e editar campanha, conjunto, criativo e anúncio.
- Upload de imagem local para a biblioteca da conta.
- Criativo de imagem única, carrossel e boost de publicação elegível quando os ativos permitirem.
- Pausar e ativar com confirmação separada.
- Público geográfico/demográfico, públicos existentes, Advantage+ e posicionamentos.

### O que esta skill não cobre

- Excluir peças.
- Criar público de engajamento de Instagram/Facebook quando a Meta restringe isso à interface.
- Instalar pixel, Conversions API ou checkout.
- Escolher estratégia de negócio sem objetivo e orçamento do dono.
- Garantir aprovação do anúncio ou resultado financeiro.
- Gerenciar contas de terceiros sem acesso e permissões adequados.

## Política de revisão

Revisar quando a Meta mudar objetivos, campos, versões, regras de Advantage+, formatos de criativo ou mutabilidade; quando aparecer erro real não coberto; ou quando a auditoria do Entregável 3 mudar o contrato local da conexão.
