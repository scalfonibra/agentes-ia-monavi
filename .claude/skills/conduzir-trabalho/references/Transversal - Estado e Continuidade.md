# Transversal - Estado e continuidade

## Por que existe

Continuidade depende de fontes claras, não de lembrar a conversa. `estado.json` e `decisoes.json` pertencem à própria casa do trabalho e governam etapa, aceites, decisões e próxima ação. A localização física governa se uma peça está em insumos, produção ou pronto. A âncora descreve a finalidade e aponta para esses registros; `estado.md`, `index.html`, `Painel.html` e o índice geral são projeções, sem poder de aprovar requisitos.

## Comportamento governado

Esta referência governa o registro de situação, decisões, versões, evidências, bloqueios, pausas, conclusões e retomadas do trabalho. Ela detalha como manter o registro do trabalho coerente depois que o `SKILL.md` encaminha uma mudança de estado.

## Gatilho recebido do `SKILL.md`

SE o `SKILL.md` encaminhar neste acionamento mudança de etapa, decisão, versão, bloqueio, retomada, pausa, conclusão ou reconciliação:
  reler esta referência na ocorrência e executar os blocos que registram ou conferem o estado correspondente
SENAO:
  não reabrir, reconciliar ou promover estado por esta referência

SE o `SKILL.md` encaminhar pausa:
  atualizar `estado.json` para `pausado`, com motivo, parcial preservado, condição de retomada e próxima ação
SENAO SE o `SKILL.md` encaminhar conclusão:
  conferir a Verificação e a prova de automação ativa ou não aplicável
  registrar `concluido` somente quando o alcance estiver provado
SENAO:
  executar o registro de estado correspondente ao encaminhamento recebido

## Fonte de estado

`estado.json` guarda etapa, situação, revisão, versões aceitas da Intenção, Especificação e Contrato, fonte de cada aceite, critérios, entregáveis, limites, tentativas, bloqueio e próxima ação. `decisoes.json` guarda o histórico de decisões humanas e de escopo. Ambos ficam na casa e viajam com ela; `Sistema TOR/estado-geral.json` é só índice reconstruível. `posicao.json`, também na casa, guarda só a última posição entregue à pessoa: serve para comparar a próxima e não governa etapa, aceite nem placar. A posição física mostra se a peça está em produção ou pronta. Estados externos ao trabalho continuam sob seus processos donos.

`situacao` admite preparação, espera de aprovação, execução, verificação, correção, pausa, bloqueio e terminais `concluido`, `bloqueado`, `inconclusivo`, `limite_atingido` e `cancelado`. Automação não aplicável é prova de fechamento, não situação terminal independente. O valor gravado segue o vocabulário em minúsculas de `scripts/tor_runtime.py`.

SE a casa TOR foi identificada neste acionamento:
  ler `estado.json` e `decisoes.json` da casa antes de usar a conversa como contexto
  executar `python3 scripts/tor_runtime.py check --workspace <raiz>` quando houver perfil TOR preparado
  SE o check apontar projeção defasada com fontes válidas:
    executar `python3 scripts/tor_runtime.py reconcile --workspace <raiz>` e conferir de novo
  SENAO SE apontar conflito, versão, aprovação, evidência ou fonte inválida:
    preservar os registros, corrigir a fonte governante ou registrar o bloqueio; não usar `reconcile` para disfarçar o conflito
SENAO:
  voltar à Etapa 00 antes de escrever estado

SE vai registrar decisão humana:
  preparar um JSON com ID único, data, decisor, texto, alcance e fonte verificável na conversa ou no registro
  executar `python3 scripts/tor_runtime.py decision --workspace <raiz> --id <id> --input <arquivo-json>`
  reler `decisoes.json` e a página da casa; hash e campo `fonte` não autenticam consentimento por si sós
SENAO SE vai alterar etapa, situação, versão, critério, entregável ou próxima ação:
  ler a revisão atual de `estado.json`
  preparar somente os campos alterados em um JSON de patch
  executar `python3 scripts/tor_runtime.py update --workspace <raiz> --id <id> --expected-revision <revisao-lida> --patch <arquivo-json>`
  SE ocorrer conflito de revisão:
    reler fonte e decisões, reconciliar a intenção e tentar de novo somente com base na revisão atual
  SENAO:
    conferir `estado.json` e `check` após a transição
SENAO:
  manter a revisão atual

SE houver outro escritor ou lock órfão:
  não remover o lock por tempo decorrido nem sobrescrever estado
  confirmar quem escreve e recuperar a execução antes de nova tentativa
SENAO:
  seguir com o escritor único da raiz

SE `estado.json` apontar `concluido`, `bloqueado`, `inconclusivo`, `limite_atingido` ou `cancelado`:
  preservar situação, parcial, evidência, decisão e próxima ação
  não avançar o pipeline sem a condição de fechamento ou retomada correspondente
SENAO:
  preservar a situação não terminal registrada e executar a próxima ação autorizada

SE uma decisão material tiver sido tomada:
  registrar data, decisor, texto, alcance, fonte e efeito em `decisoes.json`
  vincular a versão de documento afetada
SENAO:
  não fabricar registro de aprovação

SE este acionamento da skill continuar ou retomar um trabalho existente, inclusive após uma resposta da pessoa solicitante:
  ler `estado.json`, `decisoes.json` e a âncora da casa
  ler as peças em pronto da casa
  ler as peças em produção da casa
  ler os insumos pertinentes da casa
  conferir se a fonte governante ainda vale e qual é a próxima ação
  perguntar somente pela lacuna que não pode ser resolvida nos arquivos
SENAO:
  usar a casa nova identificada pela Etapa 00, sem presumir estado da conversa

SE uma etapa estiver bloqueada:
  registrar `situacao: bloqueado` em `estado.json`
  registrar causa, evidência, parcial, tentativas e condição observável de retorno
  separar frentes independentes ainda autorizadas
SENAO:
  seguir até o próximo gate

## Critérios e versões

A Especificação aceita é a fonte dos IDs. O registro do trabalho aponta para documentos e versões; não duplica cada requisito. Versões aprovadas registram Tipo, Caminho relativo, Versão, SHA-256 e Fonte do aceite. Um hash comprova bytes; não autentica consentimento humano.

SE a matriz de Verificação não contiver todos os IDs da Especificação aceita:
  marcar a verificação como incompleta
  manter a peça em produção da casa
SENAO:
  usar o conjunto completo de IDs na conferência

SE um requisito aprovado mudar:
  preservar o documento anterior
  registrar nova versão, decisão e impacto no Contrato e na Verificação
  reabrir somente os gates afetados
  registrar `situacao: em_preparacao`
SENAO:
  não reabrir fase promovida por sugestão de rascunho histórico

SE um documento aprovado for alterado:
  preservar a versão anterior no caminho aprovado; escrever a nova versão em caminho distinto
  registrar nova decisão e atualizar caminho, versão e hash em `estado.json` com a revisão esperada
SENAO:
  manter o vínculo vigente

SE houver card ou acompanhamento externo:
  confirmar que o identificador e endereço existem
  registrar ambos no registro do trabalho
  reconciliar o estado antes de declarar o trabalho em fila ou monitorado
SENAO:
  não alegar acompanhamento externo

ENQUANTO NÃO o registro do trabalho permitir recuperar querer, aceite, existência, lacuna, bloqueio e próxima ação:
  comparar registro do trabalho, caminhos físicos e versões vinculadas
  corrigir o registro que estiver divergente
  SE a divergência exigir decisão material:
    registrar a decisão pendente e parar
  SENAO:
    registrar a correção e continuar a reconciliação

## Saída e avanço

SE outra pessoa ou agente puder descobrir o querer, o que foi aceito, o que existe, o que falta, o que está bloqueado e a próxima ação:
  permitir retomada
SENAO:
  manter o trabalho em produção e registrar a informação ausente
