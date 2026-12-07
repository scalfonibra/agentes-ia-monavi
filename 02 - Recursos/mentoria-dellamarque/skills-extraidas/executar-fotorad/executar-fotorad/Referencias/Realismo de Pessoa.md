# Realismo de Pessoa

**Quando consultar:** sempre que `core.subject_pessoa.presente` for `true`. Cobre como preencher os subcampos de `core.subject_pessoa.*` para que a pessoa pareça humana: não plástica, não filtro de beleza, não render 3D.

Não cobre biomecânica de mão segurando/deformando o alimento (grip, deformação, imperfeição contextual). Isso vai em `core.subject_pessoa.interacao_alimento` e está na base **Pessoa + Produto**.

---

## Mapeamento de campos

```
core.subject_pessoa
  .quem              → quem é a pessoa (etnia, idade, traços)
  .vestimenta        → tecido, textura, rugas reais da roupa
  .expressao_gesture → expressão facial, gesto, pose corporal
  .vocabulario_realismo
      .pele          → termos técnicos de pele
      .cabelo        → termos técnicos de cabelo
      .olhos         → termos técnicos de olhos
      .maos          → termos técnicos de mãos
      .roupa         → termos técnicos de tecido
  .anti_gloss        → texto fixo literal (copiar exato)
```

---

## Quem é a pessoa - campo `quem`

```json
"quem": {
  "quantidade": "one person",
  "idade_aproximada": "woman in her early 30s",
  "caracteristicas": "Brazilian mixed heritage, Fitzpatrick III-IV, subtle facial asymmetry, natural imperfections, distinctive features",
  "relacao": "cliente",
  "classe_sucesso": "C+ mainstream"
}
```

```
SE descrevendo etnia/origem:
  usar "Brazilian mixed heritage, Fitzpatrick III-IV"
  adaptar a escala Fitzpatrick conforme a cena (III-IV para pele morena média; V para pele mais escura)
  NUNCA usar "jovem" / "adulto" / "pessoa bonita". Genérico demais.

SE descrevendo idade:
  usar faixa específica: "woman in her early 30s" / "man in his late 20s" / "teenage girl, around 17"
  NUNCA "jovem adulto" ou "adulto"

SE descrevendo traços:
  sempre incluir "subtle facial asymmetry, natural imperfections"
  acrescentar "distinctive features" quando quiser traços marcantes não genéricos
```

---

## Vestimenta - campo `vestimenta`

```
SE preenchendo vestimenta:
  NUNCA escrever "casual" ou "roupa casual" sem detalhar
  SEMPRE especificar: tecido + textura + sinal de vida (rugas, dobras, desgaste leve)
  usar 1 frase curta com 2-3 elementos

Exemplos corretos:
  "worn cotton T-shirt with natural wrinkles, slight color fade at shoulders"
  "denim jacket, visible fabric weave, creased at elbows"
  "linen shirt, natural drape with light folds, lived-in appearance"

Exemplos errados:
  "roupa casual": não descreve nada
  "camiseta azul": sem textura, sem vida
```

---

## Expressão e pose - campo `expressao_gesture`

```json
"expressao_gesture": {
  "expressao_facial": "genuine smile with eye crinkles",
  "gesto_acao": "holding the burger with both hands, mid-bite",
  "pose_corporal": "candid, mid-gesture, weight shifted to one side"
}
```

```
SE descrevendo expressão:
  NUNCA usar: "happy smile" / "beautiful smile" / "expressão feliz"
  USAR: "genuine smile with eye crinkles" (Duchenne smile) / "slight smirk" / "relaxed expression" / "unaware of camera" / "slight head tilt"
  sempre incluir nuance emocional ou assimetria: "micro-expressions", "natural asymmetry in expression"

SE descrevendo pose:
  NUNCA usar: "posed" / "mannequin-like" / "stiff" / "perfect posture"
  USAR: "candid" / "mid-gesture" / "weight shifted to one leg" / "caught mid-action" / "leaning slightly forward" / "body turned slightly" / "relaxed stance"
  a pose deve parecer capturada, não arranjada

SE descrevendo gesto/ação:
  descrever o que a pessoa está fazendo de concreto (segurando, mordendo, mostrando, celebrando)
  biomecânica de grip + deformação do produto → ver base Pessoa + Produto
```

---

## Vocabulário de realismo - campo `vocabulario_realismo`

Este campo entrega os termos técnicos que distinguem uma pessoa real de um render plástico. Escolher termos com intenção, não listar tudo.

### Pele - `vocabulario_realismo.pele`

**Termos disponíveis:**
deep micro-topology, visible pores, stratum corneum texture, natural sebum sheen on T-zone, subsurface scattering, subtle hyperpigmentation, freckles, micro-wrinkles, fine lines, peach fuzz, vellus hair on jawline, natural skin oils, uneven skin tone, moles, slight acne scarring (quando aplicável)

```
SE preenchendo pele:
  escolher 3-5 termos por pessoa
  combinar: textura + brilho + imperfeição (ex: visible pores + natural sebum sheen + micro-wrinkles)
  variar os termos entre fotos diferentes da mesma campanha

  NUNCA usar:
    "realistic skin" / "natural skin" / "detailed skin": genéricos, não ativam nada
    "perfect skin" / "flawless skin" / "porcelain skin" / "smooth skin": pele plástica
    "airbrushed" / "glossy skin" / "beauty filter": filtro de beleza

Exemplo de campo bom:
  "visible pores, natural sebum sheen on T-zone, peach fuzz, slight acne scarring, uneven skin tone"
```

### Cabelo - `vocabulario_realismo.cabelo`

**Termos disponíveis:**
stray hairs, flyaways, natural frizz, slight frizz, windswept, slightly messy, translucent hair strands in backlight, natural hair movement, hair with subtle highlights and uneven shine

```
SE preenchendo cabelo:
  escolher 1-3 termos
  objetivo: cabelo com vida, não cabelo de commercial perfeito
  permitir desordem controlada

Exemplos bons:
  "stray hairs, flyaways catching light, slight natural frizz"
  "translucent hair strands in backlight, slightly messy, natural hair movement"
```

### Olhos - `vocabulario_realismo.olhos`

**Termos disponíveis:**
catchlights, natural eye moisture, tear meniscus, prominent lacrimal caruncle, softly defined limbal ring, faint scleral capillaries, iris fibers, detailed iris, asymmetrical eyelids, eye crinkles, crow's feet

```
SE preenchendo olhos:
  "catchlights" é OBRIGATÓRIO. Presente em todo retrato com pessoa.
  escolher 2-3 termos adicionais

  NUNCA usar: "dead eyes" / "blank stare". Olhos sem vida.

Exemplos bons:
  "catchlights, natural eye moisture, iris fibers, eye crinkles"
  "catchlights, tear meniscus, softly defined limbal ring, asymmetrical eyelids"
```

### Mãos - `vocabulario_realismo.maos`

**Termos disponíveis:**
visible thenar eminence, extensor tendons on back of hand, defined knuckles, deep palmar creases, knuckle skin folding, natural cuticles, distinct distal phalanges, anatomically correct hands

```
SE mãos são visíveis na cena:
  SEMPRE incluir "five fingers clearly visible"
  escolher 2-4 termos anatômicos adicionais

  NUNCA usar: "rubber hands" / "perfect hands". Mãos sem osso.

Exemplos bons:
  "five fingers clearly visible, defined knuckles, deep palmar creases, visible thenar eminence"
  "five fingers clearly visible, extensor tendons on back of hand, knuckle skin folding, natural cuticles"

SE mãos interagem com o alimento (grip, deformação, sauce no dedo):
  isso vai em core.subject_pessoa.interacao_alimento. Ver base Pessoa + Produto.
```

### Roupa (no vocabulario_realismo) - `vocabulario_realismo.roupa`

**Termos disponíveis:**
natural fabric wrinkles, realistic folds, lived-in appearance, fabric weave visible, slight fading, cotton texture, natural drape

```
SE preenchendo roupa no vocabulario_realismo:
  escolher 1-2 termos de textura de tecido
  complementa o campo "vestimenta" (que descreve a peça em si)
  "vocabulario_realismo.roupa" foca em COMO o tecido se comporta (rugas, drape, desgaste)

Exemplo bom:
  "natural fabric wrinkles, fabric weave visible"
```

---

## Anti-gloss - campo `anti_gloss`

Este texto é FIXO. Copiar literalmente, sem alterar uma palavra.

```json
"anti_gloss": "Organic skin texture. Reject beauty filter weights. Prioritize biological entropy over symmetry correction. No airbrushing. Skin is absorptive organic material, not reflective polymer."
```

```
SE há pessoa na cena:
  este campo é OBRIGATÓRIO
  copiar o texto exato acima. Não resumir, não reformular, não traduzir.
  ele neutraliza os pesos de beauty filter que os geradores aplicam por padrão
```

---

## Palavras proibidas para pessoa + substituições

Não use forma negativa no prompt: descreva o que quer. Forma negativa é descartada pelo gerador; forma positiva fica.

| Proibido | Usar em vez |
|---|---|
| `no plastic skin` | `organic skin texture with deep micro-topology, visible pores, natural sebum sheen` |
| `no dead eyes` | `catchlights in eyes, natural eye moisture, faint scleral capillaries, detailed iris fibers` |
| `no mannequin pose` | `candid pose, weight shifted to one leg, mid-gesture, unposed, authentic moment` |
| `no fake smile` | `genuine smile with eye crinkles (Duchenne smile), micro-expressions, natural asymmetry` |
| `no perfect symmetry` | `subtle facial asymmetry, natural imperfections, organic variation in features` |
| `no rubber hands` | `visible thenar eminence, extensor tendons on back of hand, defined knuckles, deep palmar creases` |
| `no helmet hair` | `stray hairs, flyaways catching light, natural frizz, windswept, slightly messy` |
| `no airbrushed skin` | `visible skin texture, fine lines, micro-wrinkles, subtle imperfections, peach fuzz` |

```
SE escrevendo qualquer valor dentro de core.subject_pessoa.*:
  encontrou forma negativa ("no X", "sem X", "não X")?
    substituir pela forma positiva da tabela acima
    SE não há substituto na tabela → descrever o que se quer, nunca o que se evita
```

```
SE encontrar qualquer um destes termos em um campo de pessoa:
  remover ou substituir pela versão positiva (ver tabela acima)
```

Palavras banidas de qualquer campo de pessoa:
`perfect skin`, `flawless skin`, `porcelain skin`, `smooth skin`, `airbrushed`, `glossy skin`, `beauty filter`, `beautiful person`, `model-like`, `attractive`, `photorealistic` (use "photograph" ou "candid photo"), `posed`, `mannequin-like`, `stiff`, `perfect posture`, `happy smile`, `beautiful smile`, `realistic skin`, `natural skin`, `detailed skin`

---

## Exemplo completo de bloco `subject_pessoa`

```json
"subject_pessoa": {
  "presente": true,
  "quem": {
    "quantidade": "one person",
    "idade_aproximada": "woman in her early 30s",
    "caracteristicas": "Brazilian mixed heritage, Fitzpatrick III-IV, subtle facial asymmetry, natural imperfections, distinctive features",
    "relacao": "cliente",
    "classe_sucesso": "C+ mainstream"
  },
  "vestimenta": "worn cotton T-shirt with natural wrinkles, slight color fade at shoulders",
  "expressao_gesture": {
    "expressao_facial": "genuine smile with eye crinkles",
    "gesto_acao": "holding the burger with both hands",
    "pose_corporal": "candid, mid-gesture, weight shifted to one side"
  },
  "vocabulario_realismo": {
    "pele": "visible pores, natural sebum sheen on T-zone, peach fuzz, micro-wrinkles",
    "cabelo": "stray hairs, flyaways catching light, slight natural frizz",
    "olhos": "catchlights, natural eye moisture, iris fibers, eye crinkles",
    "maos": "five fingers clearly visible, defined knuckles, deep palmar creases",
    "roupa": "natural fabric wrinkles, fabric weave visible"
  },
  "anti_gloss": "Organic skin texture. Reject beauty filter weights. Prioritize biological entropy over symmetry correction. No airbrushing. Skin is absorptive organic material, not reflective polymer."
}
```
