# Pessoa + Produto

**Quando consultar:** somente quando `core.subject_pessoa.presente = true` E `meta.tipo = "Integração"` - foto onde pessoa e produto aparecem juntos e há contato físico entre os dois. Para realismo de pele, olhos, mãos paradas e cabelo, ver base Realismo de Pessoa. Não está aqui.

---

## Pré-requisito antes de abrir esta base

```
SE meta.tipo NÃO for "Integração" OU core.subject_pessoa.presente NÃO for true:
  não preencher interacao_alimento. Campo fica vazio.
  não inventar grip ou deformação em fotos estáticas
SENAO (tipo = Integração E pessoa presente = true):
  ler esta base e preencher core.subject_pessoa.interacao_alimento.*
  preencher também expressao_gesture.gesto_acao com a ação correspondente
```

---

## Grip - campo `interacao_alimento.tipo_grip`

Grip é como os dedos se posicionam no alimento. O valor descreve o posicionamento físico real. Não é um rótulo genérico como "holding". Escolher o grip pelo alimento E pelo nível de produção.

```
SE production_level = "UGC":
  preferir grip natural, casual, levemente imperfeito, como a pessoa realmente comeria
  evitar poses organizadas demais (parece PRO, quebra o UGC)
  adaptar o valor da tabela abaixo: dedos menos precisos, pegada casual, posição ligeiramente assimétrica

SE production_level = "PRO":
  grip pode ser mais intencional e fotogénico, mas sem virar pose artificial
  adaptar o valor da tabela abaixo: grip mais limpo e controlado, dedos com posicionamento intencionado
```

| Alimento | Valor para `tipo_grip` |
|---|---|
| Hambúrguer | `palmar grip bilateral, thumbs opposing, fingers wrap around burger, burger slightly compressed where fingers press` |
| Pizza | `pinch grip with thumb and index finger, other fingers relaxed, pizza slice tip drooping under weight of toppings` |
| Sanduíche | `wrap grip, fingertips visible on edges, slight pressure marks on bread` |
| Taco | `cupped hand grip, thumb and fingers forming bowl shape, preventing filling from spilling` |
| Bebida (copo) | `hook grip for cold drinks, fingertips on rim, condensation on glass where fingers touch` |
| Bebida (lata) | `cylindrical grip, thumb on top edge, fingers wrapped around can` |

```
SE o alimento não está na tabela:
  descrever o posicionamento físico real dos dedos, como a pessoa seguraria de verdade
  incluir quantos dedos envolvem o alimento e onde exercem pressão
  não usar "holding" ou "grabbing" sem detalhe de postura
```

---

## Mordida - campo `expressao_gesture.gesto_acao`

Mordida é uma ação, não expressão facial. Vai em `gesto_acao`, não em `expressao_facial`.

```
SE a cena envolve mordida:
  preencher gesto_acao com a física da mordida:
    "mouth open 30-45 degrees, lower jaw advances slightly toward food, lips mold to shape of [produto], food deforms under bite pressure"
  preencher interacao_alimento.deformacao_produto com o que acontece no produto (ver seção abaixo)
  preencher expressao_facial separado em core.subject_pessoa.expressao_gesture.expressao_facial
    o estado dos olhos durante a mordida vai aqui, não em gesto_acao
    exemplo: "eyes semiclosed, focused on food during bite action"

SE a cena é foto pré-mordida (produto próximo da boca, não tocando):
  gesto_acao descreve a intenção: "bringing [produto] toward mouth, anticipatory expression"
  não inventar contato que não existe na referência
```

---

## Deformação do produto - campo `interacao_alimento.deformacao_produto`

O alimento se deforma quando há contato humano. Isso é o que separa foto real de render 3D. Sempre incluir quando há grip ou mordida.

| Alimento | Valor para `deformacao_produto` |
|---|---|
| Hambúrguer | `burger compresses vertically where gripped, ingredients slide slightly, sauce oozes from edges` |
| Hambúrguer (mordida) | `burger compressed where bitten, bread indents, sauce escaping sides` |
| Pizza | `slice tip droops under gravity, cheese stretches when pulled, toppings shift under gravity` |
| Sanduíche | `bread compresses where held, filling peeks out from sides, mayo or sauce visible at edges` |
| Taco | `shell cracks slightly at grip point, filling bulges, small pieces fall` |

```
SE production_level = "UGC":
  deformação pode ser mais acentuada, caos apetitoso é naturalista
  cheese pull expressivo, molho escorrendo mais, pão mais amassado

SE production_level = "PRO":
  deformação existe mas é mais controlada, fotogénica, não descuidada
  priorizar o movimento que cria tensão visual sem virar bagunça
```

---

## Imperfeição contextual - campo `interacao_alimento.imperfeicao_contextual`

Escolher 1-2 imperfeições por cena. Mais que isso vira excesso. Menos que isso vira render.

```
SE a cena é UGC:
  escolher imperfeição mais visível e casual
  molho no dedo ou migalha no lábio são os mais eficazes

SE a cena é PRO:
  escolher imperfeição mais sutil: gota de condensação, grease sheen nos dedos
  evitar mancha grande de molho em foto editorial
```

Valores válidos para `imperfeicao_contextual`:

- `slight sauce on fingertip`: molho no ponta do dedo (universal, funciona em qualquer nível)
- `small sauce smudge on corner of mouth`: rastro de molho no canto da boca (UGC, naturalista)
- `crumb on lower lip`: migalha no lábio inferior (UGC, pós-mordida)
- `grease sheen on fingers`: brilho de gordura nos dedos (hambúrguer, asa de frango)
- `condensation droplets on hand from cold drink`: gotículas de condensação na mão (bebida gelada)
- `napkin crumpled in other hand`: guardanapo amassado na outra mão (qualquer alimento)
- `small piece of food on plate edge`: pedaço pequeno caído na borda do prato (fundo da cena)

**Regra dura:** imperfeição é apetitosa: molho, migalha, brilho de gordura, condensação. Nunca sujeira, nunca detritos, nunca nojo.

```
SE ficou na dúvida se a imperfeição é apetitosa ou nojenta:
  perguntar: "isso aumenta vontade de comer ou diminui?"
  SE diminui → trocar por outra da lista acima
  SE aumenta → incluir
```

---

## Como montar os três campos juntos

Exemplo completo para hambúrguer UGC com mordida:

```json
"interacao_alimento": {
  "tipo_grip": "palmar grip bilateral, thumbs opposing, fingers wrap around burger, burger slightly compressed where fingers press",
  "deformacao_produto": "burger compressed where bitten, bread indents, sauce escaping sides",
  "imperfeicao_contextual": "slight sauce on fingertip, crumb on lower lip"
},
"expressao_gesture": {
  "gesto_acao": "mouth open 30-45 degrees, lower jaw advances slightly toward burger, lips mold to shape of bun, food deforms under bite pressure",
  "expressao_facial": "eyes semiclosed, focused on food during bite action",
  "pose_corporal": "candid, mid-gesture, unposed"
}
```

```
SE os três campos estão preenchidos e a cena tem mordida:
  verificar se gesto_acao em expressao_gesture está alinhado com deformacao_produto
  exemplo: se deformacao diz "burger compressed where bitten", gesto_acao deve descrever a mordida, não "holding"
  inconsistência aqui confunde o gerador
```

---

## O que não entra aqui

- Realismo de pele, poros, cabelo, olhos, textura de mão parada → base **Realismo de Pessoa**
- Aparência e textura do produto em si → base **Linguagem do Prompt** (`subject_produto.textura_styling`)
- Quando não há pessoa na cena → esta base não se aplica; `interacao_alimento` fica vazio
