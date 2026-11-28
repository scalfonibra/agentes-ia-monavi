---
tags: dellos, trabalho, tor, integracao
Data de Criacao: 2026-11-21
Ultima Atualizacao: 2026-11-21
connects_to:
  - {doc: 'SKILL.md', why: 'O orquestrador aciona esta integracao em cada uso da TOR dentro do DellOS'}
---

SE o `SKILL.md` detectar os três marcadores do DellOS no destino deste trabalho:
  aplicar esta integração antes da Etapa 00 e de qualquer criação ou movimentação
SENAO:
  não aplicar caminhos nem regras do DellOS a outro ambiente

> Escopo: localização e gates da TOR quando executada neste sistema | Não redefine o método TOR nem governa casas externas

# Integração - DellOS

## Por que existe

O DellOS já possui raiz e anatomia próprias para trabalhos. A integração mapeia os papéis universais da TOR a essa estrutura, evitando uma segunda casa para o mesmo trabalho e impedindo que nomes locais sejam impostos fora do DellOS.

## Mapa físico

| Papel no TOR | Caminho neste sistema |
| --- | --- |
| Raiz de trabalhos | `05 - Trabalho/` (nome da v3: `08 - Trabalho/`, aceito sem renomear) |
| Casa | `05 - Trabalho/<Nome>/` |
| Registro | `Ancora - <Nome>.md` na raiz da casa |
| Estado TOR e decisões | `estado.json` e `decisoes.json` na mesma casa; a âncora aponta para eles |
| Insumos | `A - Insumos/` |
| Produção | `B - Em Produção/` |
| Pronto | `C - Pronto/` |
| Índice e leitura humana | `Sistema TOR/estado-geral.json`, `Painel.html` e `<Casa>/index.html`; todos derivados |
| Última posição entregue | `posicao.json` na casa; instantâneo de comparação, não governa |

SE o `SKILL.md` detectar o perfil DellOS neste acionamento:
  localizar a raiz do repositório pelas fontes locais de governança, não pela memória da conversa
  confirmar que `05 - Trabalho/` já existe
  mapear casa, registro e gavetas pelos caminhos acima
  consultar `01 - Sistema/Mapa Fisico.md`, `01 - Sistema/Arquitetura.md` e gates locais antes de criar casa nova
SENAO:
  não criar `05 - Trabalho/` em outro ambiente

SE existir trabalho equivalente em `05 - Trabalho/`:
  retomar sua casa e seu registro; preservar a estrutura real
SENAO SE o trabalho for novo e o gate local permitir a criação:
  criar somente a casa nova com registro e três gavetas do mapa
  não criar uma raiz de trabalhos paralela
SENAO:
  registrar o impedimento sem criar outra casa

A Intenção do Resultado da TOR (Etapa 01) é o resultado que a pessoa confirma antes de um trabalho. Ela não é camada de fundação: a fundação do sistema são os cinco documentos numerados de `03 - Crescimento/` e de `A - Fundacao/` do projeto.

SE a casa encontrada for legada e usar outros nomes de gaveta:
  mapear os papéis pela estrutura real e preservar os nomes existentes
  não renomear automaticamente
SENAO:
  usar o mapa físico canônico acima

SE o script `scripts/tor.py` for usado para criar casa nova no DellOS:
  passar `python3 scripts/tor.py new --work-root <caminho-absoluto-de-05 - Trabalho> --profile dellos --name <nome> --objective <objetivo> --days <janela> --done-criterion <criterio-de-pronto> --source <fonte>`
  conferir que o perfil da raiz foi preparado pela referência de Ambiente e Portabilidade neste acionamento e usar `python3 scripts/tor_runtime.py adopt --workspace <raiz> --work <casa> --id <id> --title <nome> --objective <objetivo>` na casa criada
SENAO:
  seguir a operação manual ou a conferência da casa existente; ao ativar TOR nessa casa, usar `adopt` sem apagar ou substituir a âncora

SE a Etapa 04 iniciar por Goal solicitado e disponível no DellOS:
  usar o disparo preparado pela Etapa 03 da própria TOR, apontando para Contrato, Intenção, Especificação e registro vigentes
  conferir se objetivo, limite, prova, retomada e condição de parada respeitam as versões aprovadas
  iniciar pela capacidade real da interface e registrar o identificador e o recorte no trabalho
SENAO:
  seguir a Etapa vigente sem exigir Goal nem outra skill

SE alguma regra DellOS governar documento, permissão, segurança, movimento ou decisão com mais especificidade:
  aplicar a regra dona ao efeito no DellOS
SENAO:
  seguir o contrato TOR registrado no trabalho
