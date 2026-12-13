---
tags: descobertas, catalogo, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: 'README', why: 'Registra os achados que alimentam os trabalhos do GPM'}
---

SE encontrando defeito, risco ou dado incorreto durante um trabalho do GPM:
  registrar o achado, quem o identificou e sua fonte abaixo para triagem do Operador Principal T3
SENAO:
  nenhuma ação necessária

> Escopo: fila de descobertas verificadas e vínculo com o trabalho responsável | a validação das correções segue o pronto quando da Sequência.

# Lista de Descobertas

Achados do levantamento de 12/12/2026 e da conferência de abertura do Subagente GPT (Codex) em 13/12/2026. Os quatro alimentam o T01 e permanecem pendentes de correção.

1. **`SUMMABLE` → `multipla_com_rep`.** Os cinco grupos em uso com mais de uma escolha estão gravados como `multipla_sem_rep` no espelho (`445918`, `422836`, `1608102`, `467449`, `787607`). O catálogo deve permitir a repetição dentro do limite do grupo. Evidência: cópia isolada do SQLite `E:\Banco de Dados Monavi\db\monavi_novo.db`, `_mapear_selecao_cw` em `backend/cardapio_service.py` e mapa § 2.3.
2. **`MISSING` → `em_falta`.** O produto CW `1556756` aparece como `oculto` na cópia SQLite. O estado esperado mantém o item ou a opção visível como indisponível e impede a seleção. Evidência: cópia do SQLite, `_mapear_status_cw` em `backend/cardapio_service.py` e mapa §§ 2.2–2.5.
3. **Preço “A partir de”.** O CardápioWeb mostra o menor preço de compra dos itens montáveis. Essa apresentação falta no catálogo do ERP. A pizza de base R$ 3 que exige duas metades exemplifica a diferença entre base e mínimo comprável. Evidência: código local consultado do catálogo e mapa §§ 2.3, 7.1 e 10.1.
4. **Itens de marketplace sem `item_id`.** O levantamento encontrou exemplos antigos de iFood e 99Food cujo nome veio preenchido com ID nulo. O pedido precisa entrar com os dados de origem e aceitar vínculo posterior pelo `catalogo_depara_marketplace`. Evidência: histórico consultado em leitura, documentado no mapa § 2.4.

Fontes de referência. [Mapa CardápioWeb](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md) · [2 - Situação Atual](../A%20-%20Fundacao/2%20-%20Situacao%20Atual%20do%20Gestao%20de%20Pedidos%20Monavi.md)
