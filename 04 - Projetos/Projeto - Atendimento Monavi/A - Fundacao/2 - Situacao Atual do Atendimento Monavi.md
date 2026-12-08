---
tags: projeto, pam, fundacao, situacao-atual
Data de Criacao: 2026-12-08
Ultima Atualizacao: 2026-12-08
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto - Atendimento Monavi'}
  - {doc: '1 - Destino Desejado do Atendimento Monavi', why: 'Documento anterior da fundacao'}
  - {doc: '3 - Gaps do Atendimento Monavi', why: 'Proximo documento da fundacao'}
  - {doc: 'Relatorio - O que Deu Certo e Errado (06-12)', why: 'Evidencia do primeiro teste ao vivo no chat'}
---

SE trabalhando no Projeto - Atendimento Monavi e precisando saber o ponto de partida real:
  consultar este documento para responder a pergunta "2 - Situacao Atual"
SENAO:
  nenhuma acao necessaria

> Escopo: retrato factual datado de 2026-12-08 do atendimento e da base ja construida | nao traz planejamento futuro nem solucoes propostas

# 2 - Situacao Atual do Atendimento Monavi

## 1. Resumo em uma tela

- **Operacao atual do atendimento:** comunicacao manual feita pela Alexandra, com demora para responder status ("ja saiu?") e falha de contorno quando ha atraso ou problema com o cliente (`[usuario, 2026-12-08]`).
- **Base tecnica de iFood e 99Food:** ja construida e publicada na VPS (`a742c61` / `fa9314c`) e instalada no PC (`E:\Banco de Dados Monavi\Robo_Chat_Monavi`), mas os robos separados ainda nao foram validados em turno completo ao vivo (1o teste humano previsto para hoje, `2026-12-08`, a partir das `18h`).
- **WhatsApp e Recuperacao de Cancelados:** ainda 100% manuais, sem agente V1, sem catalogo conectado para resposta rapida de precos/cardapio e sem fluxo estruturado de recuperacao de cancelados.

## 2. O retrato (numeros e fontes datadas)

| Frente | Estado medido hoje | Fonte e data |
|---|---|---|
| Ponte iFood e 99Food (codigo e testes locais) | Robos separados (`chat_bridge_ifood.py` e `chat_bridge_99food.py`), base neutra (`chat_bridge_base.py`), lancador (`robo_launcher.py`), instalador (`Instalar_Robo.bat`) e topbar unificada (`Ligar iFood` / `Ligar 99Food`) concluidos com `110/110` testes backend OK | `B - Base/Ancora Original - CRM iFood e 99.md` (`2026-12-07`) e `01 - Sistema/Diario/Diario - 2026-12-08.md` |
| Publicacao VPS e instalacao PC | Publicado em `app.gestaocerta.io` (`a742c61` / `fa9314c`) e instalado em `E:\Banco de Dados Monavi\Robo_Chat_Monavi` com protocolo `monavirobo://` | `01 - Sistema/Estado.json` e `B - Base/Ancora Original - CRM iFood e 99.md` (`2026-12-07`) |
| Validacao ao vivo dos robos separados | `0` turnos completos validados com os robos separados; tentativa anterior de `06/12` teve erros de mistura de canais e seletores (corrigidos em `07/12`), aguardando teste manual hoje `08/12` | `[usuario, 2026-12-08]` e `B - Base/Relatorio - O que Deu Certo e Errado (06-12).md` |
| Regras atuais da skill de atendimento | Skill `.claude/skills/atendimento-ifood-99/SKILL.md` (de `2026-12-05`) ainda bloqueia aviso aos 40/60 min e contorno de demanda/atraso; conflita com a nova diretriz do Leonardo de `08/12` | `.claude/skills/atendimento-ifood-99/SKILL.md` (`2026-12-05`) vs `[usuario, 2026-12-08]` |
| Dados de rota visiveis no Raio-X do inbox | O contrato atual documentado do `inbox` traz `etapa_operacional`, `etapa_rotulo`, `entregador_nome` e `paradas_antes`, mas ainda nao explicita total de pedidos da rota vs. quantos ja foram entregues nem gatilho automatico de pico/55 min | `.claude/skills/atendimento-ifood-99/SKILL.md` (`2026-12-05`) |
| WhatsApp e Recuperacao de Cancelados | `0` conectores ou fluxos automatizados publicados para WhatsApp ou recuperacao de cancelados | `[usuario, 2026-12-08]` e `01 - Sistema/Estado.json` |

## 3. O que ja existe

- **No ERP Gestao Certa:** modulo **Atendimento** integrado com CardapioWeb e Foody/KDS (`atendimento_service.py` e tela Atendimento com controles `Ligar iFood`, `Ligar 99Food`, `Agente`, fila e indicadores online/offline), alem da API/script `02 - Recursos/scripts/atendimento_agente.py`.
- **No PC da pizzaria:** instalacao em `E:\Banco de Dados Monavi\Robo_Chat_Monavi` com dois fluxos isolados (`chat_bridge_ifood.py` para Sendbird/IndexedDB no iFood e `chat_bridge_99food.py` para `IMStorageDB` na 99Food) e abertura do Chrome oficial para login sem bloqueio anti-robo.
- **No metodo da mentoria:** referencia completa do projeto do Dellamarque em `02 - Recursos/mentoria-dellamarque/imersao-e-temporada/projeto-agente-atendimento.md` (arquitetura V1 + V2, SQLite operacional, catalogo diario, outbox, batching, handoff humano real, gates e adversidades).
- **Licoes aprendidas preservadas:** relatorio de `06/12` em `B - Base/Relatorio - O que Deu Certo e Errado (06-12).md` documentando as 7 falhas que nunca podem se repetir.

## 4. O que nao foi medido

- Taxa real de envio/recebimento sem erros dos robos separados (`chat_bridge_ifood.py` e `chat_bridge_99food.py`) durante um expediente inteiro (de `18h` a `00h`).
- Tempo medio atual de resposta manual no WhatsApp, iFood e 99Food e volume diario de mensagens por canal.
- Quantidade de cancelamentos evitaveis causados por silencio apos `55–60` minutos ou falta de aviso em dias de pico/feriado.
- Cobertura exata no KDS/Foody para o dado completo da rota ("saiu com X pedidos, ja entregou Y") e latencia real dos alertas de entregador ("Cheguei" / sem contato).
