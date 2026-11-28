# Etapa 05 - Verificação

## Por que existe

A verificação confronta o resultado com o querer e com todos os requisitos aceitos. A declaração do executor e o teste estrutural são insumos; o veredito precisa de evidência ligada aos IDs.

## Procedimento

SE houver entrega para conferir:
  recuperar pelo registro do trabalho a Intenção, a Especificação e o Contrato vigentes
  extrair todos os IDs obrigatórios e condicionais da fonte aprovada
  construir matriz com exigido, realizado, evidência, método, verificador, situação e limitação
  conferir propósito, restrições, entregáveis reais e autorização
SENAO:
  registrar `situacao: em_preparacao`
  registrar o que falta produzir
  retornar à Execução

SE a matriz for usada:
  classificar cada ID como atendido, falhou, inconclusivo ou não aplicável com justificativa
  marcar requisito obrigatório omitido como falha
  marcar requisito condicional como não aplicável somente quando a condição não ocorreu e a justificativa estiver registrada
  aplicar rubrica e revisor proporcional a critério qualitativo
SENAO:
  não emitir veredito

SE o resultado de uma pesquisa for negativo:
  conferir cobertura, fontes, corte e método aceitos
  aceitar o resultado somente no alcance que essas provas sustentarem
SENAO:
  não converter ausência de prova em aprovação

ENQUANTO NÃO todos os IDs obrigatórios e condicionais tiverem situação e evidência suficientes:
  localizar o ID sem cobertura
  executar a verificação correspondente ou registrar por que ela é inconclusiva
  SE a falha for corrigível dentro do Contrato:
    registrar ID, causa, arquivo e correção
    voltar à Execução
  SENAO SE o ID exigir mudança de requisito, novo risco ou nova permissão:
    registrar `situacao: bloqueado` e a decisão pendente
    apresentar a decisão material à pessoa solicitante
    parar a promoção
  SENAO SE o método ou a fonte estiverem bloqueados:
    registrar `situacao: bloqueado` e a condição de retomada
    registrar teste faltante e condição de retomada
    parar
  SENAO:
    registrar `situacao: inconclusivo` e o motivo da evidência insuficiente
    parar a promoção

SE cada obrigatório estiver coberto com evidência suficiente:
  registrar conclusão apenas no alcance provado
  SE o resultado for estratégico ou interpretativo:
    obter validação explícita da pessoa solicitante
  SENAO:
    registrar que o Contrato não exige validação humana adicional
  mover a peça aprovada de produção da casa para pronto da casa
  atualizar o registro do trabalho com caminho, versão, provas, próxima ação e `situacao: em_preparacao`
  deixar o fechamento para a automação ativa ou marcada como não aplicável
SENAO:
  registrar `situacao: inconclusivo` ou `situacao: bloqueado` conforme a causa seja falta de prova ou dependência externa

SE há IDs na Especificação aceita:
  registrar a matriz completa no documento de Verificação versionado, mesmo quando a tabela for curta
  usar `assets/modelos/05-verificacao.md` quando ajudar a montar esse documento
  vincular o documento a `estado.json` e conferir sua tabela `## Matriz` contra todos os IDs da Especificação
  executar `python3 scripts/tor.py check --work <casa> --spec <spec-relativa-a-casa> --verification <verificacao-relativa-a-casa>` antes de promover a peça
  tratar esse check apenas como cobertura estrutural; conferir o sentido, a qualidade e as evidências de cada ID pelo Contrato
SENAO:
  não declarar a Especificação completa nem emitir veredito

## Saída e conclusão

SE o veredito identificar versões, matriz completa, provas, limites e aprovação real:
  encerrar a etapa com a situação registrada
SENAO:
  manter a peça em produção da casa
  registrar `situacao: inconclusivo` ou `situacao: bloqueado` e declarar o teste, recurso ou aceite faltante
