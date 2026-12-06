---
tags: projeto, ecm, handoff, especificacao, etapa-5
Data de Criacao: 2026-12-01
Ultima Atualizacao: 2026-12-01
connects_to:
  - {doc: 'Metodo - Engenheiro de Cardapio Monavi.md', why: 'Define todas as regras de negocio, indicadores e travas que o modulo precisa implementar'}
  - {doc: 'Comparativo - Formatos do Engenheiro de Cardapio.md', why: 'Registra a decisao de Leonardo pelo formato C2'}
  - {doc: '2 - Situacao Atual do Engenheiro de Cardapio Monavi.md', why: 'Fornece os codigos PDV, excecoes e lacunas dos tres canais'}
  - {doc: '5 - Sequencia do Engenheiro de Cardapio Monavi.md', why: 'Define o criterio de pronto da Etapa 5'}
  - {doc: 'GUIA_INSTALACAO_AGENTE_MONAVI.md', why: 'Passo a passo de instalacao e mapa do pacote ZIP que implementa esta especificacao'}
  - {doc: 'Prompt - Handoff para Agente Monavi.md', why: 'Mensagem de handoff que direciona o agente Monavi a esta especificacao'}
---

SE o agente Monavi for implementar o módulo Engenheiro de Cardápio no Gestão Certa (`E:\Banco de Dados Monavi\app`):
  seguir esta especificação como contrato técnico e de negócio
SENAO:
  nenhuma ação necessária

> Escopo: especificação técnica completa do módulo C2 (Tela/Módulo Engenheiro de Cardápio + Gemini API no Gestão Certa) para implementação pelo agente Monavi | não altera o Gestão Certa diretamente

# Especificação — Módulo Engenheiro de Cardápio (C2) no Gestão Certa

## 1. Objetivo e fronteira

Criar uma nova aba/módulo **Engenheiro de Cardápio** dentro do **Gestão Certa** (`E:\Banco de Dados Monavi\app`) que execute o ciclo semanal definido em `Metodo - Engenheiro de Cardapio Monavi.md` para os três canais 100% delivery da Monavi (**Cardápio Web**, **iFood** e **99Food**), **sem alterar nenhuma tela ou regra de cálculo já existente no Gestão Certa**.

O módulo nunca altera cardápios nos portais automaticamente: ele diagnostica, propõe visualmente (**antes vs depois**), registra a aprovação/rejeição de Leonardo e mede o resultado em **7, 15 e 30 dias**.

---

## 2. Arquitetura sugerida (alinhada ao padrão atual do Gestão Certa)

- **Backend (Python):**
  - `backend/engenheiro_cardapio_core.py` + `backend/test_engenheiro_cardapio_core.py`: motor puro já implementado e testado no pacote (7 testes unitários: schema SQLite `ECM_SCHEMA_SQL`, semáforo de conciliação, alertas P0, matriz Kasavana & Smith, ponte `integrar_fruta_baixa()`, cliente REST da Gemini API + validador de contrato JSON e motor de medição 7/15/30 dias).
  - `backend/engenheiro_cardapio_service.py` + `backend/test_engenheiro_cardapio_service.py`: camada de serviço já implementada e testada no pacote (3 testes E2E: persistência SQLite, agendamento semanal automático, medições pendentes 7/15/30 dias e ciclo completo de testes), pronta para o `server.py` plugar `cw_service.py` e `fruta_baixa_service.obter_painel()`.
  - `backend/server.py`: registrar as 10 novas rotas `/api/engenheiro-cardapio/*` (Seção 7).
  - `backend/db.py`: chamar `engenheiro_cardapio_service.inicializar_tabelas(conn)` na inicialização do banco (Seção 3).
- **Frontend (JS modular puro, igual a `cardapio.js` e `fruta_baixa.js`):**
  - `frontend/engenheiro_cardapio.js`: renderização dos 4 blocos da tela, modal de proposta visual antes/depois, configuração da chave Gemini e fluxo de aprovação/medição.
  - `frontend/index.html` e `frontend/app.js`: adicionar o item de menu `Engenheiro de Cardápio`.

---

## 3. Banco de dados (novas tabelas SQLite em `db.py`)

1. **`ecm_config`**:
   - `chave` (TEXT PK), `valor` (TEXT), `atualizado_em` (TEXT)
   - Uso: modelo Gemini padrão (ex.: `gemini-2.5-flash`), preferências do módulo. *(A chave secreta `GEMINI_API_KEY` deve ficar em `.secrets/` ou variável de ambiente — nunca no frontend nem versionada no Git.)*
2. **`ecm_diagnosticos`**:
   - `id` (INTEGER PK), `criado_em` (TEXT), `canal` (TEXT: `cardapioweb` | `ifood` | `99food`), `periodo_inicio` (TEXT), `periodo_fim` (TEXT), `status_conciliacao` (TEXT: `conciliado` | `provisorio`), `resumo_json` (TEXT — snapshot da matriz Kasavana & Smith e P0), `analise_ia_json` (TEXT — resposta estruturada da Gemini API ou importada).
3. **`ecm_testes`**:
   - `id` (INTEGER PK), `diagnostico_id` (INTEGER FK), `criado_em` (TEXT), `aprovado_em` (TEXT), `canal` (TEXT), `codigo_pdv` (TEXT), `item_nome` (TEXT), `prioridade` (TEXT: `P0` | `P1` | `P2` | `P3`), `tipo_mudanca` (TEXT: `foto` | `nome` | `descricao` | `preco` | `combo` | `complemento` | `destaque` | `higiene`), `hipotese` (TEXT), `fonte_base` (TEXT), `antes_json` (TEXT), `depois_json` (TEXT), `efeito_substitutos` (TEXT), `metrica_principal` (TEXT), `guardrail` (TEXT), `status` (TEXT: `proposto` | `aprovado` | `rejeitado` | `em_medicao` | `mantido` | `revertido`), `data_inicio_teste` (TEXT), `decisao_final` (TEXT), `observacoes` (TEXT).
4. **`ecm_medicoes`**:
   - `id` (INTEGER PK), `teste_id` (INTEGER FK), `janela_dias` (INTEGER: `7` | `15` | `30`), `medido_em` (TEXT), `unidades_antes` (REAL), `unidades_depois` (REAL), `margem_unit_antes` (REAL), `margem_unit_depois` (REAL), `margem_total_antes` (REAL), `margem_total_depois` (REAL), `margem_categoria_antes` (REAL), `margem_categoria_depois` (REAL), `status_conciliacao` (TEXT), `recomendacao_sistema` (TEXT: `manter` | `estender` | `reverter`).

---

## 4. Regras de negócio obrigatórias (do Método — Etapa 3)

### 4.1 Fonte financeira e travas do Gestão Certa
- Reutilizar a lógica oficial do **Raio-X por Produto** em `cw_service.py`:
  - Excluir cancelados e lanche da equipe.
  - Nos aplicativos fechados (`iFood`, `99Food`), usar a margem de contribuição já conciliada com as planilhas dos canais.
  - Nos canais próprios (`Cardápio Web`), usar o rateio já existente em `cw_service.py` (soma `taxa_centavos` de `caixa_pedido_conferencia` onde `conferido = 1`).
  - **Nunca subtrair taxas, frete ou descontos duas vezes** e **nunca recalcular margem por subtração manual de médias**.
- **Semáforo de conciliação:** para o período filtrado, verificar se há pedidos de aplicativos sem planilha conciliada ou pagamentos diretos com `conferido = 0`. Se houver, marcar o diagnóstico com badge **`MARGEM PROVISÓRIA`** e exibir aviso impedindo fechamento de decisão de preço.
- **Travas do Raio-X:**
  - Ignorar contagens históricas laterais; usar sempre o período filtrado.
  - Em combos, não somar a unidade como pizza física.
  - Incluir itens ocultos/em falta que tiveram venda no período na análise histórica.
  - Tratar `Situação ("completos")` como fechamento de CMV, não como prova de conciliação financeira.
  - Quando a mudança envolver frete/entrega, puxar a sobra após entregador do detalhe do pedido (`Pedidos → Pedidos`).

### 4.2 Exceções de PDV e Higiene (P0) — Bloqueio de soma automática
O backend deve sinalizar automaticamente em **P0** (e não somar automaticamente entre canais) os casos já mapeados na Etapa 2:
- `1556751` no iFood (dois combos distintos compartilham o mesmo código PDV).
- `2778251` (Combo G fixo no CW e 99Food, mas no iFood usa `1556751`).
- `3600813` (configurável no Cardápio Web vs sabor fixo no iFood; sem cadastro na 99Food).
- Homônimos ativos no Cardápio Web (`100016`/`3600813` e `100014`/`1658829` — sempre separar por ID).
- Itens sem código PDV (9 itens na 99Food e 1 no iFood).

### 4.3 Matriz Kasavana & Smith adaptada ao delivery
- Sempre filtrar por **1 canal por vez** e agrupar itens comparáveis (nunca misturar Pizza P com Pizza G, nem avulsa com combo).
- Eixos:
  - **Popularidade:** unidades concluídas no período (linha de corte = 70% da média do grupo, padrão Kasavana & Smith).
  - **Rentabilidade:** margem de contribuição unitária oficial do Gestão Certa (linha de corte = margem média ponderada do grupo).
- Classificação: **Estrela** (alta pop + alta margem), **Burro de Carga** (alta pop + baixa margem), **Quebra-Cabeça** (baixa pop + alta margem), **Cão** (baixa pop + baixa margem).
- Calcular também a **margem total da categoria** (para controlar canibalização de substitutos).

### 4.4 Integração direta com o módulo Fruta Baixa (`backend/fruta_baixa_service.py`)

O Gestão Certa já possui `fruta_baixa_service.obter_painel(de, ate)`, que traz a coleta completa do iFood e o estudo da região. O Engenheiro de Cardápio **não deve recoletar** o que o Fruta Baixa já traz — deve consumir `obter_painel(de, ate)` como ponte oficial para o canal iFood:
- **Funil e conversão (`coleta_portal.funil`):** alimenta o indicador secundário de funil do iFood (`sua_loja` vs `concorrencia` e fechamento da última tela), suprindo a Lacuna 3 no iFood.
- **Guardrails operacionais (`coleta_portal.operacao`):** alimenta automaticamente `cancelamentos_pct`, `chamados_pct`, `tempo_aberto_pct` e `acordos_de_atraso`.
- **Marketing e anúncios (`coleta_portal.marketing_30d`) e Selo Super (`coleta_portal.super`):** entram no contexto do diagnóstico para não confundir venda patrocinada com lucro líquido.
- **Concorrência regional (`regiao`):** fornece referência de preços/cardápios da região no iFood antes de sugerir testes de preço ou combo.
- **Ações já feitas no Fruta Baixa (`acoes` onde `decisao_do_dono == "fiz"`):** bloqueiam propostas conflitantes no mesmo item do iFood e evitam duplicar o que já está em acompanhamento no Fruta Baixa.

---

## 5. Integração com Gemini API (C2) + Fallback Híbrido

### 5.1 Chamada oficial à Gemini API (backend Python, sem dependências pesadas)
- Usar `urllib.request` chamando o endpoint REST oficial do Google Gemini:
  `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}`
- Ler `GEMINI_API_KEY` de `.secrets/gemini_api_key.txt` (ou variável de ambiente `GEMINI_API_KEY`).
- Enviar `generationConfig.responseMimeType = "application/json"` para garantir resposta estruturada que alimenta os cards visuais da tela.
- **Fallback Híbrido (obrigatório):** se a chave ainda não estiver configurada, a tela continua 100% funcional nos Blocos 1, 2 e 4 e oferece os botões **"Copiar pacote JSON da semana"** e **"Importar diagnóstico JSON"** para rodar via chat externo.

### 5.2 Contrato JSON esperado da IA (para renderizar o Bloco 3)
```json
{
  "resumo_executivo": "Texto curto em português explicando o diagnóstico da semana",
  "alertas_p0": [
    {"canal": "ifood", "item": "...", "problema": "...", "acao_higiene": "..."}
  ],
  "propostas_teste": [
    {
      "canal": "cardapioweb",
      "codigo_pdv": "1556753",
      "item_nome": "Monte Seu Combo: Pizza + Refri de 1l",
      "prioridade": "P1",
      "tipo_mudanca": "descricao",
      "problema_observado": "Dado próprio do Gestão Certa que confirma o problema",
      "fonte_especialista": "Princípio da Etapa 1 que apoia a hipótese",
      "antes": {"titulo": "...", "descricao": "...", "preco": "A partir de R$ 53,00", "observacao_foto": "..."},
      "depois": {"titulo": "...", "descricao": "...", "preco": "A partir de R$ 53,00", "observacao_foto": "..."},
      "efeito_substitutos": "Possível migração da Pizza G avulsa; acompanhar margem total da categoria",
      "aviso_grupo_compartilhado": "Indicar se altera grupo de complementos compartilhado",
      "metrica_principal": "Margem total do item e da categoria",
      "guardrail": "Cancelamentos pela loja e tempo de preparo",
      "janelas_medicao": [7, 15, 30]
    }
  ]
}
```

### 5.3 Regras embutidas no System Prompt da Gemini API
- Falar em português brasileiro, direto e claro.
- Propor **no máximo 1 mudança isolada por item/teste** (nunca mudar preço, foto e descrição ao mesmo tempo). Se propuser 2 testes no mesmo canal, garantir que não atinjam itens substitutos nem compartilhem o mesmo grupo de complementos.
- Nunca recomendar imagem inteiramente gerada por IA (regra de fidelidade ao produto e política do iFood).
- Nunca tratar preço âncora ou produto isca como ganho garantido (apenas P3 após P0/P1 estabilizados).
- Respeitar a prioridade obrigatória: **P0 → P1 → P2 → P3**.

---

## 6. Layout da tela (`frontend/engenheiro_cardapio.js`)

1. **Topo (Filtros e Ações):** seletor de Canal (`Cardápio Web`, `iFood`, `99Food`), Período (`De` / `Até`), botão **"Atualizar Matriz"**, botão **"Analisar com Gemini"** (e botões discretos **"Copiar JSON"** / **"Importar JSON"**).
2. **Bloco 1 — Semáforo de Conciliação e P0:** banner verde (`Conciliado`) ou amarelo (`Margem Provisória — X pedidos/pagamentos pendentes`) + cards colapsáveis de exceções P0.
3. **Bloco 2 — Matriz Kasavana & Smith:** filtro por grupo comparável (ex.: Pizzas G avulsas, Pizzas P, Combos 1 G, Combos 2 G, Bebidas) + tabela/quadrantes coloridos (`Estrela`, `Burro de Carga`, `Quebra-Cabeça`, `Cão`) mostrando Unidades, Margem Unit., Margem Total e Situação CMV.
4. **Bloco 3 — Diagnóstico e Proposta Visual (Antes vs Depois):** cards lado a lado simulando o card do aplicativo (**Antes** à esquerda, **Depois** à direita com mudanças destacadas), hipótese, fonte, efeito em substitutos e botões **Aprovar Teste** / **Rejeitar**.
5. **Bloco 4 — Painel de Testes (7 / 15 / 30 dias):** lista de testes aprovados com botão **"Medir agora"** (puxa automaticamente janela equivalente antes vs depois do Raio-X no Gestão Certa), exibindo variação de unidades, margem unitária, margem total do item e da categoria, e botões finais **Manter** / **Estender** / **Reverter**.

---

## 7. Rotas de API sugeridas (`backend/server.py` — 10 rotas)

- `GET /api/engenheiro-cardapio/matriz?canal=...&de=...&ate=...&grupo=...` → retorna semáforo de conciliação, alertas P0, matriz Kasavana & Smith e contexto do Fruta Baixa (no canal iFood).
- `POST /api/engenheiro-cardapio/analisar-ia` → chama Gemini API com o pacote da semana, salva em `ecm_diagnosticos` e retorna o JSON estruturado.
- `POST /api/engenheiro-cardapio/importar-diagnostico` → salva um diagnóstico JSON importado (fallback híbrido).
- `GET /api/engenheiro-cardapio/testes` → lista testes propostos, aprovados e concluídos.
- `POST /api/engenheiro-cardapio/testes/{id}/decisao` → aprova (`aprovado` + `data_inicio_teste`) ou rejeita (`rejeitado`) uma proposta.
- `POST /api/engenheiro-cardapio/testes/{id}/medir` → calcula comparação antes vs depois (7, 15 ou 30 dias) no Raio-X e grava em `ecm_medicoes`.
- `POST /api/engenheiro-cardapio/testes/{id}/encerrar` → marca como `mantido` ou `revertido`.
- `GET /api/engenheiro-cardapio/agendamento` → retorna configuração semanal, `verificar_agendamento_devido()` e lista de medições pendentes (7/15/30 dias).
- `POST /api/engenheiro-cardapio/agendamento` → salva dia da semana, horário e canais ativos em `ecm_config`.
- `POST /api/engenheiro-cardapio/agendamento/executar` → dispara a rotina semanal (diagnóstico + aviso de medições pendentes) e chama `marcar_rotina_semanal_executada()`.

---

## 8. Critérios binários de pronto (Etapa 5)

O módulo está pronto para fechar a Etapa 5 quando o agente Monavi comprovar todos os itens abaixo:
1. A tela `Engenheiro de Cardápio` abre no Gestão Certa sem quebrar nenhuma tela existente.
2. O Semáforo de Conciliação exibe corretamente o status do período (conferindo `conferido = 1` e planilhas dos apps).
3. A Matriz Kasavana & Smith calcula Unidades, Margem Unitária e Margem Total batendo com o Raio-X por Produto do Gestão Certa no mesmo período e canal.
4. As exceções de P0 (`1556751`, `2778251`, `3600813`, homônimos `100014`/`100016` e itens sem PDV) são sinalizadas sem soma indevida, e o contexto do Fruta Baixa (`integrar_fruta_baixa()`) aparece no canal iFood.
5. O fluxo completo de 1 ciclo funciona de ponta a ponta: gerar diagnóstico (via Gemini API ou importação JSON) → visualizar card **Antes vs Depois** → aprovar teste → rodar medição comparativa → encerrar teste.
