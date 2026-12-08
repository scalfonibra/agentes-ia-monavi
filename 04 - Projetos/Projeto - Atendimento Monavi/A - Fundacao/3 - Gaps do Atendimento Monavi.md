---
tags: projeto, pam, fundacao, gaps
Data de Criacao: 2026-12-08
Ultima Atualizacao: 2026-12-08
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto - Atendimento Monavi'}
  - {doc: '2 - Situacao Atual do Atendimento Monavi', why: 'Documento anterior da fundacao'}
  - {doc: '4 - Caminho do Atendimento Monavi', why: 'Proximo documento da fundacao'}
---

SE decidindo o escopo ou avaliando o que falta fechar no Projeto - Atendimento Monavi:
  ler este documento para responder a pergunta "3 - Gaps"
SENAO:
  nenhuma acao necessaria

> Escopo: distancia mensuravel entre o Destino Desejado e a Situacao Atual em 2026-12-08 | nao define solucao tecnica nem ordem de execucao

# 3 - Gaps do Atendimento Monavi

| Id | Distancia (o que falta fechar) | Destino (Secao do Doc 1) | Hoje (Secao do Doc 2) | Medida (como se mede) |
|---|---|---|---|---|
| G01 | Estabilidade da ponte iFood e 99Food com atendimento humano (Laboratorio B0) | Secao 3 (#5: provar primeiro canal funcionando no humano) | Instalado no PC (`Robo_Chat_Monavi`), mas com `0` turnos completos validados nos robos separados | `>= 1` turno real (`18h–00h`) conversando manualmente nos 2 canais com `0` falhas criticas de envio/recebimento |
| G02 | Regras de comunicacao curta (max. 2 linhas), rota detalhada e contorno empatico | Secao 1 (mensagens ate 2 linhas, verdade da rota, contorno empatico) e Secao 3 (#1, #2, #3) | Skill `atendimento-ifood-99` de `05/12` desalinhada com as diretrizes de `08/12`; `inbox` sem total de entregas da rota (`saiu com X, entregou Y`) | Playbook e skill reconciliados (ate 2 linhas, zero cupom) + `100%` dos cenarios (status/rota, reclamacao, problema na pizza) aprovados pelo Leonardo |
| G03 | Proatividade anti-frustracao (Pico/Enxurrada, 55 minutos e Alerta KDS do entregador) | Secao 1 (proatividade antes da frustracao nos 3 gatilhos) e Secao 3 (#2) | Sem disparo proativo aos `55 min`, sem aviso de pico/enxurrada na entrada e alerta KDS ainda dependente de acao manual | Os 3 gatilhos (pico, `55 min` sem "me desculpe"/sem cupom, e alerta KDS do entregador) homologados e testados sem disparo duplicado |
| G04 | Fronteira de autoridade e passagem humana imediata | Secao 1 (acolher e passar excecoes) e Secao 3 (#4: nao inventar autoridade, travar e garantir assuncao) | Risco de demora ou resposta inadequada em cancelamento, troca de endereco/telefone ou erro na pizza | `100%` das excecoes pausando automacao na hora, enviando aviso acolhedor de ate 2 linhas (*"Estou verificando o que esta acontecendo com o seu pedido"*) e sinalizando humano ate assuncao |
| G05 | Agente de Atendimento Comercial e Status no WhatsApp (Metodo Dellamarque V1) | Secao 1 (WhatsApp V1: preco, cardapio, status e encaminhamento) e Secao 3 (#5) | WhatsApp 100% manual feito pela Alexandra, sem agente V1 nem catalogo diario conectado | Jornada real no WhatsApp (texto, audio, catalogo/preco, status do pedido e assuncao humana) homologada pelo Leonardo (`AA-VS-01-V1`) |
| G06 | Recuperacao de cancelados e aprendizado supervisionado (V2) | Secao 1 (recuperacao de cancelados + V2) e Secao 3 (#7) | `0` fluxos estruturados de recuperacao de cancelados e excecoes nao viram regra formal | Fluxo de contato para cancelados ativo + ciclo recorrente de casos reais gerando propostas aprovadas pelo Leonardo |

## Gaps ainda sem retrato

- Volume exato de mensagens por hora e taxa base de cancelamento por atraso nos 3 canais (sera medido durante o teste de `G01` e primeiros turnos de `G02`/`G05`).
- Disponibilidade tecnica dos campos de rota no Foody/KDS (`total_entregas_rota`, `entregas_concluidas_rota`) para exibir exatamente *"saiu com X, ja fez Y"*.
