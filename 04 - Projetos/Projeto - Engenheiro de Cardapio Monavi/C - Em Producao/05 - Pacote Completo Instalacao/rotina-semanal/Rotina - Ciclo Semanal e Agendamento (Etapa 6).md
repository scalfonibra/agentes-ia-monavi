---
tags: projeto, ecm, rotina-semanal, agendamento, etapa-6
Data de Criacao: 2026-12-01
Ultima Atualizacao: 2026-12-01
connects_to:
  - {doc: 'Metodo - Engenheiro de Cardapio Monavi.md', why: 'Define as regras do ciclo semanal que o agendamento executa'}
  - {doc: 'GUIA_INSTALACAO_AGENTE_MONAVI.md', why: 'Explica onde plugar o agendamento no servidor do Gestao Certa'}
---

SE configurando ou operando a rotina semanal automática do Engenheiro de Cardápio no Gestão Certa (Etapa 6):
  seguir este protocolo de agendamento, revisão 7/15/30 dias e convivência com o Fruta Baixa
SENAO:
  nenhuma ação necessária

> Escopo: configuração do agendamento semanal e operação contínua da Etapa 6 no Gestão Certa | nunca autoriza alterações automáticas nos cardápios sem aprovação de Leonardo

# Rotina — Ciclo Semanal e Agendamento (Etapa 6)

## 1. Como funciona o agendamento no Gestão Certa

A lógica de agendamento já está pronta em `backend/engenheiro_cardapio_service.py`:
- **Padrão inicial (`AGENDAMENTO_PADRAO`):** toda **segunda-feira às 09:00** (editável pela tela em `ecm_config` → chave `agendamento_semanal`).
- **O que o agendamento faz automaticamente:**
  1. Verifica se a semana anterior já fechou a conciliação no Gestão Certa (`avaliar_semaforo_conciliacao()`).
  2. Puxa os dados mais recentes do **Fruta Baixa** (`fruta_baixa_service.obter_painel()`) para o canal iFood (funil, guardrails, marketing 30d, região e ações já marcadas como `"fiz"`).
  3. Calcula a Matriz Kasavana & Smith e os alertas P0 dos 3 canais (**Cardápio Web**, **iFood** e **99Food**).
  4. Identifica automaticamente todos os testes aprovados que bateram **7, 15 ou 30 dias** (`listar_medicoes_pendentes()`).
  5. Se `GEMINI_API_KEY` estiver configurada, gera o diagnóstico e as propostas **Antes vs Depois** e deixa tudo salvo em `ecm_diagnosticos` / `ecm_testes` aguardando Leonardo.
- **O que o agendamento NUNCA faz:** nunca publica nem edita nada nos portais do Cardápio Web, iFood ou 99Food sozinho.

## 2. Como ligar o disparo no servidor do Gestão Certa

O agente Monavi tem duas formas equivalentes (ambas usando `verificar_agendamento_devido(conn)`):
- **Forma A (mais simples — ao abrir a tela ou no loop leve do servidor):** a cada 30 min em background (ou no `GET /api/engenheiro-cardapio/agendamento`), o servidor chama `verificar_agendamento_devido(conn)`. Se `devido == True`, executa a rotina da semana e chama `marcar_rotina_semanal_executada(conn)`.
- **Forma B (cron / agendador do sistema):** chamar `POST /api/engenheiro-cardapio/agendamento/executar` toda segunda-feira às 09:00.

## 3. Cadência semanal do Leonardo (10 a 15 minutos)

1. **Segunda-feira (após as 09:00):** abrir a aba **Engenheiro de Cardápio** no Gestão Certa.
2. **Checar o Semáforo:** se algum canal estiver amarelo (`MARGEM PROVISÓRIA`), subir a planilha/conferir os pagamentos pendentes antes de decidir preço.
3. **Revisar medições pendentes (7 / 15 / 30 dias):** clicar em **Manter**, **Estender** ou **Reverter** nos testes que já completaram janela.
4. **Aprovar 1 teste isolado por canal (P0 → P1 → P2 → P3):** ver o card **Antes vs Depois**, aprovar se concordar e aplicar a mudança no portal (ou delegar).

## 4. Convivência com o Fruta Baixa

- O **Fruta Baixa** continua rodando sua coleta do iFood e estudo da região normalmente.
- O **Engenheiro de Cardápio** lê automaticamente `fruta_baixa_service.obter_painel()` e respeita toda ação marcada como `"fiz"` no Fruta Baixa, evitando propor mudanças conflitantes no mesmo item do iFood.
