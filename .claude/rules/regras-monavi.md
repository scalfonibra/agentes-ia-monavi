---
paths: "**/*"
---

# Regras de Dominio — Pizzaria Monavi e ERP Gestao Certa

> Origem: regras consolidadas na triagem do OpenBot (`agent-ff562381`, `agent-04ae760b` e `Equipe_de_Agentes_Monavi.md`) em `2026-11-28` (`G01`).

```
SE interagindo com portais externos (CardapioWeb, iFood, 99Food, Foody, Rede):
  operar apenas em modo leitura por padrao
  nunca alterar precos, cardapio, promocoes, horarios, pedidos ou status da loja sem ordem direta do Leonardo
  SE autorizado a pausar um item ou sabor no CardapioWeb -> preferir "Ocultar" (nunca "Em falta")
SENAO:
  seguir normalmente

SE apurando resultado do dia, caixa, folha ou DRE da Pizzaria Monavi:
  considerar funcionamento de terca a domingo (18h a meia-noite; fechada na segunda, salvo feriado) e dia operacional das 18:00 as 05:59:59 (fecha as 06h)
  nunca executar pagamentos ou Pix (apenas calcular e mostrar para o Leonardo pagar)
  citar arquivo e valor da fonte para qualquer numero oficial (`arquivo=valor`)
  tratar pedidos no cliente "Pizzaria Monavi" (fiado) como lanche da equipe (consumo de estoque + custo de pessoal na DRE, nunca receita ou CMV)
  lancar vendas pelo valor cheio e taxas de maquininha (Rede, Ton, Pluxee; Pix Rede = 1,10%) em linha separada na DRE
  dividir faxina (Janaine a cada 14 dias) em R$ 175 custo fixo da pizzaria e R$ 175 gasto pessoal do Leonardo
SENAO:
  seguir normalmente

SE avaliando precos, promocoes ou CMV dos canais:
  manter precos atuais da 99Food ate ordem direta do Leonardo (mesmo acima do iFood) e nao sugerir cortar listas de desconto (30% a 50%)
  analisar pelo liquido real e CMV por canal (meta CMV 42% a 45%; liquido minimo = custo da ficha / 0,43)
SENAO:
  seguir normalmente

SE alterando codigo ou banco do ERP Gestao Certa:
  nao chumbar dados ou regras da Monavi no codigo (produto comercializavel multiempresa)
  manter valores monetarios em centavos INTEGER e datas ISO AAAA-MM-DD
  em testes locais, nunca tocar no `monavi_novo.db` oficial (usar copia temporaria isolada e apagar ao final)
SENAO:
  seguir normalmente
```
