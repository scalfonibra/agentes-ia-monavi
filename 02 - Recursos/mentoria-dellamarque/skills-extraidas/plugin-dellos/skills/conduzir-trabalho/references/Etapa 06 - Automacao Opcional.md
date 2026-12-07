# Etapa 06 — Automação opcional

## Por que existe

Repetição amplia o alcance de uma autorização. Uma rodada bem-sucedida não prova que as próximas serão seguras, corretas ou capazes de recuperar falhas.

## Procedimento

SE o trabalho for pontual:
  registrar `automacao: {situacao: nao_aplicavel, fonte: <pedido ou decisão>}` em `estado.json`
  registrar `situacao: em_preparacao` e devolver o fechamento ao `SKILL.md`
SENAO SE a pessoa solicitante tiver pedido repetição:
  definir gatilho, entrada, saída, frequência, responsável, limite e prova por rodada
  definir recuperação ou alerta para cada falha relevante
  indicar o destinatário real de cada alerta
  localizar a capacidade real de agendamento e as regras do destino
  SE não houver capacidade de agendamento acessível:
    registrar a proposta e a condição de ativação, sem chamar a automação de ativa
  SENAO:
    usar a capacidade observada nos testes e na ativação autorizada
SENAO:
  registrar `automacao: {situacao: nao_aplicavel, fonte: <pedido ou decisão>}` em `estado.json`
  registrar `situacao: em_preparacao` e devolver o fechamento ao `SKILL.md`

SE houver desenho de automação aprovado:
  testar caso normal, falha, entrada incompleta, duplicidade e parada dentro do escopo autorizado
SENAO:
  registrar `situacao: bloqueado` e a configuração ou autorização que falta
  manter a automação sem ativação

SE os testes passarem e houver autorização específica:
  ativar somente pela ferramenta real
  registrar ID ou configuração observada, recuperação, alerta, desativação e próxima verificação
  registrar `automacao: {situacao: ativa, fonte: <autorização>, evidencias: [<comprovante-local>]}` em `estado.json`
SENAO SE os testes passarem e faltar autorização, ferramenta ou configuração:
  registrar `situacao: bloqueado` e a condição necessária para ativar
  registrar falha de ativação sem chamar a automação de ativa
SENAO:
  registrar `situacao: inconclusivo` e a evidência ou teste que faltou
  registrar falha ou aceite faltante
  não ativar

ENQUANTO NÃO cada rodada produzir prova contra os critérios vigentes:
  executar a rodada autorizada
  conferir entrada, resultado, recuperação e alerta
  registrar a evidência nova
  SE houver falha:
    executar recuperação ou alertar o destinatário real conforme o contrato
    registrar a rodada como falha
  SENAO:
    registrar a rodada como aprovada no alcance testado
  SE a recuperação não resolver ou o limite for atingido:
    SE o limite tiver sido atingido:
      registrar `situacao: limite_atingido`
    SENAO:
      registrar `situacao: bloqueado`
    parar a automação e registrar a condição de retomada
  SENAO:
    continuar a próxima rodada até a condição de saída

SE houver recorrência real:
  usar `assets/modelos/06-automacao.md`
SENAO:
  não criar configuração de recorrência

SE a automação exigir cron, webhook, acesso novo ou mecanismo:
  seguir a governança e as autorizações do ambiente para criar ou alterar esse componente
  SE a capacidade ou a autorização necessária não estiver disponível:
    registrar o impedimento e não ativar
  SENAO:
    testar o componente pela mesma matriz de caso normal, falha, entrada incompleta, duplicidade e parada
SENAO:
  manter a automação dentro do contrato aprovado

## Saída e conclusão

SE a automação estiver marcada como não aplicável:
  devolver ao `SKILL.md` a marcação de não aplicável
  deixar o `SKILL.md` registrar `situacao: concluido` somente depois do fechamento completo
SENAO SE a automação estiver ativa e houver prova por rodada:
  devolver ao `SKILL.md` a configuração e as provas observadas
  deixar o `SKILL.md` registrar `situacao: concluido` somente depois do fechamento completo
SENAO SE houver proposta ou teste concluído sem autorização, ferramenta ou configuração de ativação:
  registrar `situacao: bloqueado` e a condição necessária
  não devolver a situação como automação ativa ou não aplicável
SENAO:
  registrar `situacao: inconclusivo` e a prova faltante ou o teste falho
  não devolver a situação como automação ativa ou não aplicável
