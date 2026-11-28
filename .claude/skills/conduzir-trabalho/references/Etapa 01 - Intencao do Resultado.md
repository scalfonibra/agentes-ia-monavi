# Etapa 01 - Intenção do resultado

## Por que existe

A Intenção registra o querer humano antes da lista de tarefas. A IA pode identificar lacunas e organizar a síntese; só a pessoa solicitante pode confirmar que a síntese representa a direção que ela quer. Por isso, campos preenchidos não bastam para encerrar esta etapa.

O agente conduz a extração do querer a partir da fala, dos registros e dos fatos observados. Sua síntese precisa ajudar a pessoa a reconhecer ou corrigir a própria intenção; uma proposta inventada pelo agente não vira Intenção por estar bem escrita.

## Procedimento

SE querer, finalidade ou decisão apoiada, destinatário, resultado desejado e limite material de escopo ou risco estão definidos:
  registrar no registro do trabalho a fonte e o alcance de cada decisão
  propor subobjetivos somente quando estiverem ligados ao querer e ao resultado
SENAO:
  recuperar as palavras da pessoa sobre o querer e separar delas as interpretações do agente
  separar fatos, inferências e desconhecidos
  pesquisar o que estiver acessível sem devolver pesquisa à pessoa solicitante
  SE a pessoa descreveu só uma solução, tarefa ou formato sem resultado esperado:
    manter esse meio como hipótese e escolher como primeira lacuna a mudança que a pessoa quer obter
  SENAO:
    escolher a primeira lacuna que pode mudar o resultado ou o aceite, nesta ordem: finalidade ou decisão apoiada, destinatário, resultado desejado, limite de escopo ou risco

ENQUANTO NÃO finalidade, destinatário, resultado desejado e limite material estiverem definidos:
  resolver uma lacuna por rodada
  SE a resposta depender de decisão da pessoa solicitante:
    apresentar uma pergunta concreta sobre a primeira lacuna material; se houver uma leitura sustentada pela fala, apresentá-la como hipótese corrigível na mesma pergunta
    registrar `situacao: em_preparacao`, a pergunta pendente e a próxima ação de aguardar a resposta
    encerrar esta rodada na pergunta e preservar o rascunho
  SENAO SE a informação não estiver acessível:
    registrar `situacao: bloqueado` e a condição de retomada
    registrar a ausência, seu efeito e a condição de retomada
    parar a etapa
  SENAO:
    registrar a resposta observada, sua fonte e continuar pela próxima lacuna

SE querer, direção, porquê, uso, destinatário, resultado e limites estiverem definidos ou marcados como desconhecidos com razão:
  confrontar a síntese com o querer original
  conferir se uma entrega alinhada pode ser distinguida de outra fora do propósito
  conferir se toda ambiguidade capaz de mudar o escopo foi resolvida ou apresentada como decisão pendente
  conferir se cada subobjetivo serve à direção, sem ampliar a missão
  imaginar uma entrega que satisfaz o texto mas frustraria o querer; se ela couber, identificar o limite ou a decisão que falta
  conferir se a síntese usa a intenção da pessoa em vez de acrescentar uma finalidade inventada pelo agente
  SE as conferências passarem e a entrega frustrante não couber na síntese:
    apresentar à pessoa uma síntese curta em sua linguagem, com resultado, uso, limites e pendências materiais
  SENAO:
    corrigir com as fontes disponíveis ou fazer uma pergunta sobre a primeira decisão material que falta
    manter a síntese como proposta incompleta
SENAO:
  resolver a primeira lacuna material com uma pergunta por rodada; não apresentar versão como completa

SE a pessoa solicitante confirmar explicitamente a síntese ou a versão apresentada:
  registrar mensagem ou documento governante, data, alcance e versão
  marcar a Intenção como confirmada
SENAO SE a pessoa solicitar ajuste:
  incorporar a decisão, preservar a versão anterior e apresentar a síntese revista
  manter a confirmação da nova versão pendente
  registrar a próxima ação de aguardar confirmação da versão revista
SENAO:
  manter o aceite pendente, inclusive diante de silêncio
  registrar `situacao: em_preparacao` e a próxima ação de aguardar confirmação da síntese apresentada
  permitir rascunho local reversível somente quando o pedido já o autorizou

SE a síntese da Intenção está suficiente para ser apresentada:
  criar uma versão identificável em produção da casa, curta quando o trabalho for simples
  usar `assets/modelos/01-intencao.md` quando sua estrutura ajudar
  vincular caminho e versão em `estado.json`; após confirmação explícita, registrar decisor, fonte e SHA-256 da mesma versão
SENAO:
  manter rascunho provisório sem registrar aprovação

SE descoberta posterior invalidar a Intenção:
  preservar a versão anterior
  registrar a nova evidência
  reabrir somente a decisão afetada
SENAO:
  manter a versão vigente

## Saída e avanço

SE a Intenção versionada identificar querer, direção, porquê, uso, destinatário, situação observada, limites, subobjetivos e desconhecidos, permitir distinguir entrega alinhada de desvio, não tiver ambiguidade bloqueante e ligar cada subobjetivo ao querer:
  SE a mesma síntese tiver confirmação explícita da pessoa solicitante registrada:
    avançar para a Especificação
  SENAO:
    manter a confirmação pendente e não iniciar a Especificação formal
    registrar a próxima ação de aguardar resposta sobre a mesma síntese
SENAO:
  registrar `situacao: em_preparacao` quando a lacuna puder ser resolvida no trabalho
  registrar `situacao: bloqueado` quando depender de fonte, capacidade ou autoridade externa indisponível
  manter a Intenção em produção e registrar a lacuna ou a confirmação que impede especificá-la
