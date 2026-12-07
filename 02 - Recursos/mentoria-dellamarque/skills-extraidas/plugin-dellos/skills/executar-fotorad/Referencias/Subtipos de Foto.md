# Subtipos de Foto

**Quando consultar:** ao decidir qual tipo e subtipo de foto gerar, antes de preencher `meta.tipo`, `meta.subtipo`, `meta.production_level` e `stop_scroll` no prompt.

---

## Os três tipos

Toda foto gerada pertence a um dos três tipos. A diferença está em QUEM é o protagonista.

| Tipo | Protagonista | Quando usar |
|---|---|---|
| Produto Hero | O prato, o combo, o ingrediente | Cardápio, destaque de produto, trafego pago focado em desejo |
| Pessoa Hero | A pessoa, produto aparece contextual | Conexão emocional, UGC, identificação de público |
| Integração | Pessoa E produto, ambos protagonistas | Social, lifestyle, momentos de consumo com outra pessoa |

```
SE o objetivo é mostrar detalhes do produto, textura, quantidade ou ação visual sem rosto:
  usar Produto Hero
  PRINCÍPIO: câmera close no produto, pessoa ausente ou mínima (mãos apenas, se for Hands Only)
SENAO SE o objetivo é identificação emocional, lifestyle ou selfie autêntica:
  usar Pessoa Hero
  PRINCÍPIO: câmera mais afastada, foco NA pessoa, produto aparece mas desfocado ou contextual
SENAO SE o objetivo é mostrar um momento de consumo com pessoa E produto em destaque igual:
  usar Integração
  PRINCÍPIO: pessoa E produto AMBOS protagonistas, enquadramento equilibra os dois. Se produto sumir ou pessoa sumir, saiu do tipo.
```

### Proporções recomendadas por destino

| Destino | Produto Hero | Pessoa Hero | Integração |
|---|---|---|---|
| Redes Sociais | 50-55% | 15-20% | 25-30% |
| Cardápio | 100% | 0% | 0% |

Cardápio usa exclusivamente Produto Hero porque o comprador quer ver o prato, não a cena.

---

## UGC vs PRO - o que é cada modo e quando escolher

Antes de escolher subtipo, defina o modo de produção. Ele muda câmera, luz e energia da imagem.

| Modo | O que é | Sensação visual |
|---|---|---|
| UGC | Celular, luz natural, ambiente real, imperfeições de quem tirou com o próprio smartphone | Autêntico, próximo, "parece que um cliente tirou" |
| PRO | Câmera profissional, iluminação controlada, composição calculada | Polido, premium, "parece anúncio de revista ou delivery grande" |

```
SE o objetivo é viralização, conteúdo orgânico, histórias, UGC de cliente ou selfie:
  usar production_level: UGC
  camera_body: "iPhone 17 Pro Max"
  lens_choice: "24mm wide"
  aperture: "f/1.8"

SENAO SE o objetivo é trafego pago, cardápio impresso, lançamento de produto, imagem de vitrine:
  usar production_level: PRO
  camera_body: "Sony A7IV ou Canon R5"
  lens_choice: "85mm portrait ou 100mm macro" (depende do subtipo)
  aperture: "f/2.8"
```

O campo no prompt é `meta.production_level`. Valores válidos: `"UGC"` ou `"PRO"`.

O bloco técnico completo de câmera e luz vai em `cinematography`. Preencha com os valores do modo escolhido.

---

## Produto Hero - 13 subtipos

Campo no prompt: `meta.subtipo`. O visual do subtipo alimenta `core.subject_produto.action_pose`.

### Quando usar cada subtipo

```
SE o produto tem textura forte (queijo derretido, carne com crosta, molho brilhante)
E o objetivo é despertar desejo imediato:
  usar Close-up/Textura
  action_pose: "Close-up"
  stop_scroll.tecnica_principal: "textura sensorial"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é hiper-realismo extremo, mostrar grão de sal, poros da carne, gotícula de óleo:
  usar Macro Extremo
  action_pose: "Macro"
  stop_scroll.tecnica_principal: "hiper-realismo de detalhe"
  stop_scroll.intensidade: "ALTO"
  NOTA: use PRO quase sempre. UGC não captura nesse nível de detalhe.
```

```
SE o produto é versátil e a foto precisa funcionar em vários contextos (feed, cardápio, stories):
  usar Ângulo 45°
  action_pose: "45-degree"
  stop_scroll.tecnica_principal: "composição assimétrica com imperfeições sutis"
  stop_scroll.intensidade: "SUTIL"
```

```
SE o pedido é mostrar um combo ou kit completo (vários itens, mesa posta, variedade):
  usar Overhead/Flatlay
  action_pose: "Flatlay"
  stop_scroll.tecnica_principal: "padrão visual e cores vibrantes"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o produto tem movimento natural (cheese pull, molho despejando, fatia levantando)
E NÃO há pessoa na cena:
  usar Ação no produto
  action_pose: "Close-up" com movimento congelado
  stop_scroll.tecnica_principal: "movimento congelado, ação em progresso"
  stop_scroll.intensidade: "ALTO"
```

```
SE o produto é sofisticado (chocolate premium, vinho, prato elaborado)
E o objetivo é comunicar exclusividade ou mood noturno:
  usar Dark Moody
  action_pose: "45-degree ou Close-up"
  stop_scroll.tecnica_principal: "contraste dramático, iluminação cinematográfica"
  stop_scroll.intensidade: "MÉDIO"
  NOTA: usar PRO. UGC não sustenta lighting dramático.
```

```
SE o produto é saudável, fresco, leve (salada, açaí, sucos, poke):
  usar Bright Airy
  action_pose: "Flatlay ou 45-degree"
  stop_scroll.tecnica_principal: "cores naturais vibrantes, frescor visual"
  stop_scroll.intensidade: "SUTIL"
```

```
SE o produto tem recheio ou camadas relevantes (burger com camadas, torta, lasanha, crepe):
  usar Cross-section
  action_pose: "Cross-section"
  stop_scroll.tecnica_principal: "revelação do interior, camadas inesperadas"
  stop_scroll.intensidade: "ALTO"
```

```
SE o objetivo é comunicar fartura, promoção de quantidade ou valor percebido alto:
  usar Exagero/Abundância
  action_pose: "Flatlay ou 45-degree com escala exagerada"
  stop_scroll.tecnica_principal: "impacto visual por quantidade chocante"
  stop_scroll.intensidade: "ALTO"
```

```
SE o objetivo é mostrar interação humana sem expor rosto
(ex: mãos pegando pizza, segurando copo):
  usar Hands Only
  action_pose: "Close-up com mãos"
  stop_scroll.tecnica_principal: "interação humana com foco 100% no produto"
  stop_scroll.intensidade: "MÉDIO"
  NOTA: subject_pessoa.presente permanece false. Mãos são parte da composição do produto.
```

```
SE o briefing menciona ingredientes frescos, origem, processo artesanal:
  usar Ingredientes/Pré-preparo
  action_pose: "Flatlay"
  stop_scroll.tecnica_principal: "frescor dos ingredientes, autenticidade"
  stop_scroll.intensidade: "SUTIL"
```

```
SE o pedido é um banner de combo ou kit promocional (ex: "Combo Família"):
  usar Combos Promocionais
  action_pose: "Flatlay ou Overhead"
  stop_scroll.tecnica_principal: "variedade visual, composição artística"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é comunicação premium, editorial, marca aspiracional:
  usar Minimalist
  action_pose: "45-degree ou Flatlay com espaço negativo amplo"
  stop_scroll.tecnica_principal: "simplicidade impactante, espaço negativo"
  stop_scroll.intensidade: "SUTIL"
  NOTA: usar PRO sempre. UGC contradiz o clean editorial.
```

---

## Pessoa Hero - 6 subtipos

Aqui a câmera se afasta. O produto aparece mas desfocado ou contextual. O rosto e a expressão são o centro. Para vocabulário de realismo de pele, olhos e mãos, ver base Realismo de Pessoa.

```
SE o objetivo é mostrar a reação no primeiro contato com o produto (primeira mordida, olhos fechados de prazer):
  usar Expressão/Momento
  action_pose: "45-degree afastado, foco no rosto"
  stop_scroll.tecnica_principal: "expressão genuína"
  stop_scroll.intensidade: "ALTO"
```

```
SE o objetivo é lifestyle cotidiano (sofá, trabalho, manhã, momento pessoal):
  usar Solo Lifestyle
  action_pose: "afastado, câmera no ambiente"
  stop_scroll.tecnica_principal: "identificação com momento"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é conteúdo orgânico UGC, vibe de stories, autenticidade viral:
  usar Selfie/Stories
  production_level: UGC (obrigatório para este subtipo)
  action_pose: "câmera frontal, ângulo stories"
  stop_scroll.tecnica_principal: "proximidade UGC, autenticidade"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é comunicar tranquilidade, bem-estar, momento aspiracional:
  usar Contemplativo
  action_pose: "afastado, pessoa absorta"
  stop_scroll.tecnica_principal: "tranquilidade, momento aspiracional"
  stop_scroll.intensidade: "SUTIL"
```

```
SE o objetivo é engajamento emocional imediato e o cliente tem pet:
  usar Pet/Fofo
  action_pose: "afastado, pet protagonista com produto em cena"
  stop_scroll.tecnica_principal: "fofura instantânea"
  stop_scroll.intensidade: "ALTO"
```

```
SE o objetivo é humor, situação inusitada ou viralização por surpresa:
  usar Inusitado/Meme
  action_pose: "afastado, cena completa visível"
  stop_scroll.tecnica_principal: "surpresa, wtf moment"
  stop_scroll.intensidade: "ALTO"
```

---

## Integração - 8 subtipos

Pessoa E produto ambos protagonistas. O enquadramento equilibra os dois. Leia também a base Realismo de Pessoa para os campos do bloco `subject_pessoa`.

```
SE o objetivo é mostrar compartilhamento, amigos reunidos, pizza night, brunch:
  usar Social/Amigos
  action_pose: "afastado, grupo visível com produto no centro"
  stop_scroll.tecnica_principal: "energia do grupo, compartilhamento genuíno"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é comunicar romance, date night, ocasião especial para casal:
  usar Casal/Romance
  action_pose: "médio, rosto e produto visíveis"
  stop_scroll.tecnica_principal: "intimidade, conexão visual"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é tradição, almoço de família, reunião multigeracional:
  usar Família
  action_pose: "afastado, mesa visível, várias pessoas"
  stop_scroll.tecnica_principal: "afeto multigeracional"
  stop_scroll.intensidade: "SUTIL"
```

```
SE o objetivo é aniversário, brinde, comemoração com produto:
  usar Celebração
  action_pose: "médio, expressão festiva + produto em destaque"
  stop_scroll.tecnica_principal: "emoção da celebração"
  stop_scroll.intensidade: "ALTO"
```

```
SE o objetivo é mostrar experiência de consumo, mordendo, puxando, revelando:
  usar Solo + Ação
  action_pose: "médio, ação clara em primeiro plano"
  stop_scroll.tecnica_principal: "ação dinâmica, experiência visual"
  stop_scroll.intensidade: "ALTO"
```

```
SE o objetivo é comunicar a entrega, o soriso do cliente ao receber:
  usar Momento da Entrega
  action_pose: "médio, sacola ou caixa passando de mão"
  stop_scroll.tecnica_principal: "satisfação na entrega"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é mostrar o processo de preparo com chef visível, fogo, cozinha real:
  usar Making-of com Chef
  action_pose: "médio a afastado, chef e produto no frame"
  stop_scroll.tecnica_principal: "processo vivo, autenticidade do preparo"
  stop_scroll.intensidade: "MÉDIO"
```

```
SE o objetivo é mostrar abertura de embalagem, reação de descoberta, unboxing delivery:
  usar Unboxing de Delivery
  action_pose: "médio, mãos abrindo + expressão de satisfação"
  stop_scroll.tecnica_principal: "revelação, satisfação genuína"
  stop_scroll.intensidade: "ALTO"
```

---

## Mapeamento rápido: briefing → tipo + subtipo

Palavras do cliente que acionam tipo e subtipo diretamente:

| Palavras-chave do briefing | Tipo + Subtipo sugerido | Modo |
|---|---|---|
| "premium / artesanal / frescor / qualidade" | Produto Hero - Close-up/Textura ou Ingredientes | PRO |
| "jovem / impulso / desejo / universitário" | Produto Hero - Macro Extremo ou Pessoa Hero - Selfie/Stories | UGC |
| "família / fartura / compartilhar / fim de semana" | Integração - Social/Amigos ou Produto Hero - Exagero | PRO ou UGC |
| "queijo derretendo / molho / textura" | Produto Hero - Macro Extremo ou Ação no produto | PRO |
| "lançamento / novidade / descoberta" | Pessoa Hero - Expressão/Momento | PRO |
| "promo / desconto / oferta / combo" | Produto Hero - Exagero/Abundância com banner | PRO |
| "cardápio / foto de cardápio" | Produto Hero - Ângulo 45° (padrão) | PRO |
| "stories / viral / autêntico / UGC" | Pessoa Hero - Selfie/Stories | UGC |

---

## Campos resumidos por bloco

| Decisão | Campo no prompt |
|---|---|
| Tipo da foto | `meta.tipo` |
| Subtipo da foto | `meta.subtipo` |
| UGC ou PRO | `meta.production_level` |
| Visual da pose do produto | `core.subject_produto.action_pose` |
| O elemento que prende o olho | `stop_scroll.tecnica_principal`, `stop_scroll.intensidade`, `stop_scroll.descricao` |

```
SE preenchendo stop_scroll.descricao:
  escrever a descrição ESPECÍFICA do elemento visual que prende o olho naquela cena
  NÃO repetir a tecnica_principal (que é a categoria). Descrever o que acontece concretamente.
  Exemplos:
    tecnica_principal: "movimento congelado" → descricao: "queijo esticando no momento exato da separação"
    tecnica_principal: "expressão genuína"  → descricao: "olhos fechados, sorriso aberto, mordida ainda na boca"
    tecnica_principal: "hiper-realismo de detalhe" → descricao: "gotícula de óleo escorregando pelo grão de sal no topo da carne"
```
