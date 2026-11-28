# Etapa 02 - Especificação

## Por que existe

A Especificação transforma a Intenção confirmada em uma definição verificável da entrega. A IA pesquisa o domínio, propõe critérios e prova como cada requisito serve ao querer; a pessoa solicitante valida se esse conjunto descreve o resultado que deseja. Essa validação não exige que ela invente testes técnicos.

## Procedimento

SE há Intenção confirmada:
  ler a fonte de direção e os insumos pertinentes
  pesquisar padrões e fontes de domínio quando houver desconhecimento relevante
  propor entregáveis, destino, escopo, fora de escopo e restrições
  criar um ID estável para cada requisito
  registrar para cada ID: exigência, obrigatoriedade, porquê ligado à Intenção, critério, evidência e fonte do critério
SENAO:
  registrar `situacao: em_preparacao`
  retornar à lacuna da Etapa 01

SE há IDs propostos:
  criar uma Especificação versionada em produção da casa com a tabela `## Requisitos`, mesmo quando curta
  usar `assets/modelos/02-especificacao.md` quando ajudar a montar o documento
  vincular caminho e versão em `estado.json`; manter a proposta sem autoridade até o aceite humano
SENAO:
  completar a matriz antes de apresentá-la

SE um requisito for condicional:
  registrar a condição dentro da exigência
SENAO:
  marcar Obrigatório? como `Sim` ou `Não`

SE um critério for interpretativo:
  escrever uma rubrica observável e indicar o revisor proporcional
SENAO:
  escrever teste, dado ou artefato que prove o critério

SE houver pesquisa:
  registrar cobertura, fontes, corte temporal e condição de parada
  usar fonte primária ou declarar a limitação
  não inventar candidatos nem chamar uma lista de exaustiva para cumprir meta numérica
  aceitar resultado negativo quando o método aceito tiver sido seguido
SENAO:
  registrar que a Especificação não depende de pesquisa adicional

SE o requisito pedir fonte oficial de uma entidade:
  consultar página, API ou documento publicado sob controle dessa entidade
  registrar URL e data de consulta
SENAO SE somente fonte de terceiro estiver acessível:
  registrar a ausência da fonte oficial
  reduzir a afirmação ao que a fonte disponível sustenta ou pedir decisão de aceite
SENAO:
  registrar que nenhuma fonte adequada está acessível
  reduzir a afirmação ao alcance comprovável e registrar a condição de retomada

SE um dado factual for necessário:
  registrar unidade, período, escopo e fonte
SENAO SE o termo for ambíguo:
  escrever a condição observável que resolve a ambiguidade
SENAO:
  registrar que o requisito não depende de dado factual nem de termo ambíguo

SE o resultado principal incluir código:
  definir interface, entradas, saídas, erro esperado e cenário positivo e negativo com comando ou evidência de teste
SENAO:
  definir a prova própria do domínio

SE o pedido já fixar resultado e restrições:
  registrar a mensagem como fonte da proposta
  manter a versão como proposta até haver aceite explícito
SENAO SE faltar escolha material de resultado:
  apresentar proposta concreta e pedir somente a decisão faltante
SENAO:
  completar os critérios técnicos com fontes verificáveis

ENQUANTO NÃO cada ID tiver exigência, obrigatoriedade, critério, evidência e fonte suficiente:
  listar o campo faltante
  preencher o que puder ser verificado
  SE o campo depender de decisão material:
    registrar `situacao: em_preparacao`, a decisão pendente e a próxima ação de aguardar resposta
    apresentar a decisão e encerrar esta rodada
  SENAO SE a fonte necessária estiver inacessível:
    registrar `situacao: bloqueado` e a condição de retomada
    registrar a limitação e a condição de retomada
    parar a etapa
  SENAO:
    registrar o campo preenchido e continuar a matriz

SE todos os IDs e entregáveis estiverem definidos:
  conferir se cada obrigatório corresponde à Intenção confirmada e se não há contradição entre escopo, restrições e entregáveis
  conferir se critérios técnicos ou interpretativos têm fonte e avaliador adequados; marcar como incerto o que ainda não pode ser provado
  conferir se cada entregável tem formato, destino, conteúdo obrigatório e distinção entre atendido, lacuna e bloqueio
  simular uma entrega que passaria pelos critérios mas não realizaria o resultado da Intenção; se existir, corrigir os IDs ou levar a decisão de resultado à pessoa e repetir a simulação após a correção
  SE as conferências passarem e essa entrega desalinhada não passar pelos critérios:
    traduzir a proposta para a pessoa em termos de entrega, qualidade, limites, pendências e modo de conferir
    pedir aceite da versão ou a mudança material necessária, sem lhe devolver a criação dos critérios técnicos
  SENAO:
    corrigir o requisito com fontes disponíveis ou apresentar somente a decisão material que impede a correção
    manter a versão como proposta
SENAO:
  completar os campos executáveis antes de pedir aceite

SE a pessoa solicitante confirmou explicitamente a versão da Especificação:
  registrar fonte, alcance, versão e SHA-256 no registro do trabalho
  marcar a versão como governante
SENAO SE a pessoa solicitante pediu mudança no resultado ou no limite:
  preservar a versão proposta, revisar os IDs afetados e apresentar a nova versão
  manter o aceite da nova versão pendente
  registrar a próxima ação de aguardar resposta sobre a nova versão
SENAO:
  registrar `situacao: em_preparacao`
  manter a versão proposta
  apresentar o aceite junto do resultado provisório
  registrar a próxima ação de aguardar resposta sobre a versão apresentada

SE a Especificação ainda for proposta e houver autorização para rascunho local reversível antes do aceite formal:
  produzir a versão provisória em produção da casa
  rotular critérios como propostos e conferir preliminarmente
  não publicar, enviar, gastar ou marcar conclusão por esse atalho
SENAO SE a Especificação ainda for proposta:
  preservar a versão proposta e aguardar o aceite registrado antes da execução formal
SENAO:
  seguir para o Contrato sem aplicar a exceção de rascunho

## Saída e avanço

SE a versão governante aprovada pela pessoa corresponder à Intenção confirmada, contiver todos os IDs, definir cada entregável, não tiver contradição conhecida e cada obrigatório tiver verificação viável e autorização identificada:
  avançar para o Contrato de Trabalho
SENAO:
  registrar `situacao: em_preparacao` se a lacuna for executável pelo agente
  registrar `situacao: bloqueado` se a lacuna exigir fonte, capacidade ou autoridade externa indisponível
  manter a Especificação em produção e registrar a lacuna ou decisão pendente
