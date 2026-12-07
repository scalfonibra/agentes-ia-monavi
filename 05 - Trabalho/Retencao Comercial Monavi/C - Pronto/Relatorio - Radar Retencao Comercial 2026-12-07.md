# Radar de Retencao Comercial Monavi — 2026-12-07

- **Gerado em:** `2026-12-07 16:52:39`
- **Data de referencia (`--data-ref`):** `2026-12-07`
- **Banco lido (estritamente `?mode=ro`):** `app_2026-12-07_061501.db.gz` (`E:\Agentes IA Monavi\backups-vps-offsite\app_2026-12-07_061501.db.gz`)
- **Empresa ID:** `1` | **Limite exibido por bloco:** `25`
- **Periodo coberto na base:** `2026-01-01` a `2026-12-06` (`21281` pedidos validos, sem cancelados e sem lanche de equipe)
- **Cobertura de contato:** `7045` clientes unicos com telefone valido normalizado (`4776` pedidos sem telefone real — majoritariamente iFood mascarado / balcao — ignorados; `1` pedidos de nomes placeholder ignorados)
- **Nota de data:** Ultimo `dia_operacional` valido no backup e `2026-12-06` (1 dia(s) antes de `data_ref=2026-12-07` — esperado quando o backup da madrugada precede a abertura das 18h).

> **TRAVA OPERACIONAL (100% ASSISTIDO):** Este relatorio NAO dispara mensagens automaticas. O operador (Joao/Leonardo) deve revisar manualmente cada contato, conferir se nao houve atendimento recente no WhatsApp e copiar/enviar um a um.

## Resumo Executivo

| Bloco | Publico-alvo | Elegiveis na base | Exibidos no relatorio | Acao manual recomendada |
|---|---|---:|---:|---|
| **Bloco 1 — VIPs sumidos** | >= 3 pedidos no Cardapio Web e > 21 dias sem compra na pizzaria (`282` sumidos so do CW) | **261** | 25 | Reativacao afetiva VIP no WhatsApp |
| **Bloco 2 — Migracao Marketplace -> CW** | >= 2 pedidos em 99Food/iFood com telefone valido e 0 pedidos no Cardapio Web | **1648** | 25 | Convite para pedir direto no Cardapio Web |
| **Bloco 3 — Pos-venda 1a compra** | Exatamente 1 pedido no Cardapio Web ha 5 a 10 dias (janela ~7 dias) | **20** | 20 | Check de satisfacao da 1a pizza |

## Bloco 1 — VIPs sumidos (> 21 dias sem comprar)

> **Regra:** >= 3 pedidos no Cardapio Web (`catalog`) e ultima compra em qualquer canal > 21 dias antes da data de referencia; ordenado por maior faturamento no CW e recencia. | **Exibidos:** `25` de `261` elegiveis.

| # | Cliente | Telefone | Pedidos CW | Total gasto CW | Ultimo pedido | Dias sem comprar | Canal | Link conferencia |
|---:|---|---|---:|---:|---|---:|---|---|
| 1 | Jeferson Gerson | `(82) 99421-0200` | 27 | R$ 1.992,40 | 2026-11-15 | 22d | Cardapio Web | [WhatsApp](https://wa.me/5582994210200) |
| 2 | Lucca Oliveira | `(82) 98745-6714` | 30 | R$ 1.848,00 | 2026-10-02 | 66d | Cardapio Web | [WhatsApp](https://wa.me/5582987456714) |
| 3 | Luiz Gabriel | `(82) 99402-7022` | 19 | R$ 1.609,40 | 2026-11-08 | 29d | Cardapio Web | [WhatsApp](https://wa.me/5582994027022) |
| 4 | Emilly Thainá | `(82) 98808-0635` | 32 | R$ 1.554,60 | 2026-11-15 | 22d | Cardapio Web | [WhatsApp](https://wa.me/5582988080635) |
| 5 | Jordany | `(82) 99111-7497` | 15 | R$ 1.273,80 | 2026-09-05 | 93d | Cardapio Web | [WhatsApp](https://wa.me/5582991117497) |
| 6 | Weldes Mota Santos | `(79) 99861-9826` | 7 | R$ 1.270,50 | 2026-05-21 | 200d | Cardapio Web | [WhatsApp](https://wa.me/5579998619826) |
| 7 | Paulo Moreira | `(82) 99692-0444` | 20 | R$ 1.186,50 | 2026-11-01 | 36d | Cardapio Web | [WhatsApp](https://wa.me/5582996920444) |
| 8 | Gilketllyn | `(82) 99662-0575` | 21 | R$ 1.146,00 | 2026-10-02 | 66d | Cardapio Web | [WhatsApp](https://wa.me/5582996620575) |
| 9 | Tairlan França | `(82) 99330-1919` | 18 | R$ 1.117,70 | 2026-11-14 | 23d | Cardapio Web | [WhatsApp](https://wa.me/5582993301919) |
| 10 | Josias Wildny | `(82) 98840-1807` | 21 | R$ 1.064,00 | 2026-10-04 | 64d | Cardapio Web | [WhatsApp](https://wa.me/5582988401807) |
| 11 | Amélia Ramos | `(82) 98869-7532` | 16 | R$ 1.039,80 | 2026-11-10 | 27d | Cardapio Web | [WhatsApp](https://wa.me/5582988697532) |
| 12 | Andreza Novais Santos Souza | `(82) 99948-5657` | 13 | R$ 990,60 | 2026-10-24 | 44d | Cardapio Web | [WhatsApp](https://wa.me/5582999485657) |
| 13 | THAYSE OLIVEIRA | `(82) 99995-5785` | 15 | R$ 956,40 | 2026-09-13 | 85d | Cardapio Web | [WhatsApp](https://wa.me/5582999955785) |
| 14 | Cristiane | `(82) 99988-6152` | 11 | R$ 935,80 | 2026-09-23 | 75d | Cardapio Web | [WhatsApp](https://wa.me/5582999886152) |
| 15 | Beatriz | `(82) 98859-5587` | 11 | R$ 893,70 | 2026-06-19 | 171d | Cardapio Web | [WhatsApp](https://wa.me/5582988595587) |
| 16 | Giulia Rocha | `(82) 99323-7712` | 10 | R$ 893,00 | 2026-04-18 | 233d | Cardapio Web | [WhatsApp](https://wa.me/5582993237712) |
| 17 | Mailson Santana | `(75) 99281-9850` | 15 | R$ 879,50 | 2026-10-04 | 64d | Cardapio Web | [WhatsApp](https://wa.me/5575992819850) |
| 18 | Natália Conceição | `(81) 99856-6847` | 8 | R$ 878,60 | 2026-10-24 | 44d | Cardapio Web | [WhatsApp](https://wa.me/5581998566847) |
| 19 | Jaise Carla Silvestre da Silva | `(82) 98876-7444` | 14 | R$ 830,80 | 2026-11-07 | 30d | Cardapio Web | [WhatsApp](https://wa.me/5582988767444) |
| 20 | Elaine Nunes | `(82) 98221-6798` | 17 | R$ 829,40 | 2026-09-27 | 71d | Cardapio Web | [WhatsApp](https://wa.me/5582982216798) |
| 21 | Francisco Junior | `(86) 99524-0528` | 8 | R$ 817,40 | 2026-06-09 | 181d | Cardapio Web | [WhatsApp](https://wa.me/5586995240528) |
| 22 | Vera Lúcia | `(82) 98727-5105` | 15 | R$ 812,10 | 2026-11-14 | 23d | Cardapio Web | [WhatsApp](https://wa.me/5582987275105) |
| 23 | Gessyka | `(82) 99993-7246` | 15 | R$ 807,20 | 2026-11-06 | 31d | Cardapio Web | [WhatsApp](https://wa.me/5582999937246) |
| 24 | Rafael Aquino | `(82) 98151-8064` | 16 | R$ 784,00 | 2026-08-08 | 121d | Cardapio Web | [WhatsApp](https://wa.me/5582981518064) |
| 25 | Isa Profírio / Matheus Severo (IFOOD) | `(82) 99616-0640` | 11 | R$ 771,60 | 2026-10-08 | 60d | Cardapio Web | [WhatsApp](https://wa.me/5582996160640) |

### Textos prontos para envio manual (copiar e revisar no WhatsApp)

1. **Jeferson Gerson** (`(82) 99421-0200`):
   > Oi Jeferson, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 22 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 27 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
2. **Lucca Oliveira** (`(82) 98745-6714`):
   > Oi Lucca, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 66 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 30 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
3. **Luiz Gabriel** (`(82) 99402-7022`):
   > Oi Luiz, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 29 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 19 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
4. **Emilly Thainá** (`(82) 98808-0635`):
   > Oi Emilly, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 22 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 32 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
5. **Jordany** (`(82) 99111-7497`):
   > Oi Jordany, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 93 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 15 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
6. **Weldes Mota Santos** (`(79) 99861-9826`):
   > Oi Weldes, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 200 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 7 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
7. **Paulo Moreira** (`(82) 99692-0444`):
   > Oi Paulo, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 36 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 20 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
8. **Gilketllyn** (`(82) 99662-0575`):
   > Oi Gilketllyn, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 40 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 21 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
9. **Tairlan França** (`(82) 99330-1919`):
   > Oi Tairlan, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 23 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 18 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
10. **Josias Wildny** (`(82) 98840-1807`):
   > Oi Josias, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 64 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 21 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
11. **Amélia Ramos** (`(82) 98869-7532`):
   > Oi Amélia, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 27 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 16 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
12. **Andreza Novais Santos Souza** (`(82) 99948-5657`):
   > Oi Andreza, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 44 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 13 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
13. **THAYSE OLIVEIRA** (`(82) 99995-5785`):
   > Oi Thayse, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 85 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 15 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
14. **Cristiane** (`(82) 99988-6152`):
   > Oi Cristiane, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 75 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 11 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
15. **Beatriz** (`(82) 98859-5587`):
   > Oi Beatriz, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 171 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 11 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
16. **Giulia Rocha** (`(82) 99323-7712`):
   > Oi Giulia, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 233 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 10 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
17. **Mailson Santana** (`(75) 99281-9850`):
   > Oi Mailson, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 64 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 15 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
18. **Natália Conceição** (`(81) 99856-6847`):
   > Oi Natália, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 44 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 8 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
19. **Jaise Carla Silvestre da Silva** (`(82) 98876-7444`):
   > Oi Jaise, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 30 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 14 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
20. **Elaine Nunes** (`(82) 98221-6798`):
   > Oi Elaine, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 71 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 17 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
21. **Francisco Junior** (`(86) 99524-0528`):
   > Oi Francisco, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 181 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 8 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
22. **Vera Lúcia** (`(82) 98727-5105`):
   > Oi Vera, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 23 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 15 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
23. **Gessyka** (`(82) 99993-7246`):
   > Oi Gessyka, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 31 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 15 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
24. **Rafael Aquino** (`(82) 98151-8064`):
   > Oi Rafael, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 121 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 16 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.
25. **Isa Profírio / Matheus Severo (IFOOD)** (`(82) 99616-0640`):
   > Oi Isa, tudo bem? Aqui é da Pizzaria Monavi! Notei que já faz 60 dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — você já tem 11 pedidos com a gente no Cardápio Web! Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web.

## Bloco 2 — Recorrentes de Marketplace (0 pedidos no Cardapio Web)

> **Regra:** >= 2 pedidos em `food99`/`ifood`, telefone valido em `cliente_telefones` e 0 pedidos em `catalog`; ordenado por maior quantidade de pedidos e valor gasto. | **Exibidos:** `25` de `1648` elegiveis.

| # | Cliente | Telefone | Pedidos Mkt | Total gasto Mkt | Ultimo pedido | Dias sem comprar | Canal | Link conferencia |
|---:|---|---|---:|---:|---|---:|---|---|
| 1 | Ana Sophia | `(82) 99907-4434` | 44 | R$ 2.868,39 | 2026-10-21 | 47d | 99Food | [WhatsApp](https://wa.me/5582999074434) |
| 2 | Débora Mayara da Silva Farias | `(82) 99429-3913` | 29 | R$ 1.442,17 | 2026-12-05 | 2d | 99Food + iFood | [WhatsApp](https://wa.me/5582994293913) |
| 3 | Nicolas Leao | `(82) 99694-0771` | 20 | R$ 1.165,82 | 2026-11-08 | 29d | 99Food | [WhatsApp](https://wa.me/5582996940771) |
| 4 | Lucas Lima | `(82) 98178-2240` | 18 | R$ 990,66 | 2026-11-11 | 26d | 99Food | [WhatsApp](https://wa.me/5582981782240) |
| 5 | Luiz Henrique | `(82) 99184-7601` | 15 | R$ 1.256,32 | 2026-11-19 | 18d | 99Food | [WhatsApp](https://wa.me/5582991847601) |
| 6 | Ezequias Lemos Valentim | `(82) 99129-4554` | 15 | R$ 1.012,57 | 2026-11-02 | 35d | 99Food | [WhatsApp](https://wa.me/5582991294554) |
| 7 | Jonas Lopes | `(35) 99737-1597` | 15 | R$ 785,82 | 2026-11-26 | 11d | 99Food | [WhatsApp](https://wa.me/5535997371597) |
| 8 | Anderson Vinicius | `(82) 99430-7863` | 14 | R$ 993,54 | 2026-12-05 | 2d | 99Food | [WhatsApp](https://wa.me/5582994307863) |
| 9 | MARIA LAURA | `(82) 98298-7072` | 14 | R$ 827,41 | 2026-03-13 | 269d | iFood | [WhatsApp](https://wa.me/5582982987072) |
| 10 | kelvin B | `(82) 98713-8143` | 14 | R$ 798,30 | 2026-12-06 | 1d | 99Food | [WhatsApp](https://wa.me/5582987138143) |
| 11 | edlly Bianca | `(82) 99669-6259` | 13 | R$ 780,54 | 2026-07-30 | 130d | 99Food | [WhatsApp](https://wa.me/5582996696259) |
| 12 | Lidiane Pereira De Macêdo | `(82) 99330-0931` | 13 | R$ 675,27 | 2026-09-01 | 97d | iFood | [WhatsApp](https://wa.me/5582993300931) |
| 13 | ANISSON Willagran Silva De Carvalho | `(82) 99383-1515` | 12 | R$ 709,79 | 2026-09-26 | 72d | 99Food | [WhatsApp](https://wa.me/5582993831515) |
| 14 | Erica Santos | `(82) 98233-1164` | 12 | R$ 654,00 | 2026-11-21 | 16d | 99Food | [WhatsApp](https://wa.me/5582982331164) |
| 15 | Vitória santos | `(82) 98729-1423` | 11 | R$ 831,96 | 2026-12-02 | 5d | 99Food | [WhatsApp](https://wa.me/5582987291423) |
| 16 | Jackson Tonny | `(82) 98891-3835` | 11 | R$ 757,64 | 2026-12-04 | 3d | 99Food | [WhatsApp](https://wa.me/5582988913835) |
| 17 | Matheus Rodrigues | `(82) 98890-0172` | 11 | R$ 749,00 | 2026-11-10 | 27d | 99Food | [WhatsApp](https://wa.me/5582988900172) |
| 18 | Emanuel Silva | `(82) 98714-0785` | 11 | R$ 641,78 | 2026-07-19 | 141d | 99Food | [WhatsApp](https://wa.me/5582987140785) |
| 19 | jullya santos | `(11) 95394-5219` | 11 | R$ 622,94 | 2026-12-03 | 4d | 99Food | [WhatsApp](https://wa.me/5511953945219) |
| 20 | Mariana Cristina | `(82) 99994-6199` | 11 | R$ 595,65 | 2026-11-28 | 9d | 99Food | [WhatsApp](https://wa.me/5582999946199) |
| 21 | Dayse Anne Matias | `(82) 98822-6777` | 11 | R$ 586,09 | 2026-05-30 | 191d | 99Food | [WhatsApp](https://wa.me/5582988226777) |
| 22 | Yan Matheus C. Ramos | `(82) 98736-0405` | 11 | R$ 497,97 | 2026-10-30 | 38d | 99Food | [WhatsApp](https://wa.me/5582987360405) |
| 23 | Dáphyne Ferreira | `(82) 99666-9347` | 10 | R$ 1.261,07 | 2026-11-13 | 24d | 99Food | [WhatsApp](https://wa.me/5582996669347) |
| 24 | Aisha | `(82) 99914-1396` | 10 | R$ 682,96 | 2026-09-25 | 73d | 99Food | [WhatsApp](https://wa.me/5582999141396) |
| 25 | Carlos Fernando | `(82) 99101-0748` | 10 | R$ 679,21 | 2026-11-26 | 11d | 99Food | [WhatsApp](https://wa.me/5582991010748) |

### Textos prontos para envio manual (copiar e revisar no WhatsApp)

1. **Ana Sophia** (`(82) 99907-4434`):
   > Oi Ana, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 44 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
2. **Débora Mayara da Silva Farias** (`(82) 99429-3913`):
   > Oi Débora, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 29 vezes com a gente pelo 99Food + iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
3. **Nicolas Leao** (`(82) 99694-0771`):
   > Oi Nicolas, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 20 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
4. **Lucas Lima** (`(82) 98178-2240`):
   > Oi Lucas, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 18 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
5. **Luiz Henrique** (`(82) 99184-7601`):
   > Oi Luiz, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
6. **Ezequias Lemos Valentim** (`(82) 99129-4554`):
   > Oi Ezequias, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
7. **Jonas Lopes** (`(35) 99737-1597`):
   > Oi Jonas, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 15 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
8. **Anderson Vinicius** (`(82) 99430-7863`):
   > Oi Anderson, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 14 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
9. **MARIA LAURA** (`(82) 98298-7072`):
   > Oi Maria, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 14 vezes com a gente pelo iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
10. **kelvin B** (`(82) 98713-8143`):
   > Oi Kelvin, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 14 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
11. **edlly Bianca** (`(82) 99669-6259`):
   > Oi Edlly, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 13 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
12. **Lidiane Pereira De Macêdo** (`(82) 99330-0931`):
   > Oi Lidiane, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 13 vezes com a gente pelo iFood — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
13. **ANISSON Willagran Silva De Carvalho** (`(82) 99383-1515`):
   > Oi Anisson, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 12 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
14. **Erica Santos** (`(82) 98233-1164`):
   > Oi Erica, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 12 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
15. **Vitória santos** (`(82) 98729-1423`):
   > Oi Vitória, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
16. **Jackson Tonny** (`(82) 98891-3835`):
   > Oi Jackson, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
17. **Matheus Rodrigues** (`(82) 98890-0172`):
   > Oi Matheus, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
18. **Emanuel Silva** (`(82) 98714-0785`):
   > Oi Emanuel, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
19. **jullya santos** (`(11) 95394-5219`):
   > Oi Jullya, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
20. **Mariana Cristina** (`(82) 99994-6199`):
   > Oi Mariana, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
21. **Dayse Anne Matias** (`(82) 98822-6777`):
   > Oi Dayse, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
22. **Yan Matheus C. Ramos** (`(82) 98736-0405`):
   > Oi Yan, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 11 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
23. **Dáphyne Ferreira** (`(82) 99666-9347`):
   > Oi Dáphyne, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 10 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
24. **Aisha** (`(82) 99914-1396`):
   > Oi Aisha, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 10 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?
25. **Carlos Fernando** (`(82) 99101-0748`):
   > Oi Carlos, tudo bem? Aqui é da Pizzaria Monavi! Vi aqui que você já pediu 10 vezes com a gente pelo 99Food — muito obrigado pela preferência! Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. Posso te mandar o link?

## Bloco 3 — Pos-venda 1a compra (janela ~7 dias)

> **Regra:** Exatamente 1 pedido no Cardapio Web (`catalog`) realizado entre 5 e 10 dias antes da data de referencia; ordenado por proximidade de 7 dias. | **Exibidos:** `20` de `20` elegiveis.

| # | Cliente | Telefone | Pedidos CW | Valor 1o pedido | Data 1o pedido | Dias sem comprar | Canal | Link conferencia |
|---:|---|---|---:|---:|---|---:|---|---|
| 1 | Allana | `(82) 99620-8288` | 1 | R$ 116,60 | 2026-11-29 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582996208288) |
| 2 | Jayane | `(82) 99606-5400` | 1 | R$ 66,00 | 2026-12-01 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5582996065400) |
| 3 | James denisson | `(82) 98736-9318` | 1 | R$ 57,00 | 2026-12-01 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5582987369318) |
| 4 | Mickaelle Nascimento | `(82) 98874-6043` | 1 | R$ 56,90 | 2026-12-01 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5582988746043) |
| 5 | Alyson | `(82) 99687-5965` | 1 | R$ 54,50 | 2026-11-29 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582996875965) |
| 6 | Leo Jr | `(82) 98227-6761` | 1 | R$ 49,70 | 2026-12-01 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5582982276761) |
| 7 | Lucas Santos | `(82) 98846-6153` | 1 | R$ 47,00 | 2026-11-29 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582988466153) |
| 8 | Yuri cavar | `(82) 98768-7040` | 1 | R$ 47,00 | 2026-11-29 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582987687040) |
| 9 | Mateus comercial | `(82) 98200-2541` | 1 | R$ 46,00 | 2026-11-29 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582982002541) |
| 10 | Gregory | `(87) 98197-0205` | 1 | R$ 45,00 | 2026-12-01 | 6d | Cardapio Web | [WhatsApp](https://wa.me/5587981970205) |
| 11 | Mylena | `(82) 97400-9771` | 1 | R$ 43,00 | 2026-11-29 | 8d | Cardapio Web | [WhatsApp](https://wa.me/5582974009771) |
| 12 | Jean Lucas | `(82) 98868-7475` | 1 | R$ 114,50 | 2026-12-02 | 5d | Cardapio Web | [WhatsApp](https://wa.me/5582988687475) |
| 13 | Wilkson | `(55) 99934-3123` | 1 | R$ 74,00 | 2026-11-28 | 9d | Cardapio Web | [WhatsApp](https://wa.me/5555999343123) |
| 14 | Paulo Henrique | `(82) 99695-7737` | 1 | R$ 45,00 | 2026-12-02 | 5d | Cardapio Web | [WhatsApp](https://wa.me/5582996957737) |
| 15 | Celia Bispo | `(82) 99635-8878` | 1 | R$ 44,00 | 2026-12-02 | 5d | Cardapio Web | [WhatsApp](https://wa.me/5582996358878) |
| 16 | jeovanna | `(82) 99120-1694` | 1 | R$ 42,30 | 2026-12-02 | 5d | Cardapio Web | [WhatsApp](https://wa.me/5582991201694) |
| 17 | Maria Eduarda | `(82) 99830-6991` | 1 | R$ 37,00 | 2026-12-02 | 5d | Cardapio Web | [WhatsApp](https://wa.me/5582998306991) |
| 18 | Robert | `(79) 99998-4679` | 1 | R$ 50,00 | 2026-11-27 | 10d | Cardapio Web | [WhatsApp](https://wa.me/5579999984679) |
| 19 | Eduardo Henrique | `(82) 99963-6781` | 1 | R$ 47,00 | 2026-11-27 | 10d | Cardapio Web | [WhatsApp](https://wa.me/5582999636781) |
| 20 | Gregory | `(35) 99765-5478` | 1 | R$ 45,00 | 2026-11-27 | 10d | Cardapio Web | [WhatsApp](https://wa.me/5535997655478) |

### Textos prontos para envio manual (copiar e revisar no WhatsApp)

1. **Allana** (`(82) 99620-8288`):
   > Oi Allana, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
2. **Jayane** (`(82) 99606-5400`):
   > Oi Jayane, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
3. **James denisson** (`(82) 98736-9318`):
   > Oi James, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
4. **Mickaelle Nascimento** (`(82) 98874-6043`):
   > Oi Mickaelle, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
5. **Alyson** (`(82) 99687-5965`):
   > Oi Alyson, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
6. **Leo Jr** (`(82) 98227-6761`):
   > Oi Leo, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
7. **Lucas Santos** (`(82) 98846-6153`):
   > Oi Lucas, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
8. **Yuri cavar** (`(82) 98768-7040`):
   > Oi Yuri, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
9. **Mateus comercial** (`(82) 98200-2541`):
   > Oi Mateus, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
10. **Gregory** (`(87) 98197-0205`):
   > Oi Gregory, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 6 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
11. **Mylena** (`(82) 97400-9771`):
   > Oi Mylena, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 8 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
12. **Jean Lucas** (`(82) 98868-7475`):
   > Oi Jean, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
13. **Wilkson** (`(55) 99934-3123`):
   > Oi Wilkson, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 9 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
14. **Paulo Henrique** (`(82) 99695-7737`):
   > Oi Paulo, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
15. **Celia Bispo** (`(82) 99635-8878`):
   > Oi Celia, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
16. **jeovanna** (`(82) 99120-1694`):
   > Oi Jeovanna, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
17. **Maria Eduarda** (`(82) 99830-6991`):
   > Oi Maria, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 5 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
18. **Robert** (`(79) 99998-4679`):
   > Oi Robert, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 10 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
19. **Eduardo Henrique** (`(82) 99963-6781`):
   > Oi Eduardo, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 10 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
20. **Gregory** (`(35) 99765-5478`):
   > Oi Gregory, tudo bem? Aqui é da Pizzaria Monavi! Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há 10 dias. Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!
