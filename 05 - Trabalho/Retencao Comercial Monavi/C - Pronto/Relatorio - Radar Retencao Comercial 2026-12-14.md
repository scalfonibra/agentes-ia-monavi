# Radar de Retencao Comercial Monavi — 2026-12-14

- **Gerado em:** `2026-12-14 02:33:45`
- **Data de referencia (`--data-ref`):** `2026-12-14`
- **Banco lido (estritamente `?mode=ro`):** `app_2026-12-14_020309.db.gz` (`E:\Agentes IA Monavi\backups-vps-offsite\app_2026-12-14_020309.db.gz`)
- **Empresa ID:** `1` | **Limite exibido por bloco:** `25`
- **Periodo coberto na base:** `2026-01-01` a `2026-12-13` (`21700` pedidos validos, sem cancelados e sem lanche de equipe)
- **Cobertura de contato:** `6236` clientes unicos com telefone valido normalizado (`4052` pedidos sem telefone real — majoritariamente iFood mascarado / balcao — ignorados; `1` pedidos de nomes placeholder ignorados)
- **Nota de data:** Ultimo `dia_operacional` valido no backup e `2026-12-13` (1 dia(s) antes de `data_ref=2026-12-14` — esperado quando o backup da madrugada precede a abertura das 18h).

> **TRAVA OPERACIONAL (100% ASSISTIDO):** Este relatorio NAO dispara mensagens automaticas. O operador (Joao/Leonardo) deve revisar manualmente cada contato, conferir se nao houve atendimento recente no WhatsApp e copiar/enviar um a um.

## Resumo Executivo

| Bloco | Publico-alvo | Elegiveis na base | Exibidos no relatorio | Acao manual recomendada |
|---|---|---:|---:|---|
| **Bloco 1 — VIPs sumidos** | >= 3 pedidos no Cardapio Web e > 21 dias sem compra na pizzaria (`301` sumidos so do CW) | **265** | 25 | Reativacao afetiva VIP no WhatsApp |
| **Bloco 2 — Migracao Marketplace -> CW** | >= 2 pedidos em 99Food/iFood com telefone valido e 0 pedidos no Cardapio Web | **1712** | 25 | Convite para pedir direto no Cardapio Web |
| **Bloco 3 — Pos-venda 1a compra** | Exatamente 1 pedido no Cardapio Web ha 5 a 10 dias (janela ~7 dias) | **18** | 18 | Check de satisfacao da 1a pizza |

## Bloco 1 — VIPs sumidos (> 21 dias sem comprar)

> **Regra:** >= 3 pedidos no Cardapio Web (`catalog`) e ultima compra em qualquer canal > 21 dias antes da data de referencia; ordenado por maior faturamento no CW e recencia. | **Exibidos:** `25` de `265` elegiveis.

| # | Cliente | Telefone | Pedidos CW | Total gasto CW | Ultimo pedido | Dias sem comprar | Canal | Link conferencia |
|---:|---|---|---:|---:|---|---:|---|---|
| 1 | Toni Teixeira da Silva | `(82) 99409-1008` | 26 | R$ 2.128,25 | 2026-11-20 | 24d | Cardapio Web | [WhatsApp](https://wa.me/5582994091008) |
| 2 | Weldes Mota Santos | `(79) 99861-9826` | 12 | R$ 2.008,20 | 2026-06-12 | 185d | Cardapio Web | [WhatsApp](https://wa.me/5579998619826) |
| 3 | Lucca Oliveira | `(82) 98745-6714` | 30 | R$ 1.848,00 | 2026-10-02 | 73d | Cardapio Web | [WhatsApp](https://wa.me/5582987456714) |
| 4 | Alisson | `(82) 99176-2224` | 26 | R$ 1.614,50 | 2026-11-17 | 27d | Cardapio Web | [WhatsApp](https://wa.me/5582991762224) |
| 5 | Luiz Gabriel | `(82) 99402-7022` | 19 | R$ 1.609,40 | 2026-11-08 | 36d | Cardapio Web | [WhatsApp](https://wa.me/5582994027022) |
| 6 | Emilly Thainá | `(82) 98808-0635` | 32 | R$ 1.554,60 | 2026-11-15 | 29d | Cardapio Web | [WhatsApp](https://wa.me/5582988080635) |
| 7 | Giulia Rocha | `(82) 99323-7712` | 18 | R$ 1.530,60 | 2026-10-25 | 50d | Cardapio Web | [WhatsApp](https://wa.me/5582993237712) |
| 8 | Ivo Junior Monteiro | `(82) 98101-4308` | 25 | R$ 1.482,00 | 2026-11-21 | 23d | Cardapio Web | [WhatsApp](https://wa.me/5582981014308) |
| 9 | Jordany | `(82) 99111-7497` | 16 | R$ 1.358,80 | 2026-09-05 | 100d | Cardapio Web | [WhatsApp](https://wa.me/5582991117497) |
| 10 | Diego Andrade Carvalho | `(82) 99671-6234` | 28 | R$ 1.250,70 | 2026-11-18 | 26d | Cardapio Web | [WhatsApp](https://wa.me/5582996716234) |
| 11 | Paulo Moreira | `(82) 99692-0444` | 20 | R$ 1.186,50 | 2026-11-01 | 43d | Cardapio Web | [WhatsApp](https://wa.me/5582996920444) |
| 12 | Gilketllyn | `(82) 99662-0575` | 21 | R$ 1.146,00 | 2026-10-02 | 73d | Cardapio Web | [WhatsApp](https://wa.me/5582996620575) |
| 13 | Tairlan França | `(82) 99330-1919` | 18 | R$ 1.117,70 | 2026-11-14 | 30d | Cardapio Web | [WhatsApp](https://wa.me/5582993301919) |
| 14 | Amélia Ramos | `(82) 98869-7532` | 16 | R$ 1.039,80 | 2026-11-10 | 34d | Cardapio Web | [WhatsApp](https://wa.me/5582988697532) |
| 15 | Ingrid | `(82) 98708-0483` | 17 | R$ 1.019,00 | 2026-11-22 | 22d | Cardapio Web | [WhatsApp](https://wa.me/5582987080483) |
| 16 | Arthur Santos | `(82) 99820-6661` | 8 | R$ 998,70 | 2026-11-22 | 22d | Cardapio Web | [WhatsApp](https://wa.me/5582998206661) |
| 17 | Andreza Novais Santos Souza | `(82) 99948-5657` | 13 | R$ 990,60 | 2026-10-24 | 51d | Cardapio Web | [WhatsApp](https://wa.me/5582999485657) |
| 18 | Beatriz | `(82) 98859-5587` | 12 | R$ 958,10 | 2026-10-20 | 55d | Cardapio Web | [WhatsApp](https://wa.me/5582988595587) |
| 19 | THAYSE OLIVEIRA | `(82) 99995-5785` | 15 | R$ 956,40 | 2026-09-13 | 92d | Cardapio Web | [WhatsApp](https://wa.me/5582999955785) |
| 20 | Cristiane | `(82) 99988-6152` | 11 | R$ 935,80 | 2026-09-23 | 82d | Cardapio Web | [WhatsApp](https://wa.me/5582999886152) |
| 21 | Melissa | `(82) 98738-3523` | 12 | R$ 902,00 | 2026-11-20 | 24d | Cardapio Web | [WhatsApp](https://wa.me/5582987383523) |
| 22 | Mailson Santana | `(75) 99281-9850` | 15 | R$ 879,50 | 2026-10-04 | 71d | Cardapio Web | [WhatsApp](https://wa.me/5575992819850) |
| 23 | Natália Conceição | `(81) 99856-6847` | 8 | R$ 878,60 | 2026-10-24 | 51d | Cardapio Web | [WhatsApp](https://wa.me/5581998566847) |
| 24 | Rodrigo de Omena Costa | `(82) 99653-9241` | 16 | R$ 858,60 | 2026-11-17 | 27d | Cardapio Web | [WhatsApp](https://wa.me/5582996539241) |
| 25 | Jaise Carla Silvestre da Silva | `(82) 98876-7444` | 14 | R$ 830,80 | 2026-11-07 | 37d | Cardapio Web | [WhatsApp](https://wa.me/5582988767444) |

### Textos prontos para envio manual (copiar e revisar no WhatsApp)

1. **Toni Teixeira da Silva** (`(82) 99409-1008`):
   > Oi Toni, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 24 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 26 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
2. **Weldes Mota Santos** (`(79) 99861-9826`):
   > Oi Weldes, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 185 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 12 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
3. **Lucca Oliveira** (`(82) 98745-6714`):
   > Oi Lucca, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 73 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 30 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
4. **Alisson** (`(82) 99176-2224`):
   > Oi Alisson, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 27 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 26 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
5. **Luiz Gabriel** (`(82) 99402-7022`):
   > Oi Luiz, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 36 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 19 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
6. **Emilly Thainá** (`(82) 98808-0635`):
   > Oi Emilly, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 29 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 32 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
7. **Giulia Rocha** (`(82) 99323-7712`):
   > Oi Giulia, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 50 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 18 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
8. **Ivo Junior Monteiro** (`(82) 98101-4308`):
   > Oi Ivo, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 23 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 25 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
9. **Jordany** (`(82) 99111-7497`):
   > Oi Jordany, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 100 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 16 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
10. **Diego Andrade Carvalho** (`(82) 99671-6234`):
   > Oi Diego, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 26 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 28 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
11. **Paulo Moreira** (`(82) 99692-0444`):
   > Oi Paulo, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 43 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 20 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
12. **Gilketllyn** (`(82) 99662-0575`):
   > Oi Gilketllyn, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 47 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 21 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
13. **Tairlan França** (`(82) 99330-1919`):
   > Oi Tairlan, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 30 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 18 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
14. **Amélia Ramos** (`(82) 98869-7532`):
   > Oi Amélia, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 34 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 16 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
15. **Ingrid** (`(82) 98708-0483`):
   > Oi Ingrid, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 22 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 17 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
16. **Arthur Santos** (`(82) 99820-6661`):
   > Oi Arthur, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 22 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 8 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
17. **Andreza Novais Santos Souza** (`(82) 99948-5657`):
   > Oi Andreza, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 51 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 13 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
18. **Beatriz** (`(82) 98859-5587`):
   > Oi Beatriz, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 55 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 12 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
19. **THAYSE OLIVEIRA** (`(82) 99995-5785`):
   > Oi Thayse, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 92 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 15 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
20. **Cristiane** (`(82) 99988-6152`):
   > Oi Cristiane, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 82 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 11 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
21. **Melissa** (`(82) 98738-3523`):
   > Oi Melissa, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 24 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 12 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
22. **Mailson Santana** (`(75) 99281-9850`):
   > Oi Mailson, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 71 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 15 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
23. **Natália Conceição** (`(81) 99856-6847`):
   > Oi Natália, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 51 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 8 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
24. **Rodrigo de Omena Costa** (`(82) 99653-9241`):
   > Oi Rodrigo, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 27 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 16 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
25. **Jaise Carla Silvestre da Silva** (`(82) 98876-7444`):
   > Oi Jaise, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 37 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 14 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.

## Bloco 2 — Recorrentes de Marketplace (0 pedidos no Cardapio Web)

> **Regra:** >= 2 pedidos em `food99`/`ifood`, telefone valido em `cliente_telefones` e 0 pedidos em `catalog`; ordenado por maior quantidade de pedidos e valor gasto. | **Exibidos:** `25` de `1712` elegiveis.

| # | Cliente | Telefone | Pedidos Mkt | Total gasto Mkt | Ultimo pedido | Dias sem comprar | Canal | Link conferencia |
|---:|---|---|---:|---:|---|---:|---|---|
| 1 | Nicolas Leao | `(82) 99694-0771` | 47 | R$ 2.761,97 | 2026-12-08 | 6d | 99Food + iFood | [WhatsApp](https://wa.me/5582996940771) |
| 2 | Ana Sophia | `(82) 99907-4434` | 45 | R$ 2.934,54 | 2026-10-21 | 54d | 99Food | [WhatsApp](https://wa.me/5582999074434) |
| 3 | Evelly Freire | `(82) 99135-0208` | 35 | R$ 2.017,51 | 2026-12-05 | 9d | 99Food + iFood | [WhatsApp](https://wa.me/5582991350208) |
| 4 | William Oliveira | `(82) 98858-0867` | 31 | R$ 1.811,00 | 2026-12-13 | 1d | 99Food + iFood | [WhatsApp](https://wa.me/5582988580867) |
| 5 | Débora Mayara da Silva Farias | `(82) 99429-3913` | 30 | R$ 1.483,07 | 2026-12-10 | 4d | 99Food + iFood | [WhatsApp](https://wa.me/5582994293913) |
| 6 | Héricles Pimentel | `(82) 98828-6969` | 29 | R$ 1.594,87 | 2026-12-10 | 4d | 99Food + iFood | [WhatsApp](https://wa.me/5582988286969) |
| 7 | kelvin B | `(82) 98713-8143` | 24 | R$ 1.282,70 | 2026-12-06 | 8d | 99Food + iFood | [WhatsApp](https://wa.me/5582987138143) |
| 8 | Dayse Anne Matias | `(82) 98822-6777` | 21 | R$ 1.158,53 | 2026-09-27 | 78d | 99Food | [WhatsApp](https://wa.me/5582988226777) |
| 9 | João Victor Leite | `(82) 99429-4400` | 21 | R$ 951,39 | 2026-12-13 | 1d | 99Food + iFood | [WhatsApp](https://wa.me/5582994294400) |
| 10 | junior silva | `(82) 99943-4949` | 20 | R$ 1.069,02 | 2026-12-12 | 2d | 99Food + iFood | [WhatsApp](https://wa.me/5582999434949) |
| 11 | Rayssa Moreira | `(82) 99301-1198` | 19 | R$ 929,61 | 2026-11-13 | 31d | 99Food + iFood | [WhatsApp](https://wa.me/5582993011198) |
| 12 | Dáphyne Ferreira | `(82) 99666-9347` | 18 | R$ 2.216,74 | 2026-12-10 | 4d | 99Food | [WhatsApp](https://wa.me/5582996669347) |
| 13 | LUCELIA ALEXANDRE DA SILVA | `(82) 99804-1486` | 18 | R$ 945,10 | 2026-12-09 | 5d | 99Food + iFood | [WhatsApp](https://wa.me/5582998041486) |
| 14 | Josué Vitor da Silva Santos | `(82) 92001-7705` | 16 | R$ 758,23 | 2026-12-13 | 1d | 99Food + iFood | [WhatsApp](https://wa.me/5582920017705) |
| 15 | CARLOS FERNANDO | `(82) 98870-3647` | 16 | R$ 725,44 | 2026-12-12 | 2d | 99Food + iFood | [WhatsApp](https://wa.me/5582988703647) |
| 16 | Luiz Henrique | `(82) 99184-7601` | 15 | R$ 1.256,32 | 2026-11-19 | 25d | 99Food | [WhatsApp](https://wa.me/5582991847601) |
| 17 | Paula Rosendo | `(82) 98163-0952` | 15 | R$ 1.074,27 | 2026-12-09 | 5d | 99Food | [WhatsApp](https://wa.me/5582981630952) |
| 18 | Ezequias Lemos Valentim | `(82) 99129-4554` | 15 | R$ 1.012,57 | 2026-11-02 | 42d | 99Food | [WhatsApp](https://wa.me/5582991294554) |
| 19 | Jennifer Santos | `(82) 99697-0624` | 15 | R$ 906,77 | 2026-12-11 | 3d | 99Food + iFood | [WhatsApp](https://wa.me/5582996970624) |
| 20 | Jonas Lopes | `(35) 99737-1597` | 15 | R$ 785,82 | 2026-11-26 | 18d | 99Food | [WhatsApp](https://wa.me/5535997371597) |
| 21 | Moacir jr | `(82) 99336-5045` | 15 | R$ 715,78 | 2026-11-25 | 19d | 99Food | [WhatsApp](https://wa.me/5582993365045) |
| 22 | Anderson Vinicius | `(82) 99430-7863` | 14 | R$ 993,54 | 2026-12-05 | 9d | 99Food | [WhatsApp](https://wa.me/5582994307863) |
| 23 | Jackellyne Santos | `(82) 98708-7718` | 14 | R$ 926,13 | 2026-12-08 | 6d | 99Food | [WhatsApp](https://wa.me/5582987087718) |
| 24 | MARIA LAURA | `(82) 98298-7072` | 14 | R$ 827,41 | 2026-03-13 | 276d | iFood | [WhatsApp](https://wa.me/5582982987072) |
| 25 | ANISSON Willagran Silva De Carvalho | `(82) 99383-1515` | 14 | R$ 822,58 | 2026-12-11 | 3d | 99Food | [WhatsApp](https://wa.me/5582993831515) |

### Textos prontos para envio manual (copiar e revisar no WhatsApp)

1. **Nicolas Leao** (`(82) 99694-0771`):
   > Oi Nicolas, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 47 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
2. **Ana Sophia** (`(82) 99907-4434`):
   > Oi Ana, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 45 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
3. **Evelly Freire** (`(82) 99135-0208`):
   > Oi Evelly, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 35 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
4. **William Oliveira** (`(82) 98858-0867`):
   > Oi William, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 31 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
5. **Débora Mayara da Silva Farias** (`(82) 99429-3913`):
   > Oi Débora, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 30 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
6. **Héricles Pimentel** (`(82) 98828-6969`):
   > Oi Héricles, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 29 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
7. **kelvin B** (`(82) 98713-8143`):
   > Oi Kelvin, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 24 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
8. **Dayse Anne Matias** (`(82) 98822-6777`):
   > Oi Dayse, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 21 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
9. **João Victor Leite** (`(82) 99429-4400`):
   > Oi João, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 21 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
10. **junior silva** (`(82) 99943-4949`):
   > Oi Junior, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 20 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
11. **Rayssa Moreira** (`(82) 99301-1198`):
   > Oi Rayssa, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 19 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
12. **Dáphyne Ferreira** (`(82) 99666-9347`):
   > Oi Dáphyne, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 18 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
13. **LUCELIA ALEXANDRE DA SILVA** (`(82) 99804-1486`):
   > Oi Lucelia, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 18 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
14. **Josué Vitor da Silva Santos** (`(82) 92001-7705`):
   > Oi Josué, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 16 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
15. **CARLOS FERNANDO** (`(82) 98870-3647`):
   > Oi Carlos, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 16 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
16. **Luiz Henrique** (`(82) 99184-7601`):
   > Oi Luiz, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
17. **Paula Rosendo** (`(82) 98163-0952`):
   > Oi Paula, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
18. **Ezequias Lemos Valentim** (`(82) 99129-4554`):
   > Oi Ezequias, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
19. **Jennifer Santos** (`(82) 99697-0624`):
   > Oi Jennifer, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
20. **Jonas Lopes** (`(35) 99737-1597`):
   > Oi Jonas, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
21. **Moacir jr** (`(82) 99336-5045`):
   > Oi Moacir, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
22. **Anderson Vinicius** (`(82) 99430-7863`):
   > Oi Anderson, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 14 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
23. **Jackellyne Santos** (`(82) 98708-7718`):
   > Oi Jackellyne, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 14 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
24. **MARIA LAURA** (`(82) 98298-7072`):
   > Oi Maria, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 14 vezes com a gente pelo iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
25. **ANISSON Willagran Silva De Carvalho** (`(82) 99383-1515`):
   > Oi Anisson, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 14 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?

## Bloco 3 — Pos-venda 1a compra (janela ~7 dias)

> **Regra:** Exatamente 1 pedido no Cardapio Web (`catalog`) realizado entre 5 e 10 dias antes da data de referencia; ordenado por proximidade de 7 dias. | **Exibidos:** `18` de `18` elegiveis.

| # | Cliente | Telefone | Pedidos CW | Valor 1o pedido | Data 1o pedido | Dias sem comprar | Canal | Link conferencia |
|---:|---|---|---:|---:|---|---:|---|---|
| 1 | Flavia | `(82) 98727-2789` | 1 | R$ 145,90 | 2026-12-06 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582987272789) |
| 2 | Edilane | `(82) 99961-1529` | 1 | R$ 85,70 | 2026-12-08 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5582999611529) |
| 3 | Lucileide patrício da Silv leide | `(82) 99912-5648` | 1 | R$ 62,00 | 2026-12-06 | 8d | Cardapio Web + 99Food | [WhatsApp](https://wa.me/5582999125648) |
| 4 | Steffanya Barros | `(82) 99609-6127` | 1 | R$ 51,50 | 2026-12-06 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582996096127) |
| 5 | Henrique | `(81) 98297-4194` | 1 | R$ 51,00 | 2026-12-06 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5581982974194) |
| 6 | Andresson Moreno | `(82) 98841-3032` | 1 | R$ 49,00 | 2026-12-08 | 6d | Cardapio Web + 99Food + iFood | [WhatsApp](https://wa.me/5582988413032) |
| 7 | Valdemir da Silva Santiago | `(82) 99648-5618` | 1 | R$ 48,70 | 2026-12-08 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5582996485618) |
| 8 | Gregory | `(82) 99690-3894` | 1 | R$ 45,00 | 2026-12-06 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582996903894) |
| 9 | Gregory 😁👌🏼 | `(35) 99892-5880` | 1 | R$ 45,00 | 2026-12-08 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5535998925880) |
| 10 | Leilyane | `(82) 99324-7684` | 1 | R$ 44,30 | 2026-12-06 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582993247684) |
| 11 | Paulo Junior | `(82) 98171-2954` | 1 | R$ 42,30 | 2026-12-08 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5582981712954) |
| 12 | Lene | `(82) 98765-8772` | 1 | R$ 97,00 | 2026-12-09 | 5d | Cardapio Web + WhatsApp | [WhatsApp](https://wa.me/5582987658772) |
| 13 | LUIZ HENRIQUE FONSECA RIOS | `(82) 99669-3296` | 1 | R$ 88,50 | 2026-12-05 | 9d | Cardapio Web | [WhatsApp](https://wa.me/5582996693296) |
| 14 | Jaciara Scalfoni | `(82) 99311-0770` | 1 | R$ 55,00 | 2026-12-09 | 5d | Cardapio Web | [WhatsApp](https://wa.me/5582993110770) |
| 15 | Paula Patrícia | `(82) 98837-2663` | 1 | R$ 49,70 | 2026-12-05 | 9d | Cardapio Web | [WhatsApp](https://wa.me/5582988372663) |
| 16 | Luzia Oliveira | `(82) 98717-4709` | 1 | R$ 48,70 | 2026-12-05 | 9d | Cardapio Web | [WhatsApp](https://wa.me/5582987174709) |
| 17 | Pedro eumerio Felix carvalho | `(82) 99171-1494` | 1 | R$ 40,00 | 2026-12-05 | 9d | Cardapio Web | [WhatsApp](https://wa.me/5582991711494) |
| 18 | Beatriz | `(82) 99184-1965` | 1 | R$ 28,10 | 2026-12-09 | 5d | Cardapio Web | [WhatsApp](https://wa.me/5582991841965) |

### Textos prontos para envio manual (copiar e revisar no WhatsApp)

1. **Flavia** (`(82) 98727-2789`):
   > Oi Flavia, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
2. **Edilane** (`(82) 99961-1529`):
   > Oi Edilane, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
3. **Lucileide patrício da Silv leide** (`(82) 99912-5648`):
   > Oi Lucileide, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
4. **Steffanya Barros** (`(82) 99609-6127`):
   > Oi Steffanya, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
5. **Henrique** (`(81) 98297-4194`):
   > Oi Henrique, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
6. **Andresson Moreno** (`(82) 98841-3032`):
   > Oi Andresson, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
7. **Valdemir da Silva Santiago** (`(82) 99648-5618`):
   > Oi Valdemir, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
8. **Gregory** (`(82) 99690-3894`):
   > Oi Gregory, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
9. **Gregory 😁👌🏼** (`(35) 99892-5880`):
   > Oi Gregory, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
10. **Leilyane** (`(82) 99324-7684`):
   > Oi Leilyane, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
11. **Paulo Junior** (`(82) 98171-2954`):
   > Oi Paulo, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
12. **Lene** (`(82) 98765-8772`):
   > Oi Lene, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
13. **LUIZ HENRIQUE FONSECA RIOS** (`(82) 99669-3296`):
   > Oi Luiz, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 9 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
14. **Jaciara Scalfoni** (`(82) 99311-0770`):
   > Oi Jaciara, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
15. **Paula Patrícia** (`(82) 98837-2663`):
   > Oi Paula, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 9 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
16. **Luzia Oliveira** (`(82) 98717-4709`):
   > Oi Luzia, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 9 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
17. **Pedro eumerio Felix carvalho** (`(82) 99171-1494`):
   > Oi Pedro, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 9 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
18. **Beatriz** (`(82) 99184-1965`):
   > Oi Beatriz, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
