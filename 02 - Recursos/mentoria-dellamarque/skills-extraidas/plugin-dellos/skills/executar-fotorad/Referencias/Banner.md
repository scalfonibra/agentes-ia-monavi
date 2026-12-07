# Banner

**Quando consultar:** SE o cliente quer transformar a foto de um produto em arte de oferta, com nome do produto, preço, CTA e logo visíveis na imagem. SE o pedido tem qualquer um desses elementos: banner, arte promocional, post com preço, criativo de tráfego, anúncio, poster, stories promocional, card de oferta.

SE a foto não vai ter texto, preço ou logo: não usar esta base. Usar só o Bloco BASE do esquema.

---

## O que este documento faz

Ensina a preencher a camada `ad_design_layer` do esquema. Essa camada é opcional: existe só quando `banner_overlay.enabled: true`. O Bloco BASE (foto do produto) continua obrigatório e separado.

A foto já existe. O trabalho aqui é transformar essa foto numa peça de oferta visual. Não é pensar a estratégia da oferta: é fazer a arte.

```
SE é foto comum (feed, cardápio sem preço):
  manter "banner_overlay.enabled": false
  não incluir ad_design_layer
  parar aqui

SE é banner / oferta com preço:
  ligar "banner_overlay.enabled": true, preencher product_name e price_to no Bloco BASE
  preencher ad_design_layer conforme esta base
  seguir
```

---

## Cor e tipografia: sempre da marca do cliente

Cor e fonte VARIAM de conta pra conta. Nunca fixe paleta nem fonte específica.

```
SE for preencher color_system ou typography_system:
  perguntar ao cliente (ou extrair do material que ele enviou):
    - cor principal da marca
    - cor de contraste / destaque
    - cor que usa no preço normalmente
    - referência de fonte que ele gosta (ou mostrar exemplos dos arquétipos)
  preencher os campos #HEX com as cores reais da marca
  citar fonte como referência de estilo ("Anton style"), nunca como arquivo obrigatório

SENAO (cliente não tem identidade de cor definida):
  usar a ENERGIA de cor do arquétipo como ponto de partida:
    - Promo Fast Food Agressivo → cores quentes saturadas (vermelho, laranja, amarelo)
    - Poster Editorial de Autoridade → contraste extremo (escuro + dourado ou branco puro)
    - Banner Promocional Limpo → paleta neutra + um acento da marca
    - Premium Minimal → tons sóbrios, baixa saturação, textura sobre cor
    - UGC Sticker / Stories → cores primárias vivas com fundo claro ou foto
  documentar a escolha como sugestão, sempre ajustável à marca real do cliente
```

As fontes e paletas nos arquétipos abaixo são referência de estilo e exemplo. Nunca regra fixa.

---

## Passo 1: Escolher o arquétipo

O arquétipo orienta `layout_system`, `typography_system`, `graphic_system` e `style_reference` ao mesmo tempo. Escolha um antes de preencher qualquer outro campo.

```
SE produto popular (hambúrguer, pizza, frango, combo, "2 por"):
  → arquétipo 1: Promo Fast Food Agressivo

SE pessoa é protagonista (criador, chef, campanha com frase forte):
  → arquétipo 2: Poster Editorial de Autoridade

SE a leitura precisa ser rápida e limpa (cardápio, produto único, delivery organizado):
  → arquétipo 3: Banner Promocional Limpo

SE produto é caro ou artesanal (confeitaria, sushi, café, gourmet):
  → arquétipo 4: Premium Minimal

SE é stories ou prova social (público jovem, "pedi e chegou", tom espontâneo):
  → arquétipo 5: UGC Sticker / Stories
```

### Composição por dominância: guia de decisão para `layout_system`

Dentro de qualquer arquétipo, o `layout_system` organiza as zonas segundo o que domina a peça. Decida a dominância antes de preencher as zonas.

```
SE a oferta é o gancho (preço, combo, "2 por"):
  → Preço Dominante
  layout_system:
    hierarquia_visual: "1 preço, 2 produto, 3 CTA, 4 logo"
    zona_preco: "centro dominante"
    zona_produto: "metade inferior"
    focus_point: "preço primeiro, produto segundo"

SE textura e desejo visual vendem mais que o preço:
  → Produto Dominante
  layout_system:
    hierarquia_visual: "1 produto, 2 textura, 3 preço, 4 CTA"
    zona_produto: "centro ocupando 60% do canvas"
    focus_point: "textura do produto"

SE criador, autoridade ou emoção é o gancho principal:
  → Pessoa Dominante
  layout_system:
    hierarquia_visual: "1 rosto/pessoa, 2 headline, 3 CTA, 4 produto"
    zona_pessoa: "recorte dominante"
    focus_point: "expressão humana"

SE a peça precisa parecer campanha (não panfleto):
  → Poster Editorial
  layout_system:
    hierarquia_visual: "1 pessoa/produto, 2 headline gigante, 3 grafismos, 4 CTA"
    regra_sobreposicao: "headline pode ficar atrás do recorte, mas continua legível"
  graphic_system:
    background_style: "paper texture with layered graphic shapes"
    depth_effects: "cutout stroke, contact shadow, layered typography"
```

---

## Passo 2: Aplicar o arquétipo nos campos

### Arquétipo 1: Promo Fast Food Agressivo

Quando usar: preço forte, combo, oferta do dia, hambúrguer, pizza, frango frito, sobremesa popular.

```
layout_system:
  hierarquia_visual: "1 preço, 2 produto, 3 headline, 4 CTA, 5 logo"
  zona_preco: "centro dominante ou bloco gigante"
  zona_produto: "metade inferior, textura em evidência"
  espaco_negativo: "baixo"
  grid: "centralizado ou diagonal"

typography_system → price_lockup_style:
  font_family_style: "heavy rounded display ou condensed impact"
  font_reference_names: "Cooper Black style / Bungee style / Anton style / Bebas Neue style"
  font_weight: "900"
  font_case: "uppercase"
  number_dominance: "o número é o maior elemento da peça"
  texture_finish: "inked print ou sticker"

graphic_system:
  background_style: "cor sólida quente ou gradiente de alta energia"
  shape_language: "arredondado ou sticker"
  visual_noise_level: "alto com hierarquia clara"
  motion_cues: "selos burst, setas, linhas diagonais"

style_reference:
  referencias: "fast food agressivo"
  extrair: "contraste, energia, tipografia pesada, preço dominante"
```

### Arquétipo 2: Poster Editorial de Autoridade

Quando usar: pessoa como protagonista, marca pessoal, campanha com frase forte, estilo esportivo, anúncio de direct.

```
layout_system:
  hierarquia_visual: "1 rosto/pessoa, 2 headline, 3 CTA, 4 produto"
  zona_pessoa: "recorte dominante, ocupa a maior parte do canvas"
  zona_headline: "fundo gigante, atrás ou ao redor do recorte"
  grid: "editorial ou caos organizado"
  regra_sobreposicao: "headline pode ficar atrás do recorte, mas continua legível"

asset_compositing:
  pessoa_recortada: true
  contorno: "stroke branco ou glow"
  camadas: ["fundo com textura", "headline gigante", "grafismos", "recorte da pessoa", "preço", "CTA", "logo"]

typography_system → headline_style:
  font_family_style: "condensed e pesada"
  font_reference_names: "Druk style / Anton style / Bebas Neue style / Impact style"

graphic_system:
  background_style: "paper texture with layered graphic shapes"
  depth_effects: "cutout stroke, contact shadow, layered typography"
  texture_overlay: "grão de papel ou ruído de tinta"

style_reference:
  referencias: "poster esportivo, campanha editorial"
  extrair: "grid, contraste, energia, recorte, camadas"
```

```
SE houver pessoa no banner (qualquer arquétipo):
  preencher subject_pessoa pela base Realismo de Pessoa
  SE a pessoa interage com o produto (segura, morde, apresenta):
    preencher também interacao_alimento pela base Pessoa + Produto
```

### Arquétipo 3: Banner Promocional Limpo

Quando usar: cardápio, produto único, oferta com leitura rápida, delivery premium, marca que precisa parecer organizada.

```
layout_system:
  hierarquia_visual: "1 produto, 2 preço, 3 headline, 4 CTA, 5 logo"
  zona_produto: "centro, bem recortado"
  zona_preco: "bloco legível com respiro"
  espaco_negativo: "médio a alto"
  grid: "centralizado"

typography_system → price_lockup_style:
  font_family_style: "sans-serif legível e limpa"
  font_reference_names: "Montserrat style / Poppins style / Gotham style / Inter style"
  font_weight: "700 a 900"

graphic_system:
  background_style: "cor sólida da marca ou gradiente suave"
  visual_noise_level: "baixo"
  shape_language: "arredondado ou blocos simples"
  texture_overlay: "nenhum"
```

### Arquétipo 4: Premium Minimal

Quando usar: artesanal, produto caro, confeitaria, sushi, café, experiência gourmet.

```
layout_system:
  hierarquia_visual: "1 produto, 2 textura, 3 preço (discreto), 4 logo"
  zona_produto: "domina o canvas com textura"
  espaco_negativo: "alto, espaço faz parte do design"
  grid: "editorial ou centralizado com muito respiro"

typography_system → price_lockup_style:
  font_family_style: "display elegante ou serif refinada"
  font_reference_names: "Playfair Display style / Cormorant Garamond style / Bodoni style / Didot style"
  font_weight: "400 a 700"
  texture_finish: "matte block"

graphic_system:
  background_style: "cor neutra ou textura fina de papel"
  visual_noise_level: "baixo"
  texture_overlay: "grão suave de papel"
  shape_language: "linhas finas, separadores discretos"

style_reference:
  referencias: "premium minimal"
  extrair: "espaço, refinamento, tipografia elegante"
```

### Arquétipo 5: UGC Sticker / Stories

Quando usar: stories, público jovem, promo rápida, prova social, tom espontâneo.

```
layout_system:
  hierarquia_visual: "1 produto real, 2 sticker/preço, 3 texto direto"
  grid: "caos organizado"
  espaco_negativo: "baixo"

typography_system:
  font_reference_names: "bold rounded sans / handwritten marker style / Instagram sticker style"
  texture_finish: "sticker"

graphic_system:
  background_style: "foto como fundo ou fundo claro informal"
  shape_language: "sticker, setas, selos desalinhados"
  visual_noise_level: "médio, com hierarquia clara"
  motion_cues: "setas, adesivos, bordas de sticker"

canvas_spec:
  formato: "stories 9:16"

style_reference:
  referencias: "UGC sticker"
  extrair: "informalidade controlada, produto real, texto direto"
```

---

## Passo 3: Preencher os campos restantes

### copy_system: texto exato

O texto que entra aqui vai aparecer NA imagem. Deve estar em português. Preço é intocável: copiar exatamente o que o cliente informou, normalizado com R$.

```
SE cliente disser "2 por 25":
  price_message.texto_exato: "2 POR R$25"
  price_integrity_lock: true

SE cliente disser "de 39 por 29":
  price_message.texto_exato: "DE R$39 POR R$29"
  price_integrity_lock: true

SE o design pede que o texto quebre em linhas:
  definir line_breaks: "2 / POR / R$25"
```

### typography_system: valores por arquétipo

O preço não é legenda. É o maior elemento da peça na maioria dos arquétipos. Decida os valores do `price_lockup_style` pelo arquétipo escolhido no Passo 1.

```
SE arquétipo 1 (Promo Fast Food Agressivo):
  font_weight: "900"
  font_reference_names: "Cooper Black style / Bungee style / Anton style"
  texture_finish: "inked print"
  number_dominance: "o número é o maior elemento da peça"

SE arquétipo 2 (Poster Editorial de Autoridade):
  font_weight: "900"
  font_reference_names: "Druk style / Anton style / Bebas Neue style"
  texture_finish: "inked poster"
  number_dominance: "preço integrado à composição, não necessariamente o maior"

SE arquétipo 3 (Banner Promocional Limpo):
  font_weight: "700 a 900"
  font_reference_names: "Montserrat style / Poppins style / Gotham style"
  texture_finish: "sharp commercial print"
  number_dominance: "o número é o maior elemento, com respiro ao redor"

SE arquétipo 4 (Premium Minimal):
  font_weight: "400 a 700"
  font_reference_names: "Playfair Display style / Cormorant Garamond style / Bodoni style"
  texture_finish: "matte block"
  number_dominance: "preço discreto, elegante, não domina o canvas"

SE arquétipo 5 (UGC Sticker / Stories):
  font_weight: "800"
  font_reference_names: "bold rounded sans / handwritten marker style / Instagram sticker style"
  texture_finish: "sticker"
  number_dominance: "preço como sticker: destacado, informal"
```

Em todos os casos:
- `font_case`: "uppercase"
- `placement_behavior`: "preço na zona hero, legível em miniatura"
- `color_fill_main_number`: cor da marca do cliente em #HEX

Fontes entram sempre com o sufixo "style". Nunca como arquivo de dependência.

O campo `text_rendering_rules` já está preenchido no esquema e não deve ser alterado. Ele garante que letras, números e texto saiam corretos.

### brand_system: logo

```
SE cliente enviou logo:
  logo.source: "logo enviado"
  logo.tratamento: "sem distorção, alto contraste, área de respiro"
  logo.logo_integrity_lock: true
  não recolorir sem pedido
  não cobrir produto ou preço com o logo

SE cliente não enviou logo:
  logo.source: "texto da marca"
  não inventar logotipo complexo
  não usar marca de terceiros
```

Posição padrão do logo: `canto inferior` com tamanho `pequeno`. Só muda com pedido explícito.

### asset_compositing: camadas

Ordem de montagem padrão para arquétipos 1, 3 e 5:
```
camadas: ["fundo", "blocos de cor da marca", "grafismos", "título gigante", "recorte do produto", "bloco de preço", "CTA", "logo"]
```

Para arquétipo 2 (pessoa dominante), incluir `"recorte da pessoa"` após os grafismos, antes do preço.

Regra de oclusão: elementos se sobrepõem com intenção. Preço e produto nunca ficam escondidos atrás de outros elementos.

### platform_rules: safe area por formato

```
SE formato stories 9:16 (Instagram Stories / WhatsApp Status):
  manter CTA e preço fora das bordas extremas (topo: ~120px, base: ~180px)
  texto centralizado e grande

SE formato feed quadrado 1:1 ou 4:5:
  manter informação crítica longe das bordas
  4:5 ocupa mais tela. Preferir quando possível.

SE formato horizontal 16:9 (anúncio, Google Display):
  produto, oferta e CTA em hierarquia rápida, lidos da esquerda pra direita
```

### export_rules: nitidez como prioridade

```
SE exportando:
  prioridade de nitidez: texto > preço > produto > logo
  formato PNG para peças com texto e logo
  formato JPG quando a imagem é majoritariamente foto
  garantir que preço e headline sejam legíveis em tela pequena antes de exportar
```

---

## Passo 4: Verificar legibilidade

Antes de fechar o JSON, conferir mentalmente:

```
SE o banner tivesse 3cm de largura no feed, daria pra ler o preço?
  SE não → aumentar contraste, simplificar, aumentar peso da fonte

O preço está numa área sem elemento competindo?
  SE não → mover zona_preco ou reduzir o que está competindo

O logo está num canto com fundo contrastante?
  SE não → ajustar posição ou adicionar chip de fundo

Tem mais de 2 famílias de fonte?
  SE sim → reduzir para 2 (display para título+preço, sans para apoio)
```

---

## Restrições que sempre entram

No campo `negative_design_constraints.banned_elements` do `ad_design_layer`, sempre incluir:

> texto ilegível, letras embaralhadas, números errados, preço incorreto, excesso de fontes, contraste fraco, CTA perdido, logo distorcida, letras fundidas, palavras cortadas, baixa leitura em thumbnail, poluição visual sem hierarquia, recorte mal feito, cópia de marca concorrente

No campo `negative_constraints.banned_elements` do Bloco BASE, manter o padrão da base Estética e Proibições.

---

## Saída

O JSON final tem dois blocos lado a lado:

```json
{
  "prompt_v4": { "...Bloco BASE completo..." },
  "ad_design_layer": { "...campos preenchidos conforme esta base..." }
}
```

Exportar como JSON dentro de bloco de código, sem comentários `//`. Não acionar gerador de imagem: o JSON vai pro Flow na mão.
