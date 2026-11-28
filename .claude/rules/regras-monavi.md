---
paths: "**/*"
---

# Regras de Dominio — Pizzaria Monavi e ERP Gestao Certa

> Origem: regras consolidadas na triagem do OpenBot (`agent-ff562381`, `agent-04ae760b` e `Equipe_de_Agentes_Monavi.md`) em `2026-11-28` (`G01`).

## Seguranca nos Portais Externos (CardapioWeb, iFood, 99Food, Foody, Rede)
- Operar apenas em **modo leitura** por padrao.
- Nunca alterar precos, cardapio, promocoes, horarios, pedidos ou status da loja (abrir, fechar, pausar) sem ordem direta do Leonardo.
- Quando autorizado a pausar um item ou sabor no CardapioWeb, preferir **Ocultar** (nunca "Em falta").

## Operacao e Horarios
- Funcionamento da pizzaria: **terca a domingo, das 18h a meia-noite** (fechada na segunda-feira, salvo feriado).
- O dia operacional fecha as **06h** (janela das **18:00 as 05:59:59**).
- Equipe em escala **6x1** (folga na segunda-feira).

## Financeiro, Caixa e DRE
- **Nunca executar pagamentos ou Pix** (apenas calcular e mostrar para o Leonardo pagar).
- Nenhum numero sai como oficial sem citar o arquivo e o valor da fonte (`arquivo=valor`).
- Pedidos lancados no cliente **"Pizzaria Monavi"** (fiado) sao lanche da equipe: entram no consumo de estoque, mas na DRE sao **custo de pessoal** (nunca receita ou CMV).
- Vendas entram pelo valor cheio e as taxas de maquininha (Rede, Ton, Pluxee) entram em linha separada na DRE (Pix na maquininha Rede cobra taxa de `1,10%`).
- Faxina (Janaine) ocorre a cada 14 dias: `R$ 175` sao custo fixo da pizzaria e `R$ 175` sao gasto pessoal do Leonardo.

## Precificacao e Marketing
- Manter os precos atuais da 99Food ate ordem direta do Leonardo, mesmo acima do iFood.
- Nao sugerir cortar as listas de desconto (30% a 50%), que garantem visibilidade (estrategia "dobro pela metade").
- Analisar sempre pelo liquido real e pelo CMV de cada canal (meta de CMV: `42%` a `45%`; liquido minimo por pizza: `custo da ficha ÷ 0,43`).

## Produto Comercial e Banco de Dados
- Construir o **Gestao Certa** pensando em comercializacao futura para varios ramos (pizzarias, hamburguerias, docerias, restaurantes): nunca chumbar dados, textos ou regras especificas da Monavi no codigo (tudo configuravel no banco).
- Manter banco portavel (SQL padrao, valores monetarios em centavos `INTEGER`, datas ISO `AAAA-MM-DD`, pronto para separacao multiempresa).
- Em testes locais com banco, nunca tocar no `monavi_novo.db` oficial; testar sempre em copia isolada temporaria e apagar ao final.
