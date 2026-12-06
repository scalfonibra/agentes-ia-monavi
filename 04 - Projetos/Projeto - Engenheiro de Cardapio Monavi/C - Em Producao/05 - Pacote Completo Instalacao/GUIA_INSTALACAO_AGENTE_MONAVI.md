---
tags: projeto, ecm, handoff, instalacao, guia
Data de Criacao: 2026-12-01
Ultima Atualizacao: 2026-12-01
connects_to:
  - {doc: 'Especificacao - Modulo Engenheiro de Cardapio (C2).md', why: 'Contrato tecnico completo que este guia ajuda a instalar'}
  - {doc: 'Metodo - Engenheiro de Cardapio Monavi.md', why: 'Regras de negocio e prioridades P0-P3'}
  - {doc: 'Rotina - Ciclo Semanal e Agendamento (Etapa 6).md', why: 'Detalha a configuracao e operacao do agendamento semanal'}
---

SE o agente Monavi recebeu o arquivo `Pacote-Engenheiro-de-Cardapio-Monavi-Completo.zip` para instalar e dar continuidade ao Engenheiro de Cardápio no Gestão Certa:
  seguir este guia na ordem (Seções 1 a 4)
SENAO:
  nenhuma ação necessária

> Escopo: mapa completo de todos os arquivos do pacote ZIP e guia passo a passo de instalação e integração com `cw_service.py` e `fruta_baixa_service.py` no Gestão Certa | não substitui a especificação detalhada

# Guia de Instalação e Continuidade — Agente Monavi

Este pacote contém **tudo o que foi pesquisado, levantado, definido, especificado e testado** nas Etapas 1 a 5 do projeto **Engenheiro de Cardápio Monavi (formato C2 — Tela/Módulo novo no Gestão Certa + Gemini API + Integração Fruta Baixa)**.

---

## 1. Mapa completo do pacote (onde está cada coisa)

```text
Pacote-Engenheiro-de-Cardapio-Monavi-Completo.zip
├── GUIA_INSTALACAO_AGENTE_MONAVI.md          <-- VOCÊ ESTÁ AQUI (leia primeiro)
├── Prompt - Handoff para Agente Monavi.md    <-- Resumo executivo da missão
├── README.md                                 <-- Identificação do projeto ECM
├── backend/
│   ├── engenheiro_cardapio_core.py           <-- Motor Python puro (pronto e testado, zero libs externas)
│   ├── engenheiro_cardapio_service.py        <-- Camada de serviço completa (SQLite, Fruta Baixa, Gemini, Agendamento semanal)
│   ├── test_engenheiro_cardapio_core.py      <-- Suíte unitária do motor (7 testes passando 100%)
│   └── test_engenheiro_cardapio_service.py   <-- Suíte E2E do serviço, agendamento e 5 critérios (3 testes passando 100%)
├── rotina-semanal/
│   └── Rotina - Ciclo Semanal e Agendamento (Etapa 6).md  <-- Protocolo de agendamento semanal e convivência com Fruta Baixa
├── especificacao/
│   ├── Especificacao - Modulo Engenheiro de Cardapio (C2).md   <-- Contrato técnico + integração Fruta Baixa
│   ├── Metodo - Engenheiro de Cardapio Monavi.md               <-- Regras oficiais (Etapa 3)
│   └── Comparativo - Formatos do Engenheiro de Cardapio.md     <-- Decisão C2 de Leonardo (Etapa 4)
├── fundacao/
│   ├── 1 - Destino Desejado do Engenheiro de Cardapio Monavi.md
│   ├── 2 - Situacao Atual do Engenheiro de Cardapio Monavi.md  <-- Inventário dos 3 canais + códigos PDV + lacunas
│   ├── 3 - Gaps do Engenheiro de Cardapio Monavi.md
│   ├── 4 - Caminho do Engenheiro de Cardapio Monavi.md
│   ├── 5 - Sequencia do Engenheiro de Cardapio Monavi.md
│   ├── Como Operar.md
│   └── Estado.json
└── base-conhecimento-etapa-1/
    ├── Sintese - Conhecimento para o Cardapio Delivery.md      <-- Recomendações e limites das fontes oficiais
    ├── Auditoria - Ciclo Completo de Engenharia de Cardapio.md
    ├── Inventario - Fontes Conferidas.md
    └── Mapa de Fontes.md
```

---

## 2. Passo a passo de instalação no Gestão Certa (`E:\Banco de Dados Monavi\app`)

1. **Copiar o backend já pronto e testado para o Gestão Certa:**
   - Copiar os 4 arquivos de `backend/` (`engenheiro_cardapio_core.py`, `engenheiro_cardapio_service.py`, `test_engenheiro_cardapio_core.py` e `test_engenheiro_cardapio_service.py`) para `E:\Banco de Dados Monavi\app\backend\`.
   - Rodar `python -m unittest discover -s backend -p "test_engenheiro_cardapio_*.py" -v` a partir da raiz do Gestão Certa para confirmar que **todos os 10 testes (motor + serviço E2E + agendamento + 5 critérios)** passam no ambiente.
2. **Criar as 4 tabelas SQLite em `backend/db.py`:**
   - Chamar `engenheiro_cardapio_service.inicializar_tabelas(conn)` na inicialização do banco (`ecm_config`, `ecm_diagnosticos`, `ecm_testes`, `ecm_medicoes`).
3. **Conectar os dados reais do Gestão Certa em `backend/server.py` (ligação fina):**
   - **Financeiro (`cw_service.py`):** passar os itens lidos do Raio-X por Produto (excluindo cancelados/equipe e respeitando `conferido = 1` em `caixa_pedido_conferencia`) para `engenheiro_cardapio_service.montar_pacote_matriz(...)`.
   - **iFood + Região (`fruta_baixa_service.py`):** no canal `ifood`, passar `fruta_baixa_service.obter_painel(de, ate)` para `montar_pacote_matriz(..., painel_fruta_baixa=...)` — o serviço já extrai funil, guardrails, marketing 30d, região e ações marcadas como `"fiz"`.
   - **IA (`Gemini API oficial` + fallback):** usar `executar_analise_com_gemini(conn, pacote, caminho_secrets=Path(".secrets/gemini_api_key.txt"))` ou `salvar_diagnostico_e_propostas(conn, pacote, json_importado)` no fallback.
   - **Agendamento semanal:** expor `GET/POST /api/engenheiro-cardapio/agendamento` usando `obter_agendamento()`, `salvar_agendamento()`, `verificar_agendamento_devido()` e `listar_medicoes_pendentes()` (detalhes em `rotina-semanal/Rotina - Ciclo Semanal e Agendamento (Etapa 6).md`).
4. **Registrar as 10 rotas em `backend/server.py`:**
   - Seguir exatamente a Seção 7 de `especificacao/Especificacao - Modulo Engenheiro de Cardapio (C2).md` (7 rotas do ciclo principal + 3 rotas de agendamento semanal, incluindo `POST /api/engenheiro-cardapio/agendamento/executar`).
5. **Criar a tela `frontend/engenheiro_cardapio.js` e adicionar ao menu (`index.html` / `app.js`):**
   - Seguir o padrão visual de `cardapio.js` / `fruta_baixa.js` com os 4 blocos da Seção 6 da Especificação (Semáforo P0, Matriz Kasavana & Smith, Card Visual Antes vs Depois com botões Aprovar/Rejeitar e Painel de Testes 7/15/30 dias).

---

## 3. Regra de ouro de convivência com o Fruta Baixa

- **Fruta Baixa** continua responsável por coletar o Portal do Parceiro iFood, mapear a região e sugerir ações rápidas operacionais.
- **Engenheiro de Cardápio** consome esses dados do Fruta Baixa (via `integrar_fruta_baixa()`) e cruza com a **margem oficial do Gestão Certa** nos **3 canais** (Cardápio Web, iFood e 99Food) para conduzir testes isolados de cardápio com proposta visual **Antes vs Depois** e medição em **7, 15 e 30 dias**.
- Nunca alterar nenhuma tela ou rotina existente do Fruta Baixa ou do Gestão Certa.

---

## 4. Critérios binários de pronto (validação final da Etapa 5)

Antes de encerrar a Etapa 5, validar os 5 critérios da Seção 8 da Especificação:
1. Aba `Engenheiro de Cardápio` abre sem quebrar nenhuma tela existente.
2. Semáforo de conciliação reflete corretamente planilhas pendentes e `conferido = 1`.
3. Matriz Kasavana & Smith bate com os números do Raio-X por Produto no mesmo canal/período.
4. Exceções P0 (`1556751`, `2778251`, `3600813`, homônimos `100014`/`100016` e itens sem PDV) são sinalizadas sem soma indevida, e o contexto do Fruta Baixa aparece no canal iFood.
5. Um ciclo completo funciona de ponta a ponta: diagnóstico (Gemini ou JSON importado) → card **Antes vs Depois** → aprovar teste → medição comparativa → encerrar teste.
