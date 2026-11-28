# Etapa 03 - Contrato de Trabalho

## Por que existe

O contrato transforma requisitos aceitos em uma missão executável por agente. A Especificação faz o papel de definição do resultado, semelhante à função de um PRD; o Contrato reúne essa definição, o contexto, os meios, as permissões e a prova de conclusão. Um prompt ou Goal pode iniciar a missão, mas não substitui as versões governantes.

O Contrato contém o ciclo de execução completo para o agente: observar o estado, escolher uma unidade autorizada, produzir, medir a diferença pelos IDs, corrigir dentro dos limites e registrar a próxima ação. Ele funciona mesmo quando não existe ferramenta de Goal ou outra skill de escrita de prompt.

## Procedimento

SE Intenção e Especificação têm versões governantes:
  listar fontes, capacidades, skills, revisores e ferramentas realmente acessíveis
  classificar cada recurso como confirmado, indisponível, desconhecido ou não aplicável
  para cada entregável e requisito, procurar primeiro peça ou processo existente que cumpra o resultado
  decidir e registrar REUTILIZAR, ADAPTAR ou CRIAR, citando a peça encontrada, o que falta e por que a opção atende aos IDs
  não duplicar trabalho existente por falta de busca nem forçar reuso que descumpra a Especificação
  mapear cada ID a uma unidade de execução e a uma prova
  definir executor, decisor, revisor, dependência, destino, limite, tentativas, parada e retorno
  classificar a autonomia de cada unidade em LIVRE, JÁ AUTORIZADA, PROIBIDA ou RESERVADA À PESSOA, com fonte e alcance
  definir como o agente retoma após interrupção e como trata falha, parcial ou prova ausente
  registrar a missão do agente, a fonte da verdade e a próxima ação executável sem depender de microinstrução humana
SENAO:
  registrar `situacao: bloqueado`
  registrar a fonte ou decisão que falta
  não declarar contrato aprovado

SE o trabalho for curto:
  criar Contrato conciso e versionado em produção da casa, cobrindo decisão de reuso, IDs, autorização e prova
SENAO:
  criar `03 - Contrato de Trabalho.md` em produção da casa
  usar `assets/modelos/03-contrato.md` quando o documento próprio ajudar o rastreio

SE a divisão de trabalho estiver ambígua:
  usar atividades e primitivas da pesquisa de origem somente como lente opcional
  registrar a decisão concreta de executor, decisor e revisor
  não impor classificação completa nem percentuais fixos de autonomia
SENAO:
  manter a divisão já aceita

SE uma unidade foi classificada como LIVRE:
  executar o meio reversível dentro do objetivo, dos dados e dos limites do Contrato sem pedir microaprovação
SENAO SE foi classificada como JÁ AUTORIZADA:
  citar pedido ou decisão registrada, seu alcance e a ação coberta; executar sem repetir a pergunta
SENAO SE foi classificada como PROIBIDA:
  excluir a ação do plano executável; não convertê-la em autorização implícita por capacidade técnica
SENAO SE foi classificada como RESERVADA À PESSOA:
  apresentar a decisão concreta e seu efeito; aguardar resposta antes da unidade dependente
SENAO:
  manter a unidade fora da execução até classificar sua autoridade

SE a entrega tiver efeito financeiro, público, jurídico, profissional ou estratégico relevante:
  definir revisor e aceite proporcionais à consequência, indicando qual decisão pertence à pessoa
  não atribuir autoridade profissional ao agente só porque ele consegue produzir o artefato
SENAO:
  usar revisão proporcional ao critério sem criar um aprovador artificial

SE o resultado principal for código:
  ler `AGENTS.md`, documentação do repositório, comandos de teste e processo de engenharia disponível
  SE houver processo documentado no repositório:
    nomear o processo no contrato e seguir seus gates
  SENAO:
    registrar contrato técnico mínimo com interface, entradas, saídas, erro, teste positivo, teste negativo e comando de verificação
  SE houver pedido de teste primeiro:
    escrever e executar primeiro um teste que falhe pelo comportamento ausente
    implementar o comportamento e repetir o teste até passar
    executar os testes de regressão pertinentes antes de afirmar conclusão
  SENAO:
    executar os testes positivos, negativos e de regressão pertinentes depois da implementação
  não afirmar que seguiu processo inexistente
SENAO:
  escolher o processo especializado do domínio, quando houver

SE a classificação ou a fonte de uma unidade mudar:
  atualizar o Contrato e o registro de decisão antes de agir
  SE mudar finalidade, requisito, orçamento ou efeito externo irreversível:
    levar a decisão concreta à pessoa solicitante
  SENAO:
    seguir a categoria e o alcance vigentes sem pedir a mesma permissão novamente
SENAO:
  aplicar a classificação já registrada

SE uma unidade depender de capacidade não observada:
  testar a capacidade em leitura ou simulação autorizada
  registrar o resultado antes de declará-la disponível
SENAO:
  usar a capacidade confirmada

SE o Contrato tiver objetivo, versões governantes, todos os IDs aceitos ligados a unidades ou a uma não aplicação justificada, provas dos obrigatórios, categorias de autonomia, fonte de autorização, revisão proporcional, limites e parada identificados:
  registrar o Contrato como documento versionado e vinculá-lo em `estado.json` com caminho, versão, fonte de autorização e hash
  avançar à Execução somente quando a autorização do Contrato estiver registrada e sua versão íntegra
  SE a interface exigir um prompt de disparo ou o Contrato selecionar mecanismo contínuo:
    escrever na mensagem ao executor ou no registro do trabalho um disparo curto com objetivo, localização das versões vigentes, primeira unidade, ciclo observar-executar-verificar-corrigir, limites, condição de parada e formato de retorno
    não redefinir os requisitos nem criar outro contrato governante
  SENAO:
    entregar as versões governantes diretamente na Etapa 04
  SE o executor não puder ler a casa do trabalho:
    incluir no mesmo envio uma cópia identificada das versões vigentes, com os IDs, limites e provas necessários
    SE a superfície não comportar a missão completa sem truncar:
      registrar a limitação, não iniciar essa execução e parar a unidade
    SENAO:
      registrar o pacote que o executor receberá
  SENAO:
    manter o acesso direto às versões vigentes
  SE a pessoa tiver pedido um mecanismo contínuo e ele estiver disponível:
    registrar o veículo escolhido e o disparo para a Etapa 04, sem executar a unidade nesta etapa
  SENAO SE a pessoa tiver exigido esse mecanismo e ele estiver indisponível:
    registrar a limitação, não iniciar a unidade por outro veículo sem nova decisão e parar
  SENAO:
    registrar o agente executor e o Contrato ou pacote completo que receberá na Etapa 04
SENAO:
  não iniciar execução formal nem gerar prompt que disfarce lacuna do Contrato

ENQUANTO houver ID aceito sem decisão REUTILIZAR/ADAPTAR/CRIAR, unidade, prova, executor, categoria de autonomia, fonte de autoridade e condição de parada nem não aplicação justificada:
  localizar o vínculo faltante
  completar o contrato com evidência disponível
  SE o vínculo exigir mudança de finalidade, requisito ou permissão:
    registrar `situacao: bloqueado` e a decisão pendente
    apresentar a decisão material e parar
  SENAO SE a capacidade não puder ser observada:
    registrar `situacao: bloqueado` e a condição de retomada
    registrar impedimento e condição de retomada
    parar
  SENAO:
    registrar o vínculo completado e continuar o contrato

SE uma frente estiver bloqueada e outra for independente e autorizada:
  continuar a frente livre
  registrar o bloqueio separado
SENAO SE todas as frentes estiverem bloqueadas:
  registrar `situacao: bloqueado`
  registrar causa, evidência e condição de retorno
  parar a execução

## Saída e avanço

SE o contrato cobrir todos os IDs aceitos, recursos confirmados ou impedimentos honestos, uma categoria de autonomia fundamentada por unidade, revisão proporcional, verificação preparada e próxima ação que o agente consiga executar sem microgestão:
  avançar para a Execução
SENAO:
  registrar `situacao: em_preparacao` ou `situacao: bloqueado` conforme o campo pendente seja executável ou dependa de decisão externa
  manter o contrato em produção e registrar o campo ou decisão pendente
