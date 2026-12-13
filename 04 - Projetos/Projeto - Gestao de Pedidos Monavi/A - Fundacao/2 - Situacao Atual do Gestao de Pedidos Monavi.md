---
tags: fundacao, situacao-atual, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: 'README', why: 'Dá ao GPM o retrato de partida e as fontes'}
---

SE comparando uma entrega do GPM com a linha de base:
  usar o retrato datado, a fonte de cada achado e a lista de medições pendentes
SENAO:
  nenhuma ação necessária

> Escopo: retrato de 2026-12-12 e 2026-12-13, recursos existentes e medições pendentes | o destino está no documento anterior.

# 2 - Situação Atual do Gestão de Pedidos Monavi

## 1. Resumo em uma tela

O Gestão Certa já recebe pedidos do CardápioWeb e tem catálogo estruturado, KDS, despacho, rotas, App Entregador, Clientes, Fiados e Conferência de Caixa. O portal CardápioWeb ainda é a referência operacional do Gestor, PDV e Caixa do Dia. O objetivo da migração está no documento anterior. [1 - Destino Desejado](1%20-%20Destino%20Desejado%20do%20Gestao%20de%20Pedidos%20Monavi.md)

## 2. O retrato

- **CardápioWeb em 12/12** — a API e o portal foram consultados em leitura. O mapa registra 4 categorias, 17 itens, 13 grupos de complementos, 8 pedidos detalhados dos 5 canais e 15 polígonos de entrega. A fonte original está em `C:\Users\Home\Downloads\estrutura-cardapioweb-pdv-e-site.md`. [Cópia de consulta, §§ 1.2, 2, 3.3 e 6–11](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md)
- **`SUMMABLE` em 13/12** — os cinco grupos em uso com máximo acima de uma escolha (`445918`, `422836`, `1608102`, `467449`, `787607`) estão gravados como `multipla_sem_rep`. O esperado é `multipla_com_rep`, permitindo repetir a mesma metade ou adicional até o limite do grupo. O grupo `425433` tem máximo 1 e está gravado como `unica`. Fontes da checagem: cópia isolada em memória de `E:\Banco de Dados Monavi\db\monavi_novo.db`, `cardapio_service.py` em `E:\Banco de Dados Monavi\app\backend\` e o mapa do CardápioWeb. [Mapa, § 2.3](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md#23-grupos-de-complementos-13-no-total-4-não-aparecem-no-cardápio-atual)
- **`MISSING` em 13/12** — o item CW `1556756`, Dupla dos Sonhos, aparece como `oculto` na cópia SQLite. O importador também cai no valor `oculto` para esse estado. O destino é `em_falta`, visível como indisponível e bloqueado para seleção. Fontes: a mesma cópia SQLite, `cardapio_service.py` e o mapa. [Mapa, §§ 2.2–2.5](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md)
- **Preço “A partir de” em 12–13/12** — está presente no PDV e na vitrine do CardápioWeb e falta na apresentação do catálogo do Gestão Certa para itens montáveis. A pizza grande do exemplo tem base de R$ 3 e exige duas metades, então a base isolada não é o preço mínimo comprável. Fontes: mapa do CardápioWeb e consulta ao código local do catálogo do ERP. [Mapa, §§ 2.3, 7 e 10](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md)
- **Marketplace em 12/12** — há itens antigos de pedidos de iFood e 99Food com `item_id` nulo, embora o nome do marketplace venha no pedido. Os exemplos incluem “Dupla Arretada…” e “1x Pizza Grande + Coca 1l”. A fonte registra a ocorrência sem uma contagem total dos itens sem vínculo. [Mapa, § 2.4](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md)
- **Impressão em 13/12** — Leonardo confirmou a **Epson TM-T20** no PC do caixa. A confirmação identifica o equipamento para a conferência física do T03.
- **Produção em 12/12** — 4 serviços do ERP com PostgreSQL, 2 processos web atrás do Caddy e 2 workers dedicados (IA e integrações). O registro da sessão confirma `DB_ENGINE=postgres` nos 4 serviços e a referência operacional registra PostgreSQL 18.7. [Estado do sistema](../../../01%20-%20Sistema/Estado.json) · [Memória operacional](../../../.claude/memory/MEMORY.md)

## 3. O que já existe

- **Entrada do CardápioWeb por polling e webhook** em `cw_service.py` e `server.py`. Atendimento e operação recebem os dados do pedido e do canal.
- **Catálogo estruturado** com categorias, produtos, grupos, opções e vínculos de preço. Atendimento e catálogo usam o espelho em `cardapio_service.py` e o modelo em `db.py`.
- **KDS Cozinha, Despacho e Rotas** em `despacho_service.py`, com App Entregador integrado às rotas. A cozinha conduz o preparo, o despacho organiza saídas e os entregadores registram as entregas.
- **Clientes, Fiados e Conferência de Caixa** ativos no ERP. O caixa e a Folha aproveitam Clientes e `fiados_service.py`. `caixa_service.py`, a Conferência de Entregas e a Trava Vermelha sustentam a apuração com valores em rota.

Fonte do código local conferido em 13/12/2026: `E:\Banco de Dados Monavi\app\backend\`. Atualizar este retrato quando o Operador Principal T3 validar uma entrega.

## 4. O que não foi medido

- Fluxo completo de fechamento no portal CardápioWeb com a loja aberta após as 18h. O mapa descreve a tela de Caixa e seus resumos. Conferir o fluxo e os efeitos do fechamento antes do aceite do T05.
- Tela `/configuracoes/impressao` e configuração da impressão automática no portal CardápioWeb. Conferir antes de validar o T03 em hardware real.
- Checkout completo do site em funcionamento, bloqueado na visita da manhã pela loja fechada. Conferir antes do aceite do T06. [Mapa, § 11](../B%20-%20Base/estrutura-cardapioweb-pdv-e-site.md#11-limites-observados-neste-levantamento-para-a-outra-ia-considerar)
