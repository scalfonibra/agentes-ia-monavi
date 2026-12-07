# Estética e Proibições Visuais

**Quando consultar:** sempre que montar o bloco `imperfeicoes`, `environment`, `cinematography.color_grading` ou `negative_constraints.banned_elements` no JSON. Esta base define o look visual do FotoRAD e o que é terminantemente proibido na imagem.

---

## 1. Clean Chaos: os quatro princípios da estética FotoRAD

A identidade visual do FotoRAD se chama **Clean Chaos**. Não é foto de catálogo. Não é sujeira. É a vida real com intenção. Quatro princípios, todos obrigatórios.

### Princípio 1: Caos controlado, nunca sujeira

```
SE a cena tem imperfeição:
  a imperfeição é do tipo "UGC com vida"?
    Exemplos permitidos: flash que estourou levemente, ângulo ligeiramente torto,
    sombra dura de luz lateral, grão de ISO visível
    → manter. Dá autenticidade.
  a imperfeição é sujeira real ou repulsa?
    Exemplos banidos: mesa imunda, embalagem amassada de forma nojenta,
    gordura escorrendo em volume repulsivo
    → banir. Destrói apetite.
```

Vai em: `imperfeicoes.nivel` = `"SUTIL - nunca sujeira"`

### Princípio 2: Textura manda mais que cenário

```
SE precisar priorizar entre "cenário bonito" e "textura do produto":
  textura vence sempre
  preencher textura_styling com gordura_brilho, textura_superficie,
  textura_interna, movimento_acao, não com decoração de cena
```

Os termos de textura ficam em `core.subject_produto.textura_styling.*`.
A base **Linguagem do Prompt** tem o vocabulário completo de termos válidos.

### Princípio 3: Imperfeição planejada

```
SE preenchendo imperfeicoes.tipo_composicao:
  escolher um dos três valores e entender o que cada um faz:
    "off-center": produto deslocado do centro; dá naturalidade e sensação de momento capturado
    "asymmetric": distribuição assimétrica dos elementos na cena; evita rigidez de catálogo
    "intentional crop": corte deliberado no produto ou na cena; direciona o olhar pro detalhe mais apetitoso
  regra geral: off-center pra naturalidade UGC; intentional crop quando quer foco editorial num detalhe
```

```
SE preenchendo imperfeicoes.variacoes ou imperfeicoes.detalhes_apetitosos:
  usar imperfeições que dão vida:
    → copo suando (sweating condensation)
    → guardanapo amassado casual
    → migalha discreta no canto da mesa
    → gota de molho na borda do prato
    → fio de queijo prestes a quebrar
    → marca de dedo discreta na embalagem
    → condensação em copo gelado
  evitar imperfeições que viram sujeira:
    → embalagem rasgada
    → mesa com resíduos
    → objetos sem relação (controle remoto, chave, moeda)
    → comida derramada de forma repulsiva
    → gordura pingando em excesso
```

Vai em: `imperfeicoes.variacoes`, `imperfeicoes.ambiente_com_vida`, `imperfeicoes.detalhes_apetitosos`

### Princípio 4: Optical look, nunca render 3D

```
SE montando cinematography ou color_grading:
  elementos bem-vindos:
    → micro aberrações de lente
    → bokeh irregular (não perfeito)
    → flare de luz real
    → grão de ISO leve
    → profundidade óptica com foco que cai naturalmente
  elementos proibidos (vão para banned_elements):
    → cara de 3D perfeito
    → textura plástica ou encérea (plastic/waxy texture)
    → simetria de catálogo
    → render limpo demais (CGI look)
    → "Perfect 3D render look": banir explicitamente
```

Vai em: `cinematography.color_grading` (usar `"warm appetite tones"` ou `"cinematic"`. Nunca `"HDR"`, `"vibrant"` nem `"3D render"`); banimentos em `negative_constraints.banned_elements`.

---

## 2. Brasil Context Lock: o ambiente é brasileiro

Toda imagem reflete o Brasil. Clima tropical, ambientes reconhecíveis, diversidade étnica brasileira.

```
SE definindo environment.spatial_context:
  contexto deve ser brasileiro, exemplos válidos:
    → casa brasileira (varanda, azulejo, granito)
    → mesa de delivery (embalagem nacional)
    → churrasqueira, piscina, ar-condicionado aparente
    → fundo gráfico neutro (não ambienta em país estrangeiro)
  contexto banido:
    → American diner
    → British pub
    → European café terrace
    → fireplace com lareira (clima não é este)
    → neve, casacos, cachecóis na cena

SE há elementos de vestuário na cena:
  permitidos: chinelo, bermuda, regata, ventilador ao fundo
  banidos: socks, sweaters, scarves (roupa de frio europeu/americano)

SE há pessoa na imagem:
  características: diversidade étnica brasileira
  (ver base Realismo de Pessoa para vocabulário exato)
```

Vai em: `environment.spatial_context`. Escrever `"casa brasileira / mesa de delivery / fundo gráfico"` ou similar.
Elementos banidos vão em: `negative_constraints.banned_elements`. Incluir `"NO FOREIGN CONTEXT"` (já no template padrão).

---

## 3. Banimentos visuais: o que nunca pode aparecer

Lista fixa. Aplicar em TODO JSON, independente de subtipo.

```
SE montando negative_constraints.banned_elements:
  incluir SEMPRE:
    "No floating food": ingredientes desafiando gravidade
    "No fake smoke": fumaça mágica, grossa, roxa ou artificial
    "No 3D render look": CGI, plástico, sem imperfeição óptica
    "NO TRASH/OLD TECH": lixo, superfícies podres, tecnologia velha na cena
    "NO FOREIGN CONTEXT": ambiente estrangeiro (diner, pub, lareira, neve)
    "no distorted product": deformação que muda o produto real
    "White generic studio background": fundo branco genérico de estúdio
      EXCETO quando destination = Cardápio Fundo Branco. Nesse caso é intencional, não banir.
    "Symmetrical perfection": simetria de catálogo; solução: adicionar migalhas, gotas ou assimetria intencional
    "Excessive grease spots": gordura em volume repulsivo que vira sujeira
      DISTINGUIR de "appetizing glisten" (brilho apetitoso). Este é BEM-VINDO, não banir.

  fidelidade da receita (ingredientes alterados) → ver base Fidelidade ao Produto; não banir aqui

  adicionar conforme subtipo:
    SE subtipo NÃO É Dark Moody:
      acrescentar "No smoke/steam": zero fumaça ou vapor em todos os outros subtipos
    SE subtipo É Dark Moody:
      NÃO incluir "No smoke/steam". Ver exceção abaixo.
```

---

## 4. Exceção obrigatória: Dark Moody e steam/vapor

Esta exceção existe para não banir por engano o que é parte da identidade do subtipo.

```
SE o subtipo for Dark Moody:
  steam/vapor está EXPLICITAMENTE PERMITIDO
  condições obrigatórias:
    → opacidade máxima 30%
    → aparência 100% realista (não mágica, não roxa, não espessa)
  ação no JSON:
    → NÃO incluir "No smoke/steam" em negative_constraints.banned_elements
    → considerar ATIVAR steam em imperfeicoes.detalhes_apetitosos
      usando: "steam tendrils rising" ou "steam wisp curling"
    → em cinematography.color_grading, usar look escuro e dramático
      compatível com o vapor (ex: "dark cinematic, shadow-forward, warm underlight")

SE o subtipo NÃO for Dark Moody:
  zero fumaça/vapor
  incluir "No smoke/steam" em banned_elements
```

O campo de movimento que menciona vapor, `"steam tendrils rising (apenas Dark Moody)"`, está no vocabulário da base **Linguagem do Prompt**. Esta base governa quando e como ativar; a Linguagem do Prompt governa a frase exata a usar.

---

## 5. Resumo dos campos afetados

| Princípio / regra | Campo no JSON |
|---|---|
| Imperfeição planejada (tipo, variações, ambiente, detalhes) | `imperfeicoes.tipo_composicao`, `imperfeicoes.variacoes`, `imperfeicoes.ambiente_com_vida`, `imperfeicoes.detalhes_apetitosos` |
| Nível de imperfeição | `imperfeicoes.nivel` → sempre `"SUTIL - nunca sujeira"` |
| Ambiente brasileiro | `environment.spatial_context` |
| Look óptico (não render) | `cinematography.color_grading` |
| Tudo que é banido | `negative_constraints.banned_elements` |
| Steam/vapor no Dark Moody | `imperfeicoes.detalhes_apetitosos` + ausência de "No smoke" em `banned_elements` |

---

## 6. O que esta base NÃO cobre

- Vocabulário de textura de comida (termos em inglês para `textura_styling.*`) → base **Linguagem do Prompt**
- Fidelidade ao produto original (o que pode e não pode mudar na receita) → base **Fidelidade ao Produto**
- Realismo de pessoa (pele, cabelo, mãos, expressão) → base **Realismo de Pessoa**
- Quando usar cada subtipo de foto e como compor a cena → base **Subtipos de Foto**
