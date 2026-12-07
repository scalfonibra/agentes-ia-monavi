# Linguagem do Prompt

**Quando consultar:** sempre que for preencher qualquer subcampo de `core.subject_produto.textura_styling` ou o campo `imperfeicoes.detalhes_apetitosos`. Esta base é o vocabulário que dá "água na boca": os termos que fazem o gerador produzir textura real em vez de imagem de catálogo plástico.

---

## O objetivo: injeção de saliva

Uma foto de comida funciona quando o espectador sente o produto: sente o calor, a gordura, a crocância, o molho prestes a escorrer. Isso se chama injeção de saliva. Não é resultado de cenário bonito nem de estúdio limpo. É resultado de vocabulário de textura preciso nos campos certos do JSON.

```
SE o produto na imagem parece apetitoso mas "montado" (limpo demais, controlado, brilho uniforme):
  os campos textura_styling estão preenchidos com vocabulário genérico ou vazio
  → rever cada subcampo usando o vocabulário desta base
SENAO (o produto parece real, denso, com textura viva):
  o vocabulário está funcionando. Manter.
```

---

## Vocabulário positivo por subcampo

Os 6 subcampos de `core.subject_produto.textura_styling` têm vocabulários específicos. Cada um descreve um ângulo diferente da textura do produto.

### `gordura_brilho`

O brilho que indica que o produto é real, gorduroso, saboroso. Não é reflexo de plástico: é gordura de proteína, molho cascateando, vapor condensado.

Termos que funcionam:
- greasy sheen
- oily glaze
- glistening surface
- rendered fat dripping
- condensation droplets
- sweaty cold glass
- sauce cascade
- mayo drip
- melting butter pool
- golden grease shine
- glossy lacquer finish
- beaded oil

### `textura_superficie`

A casca, a crosta, a superfície que o olho toca antes da boca. Imperfeição e irregularidade são sinal de que é real.

Termos que funcionam:
- charred edges
- blistered crust
- micro-cracked bread surface
- golden caramelization
- crisped corners
- blackened spots
- flaky layered crust
- rough hand-formed surface
- slight burn marks
- irregular crumb
- sesame-studded top

### `textura_interna`

O corte, a camada interna, o que aparece quando o produto está aberto ou partido. É onde o molho, o queijo e a proteína se revelam.

Termos que funcionam:
- melted layers
- juicy fibers
- melting frosting sliding
- foam settling on liquid
- fluffy interior visible

> Nota: este subcampo só tem impacto real quando a composição mostra cross-section ou o produto foi cortado. Se o ângulo é fechado na superfície, priorize `textura_superficie` e `gordura_brilho`.

### `movimento_acao`

O instante congelado que o olho não para de ver: o fio de queijo, a gota de molho antes de cair, o vapor subindo. Dá a sensação de que a foto foi tirada no segundo certo.

Termos que funcionam:
- cheese pull mid-snap
- sauce drip about to fall
- juice oozing from cut
- dripping syrup pooling
- fat rendering in heat
- batter cascading
- foam settling on liquid
- melting frosting sliding

```
SE o subtipo da foto é Dark Moody:
  adicionar também: steam tendrils rising, smoke wisp curling
SENAO:
  não usar steam nem smoke: banidos nos outros subtipos
```

### `marca_coccao`

As marcas que o calor deixa. Provam que o produto foi feito de verdade: não montado, não digital.

```
SE o foco é a PROVA do preparo (a história de que entrou no forno, na grelha, na frigideira):
  usar `marca_coccao`: char marks, golden caramelization, slight burn marks
SE o foco é o DETALHE VISUAL da casca ou superfície em si (textura que o olho toca):
  usar `textura_superficie`: micro-cracked bread surface, flaky layered crust, rough hand-formed surface
SE os dois coexistem na imagem:
  preencher os dois subcampos, cada um com ênfase própria
```

> Termos como `blistered crust`, `blackened spots` e `crisped corners` aparecem nos dois campos porque carregam os dois significados. Quando usar: `marca_coccao` se a intenção é "isso saiu do fogo"; `textura_superficie` se a intenção é "isso tem essa casca".

Termos que funcionam:
- char marks
- golden caramelization
- slight burn marks
- blackened spots
- crisped corners
- blistered crust

### `detalhe_ingrediente`

Os detalhes pequenos que enriquecem a imagem sem competir com o produto. Gergelim caído, folha de erva, cristal de sal. São os detalhes que os olhos encontram depois.

Termos que funcionam:
- sesame seed
- herb leaf
- salt crystal
- charred sugar speck

---

## Vocabulário do campo `imperfeicoes.detalhes_apetitosos`

Este campo recebe os detalhes de cena que ficam fora do produto mas reforçam que a cena é real. Use os mesmos termos de textura, agora aplicados ao entorno imediato:

Termos que funcionam:
- crumbs scattered nearby
- single drop of grease
- errant herb leaf on plate
- melted cheese pool spreading
- sauce splash on rim
- sesame seed fallen
- charred sugar speck
- salt crystal cluster
- drop of condensation about to fall
- fingerprint smudge on glass

> O campo tem uma instrução fixa no esquema: `"nivel": "SUTIL - nunca sujeira"`. Os termos acima respeitam esse limite: são detalhes apetitosos, não descuido. Ver o que é sujeira banida na base Estética e Proibições.

---

## Como encadear os termos

Cada subcampo recebe uma frase de 3 a 5 termos encadeados. Não uma lista solta. O encadeamento cria uma instrução coesa para o gerador.

```
SE for preencher um subcampo de textura_styling:
  montar frase com 3-5 termos do vocabulário desta base
  conectar com vírgula ou "with" em inglês
  descrever o produto específico, não o genérico
SENAO (subcampo não se aplica ao produto):
  deixar com descrição mínima ou omitir se o campo for realmente irrelevante
```

Exemplo de `gordura_brilho` BOM:
`"greasy sheen on bacon strips, glistening melted cheese cascading down the patty, beaded condensation on cold glass, golden grease shine on toasted bun"`

Exemplo RUIM:
`"controlled oil sheen, soft reflexos, subtle cream finish"`

---

## Termos proibidos como descritores primários de textura

Estas palavras descrevem a ausência de textura: o oposto do que queremos. Quando aparecem como adjetivo principal num campo de aparência do produto, matam a sensação.

Proibidos como primários:
- controlled / controlado
- gentle
- soft / suave
- subtle / sutil
- refined
- even / uniforme
- smooth
- uniform
- satin-like / acetinado
- polido
- delicado

```
SE algum desses termos aparecer como descritor principal em textura_styling ou detalhes_apetitosos:
  substituir por termo do vocabulário positivo desta base
SENAO (o termo aparece como qualificador secundário em frase com vocabulário positivo dominante):
  avaliar se prejudica. Geralmente sim, preferir reescrever.
```

> Atenção: esses termos são permitidos em outros contextos (ex: `atmosphere_mood`, `cinematography`, `composition_rules`). O banimento é específico para campos de aparência e textura do produto.

---

## Técnica de substituição positiva

O gerador descarta negações no início do prompt. A forma correta é descrever o que SE QUER, não o que não quer.

Aplicações diretas para textura de comida:

| Em vez de... | Escrever... |
|---|---|
| no blur | tack-sharp focus, crisp details |
| no plastic | realistic matte textures, natural surface detail |
| not artificial | genuine, authentic, candid |
| no perfect | subtle imperfections, organic asymmetry |
| not too greasy | appetizing glisten, controlled sauce drip |

```
SE quiser proibir algo na textura do produto:
  NÃO usar "no X" no campo de textura_styling
  usar "X" positivo que descreve o que o gerador deve produzir
  reservar negações para negative_constraints.banned_elements, que é o lugar certo
SENAO (negação é de elemento banido estrutural):
  ir para negative_constraints
```

---

## Palavras proibidas de estilo e genéricos vagos

Além dos termos que matam textura acima, há duas listas adicionais que se aplicam ao JSON inteiro.

**Estilo (removem realismo):**
- Perfect / Flawless
- HDR
- Vibrant colors / Vivid
- 3D render / Octane / Cinema 4D
- Clean sem contexto
- Artstation / Concept art

**Genéricos vagos (sem instrução real para o gerador):**
- artístico / vibrante / suntuoso / majestoso / requintado / exuberante / esplêndido / magnífico / deslumbrante / radiante / resplandecente / espetacular / sublime

```
SE um desses termos aparecer em qualquer campo do JSON:
  remover ou substituir por descrição concreta e visual
SENAO:
  seguir
```

---

## O que esta base NÃO cobre

- **Palavras proibidas para descrever pessoa** e técnica de substituição de pele, cabelo, olhos, mãos → base Realismo de Pessoa.
- **Identidade do produto** (o que não pode mudar na receita) → base Fidelidade ao Produto.
- **Estética geral** (imperfeições de cena, ambiente, banimentos visuais estruturais) → base Estética e Proibições.
- **Estrutura completa do JSON e onde cada bloco vai** → Esquema do Prompt.
