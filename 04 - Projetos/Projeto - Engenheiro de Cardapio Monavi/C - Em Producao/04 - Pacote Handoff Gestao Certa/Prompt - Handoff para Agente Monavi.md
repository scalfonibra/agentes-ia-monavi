---
tags: projeto, ecm, handoff, prompt, etapa-5
Data de Criacao: 2026-12-01
Ultima Atualizacao: 2026-12-01
connects_to:
  - {doc: 'Especificacao - Modulo Engenheiro de Cardapio (C2).md', why: 'Contem o contrato tecnico completo que o agente Monavi deve implementar'}
  - {doc: 'Metodo - Engenheiro de Cardapio Monavi.md', why: 'Referencia oficial das regras de negocio da Etapa 3'}
  - {doc: 'GUIA_INSTALACAO_AGENTE_MONAVI.md', why: 'Mapa de arquivos e passo a passo de instalacao dentro do pacote ZIP'}
---

SE Leonardo for passar a implementação da Etapa 5 para o agente Monavi (responsável pelo Gestão Certa):
  copiar e enviar o bloco abaixo para o agente Monavi
SENAO:
  nenhuma ação necessária

> Escopo: prompt de handoff pronto para Leonardo enviar ao agente Monavi implementar o módulo C2 no Gestão Certa | não substitui a especificação completa

# Prompt de Handoff — Agente Monavi

Copie e envie a mensagem abaixo para o **agente Monavi**:

---

```text
Preciso implementar no Gestão Certa (`E:\Banco de Dados Monavi\app`) um novo módulo chamado **Engenheiro de Cardápio** (formato C2 — Tela/Módulo novo dentro do Gestão Certa + Gemini API).

Toda a pesquisa, levantamento dos 3 canais (Cardápio Web, iFood e 99Food), método de análise e especificação técnica já estão prontos. Leia primeiro a especificação completa antes de codar:

- Pacote ZIP completo: `E:\Monavi IA\04 - Projetos\Projeto - Engenheiro de Cardapio Monavi\D - Pronto\Pacote-Engenheiro-de-Cardapio-Monavi-Completo.zip`
- Especificação técnica completa: `E:\Monavi IA\04 - Projetos\Projeto - Engenheiro de Cardapio Monavi\C - Em Producao\04 - Pacote Handoff Gestao Certa\Especificacao - Modulo Engenheiro de Cardapio (C2).md`
- Método de análise (referência das regras): `E:\Monavi IA\04 - Projetos\Projeto - Engenheiro de Cardapio Monavi\C - Em Producao\02 - Metodo de Analise\Metodo - Engenheiro de Cardapio Monavi.md`

Regras importantes para a implementação:
1. Comece lendo `GUIA_INSTALACAO_AGENTE_MONAVI.md` dentro do pacote ZIP — ele traz o mapa exato de todos os arquivos e o passo a passo de instalação.
2. Copie os 4 arquivos já prontos e testados de `backend/` (`engenheiro_cardapio_core.py`, `engenheiro_cardapio_service.py`, `test_engenheiro_cardapio_core.py` e `test_engenheiro_cardapio_service.py` — 10 testes passando) e conecte as 10 rotas em `server.py`, as tabelas `ecm_*` em `db.py` e a tela `frontend/engenheiro_cardapio.js` sem alterar telas existentes.
3. Reutilize os cálculos oficiais do Raio-X por Produto em `cw_service.py` (incluindo o rateio de `taxa_centavos` com `conferido = 1` em `caixa_pedido_conferencia`) e integre o canal iFood com o módulo **Fruta Baixa** chamando `fruta_baixa_service.obter_painel(de, ate)` via `integrar_fruta_baixa()` (para puxar funil do iFood, guardrails, marketing, concorrência da região e ações já feitas).
4. Use a integração oficial via REST com a **Gemini API** (lendo `GEMINI_API_KEY` de `.secrets/gemini_api_key.txt` ou variável de ambiente) + fallback de copiar/importar diagnóstico JSON caso a chave ainda não esteja salva.
5. Valide todos os 5 critérios binários de pronto listados na Seção 8 da especificação antes de declarar concluído.
```
