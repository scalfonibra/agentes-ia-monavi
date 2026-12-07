# Fidelidade ao Produto

**Quando consultar:** sempre que houver foto de referência do cliente: antes de preencher `core.subject_produto.identity` e antes de montar `negative_constraints.banned_elements`.

---

## A regra central

Quando há foto de referência (`reference_handling.use_reference_image: true`), o produto gerado é o **mesmo produto da foto**: só melhor fotografado. Não é inspiração. Não é "estilo similar". É o mesmo item.

O que muda: luz, ângulo, enquadramento, fundo, composição.

O que não muda: receita, ingredientes, montagem.

---

## Snapshot mental: faça antes de preencher o JSON

```
SE há foto de referência:
  antes de escrever qualquer campo, fazer o snapshot mental dos 6 campos abaixo
  anotar mentalmente cada um. Eles vão EXPLICITAMENTE no identity.

  1. tipo_base      → pizza, hambúrguer, hot dog, açaí, tapioca, sushi, etc.
  2. carbo_base     → tipo de pão (brioche, australiano, ciabatta), massa (fina, grossa, recheada), arroz, etc.
  3. proteína       → carne bovina, frango, peixe, vegano, etc.
  4. cobertura      → molho, queijo derretido, creme, sauce específico
  5. topping        → bacon em tiras, ovo, chips, crosta, gergelim, etc.
  6. formato geral  → disco, torre, comprido, bowl, fatia, redondo baixo, etc.

SENAO (sem foto de referência):
  descrever o produto como o cliente informou, seguindo os mesmos 6 campos como guia de completude
```

---

## Onde entra no JSON: `core.subject_produto.identity`

O campo `identity` recebe uma frase que:

- Declara que é o **mesmo produto** da foto de referência
- Lista os 6 campos do snapshot de forma explícita
- **Não descreve produto genérico**

Exemplo de `identity` correto para um hambúrguer com bacon:

```
"identity": "Same burger as reference photo: brioche bun, beef patty, melted yellow cheese cascading over edges, crispy bacon strips on top, sesame seeds on bun, tower format."
```

Exemplo incorreto (genérico, proibido):

```
"identity": "delicious burger with cheese and toppings"
```

---

## O que é permitido melhorar

```
SE está na foto e pode melhorar:
  ângulo → mais alto, mais baixo, macro, 45°
  enquadramento → crop diferente, mais próximo, afastar
  fundo → trocar por outro ambiente ou fundo gráfico
  iluminação → contraste, saturação, temperatura de cor, nitidez
  composição → regra dos terços, centralizado, flatlay, sem deformar o produto
```

---

## O que é proibido

```
SE qualquer um dos itens abaixo estiver no prompt:
  PARAR. É outro produto, não melhoria.

  - trocar tipo de pão / massa / base
  - trocar a proteína principal
  - trocar a cobertura principal (ex: molho amarelo virar vermelho)
  - remover ou substituir o topping dominante
  - alterar radicalmente a proporção dos elementos
  - reorganizar a montagem (mesmos ingredientes em disposição ou apresentação diferente)
  - transformar em outra categoria (hot dog virar hambúrguer, pizza virar sanduíche)
```

---

## `negative_constraints.banned_elements`: adaptar ao produto real

O campo já tem uma lista base no Esquema. Para fidelidade ao produto, **adicionar proibições específicas do item da foto**.

```
SE o produto tem ingrediente identificado no snapshot:
  adicionar no banned_elements a proibição explícita de trocar esse ingrediente

  Exemplos de adições ao campo:
  "no bread swap, no sauce color change, no bacon removal"
  "no crust type change, no topping substitution, no format change"
  "no rice swap, no protein change, no sauce removal"
```

O campo final fica assim (base + específico do produto):

```json
"negative_constraints": {
  "banned_elements": "No floating food, No fake smoke, No 3D render look, NO TRASH/OLD TECH, NO FOREIGN CONTEXT, no distorted product, no recipe change, [adicionar: proibição específica do produto da foto]"
}
```

---

## `reference_handling`: como preencher

```json
"reference_handling": {
  "use_reference_image": true,
  "preservation_focus": "[Ingredients / Shape]"
}
```

```
SE o produto tem formato característico (torre de hambúrguer, pizza redonda, bowl):
  "preservation_focus": "Shape"
SE o produto tem ingrediente que domina visualmente (cobertura específica, topping incomum):
  "preservation_focus": "Ingredients"
SE os dois importam igualmente:
  "preservation_focus": "Ingredients" (ingrediente tem prioridade sobre formato quando há dúvida)
```

---

## Se o cliente pedir troca de receita

```
SE o cliente pedir trocar ingrediente ou mudar a montagem do produto:
  NÃO gerar o prompt alterado silenciosamente
  explicar: "Trocar [ingrediente] criaria outro produto, não a versão melhorada desse.
             Posso gerar o prompt do produto original em qualidade profissional,
             ou gerar um prompt separado para a nova receita. Qual prefere?"
  aguardar confirmação antes de gerar
```

---

## O que esta base NÃO cobre

- Vocabulário de textura (greasy sheen, charred edges, cheese pull) → base **Linguagem do Prompt**
- Estética geral, imperfeições, filosofia Clean Chaos → base **Estética e Proibições**
- Como preencher os outros campos do JSON → **Esquema do Prompt**
