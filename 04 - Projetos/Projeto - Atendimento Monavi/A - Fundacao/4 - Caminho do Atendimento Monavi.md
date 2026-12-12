---
tags: projeto, pam, fundacao, caminho
Data de Criacao: 2026-12-08
Ultima Atualizacao: 2026-12-11
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto - Atendimento Monavi'}
  - {doc: '3 - Gaps do Atendimento Monavi', why: 'Documento anterior da fundacao'}
  - {doc: '5 - Sequencia do Atendimento Monavi', why: 'Proximo documento da fundacao'}
  - {doc: 'projeto-agente-atendimento', why: 'Base arquitetural V1 e V2 do mentor Dellamarque'}
---

SE desenhando a solucao para qualquer gap do Projeto - Atendimento Monavi:
  ler este documento para responder a pergunta "4 - Caminho"
SENAO:
  nenhuma acao necessaria

> Escopo: como fechar os gaps G01 a G06 reaproveitando o que ja existe e seguindo o metodo Dellamarque | nao autoriza codar nesta fase de fundacao

# 4 - Caminho do Atendimento Monavi

## Rota 1 — Estabilidade da ponte iFood e 99Food no humano (fecha G01)

- **O que o destino pede:** iFood e 99Food recebendo e enviando mensagens pela tela do Gestao Certa com estabilidade, antes de qualquer automacao de IA responder clientes.
- **O que ja existe e se aproveita:** arquitetura separada ja publicada na VPS (`chat_bridge_ifood.py`, `chat_bridge_99food.py`, `chat_bridge_base.py`, `robo_launcher.py`, `Instalar_Robo.bat`) e topbar unificada (`Ligar iFood` / `Ligar 99Food`) em Atendimento.
- **O que muda:** nenhum codigo novo antes do teste real; executar teste ao vivo conversando manualmente no expediente de hoje (`08/12`) e registrar cada erro especifico com evidencia para correcao pontual apenas se quebrar.
- **Quem faz / quem confere:** Leonardo e equipe operam o atendimento manual ao vivo; Operador T3 analisa logs/evidencias e Subagente Conferente valida ausencia de regressao se houver reparo.
- **Pronto quando:** `>= 1` turno completo com envio e recebimento reais nos 2 canais sem travamentos nem mistura de pedidos.
- **Quem usa e quando:** Alexandra / operador humano na abertura diaria (`18h–00h`), ja a partir do teste de hoje.

## Rota 2 — Playbook de 2 linhas, rota detalhada, contorno empatico e passagem humana (fecha G02 e G04)

- **O que o destino pede:** comunicacao curta (maximo 2 linhas), verdade transparente sobre a rota, contorno empatico quando o cliente reclamar e passagem humana imediata nas excecoes. (Os avisos proativos na entrada com estimativa e aos `50 min` passam para o Agente IA unificado na Rota 3.)
- **O que ja existe e se aproveita:** endpoint/script `atendimento_agente.py`, Raio-X e alertas do `atendimento_service.py` (integrados a CardapioWeb e Foody/KDS) e a skill `.claude/skills/atendimento-ifood-99/SKILL.md`.
- **O que muda:**
  1. Reconciliar `.claude/skills/atendimento-ifood-99/SKILL.md` e as instrucoes do sistema com a diretriz de `08/12` (maximo 2 linhas, zero cupom automatico, zero "me desculpe" solto sem reclamacao e contorno empatico na reclamacao).
  2. Entregar Chat Bidirecional do Entregador, Raio-X da rota real + layout clean e aba Kanban funcional no `#atendimento`.
  3. Garantir no fluxo de excecao que pedidos de cancelamento, erro na pizza, troca de endereco/telefone ou falta de dado disparem o acolhimento curto e travem a IA ate um humano assumir o caso.
- **Quem faz / quem confere:** Operador T3 desenha playbook e ajustes no ERP; Subagente Conferente independente testa cenarios e adversidades; Leonardo aprova cada mensagem modelo antes de ativar envio real.
- **Pronto quando:** Chat do entregador, Raio-X de rota real, playbook de ate 2 linhas e layout clean + Kanban estao em producao com `100%` das excecoes travando para humano.
- **Quem usa e quando:** agente de atendimento + operador humano durante todo o expediente (`18h–00h`).

## Rota 3 — Agente IA Humanizado Unificado (iFood, 99Food e WhatsApp) com entrada, 50 min e historico (fecha G03 e G05)

- **O que o destino pede:** um unico Agente IA humanizado (que nunca pareca robo nem diga que vai transferir) para os 3 canais (**iFood, 99Food e WhatsApp**), capaz de: (1) mandar aviso de boas-vindas na entrada com estimativa media positiva (sem incentivar cancelamento), (2) mandar status real aos `50 minutos` com trava rigorosa anti-spam, (3) responder variando a linguagem por cliente aprendendo com o historico da conversa e mensagens humanas da loja, e (4) responder catalogo/preco/status passando excecoes para o humano.
- **O que ja existe e se aproveita:** `atendimento_service.py` + `whatsapp_connector.py` (Evolution API ja ao vivo em T03 Fase 3.1), Raio-X do pedido, historico real de mensagens humanas da loja e arquitetura de referencia em `02 - Recursos/mentoria-dellamarque/imersao-e-temporada/projeto-agente-atendimento.md`.
- **O que muda:**
  1. Unificar T02.3 (avisos proativos de entrada e `50 min`) dentro do proprio Agente IA para `ifood`, `food99` e `whatsapp`, com colunas anti-spam (`aviso_entrada_em`, `aviso_50min_em`), intervalo minimo de `20 min` sem mensagem da loja antes do aviso de `50 min` e chaves opcionais ligaveis em `⚙`.
  2. Alimentar o prompt da IA com historico ampliado (`12` mensagens) + exemplos humanos recentes da loja (`origem='humano'`) e variacoes locais sem repeticao.
  3. Evoluir catalogo/precos diarios para o WhatsApp V1, provando em laboratorio controlado com Leonardo (`AA-VS-01-V1`).
- **Quem faz / quem confere:** Leonardo escolhe os textos/configuracoes e valida em teste real; Operador T3 / Codex implementam e testam; Subagente Conferente audita regras anti-spam, gates `E1-G00..E1-G11` e humanizacao.
- **Pronto quando:** avisos proativos (entrada + `50 min`) e respostas humanizadas com historico funcionando nos 3 canais sem spam, somados ao WhatsApp V1 validado.
- **Quem usa e quando:** clientes da Monavi no iFood, 99Food e WhatsApp durante o expediente, sob supervisao do Leonardo/equipe.

## Rota 4 — Recuperacao de Cancelados e Melhoria Supervisionada V2 (congelado para o futuro — G06)

- **O que o destino pede:** em etapa futura (apos estabilizar totalmente o atendimento de entrada, queixas e WhatsApp V1), criar recuperacao pontual sem spam para cancelados e ciclo supervisionado de melhoria continua.
- **Decisao de direcao (`[usuario, 2026-12-11]`):** congelado para o futuro para concentrar energia em atender quem chega sem perder vendas e contornar queixas, sem disparar mensagens o tempo todo.

## Decisoes ja tomadas

- `[usuario, 2026-12-11]` Unificar os avisos proativos (entrada com estimativa positiva + `50 min` anti-spam) dentro do Agente IA humanizado nos 3 canais (iFood, 99Food e WhatsApp), com aprendizado pelo historico e layout clean + aba Kanban funcional no `#atendimento`; congelar `T04` (recuperacao de cancelados) para o futuro.
- `[usuario, 2026-12-08]` Provar primeiro iFood e 99Food funcionando no atendimento humano antes de mexer no codigo do Gestao Certa, dos robos ou ativar IA autonoma.
- `[usuario, 2026-12-08]` Nao alterar codigo do ERP nem dos robos durante a fase de estruturacao da fundacao.
- `[usuario, 2026-12-08]` Adotar o metodo Dellamarque (`projeto-agente-atendimento.md`) em dois estagios (`V1` atender/consultar/encaminhar/status -> `V2` concluir pedido/Diretor supervisionado).

## O que recusamos

- Enviar mensagens longas ("Biblia") com mais de 2 linhas para o cliente.
- Oferecer cupom de desconto automatico por atraso ou falha.
- Pedir desculpas frias ("me desculpe pelo atraso") quando o cliente ainda nao reclamou — usar contato proativo informativo aos `55 min` e em picos.
- Inventar status, minutos exatos nao medidos ou prometer o que o sistema nao confirma.
- Misturar robos de iFood e 99Food no mesmo codigo ou soltar IA sem provar o canal no humano primeiro.

## Pontos soltos (com responsavel)

- **Conector WhatsApp (Meta oficial vs. alternativa):** decidir na abertura de `T03` (Responsavel: **Leonardo** com recomendacao tecnica do **Operador T3**).
- **Texto exato da abordagem de recuperacao de cancelados (sem cupom vs. condicao especial aprovada):** definir na abertura de `T04` (Responsavel: **Leonardo**).
- **Campos de rota no Foody/KDS ("saiu com X, ja fez Y"):** auditar no inicio de `T02` (Responsavel: **Operador T3**).
