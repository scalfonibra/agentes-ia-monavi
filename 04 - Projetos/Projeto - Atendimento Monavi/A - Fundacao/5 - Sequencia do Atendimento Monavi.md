---
tags: projeto, pam, fundacao, sequencia
Data de Criacao: 2026-12-08
Ultima Atualizacao: 2026-12-09
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto - Atendimento Monavi'}
  - {doc: '4 - Caminho do Atendimento Monavi', why: 'Documento anterior da fundacao'}
  - {doc: 'Como Operar', why: 'Define como os trabalhos desta sequencia andam e fecham'}
---

SE abrindo uma sessao de trabalho ou decidindo o proximo passo no Projeto - Atendimento Monavi:
  ler este documento para responder a pergunta "5 - Sequencia"
SENAO:
  nenhuma acao necessaria

> Escopo: ordem executavel dos trabalhos T01 a T04 para fechar os gaps G01 a G06 | nao contem detalhamento de implementacao de codigo

# 5 - Sequencia do Atendimento Monavi

## 1. Onde paramos

- **Fundacao do projeto criada em `2026-12-08`**, promovendo o trabalho `CRM iFood e 99` e adotando o metodo do mentor Dellamarque (`projeto-agente-atendimento.md`).
- **`T01` concluido ao vivo em `08/12`** (6 deploys `b68acfb -> be86513`, ponte iFood/99Food + Cheguei + Checkup 99Food estabilizados).
- **Marco ativo agora (`T02`):** Sub-etapas **`2.1`** (Chat Bidirecional do Entregador — Opcao A) e **`2.2`** (Raio-X da Rota Real + Playbook 2 linhas + Contorno Empatico) **implementadas e testadas localmente**, aguardando aprovacao do Leonardo para publicar na VPS; na sequencia vira **`2.3`** (automacao proativa de pico/enxurrada e alerta aos 55 min).

## 2. O tamanho real

- **Total de trabalhos mapeados:** `4` trabalhos principais (`T01` a `T04`), divididos em ondas curtas e testaveis conforme o metodo Dellamarque (`canal humano -> playbook + proatividade iFood/99 -> WhatsApp V1 -> Cancelados + V2`).
- **Regra de avancos:** nao abrir o trabalho seguinte sem provar o anterior no ponto onde o cliente real usa (ou sem aprovacao explicita do Leonardo para antecipar).

## 3. As regras da Sequencia

1. **Primeiro provar no humano, depois automatizar:** nenhum agente responde cliente em canal que ainda falha no envio/recebimento manual.
2. **Fechar antes de abrir:** concluir a validacao de `T01` antes de ajustar codigo em `T02`.
3. **Quem faz nao confere:** toda entrega tecnica ou revisao de playbook passa por conferente independente antes do aceite final.
4. **Protecao do expediente (`18h–00h`):** nunca publicar mudanca na VPS ou nos robos durante o horario de pico sem autorizacao explicita do Leonardo.
5. **Mensagens e regras aprovadas pelo dono:** nenhum modelo de texto proativo, contorno ou abordagem de cancelado vai para o ar sem o "ok" do Leonardo.

## 4. A ordem

| Id | Trabalho | O que entrega | Gaps que fecha | Quem faz | Quem confere | Depende de | Pronto quando | Risco |
|---|---|---|---|---|---|---|---|---|
| T01 | Validacao ao vivo da ponte iFood e 99Food (atendimento humano) | Registro do turno real conversando manualmente pelos 2 canais + lista objetiva de eventuais erros restantes | G01 | Leonardo e equipe (operacao ao vivo) + Operador T3 (acompanhamento e registro) | Subagente Conferente (se houver ajuste de codigo apos teste) + Leonardo | Fundacao aprovada; botoes `Ligar iFood` / `Ligar 99Food` ativos no PC | **Concluido ao vivo em `08/12`** (`be86513`): turno real estabilizado com envio/recebimento nos 2 canais | Medio — depende de sessao logada e seletores reais no expediente |
| T02 | Playbook de 2 linhas, rota real, proatividade (Pico / 55 min / KDS) e contorno empatico no iFood/99 | Skill `atendimento-ifood-99` reconciliada + Chat Bidirecional Entregador (Opcao A) + dados de rota no Raio-X + 3 gatilhos proativos + trava humana com acolhimento curto | G02, G03, G04 | Operador T3 | Subagente Conferente independente + Leonardo (aprovacao dos textos) | T01 provado ao vivo | **Em andamento:** Sub-etapas 2.1 e 2.2 prontas localmente aguardando aprovacao para deploy na VPS; falta 2.3 (pico/enxurrada e 55 min) | Medio — risco de disparo duplicado ou dado incompleto de rota no KDS |
| T03 | Agente de Atendimento WhatsApp V1 (catalogo, preco, status e handoff humano pelo metodo Dellamarque) | Conector WhatsApp escolhido + catalogo diario validado + agente V1 respondendo preco/cardapio/status em <= 2 linhas e passando excecoes para humano | G05 | Operador T3 + Leonardo (credenciais e laboratorio) | Subagente Conferente (gates `E1-G00..E1-G11` e adversidades Dellamarque) + Leonardo | T02 estavel e definicao do conector WhatsApp pelo Leonardo | Jornada real de texto, audio, catalogo/preco, status e assuncao humana aprovada em laboratorio (`AA-VS-01-V1`) e validada ao vivo | Alto — envolve numero/canal oficial, limites de custo e risco de resposta incorreta sem catalogo fresco |
| T04 | Recuperacao de cancelados e melhoria supervisionada (V2) | Fluxo padronizado para recuperar pedidos cancelados + revisao recorrente de atendimentos gerando propostas de regra para aprovacao do dono | G06 | Operador T3 | Subagente Conferente + Leonardo (aprovacao de cada regra/texto) | T02 e T03 operando com historico real | Fluxo de cancelados ativo e `>= 1` ciclo de revisao de conversas gerando propostas rastreaveis aprovadas pelo Leonardo | Baixo/Medio — abordagem de cancelado exige tato comercial definido pelo Leonardo |

## 5. Decisoes sobre pontos soltos

- **Em aberto para `T02`:** confirmar no codigo do Foody/KDS (apenas quando `T02` iniciar) se ha campo exato para total de pedidos da rota e quantos ja foram entregues.
- **Em aberto para `T03`:** escolher conector WhatsApp (Meta oficial vs. alternativa) antes de construir o servico V1.
- **Em aberto para `T04`:** definir politica comercial da Monavi na recuperacao de cancelados.

## 6. O que sobe ao humano

- Confirmacao dos testes manuais de iFood e 99Food hoje no expediente (`T01`).
- Aprovacao dos textos-modelo curtos (ate 2 linhas) para pico/enxurrada, `55 min`, alerta KDS e contorno empatico antes de ligar em `T02`.
- Escolha do numero/conector de WhatsApp e liberacao do laboratorio em `T03`.
- Aprovacao de qualquer nova regra de atendimento surgida das excecoes reais (`T04`).
