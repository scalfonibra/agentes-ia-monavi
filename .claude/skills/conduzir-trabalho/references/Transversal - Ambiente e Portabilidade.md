---
tags: tor, ambiente, portabilidade
Data de Criacao: 2026-09-30
Ultima Atualizacao: 2026-09-30
connects_to:
  - {doc: 'SKILL.md', why: 'O orquestrador aciona esta referência em cada uso da TOR'}
---

SE o `SKILL.md` encaminhar uso, instalação, retomada ou compartilhamento da TOR:
  observar o ambiente real e aplicar somente os blocos correspondentes à ação deste acionamento
SENAO:
  não preparar perfil nem instalar ou empacotar a skill

> Escopo: perfil do ambiente, capacidades observadas, instalação, migração e pacote portátil | Não decide a finalidade de um trabalho

# Transversal - Ambiente e portabilidade

## Por que existe

Uma pasta de skill compartilhável, a descoberta pelo agente e os dados de trabalho são três coisas distintas. A existência de arquivos não comprova que o host carregou a skill; um perfil antigo não autoriza reiniciar estados; uma ferramenta encontrada não prova conexão ou permissão. Esta referência conserva essas distinções em cada acionamento, inclusive fora do DellOS.

## Reconhecimento em cada acionamento

SE há uma raiz de trabalhos identificada pela Casa do Trabalho:
  ler as instruções locais e localizar a raiz real sem varrer home, outras contas ou disco inteiro
  executar `python3 scripts/tor_runtime.py inspect --workspace <raiz> --host <host-observado>` quando Python 3.10+ em POSIX estiver disponível
  SE `Sistema TOR/ambiente.json` existir:
    comparar raiz, perfil `dellos|portable`, sistema, versão de layout e integridade do estado antes de escrever
    executar `python3 scripts/tor_runtime.py check --workspace <raiz>`; se só as projeções estiverem defasadas, executar `python3 scripts/tor_runtime.py reconcile --workspace <raiz>` e conferir de novo
    SE o check falhar por estado, decisão, versão ou evidência inválida:
      preservar a fonte e parar a transição dependente; recuperar a divergência pela referência Estado e Continuidade
    SENAO:
      continuar pela etapa registrada
  SENAO SE `Sistema TOR/`, `Painel.html`, `.tor/`, `trabalhos/`, `Trabalhos/`, `Sistema/` ou índice geral antigo já existirem:
    preservar os arquivos e parar a inicialização automática; identificar se são TOR antiga, instalação parcial ou dados de outro processo
  SENAO:
    preparar apenas a raiz existente e autorizada com `python3 scripts/tor_runtime.py init --workspace <raiz> --profile <dellos|portable> --apply`
    reler `ambiente.json`, `capacidades.md` e `estado-geral.json` após a escrita
SENAO:
  não inferir uma raiz pelo nome da skill; resolver a localização antes de `init` ou `install`

SE `inspect` encontrar binário, pasta, conector ou ferramenta:
  tratá-lo como candidato, não como capacidade confirmada
  registrar em `Sistema TOR/capacidades.md` nome, situação `confirmada|indisponível|desconhecida`, comprovante, escopo/efeito e data após observação real
  não testar envio, publicação, gasto ou alteração externa apenas para preencher o inventário
SENAO:
  deixar a capacidade como desconhecida e escolher meio que exista ou registrar o bloqueio

SE Python 3.10+ ou filesystem POSIX não estiver disponível:
  preservar insumos e registrar o trabalho documentalmente com um único responsável se o ambiente permitir
  registrar que locks, revisão esperada, hashes, projeções e testes do utilitário não foram executados
  não declarar `concluido` pelo motor TOR nem proteções técnicas que não rodaram; informar o bloqueio de continuidade automatizada
SENAO:
  usar o motor e seus gates antes de afirmar continuidade ou conclusão

## Instalação e descoberta pelo host

SE a pessoa pediu instalar ou ativar a skill num host, ou a TOR ainda não é descoberta por ele:
  distinguir pacote recebido, arquivos instalados e descoberta efetiva pelo agente
  verificar o caminho de skills reconhecido pelo host atual e o escopo autorizado
  SE for Codex local e a raiz de trabalhos existir:
    executar `python3 scripts/tor_runtime.py install --workspace <raiz> --profile <dellos|portable> --scope <project|user>` sem `--apply` para conferir destino e colisões
    SE a instalação estiver autorizada e o destino estiver íntegro ou livre:
      executar o mesmo comando completo com `--apply`
      conferir arquivos no destino, executar `check-package` e observar numa nova invocação se o host reconhece `conduzir-trabalho`
    SENAO:
      preservar a instalação existente e registrar o impedimento
  SENAO:
    usar a forma real de carregamento do host ou leitura explícita de `SKILL.md`; não inventar caminho padrão nem afirmar descoberta
  SE a preparação da raiz passar mas a instalação falhar:
    registrar o parcial e reutilizar o perfil numa nova tentativa; não reiniciar trabalhos
SENAO:
  seguir com a skill já carregada e a raiz preparada, sem reinstalar em cada trabalho

## Mudança de ambiente e compartilhamento

SE a raiz foi movida, copiada ou tem perfil incompatível, ou há estrutura TOR anterior no mesmo local:
  preservar perfil, estados, decisões, histórico e documentos aprovados
  comparar local antigo e novo, permissões, ferramentas observadas e versões antes de qualquer migração
  registrar plano e prova de migração; não executar `init` para contornar a incompatibilidade nem abrir outra raiz para esconder o conflito
SENAO:
  manter a raiz vigente

SE a pessoa pediu compartilhar a skill, não os trabalhos:
  executar `python3 -m unittest discover -s tests -v`, `python3 scripts/tor.py check-package` e `python3 scripts/tor_runtime.py check-package` na pasta da skill
  executar `python3 scripts/tor_runtime.py pack --output <zip-novo>` somente depois de conferir a lista permitida de `manifest.json`
  conferir que o pacote contém só `SKILL.md`, references, assets, scripts, testes e metadados públicos; não incluir `Sistema TOR/`, casas, estados, históricos, credenciais ou aceites pessoais
  informar o alcance real da validação; o destinatário começa com perfil, capacidades e autorizações próprios
SENAO:
  manter pacote e dados de trabalho separados

ENQUANTO uma capacidade, instalação, migração ou pacote for tratado como confirmado sem prova observável:
  localizar o comprovante e o escopo
  SE a prova faltar:
    rebaixar a afirmação para desconhecida, planejada ou bloqueada
    parar apenas a ação dependente
  SENAO:
    registrar a prova e continuar no alcance confirmado
