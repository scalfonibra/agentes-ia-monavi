# Transversal - Posição e acompanhamento

## Por que existe

Quem pede posição quer saber em segundos três coisas: se o trabalho andou, o que está rodando e se precisa agir. Muitas vezes lê no celular, entre outras tarefas. Página, quadro visual ou arquivo podem não abrir nesse uso, e texto longo não é lido. Por isso a posição é texto curto no próprio chat, sempre no mesmo formato.

O placar só tem valor quando cada ponto tem prova. Número sem origem é repassado como fato e vira premissa errada de outra decisão. Por isso o placar conta somente requisitos da Especificação aceita com prova registrada no estado, e diz de onde veio.

A comparação com a posição anterior é o que a pessoa mais usa: ela quer o antes e depois, não o quadro inteiro de novo. A memória da conversa não guarda isso de forma confiável entre acionamentos. Por isso a última posição entregue fica gravada na casa, em `posicao.json`, e cada posição nova compara contra ela.

## Comportamento governado

Esta referência governa a resposta a um pedido de posição: placar, linha do agora, linha do depois, mudanças desde a última, estado de cada executor, espera de terceiros e o que se precisa da pessoa. Ela não muda etapa, aceite, critério nem próxima ação; essas mudanças continuam com Estado e Continuidade. `posicao.json` é instantâneo de comparação e não governa nada.

## Gatilho recebido do `SKILL.md`

SE o `SKILL.md` encaminhar neste acionamento um pedido de posição sobre um trabalho identificado:
  reler esta referência e aplicar os blocos abaixo antes de responder
SENAO:
  não montar posição por esta referência

## Formato da posição

A posição tem seis blocos, nesta ordem. Cada item ocupa uma linha.

1. Placar: `N de M prontos` e uma barra de 12 posições feita de caracteres, como `████████░░░░`; logo abaixo, uma linha `Fonte:` dizendo de onde veio o número.
2. `Agora:` uma linha com o que está rodando. `Depois:` uma linha com o próximo marco.
3. `O que mudou desde a última (hora):` antes e depois, só do que mudou, uma linha por item.
4. `Sessões:` (ou o nome que o ambiente usa para executores) uma linha por executor: nome, estado em uma palavra e o que faz ou espera em poucas palavras.
5. `Esperando de fora:` o que depende de cliente ou terceiro, só quando houver.
6. No fim, em destaque: `Preciso de você:` com a decisão concreta, ou `Não preciso de nada seu agora.`

M é o número de requisitos da Especificação aceita, tirando os marcados como não aplicáveis com justificativa. N é o número desses requisitos com situação `atendido` e prova registrada no `estado.json`. O estado do executor usa o vocabulário: trabalhando, aguardando, parada, fora do ar, não observado.

## Montar a posição

SE a casa foi identificada pela Etapa 00 neste acionamento:
  ler `estado.json`, `decisoes.json`, a Especificação aceita e o registro de execução da casa, quando houver
  seguir para a observação dos executores
SENAO:
  pedir a identificação do trabalho; não montar posição de casa incerta

SE há executores registrados para o trabalho (sessões, agentes, mecanismos contínuos ou ferramentas com unidade em curso):
  observar cada um pela ferramenta real do ambiente: lista de sessões ativas e ociosas, registro da sessão, processo ou saída do mecanismo
  anotar, para cada executor, o estado observado, o que faz ou espera e a fonte da observação
  SE não foi possível observar um executor neste acionamento:
    marcar `nao_observado` e não descrevê-lo como trabalhando
  SENAO:
    usar o estado observado, nunca o lembrado da conversa
SENAO:
  omitir o bloco de executores

SE o próximo marco está autorizado e pode ser executado hoje:
  não descrevê-lo como "amanhã" nem empurrá-lo para depois
  SE nenhum executor está nele:
    dizer em `Agora:` quem vai rodá-lo e seguir o Pipeline depois de entregar a posição
  SENAO:
    dizer em `Agora:` quem já está nele
SENAO:
  dizer em `Depois:` o marco e, em poucas palavras, o que o segura

SE há decisão material pendente da pessoa no registro ou nesta conversa:
  escrever em `Preciso de você:` a decisão concreta, pronta para sim ou não
SENAO:
  escrever `Não preciso de nada seu agora.`

## Calcular, comparar e gravar

SE o perfil TOR foi preparado na raiz e Python 3.10+ está disponível:
  preparar um JSON de observação com `agora`, `depois`, `executores` (cada um com `nome`, `estado`, `faz`, `fonte`), `espera_de_fora`, `preciso_de_voce`, `rotulo_executores` quando o ambiente não chama executor de sessão e, se o placar não andou, `por_que_placar_parado`
  executar `python3 scripts/tor_runtime.py posicao --workspace <raiz> --id <id> --observacao <arquivo-json> --fuso=<fuso-da-pessoa> --so-texto`
  SE o comando recusar com placar parado:
    escrever em uma frase por que nenhum requisito ganhou prova desde a última posição e executar de novo
  SENAO SE recusar por prova ausente, executor sem fonte ou instantâneo de outro trabalho:
    corrigir a fonte governante ou a observação; não contornar a recusa nem editar `posicao.json` à mão
  SENAO:
    entregar o texto devolvido no chat; o comando já gravou `posicao.json` na casa
SENAO:
  montar o mesmo formato à mão: contar só requisitos com prova no `estado.json`, comparar com `posicao.json` se existir e gravar o novo instantâneo nos mesmos campos
  SE não houver como gravar o instantâneo:
    dizer na posição que a próxima comparação vai ficar sem o antes

SE o placar não mudou desde a última posição:
  explicar em uma frase por que, dentro do bloco de mudanças
SENAO:
  mostrar o placar antes e depois e os requisitos que ganharam ou perderam prova

SE um requisito parece pronto mas não tem prova registrada no estado:
  não contá-lo no placar
  registrar a prova pelo Estado e Continuidade, quando ela existir, e só então contar
SENAO:
  contar somente o que o estado sustenta

## Entregar

SE vai devolver a posição:
  entregar em texto no próprio chat
  não substituir por página, quadro visual, arquivo ou widget
  manter cada item em uma linha e não acrescentar blocos fora do formato
SENAO:
  nenhuma ação necessária

SE o pedido foi só de posição:
  não alterar etapa, aceite, critério nem próxima ação por causa da posição
  depois de entregar, seguir as Regras do Pipeline com a próxima ação autorizada
SENAO:
  entregar a posição e tratar o restante do pedido pelos gatilhos do `SKILL.md`

## Saída e avanço

SE a posição entregue tem placar com fonte, agora, depois, mudanças, executores observados e o que se precisa da pessoa, e o instantâneo foi gravado ou sua falta foi dita:
  considerar a posição entregue
SENAO:
  completar o bloco faltante antes de entregar
