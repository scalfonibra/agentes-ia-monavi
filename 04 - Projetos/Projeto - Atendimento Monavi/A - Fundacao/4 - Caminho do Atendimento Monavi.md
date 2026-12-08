---
tags: projeto, pam, fundacao, caminho
Data de Criacao: 2026-12-08
Ultima Atualizacao: 2026-12-08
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

## Rota 2 — Playbook de 2 linhas, rota detalhada, proatividade e passagem humana no iFood/99 (fecha G02, G03 e G04)

- **O que o destino pede:** comunicacao curta (maximo 2 linhas), verdade transparente sobre a rota, proatividade antes da frustracao (pico/enxurrada na entrada, `55 minutos` e alerta do entregador no KDS), contorno empatico quando o cliente reclamar e passagem humana imediata nas excecoes.
- **O que ja existe e se aproveita:** endpoint/script `atendimento_agente.py`, Raio-X e alertas do `atendimento_service.py` (integrados a CardapioWeb e Foody/KDS) e a skill `.claude/skills/atendimento-ifood-99/SKILL.md`.
- **O que muda:**
  1. Reconciliar `.claude/skills/atendimento-ifood-99/SKILL.md` e as instrucoes do sistema com a diretriz de `08/12` (maximo 2 linhas, zero cupom automatico, zero "me desculpe" solto sem reclamacao, contorno empatico na reclamacao, e novo limite de `55 min`).
  2. Enriquecer (na etapa propria) o Raio-X do Gestao Certa para expor `saiu com X pedidos / ja fez Y entregas` a partir do KDS/Foody e os 3 gatilhos proativos com trava anti-duplicidade (`alerta_pico`, `alerta_55min`, `alerta_kds_entregador`).
  3. Garantir no fluxo de excecao que pedidos de cancelamento, erro na pizza, troca de endereco/telefone ou falta de dado disparem o acolhimento curto (*"Estou verificando o que esta acontecendo com o seu pedido"*) e travem a IA ate um humano assumir o caso.
- **Quem faz / quem confere:** Operador T3 desenha playbook e ajustes no ERP; Subagente Conferente independente testa cenarios e adversidades; Leonardo aprova cada mensagem modelo antes de ativar envio real.
- **Pronto quando:** os 3 gatilhos proativos e o playbook de ate 2 linhas funcionam em modo assistido/autorizado com `0` duplicacoes e `100%` das excecoes travando para humano.
- **Quem usa e quando:** agente de atendimento + operador humano durante todo o expediente (`18h–00h`).

## Rota 3 — Agente de Atendimento WhatsApp V1 pelo metodo Dellamarque (fecha G05)

- **O que o destino pede:** tirar o WhatsApp da dependencia manual da Alexandra, respondendo duvidas de preco/cardapio, puxando status do pedido, conduzindo comercialmente em ate 2 linhas e passando excecoes para o humano.
- **O que ja existe e se aproveita:** arquitetura completa de referencia em `02 - Recursos/mentoria-dellamarque/imersao-e-temporada/projeto-agente-atendimento.md` (V1 com SQLite WAL, catalogo diario validado, batching, leases por conversa, outbox persistente e handoff real), catalogo real do CardapioWeb ja mapeado no Gestao Certa e mesmo motor de Raio-X do pedido.
- **O que muda:** definir conector oficial de WhatsApp (Meta oficial principal ou alternativa definida na etapa), montar snapshot diario do cardapio/precos da Monavi com validade e frescor, conectar consulta de status do pedido e provar jornada real (`AA-VS-01-V1`: texto, audio, catalogo/preco, status e assuncao humana) primeiro em laboratorio controlado com Leonardo antes de abrir para clientes.
- **Quem faz / quem confere:** Leonardo escolhe o numero/conector e valida o laboratorio; Operador T3 implementa V1 respeitando os gates `E1-G00..E1-G11` do Dellamarque; Subagente Conferente audita adversidades obrigatorias (mensagens picadas, duplicidade, injection, falha de canal, humano assumindo antes do envio).
- **Pronto quando:** laboratorio aprovado no WhatsApp (`AA-VS-01-V1`) com resposta <= 2 linhas e passagem humana comprovada.
- **Quem usa e quando:** clientes da Monavi no WhatsApp durante o horario de atendimento, sob supervisao do Leonardo/equipe.

## Rota 4 — Recuperacao de Cancelados e Melhoria Supervisionada V2 (fecha G06)

- **O que o destino pede:** nao deixar cliente que cancelou ir embora no silencio e transformar falhas/excecoes reais em melhoria continua aprovada pelo dono.
- **O que ja existe e se aproveita:** dados de pedidos cancelados no CardapioWeb/Gestao Certa e contrato V2 do Dellamarque (Diretor + propostas de regra rastreaveis com aprovacao humana).
- **O que muda:** criar esteira de recuperacao de cancelados (abordagem curta, acolhedora e rastreada) e rotina de revisao dos atendimentos reais gerando propostas de ajuste de regra para o Leonardo aprovar ou rejeitar (nunca autoaplicadas sem aprovacao).
- **Quem faz / quem confere:** Operador T3 estrutura o fluxo e relatorio de propostas; Leonardo aprova textos, regras e criterios.
- **Pronto quando:** fluxo de recuperacao ativo com registro de retorno e ciclo de aprendizado supervisionado gerando regras versionadas.
- **Quem usa e quando:** operador/IA apos fechamento/cancelamento de pedido e Leonardo nas revisoes semanais.

## Decisoes ja tomadas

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
