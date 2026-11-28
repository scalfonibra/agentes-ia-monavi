# Etapa 04 - Execução

## Por que existe

A execução é o trabalho do agente dentro do Contrato vigente: escolher a próxima unidade, realizar, conferir, corrigir e continuar. Um Goal pode manter esse ciclo entre interações quando solicitado, mas seu estado não prova a entrega. O mesmo recorte não deve ser executado ao mesmo tempo por Goal e por outro agente.

## Procedimento

SE o Contrato tiver uma unidade autorizada e executável:
  reler o registro do trabalho, a Intenção, a Especificação e o Contrato vigentes
  escolher a próxima unidade pela dependência e pelo ID que ela atende
  identificar executor, processo técnico, limite, evidência exigida e condição de parada
SENAO:
  registrar `situacao: bloqueado`, parcial e condição observável de retomada
  parar a frente sem inventar execução

SE a execução atravessar sessões, tiver várias unidades ou envolver mais de um agente:
  SE já houver registro equivalente das unidades na casa:
    continuar nesse registro
  SENAO:
    criar `04 - Execucao.md` em produção da casa usando `assets/modelos/04-execucao.md`
    ligar o documento ao registro do trabalho
  usar o registro escolhido para unidades, resultados, provas, falhas, correções e próxima ação
SENAO:
  registrar o andamento proporcional no registro existente da casa

SE o resultado principal incluir código:
  entregar ao executor o processo de engenharia nomeado no Contrato ou o procedimento técnico mínimo da Etapa 03, incluindo testes e gates
SENAO SE o domínio exigir pesquisa ou revisão:
  exigir do executor as fontes e a revisão acordadas no Contrato antes de afirmar correção
SENAO:
  entregar ao executor o ciclo desta etapa e os critérios do Contrato; acrescentar processo especializado somente quando estiver registrado

SE o Contrato selecionar um mecanismo contínuo para a unidade e ainda não houver execução ativa registrada:
  iniciar o mecanismo com o disparo preparado na Etapa 03 e as versões vigentes acessíveis ao executor
  SE o início produzir identificador real:
    registrar identificador, recorte e situação no registro do trabalho
  SENAO:
    registrar a falha de início e não afirmar que o mecanismo está ativo
    parar a unidade dependente
SENAO:
  preservar o executor já registrado para esta unidade

SE houver Goal ou outro mecanismo contínuo ativo para esta unidade:
  conferir seu identificador e o recorte assumido no registro do trabalho
  ler o resultado e as evidências reais produzidas pelo mecanismo
  SE a unidade ainda estiver em execução sem resultado observável:
    registrar a próxima ação de aguardar ou acompanhar esse resultado
    encerrar este acionamento sem iniciar a mesma unidade por outro executor
  SENAO:
    tratar a saída recebida como candidata à conferência, não como aceite automático
SENAO SE a unidade for delegada a outro agente:
  enviar objetivo, contexto, versões governantes, autoridade, entrega, critério e limite
  manter um único escritor na peça
  receber artefato e evidência antes de incorporá-los
SENAO:
  executar a unidade diretamente com a ferramenta real disponível

SE houver resultado observável da unidade:
  salvar a peça em produção da casa
  comparar resultado e evidência com o ID correspondente da Especificação
  registrar no acompanhamento escolhido o realizado, a prova, a falha quando houver e a próxima ação
SENAO:
  registrar o impedimento ou a falta de prova, preservar o parcial e parar a frente dependente

SE o plano operacional ficar inviável e o resultado continuar possível dentro do mandato:
  registrar a evidência do problema
  escolher novo meio sem mudar finalidade, requisito ou permissão
  registrar o efeito no Contrato e continuar
SENAO SE requisito, finalidade ou permissão material precisar mudar:
  preservar as versões vigentes e voltar à etapa dona da decisão
  registrar `situacao: em_preparacao` e a próxima decisão necessária
  parar a unidade dependente
SENAO:
  manter o plano vigente

ENQUANTO NÃO a unidade atender o critério do ID ou tiver impedimento registrado:
  conferir tentativas, prazo e progresso contra os limites do Contrato
  SE houver correção executável dentro do mandato e dos limites:
    enviar a diferença observada ao executor já designado ou corrigir diretamente quando não houver delegação
    não abrir segundo executor para a mesma unidade ativa
    conferir a nova saída e registrar prova, contador e próxima ação
  SENAO SE o limite do Contrato tiver sido atingido:
    registrar `situacao: limite_atingido`, parcial, tentativas e condição de retomada
    parar a frente dependente
  SENAO SE faltar fonte, capacidade ou decisão fora do mandato:
    registrar `situacao: bloqueado`, causa, parcial e condição de retomada
    parar a frente dependente
  SENAO:
    registrar `situacao: inconclusivo`, prova faltante e próximo teste possível
    parar a frente dependente

## Saída e avanço

SE houver entregável observável em produção da casa e registro proporcional das unidades, falhas, correções e comprovantes:
  avançar para a Verificação sem declarar aceite final
SENAO:
  manter a execução em produção e devolver o impedimento ou a próxima ação verificável
