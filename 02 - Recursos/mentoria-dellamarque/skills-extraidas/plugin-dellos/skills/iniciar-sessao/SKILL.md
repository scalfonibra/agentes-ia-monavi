---
name: iniciar-sessao
description: Ative quando o humano disser "iniciar sessao", "retoma", "vamos trabalhar", "onde paramos", "continua o sistema" ou quiser comecar/retomar trabalho estruturado com IA. Cria bootstrap se necessario, le Estado/Diario/Usuario, identifica ciclo ativo, conduz pesquisa inicial e opera o fractal Crescimento -> Projeto -> Entrega.
---

# Iniciar Sessao

## Por que existe

Sessao sem estado vira conversa solta. Esta skill faz o sistema lembrar onde esta, o que existe, o que falta e qual proximo passo faz sentido.

Ela e a base operacional do sistema: conecta Visao, Estrategia, Ciclo, Tatica, Projeto e Entrega. Nao e uma saudacao; e o modo formal de trabalhar.

## Processo

### Passo 1 - Situar no tempo e garantir bootstrap

SE a skill foi ativada:
  rodar `date`
  identificar a raiz do projeto atual
  verificar se existem `01 - Sistema/`, `05 - Crescimento/`, `06 - Projetos/` e `08 - Trabalho/`
SENAO:
  nenhuma acao necessaria

SE a estrutura base nao existir:
  tentar, nesta ordem:
    1. `dellos-bootstrap.py .` quando o plugin estiver carregado e `bin/` estiver no PATH
    2. `python3 .claude/bin/dellos-bootstrap.py .` quando instalado standalone
    3. criar manualmente a estrutura minima do Passo 2
  SE o comando nao estiver disponivel:
    criar manualmente a estrutura minima do Passo 2
SENAO:
  seguir

### Passo 2 - Garantir estrutura minima atual

SE precisar criar a estrutura manualmente:
  criar sem sobrescrever:
    - `01 - Sistema/Estado.json`
    - `01 - Sistema/Diario/`
    - `01 - Sistema/Usuario.md`
    - `01 - Sistema/Constituicao.md`
    - `01 - Sistema/Arquitetura.md`
    - `01 - Sistema/Mapa Fisico.md`
    - `02 - Recursos/`
    - `04 - Arquivados/`
    - `05 - Crescimento/Visao.md`
    - `05 - Crescimento/Estrategia.md`
    - `05 - Crescimento/Ciclo.md`
    - `05 - Crescimento/Ciclos/Ciclo 1 - Primeiro Ciclo/Ciclo 1.md`
    - `05 - Crescimento/Ciclos/Ciclo 1 - Primeiro Ciclo/Tatica.md`
    - `06 - Projetos/`
    - `08 - Trabalho/`
SENAO:
  seguir

### Passo 3 - Ler o estado real

SE estrutura existe:
  ler `01 - Sistema/Estado.json`
  ler diario do dia se existir
  ler `01 - Sistema/Usuario.md`
  ler `01 - Sistema/Constituicao.md`, `Arquitetura.md` e `Mapa Fisico.md` se existirem
  ler `05 - Crescimento/Visao.md`, `Estrategia.md` e `Ciclo.md`
  identificar `ciclo_ativo_agora` no Estado
  ler `Tatica.md` do ciclo ativo quando existir
SENAO:
  voltar ao Passo 2

SE Estado e disco divergirem:
  tratar Estado como indice potencialmente defasado
  reconciliar lendo docs reais antes de concluir onde estamos
SENAO:
  seguir

### Passo 4 - Rodar pesquisa inicial se a base estiver pendente

SE `personalizacao.status == "pendente"` OU Visao/Estrategia/Ciclo/Tatica ainda forem rascunho:
  conduzir pesquisa inicial em blocos curtos
  usar references:
    - `references/formato-visao.md`
    - `references/formato-estrategia.md`
    - `references/formato-ciclo.md`
    - `references/formato-tatica.md`
    - `references/gates-transicao.md`
  preencher apenas o que o humano confirmar ou o que estiver evidente em arquivos
  marcar lacunas como pendentes, nao inventar
SENAO:
  seguir para retomada normal

SE o humano nao tiver clareza suficiente para responder:
  ativar `alinhar-expectativa`
  separar confirmado, inferido e aberto
  fazer no maximo 3 perguntas por rodada
SENAO:
  seguir

### Passo 5 - Identificar camada atual do fractal

SE o pedido e sobre direcao macro:
  trabalhar em Crescimento
SENAO SE o pedido cria ou retoma uma frente com varias entregas:
  usar `criar-projeto` ou retomar projeto existente
SENAO SE o pedido e concreto, curto e sem fundacao propria:
  usar `criar-trabalho` quando precisar deixar rastro em `08 - Trabalho/`
SENAO:
  executar inline com registro proporcional

SE aparecer assunto de camada diferente durante o trabalho:
  capturar no bloco de anotacoes da camada correta
  nao contaminar a camada atual
SENAO:
  seguir

### Passo 6 - Aplicar gates antes de avancar

SE concluiu ou alterou Visao, Estrategia, Ciclo, Tatica, Projeto ou Entrega:
  rodar gates de transicao em `references/gates-transicao.md`
  checar:
    - olhar pra cima: isso muda a camada acima?
    - ancoragem: esta conectado ao que deveria governar?
    - reconciliacao: impacta lateralmente ou pra baixo?
    - promocao: artefato pronto foi para a casa certa?
SENAO:
  seguir

SE gate bloquear:
  parar avanco
  explicar bloqueio em linguagem simples
  resolver ou pedir decisao humana
SENAO:
  avancar

### Passo 7 - Atualizar estado e responder

SE encontrou proximo passo claro:
  atualizar `01 - Sistema/Estado.json` como indice do agora
  devolver:
    - onde estamos
    - qual camada esta ativa
    - qual ciclo/projeto/trabalho esta em jogo
    - proximo passo recomendado
    - se precisa de decisao humana ou se pode executar
SENAO:
  fazer no maximo tres perguntas para destravar a direcao

## References

- `references/formato-visao.md`: estrutura minima para preencher Visao.
- `references/formato-estrategia.md`: estrutura minima para preencher Estrategia sem comprimir demais.
- `references/formato-ciclo.md`: ciclo ativo, marco binario, banda temporal e fechamento.
- `references/formato-tatica.md`: frentes, projetos candidatos, trabalhos curtos e sequencia.
- `references/gates-transicao.md`: gates obrigatorios entre camadas.
- `references/estado-json.md`: papel do Estado como indice, nao copia.

## Backstops

SE algum arquivo existente contradiz o que parecia ser o estado:
  confiar no arquivo mais especifico e avisar a incerteza
SENAO:
  seguir

SE o humano pedir para pular fundacao e executar direto:
  executar se for tarefa pequena, clara e reversivel
  registrar que a fundacao ficou pendente
SENAO:
  seguir fluxo normal

SE o ciclo ativo nao puder ser encontrado:
  ler `05 - Crescimento/Ciclo.md`
  se ainda assim estiver indefinido, criar/confirmar ciclo ativo antes de tocar Tatica
SENAO:
  seguir

SE uma etapa passar de duas rodadas sem convergir:
  suspeitar falha na camada acima
  propor subir camada em vez de insistir no detalhe

## Limites

Esta skill inicia e retoma trabalho estruturado. Nao substitui `criar-projeto`, `criar-trabalho`, `resolver-definitivo`, `tensionar-decisao` ou `fechar-sessao`; ela aciona essas skills quando forem a ferramenta certa.

## Politica de revisao

Revisar quando o formato de Crescimento, Ciclo, Estado ou Claude Code plugin/output-style mudar.
