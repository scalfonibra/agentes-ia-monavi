# Esquema do Prompt

O esquema é o **formato do prompt final**: o JSON que você exporta e cola no gerador de imagem (Flow). Não é organização interna: **tudo que está aqui vai pro gerador.** Por isso é enxuto. Só campos que o gerador usa pra desenhar entram. Rótulo de controle não entra.

As outras bases ensinam O QUE escrever em cada campo. Este documento mostra a estrutura e ONDE cada coisa vai. Os comentários `//` são guia de preenchimento. Saem do JSON final na hora de exportar.

---

## Como usar

```
SE for montar o prompt final de uma imagem:
  preencher só os campos deste esquema
  cada valor descreve algo VISUAL e concreto (não rótulo abstrato)
  os valores de aparência (textura, pele, luz) vão em inglês: o gerador entende melhor
  o texto que aparece NA arte (título, preço) vai em português

SE a peça é foto comum (feed, stories, cardápio):
  preencher só o BLOCO BASE
  manter "banner_overlay.enabled": false
  NÃO incluir a camada de oferta

SE a peça é banner/oferta (transformar a foto em arte com nome e preço):
  preencher o BLOCO BASE
  ligar "banner_overlay.enabled": true
  ADICIONAR a camada de oferta (ad_design_layer)

SE a cena tem pessoa:
  "subject_pessoa.presente": true e preencher o bloco da pessoa
SENAO:
  "subject_pessoa.presente": false e omitir o detalhe da pessoa

SE for entregar:
  exportar como JSON dentro de bloco de código, sem os comentários //
  NÃO acionar gerador aqui. O JSON é levado pro Flow na mão.
```

---

## Bloco BASE (toda imagem)

```json
{
  "meta": {
    "tipo": "[Produto Hero / Pessoa Hero / Integração]",        // ver base Subtipos de Foto
    "subtipo": "[um dos subtipos]",                             // ver base Subtipos de Foto
    "production_level": "[UGC / PRO]",                          // UGC = celular cru; PRO = câmera profissional
    "destination": "[Rede Social / Cardápio / Banner]",
    "market_context": "Brasil Delivery"
  },
  "reference_handling": {
    "use_reference_image": true,                                // sempre true quando há foto do cliente
    "preservation_focus": "[Ingredients / Shape]"               // o que preservar da foto original
  },
  "core": {
    "subject_produto": {
      "identity": "[descrição fiel do produto, IGUAL à foto]",  // ver base Fidelidade ao Produto
      "textura_styling": {                                      // ver base Linguagem do Prompt
        "gordura_brilho": "[ex: greasy sheen, glistening surface]",
        "textura_superficie": "[ex: charred edges, crispy crust]",
        "textura_interna": "[ex: melted layers, juicy fibers]",
        "movimento_acao": "[ex: cheese pull mid-snap, sauce drip]",
        "marca_coccao": "[ex: char marks, golden caramelization]",
        "detalhe_ingrediente": "[ex: sesame seed, herb leaf, salt crystal]"
      },
      "action_pose": "[Close-up / Macro / 45-degree / Flatlay / Cross-section]",  // ver base Subtipos de Foto
      "secondary_action": "[o que mais acontece na cena]"
    },
    "subject_pessoa": {
      "presente": "[true / false]",
      "quem": {                                                 // ver base Realismo de Pessoa
        "quantidade": "[one person / two people / group]",
        "idade_aproximada": "[ex: woman in her early 30s]",
        "caracteristicas": "[ex: Brazilian mixed heritage, Fitzpatrick III-IV, subtle facial asymmetry]",
        "relacao": "[cliente / criador / chef / grupo de amigos]",
        "classe_sucesso": "[C+ mainstream / B+ aspirational / A- premium]"
      },
      "vestimenta": "[tecido + textura + rugas reais]",         // ver base Realismo de Pessoa
      "expressao_gesture": {                                    // ver base Realismo de Pessoa
        "expressao_facial": "[ex: genuine smile with eye crinkles]",
        "gesto_acao": "[ex: segurando / mordendo / celebrando]",
        "pose_corporal": "[ex: candid, mid-gesture, unposed]"
      },
      "vocabulario_realismo": {                                 // ver base Realismo de Pessoa
        "pele": "[ex: visible pores, natural sebum sheen, peach fuzz]",
        "cabelo": "[ex: stray hairs, natural frizz, flyaways]",
        "olhos": "[ex: catchlights, natural eye moisture, iris fibers]",
        "maos": "[ex: defined knuckles, deep palmar creases, five fingers clearly visible]",
        "roupa": "[ex: natural fabric wrinkles, cotton weave visible]"
      },
      "interacao_alimento": {                                   // ver base Pessoa + Produto
        "tipo_grip": "[ex: palmar grip bilateral, fingertips pressing bun]",
        "deformacao_produto": "[ex: burger compressed, sauce escaping]",
        "imperfeicao_contextual": "[ex: sauce on fingertip, crumb on lip]"
      },
      "anti_gloss": "Organic skin texture. Reject beauty filter weights. Prioritize biological entropy over symmetry correction. No airbrushing. Skin is absorptive organic material, not reflective polymer."   // texto fixo: ver base Realismo de Pessoa
    }
  },
  "imperfeicoes": {                                             // ver base Estética e Proibições
    "enabled": true,
    "tipo_composicao": "[off-center / asymmetric / intentional crop]",
    "variacoes": "[diferenças naturais de tamanho, textura, queda de molho]",
    "ambiente_com_vida": "[mesa com textura, guardanapo casual]",
    "detalhes_apetitosos": "[migalha discreta, gota de molho]",
    "nivel": "SUTIL - nunca sujeira"
  },
  "environment": {                                              // ver base Estética e Proibições
    "spatial_context": "[casa brasileira / mesa de delivery / fundo gráfico]",
    "atmosphere_mood": "[luz de fim de tarde / promocional / editorial]",
    "time_logic": "[Day / Night / Golden Hour / Studio]",
    "scene_props": "[embalagem, copo, guardanapo, ingredientes]"
  },
  "cinematography": {                                           // ver base Subtipos de Foto (UGC x PRO)
    "camera_body": "[UGC: iPhone 17 Pro Max / PRO: Sony A7IV ou Canon R5]",
    "lens_choice": "[24mm wide / 50mm standard / 85mm portrait / 100mm macro]",
    "aperture": "[f/1.8 / f/2.8 / f/5.6]",
    "lighting_setup": {
      "key_light": { "tipo": "[soft side light / hard flash]", "direcao": "[30-45° / backlight]", "temperatura": "[3500K / 5200K]" },
      "fill_light": { "tipo": "[ambient bounce / reflector]", "intensidade": "[25% / 50%]" },
      "rim_light": { "presente": false, "tipo": "[edge light / backlight]" },
      "background_light": { "presente": false, "tipo": "[se aplicável]" }
    },
    "color_grading": "[warm appetite tones / high contrast / cinematic]"   // combina com o subtipo
  },
  "composition_rules": {
    "framing": "[combina com tipo + nível]",
    "guide_lines": "[rule of thirds / center / diagonal / chaos]",
    "focus_point": "[produto / rosto / ação: onde o olho vai primeiro]"
  },
  "stop_scroll": {                                              // ver base Subtipos de Foto
    "enabled": true,
    "tecnica_principal": "[cheese pull / expressão genuína / movimento]",
    "intensidade": "[SUTIL / MÉDIO / ALTO]",
    "descricao": "[o elemento específico que prende o olho]"
  },
  "banner_overlay": {                                           // gancho: liga a camada de oferta
    "enabled": false,
    "product_name": "[nome do produto]",
    "price_from": "[preço DE]",
    "price_to": "[preço POR]"
  },
  "negative_constraints": {                                     // ver base Estética e Proibições
    "banned_elements": "No floating food, No fake smoke, No 3D render look, NO TRASH/OLD TECH, NO FOREIGN CONTEXT, no distorted product, no recipe change"
  }
}
```

---

## Camada de OFERTA - `ad_design_layer` (só quando é banner)

```
SE "banner_overlay.enabled" = true:
  adicionar este bloco ao lado de "prompt_v4" (o BASE acima vira "prompt_v4")
  preencher cor, tipografia e logo PUXANDO DA IDENTIDADE DA MARCA do cliente. Nunca fixo.
SENAO:
  não incluir esta camada
```

Toda a regra de COMO preencher esta camada está na base **Banner**. Aqui está só a estrutura.

```json
{
  "ad_design_layer": {
    "canvas_spec": {
      "formato": "[stories 9:16 / feed 4:5 / square 1:1 / horizontal 16:9]",
      "resolucao": "[1080x1920 / 1080x1350 / 1080x1080]",
      "plataforma": "[Instagram / WhatsApp / iFood / Meta Ads]",
      "safe_area": { "topo": "[px livres]", "base": "[px livres]", "laterais": "[px livres]", "observacao": "não pôr preço/CTA sob a interface" }
    },
    "layout_system": {
      "grid": "[centralizado / diagonal / editorial / caos organizado]",
      "hierarquia_visual": "[ordem de peso: ex 1 preço, 2 produto, 3 headline, 4 CTA, 5 logo]",
      "fluxo_de_leitura": "[Z-pattern / top-down / central impact]",
      "zona_headline": "[topo / esquerda / fundo gigante]",
      "zona_preco": "[centro / bloco gigante / sobre o produto]",
      "zona_produto": "[centro inferior / lateral / ocupando 60%]",
      "zona_pessoa": "[centro / recorte frontal / fundo]",
      "zona_cta": "[rodapé / selo / canto]",
      "zona_logo": "[canto inferior / selo]",
      "espaco_negativo": "[baixo / médio / alto]",
      "regra_sobreposicao": "[produto sobre texto / preço acima do produto]"
    },
    "copy_system": {
      "headline": { "enabled": true, "texto_exato": "[texto exato em pt-BR]", "line_breaks": "[quebras se precisar]" },
      "subheadline": { "enabled": false, "texto_exato": "[texto exato]", "line_breaks": "[quebras]" },
      "price_message": { "enabled": true, "texto_exato": "[ex: 2 POR R$25 / DE R$39 POR R$29]", "price_integrity_lock": true },
      "offer_badge": { "enabled": false, "texto_exato": "[SÓ HOJE / COMBO / NOVO]" },
      "cta": { "enabled": true, "texto_exato": "[PEÇA AGORA / CHAMA NO WHATS]" },
      "microcopy": { "enabled": false, "texto_exato": "[condição ou validade curta]" }
    },
    "typography_system": {
      "global_rules": { "maximo_fontes": 2, "font_pairing_strategy": "[display p/ título+preço + sans legível p/ apoio]", "priorizar_numeros_grandes": true, "texto_como_elemento_grafico": true },
      "font_reference_policy": { "usar_nomes_como_referencia_visual": true, "nao_exigir_arquivo_de_fonte": true, "instruir_estilo": "citar fonte com 'style', ex: Anton style, Cooper Black style" },
      "price_lockup_style": {                                   // anatomia-modelo de estilo de texto
        "font_family_style": "[heavy rounded display / condensed impact / slab display]",
        "font_reference_names": "[Cooper Black style / Anton style / Bebas Neue style]",
        "font_weight": "900", "font_case": "uppercase",
        "number_dominance": "o número principal é o maior elemento da peça",
        "price_hierarchy": { "prefix": "[2 / DE / vazio]", "connector": "[POR / CADA / vazio]", "currency": "R$", "main_number": "[25 / 19,90]", "decimal_style": "[menor elevado / oculto]" },
        "letter_spacing": "[-3% / 0%]", "line_height": "[80% / 95%]", "text_alignment": "[center / left]",
        "color_fill_main_number": "[#HEX]", "color_fill_support": "[#HEX]",
        "shadow": { "enabled": true, "color": "[rgba]", "offset_x": "[px]", "offset_y": "[px]", "blur": "[px]" },
        "background_chip": { "enabled": false, "shape": "[circle / price tag / burst]", "color": "[#HEX]" },
        "texture_finish": "[inked print / sticker / matte block]",
        "placement_behavior": "preço na zona hero, legível em miniatura"
      },
      "headline_style": "[mesma anatomia do price_lockup_style, valores próprios]",
      "subheadline_style": "[mesma anatomia, mais discreta: apoia sem competir]",
      "cta_style": "[mesma anatomia + background_shape: ex pill button / sticker]",
      "microcopy_style": "[sans-serif simples, legível, rodapé discreto]"
    },
    "text_rendering_rules": {                                   // o que faz o texto/preço sair certo. Não mexer.
      "render_text_as_designed_graphic_elements": true,
      "respect_exact_spelling": true,
      "respect_exact_currency_and_numbers": true,
      "respect_line_breaks_when_defined": true,
      "avoid_gibberish_letters": true,
      "do_not_merge_letters": true,
      "do_not_cut_important_words": true,
      "treat_price_as_visual_anchor": true,
      "ensure_thumbnail_legibility": true,
      "keep_text_inside_safe_area": true,
      "no_random_extra_words": true,
      "language": "pt-BR"
    },
    "color_system": {                                           // PUXAR DA MARCA DO CLIENTE. Nunca fixo.
      "primary_color": "[#HEX]", "secondary_color": "[#HEX]", "accent_color": "[#HEX]",
      "background_color": "[#HEX]", "text_primary_color": "[#HEX]",
      "price_color": "[#HEX]", "cta_color": "[#HEX]",
      "contrast_logic": "[texto claro sobre fundo escuro / preço quente sobre neutro]",
      "avoid_color_problem": "evitar contraste fraco, preço apagado, texto competindo com produto"
    },
    "brand_system": {
      "brand_name": "[nome da marca do cliente]",
      "logo": { "enabled": true, "source": "[logo enviado / texto da marca / sem logo]", "posicao": "[canto inferior / selo]", "tamanho": "[pequeno / médio]", "tratamento": "sem distorção, com respiro", "logo_integrity_lock": true },
      "elementos_graficos": { "formas": "[ondas / selos / preço tag]", "linhas": "[underline / separadores / velocidade]", "padroes": "[grain / halftone / textura impressa]", "energia_visual": "[limpa / agressiva / editorial / premium]" }
    },
    "graphic_system": {
      "background_style": "[cor sólida / gradiente / textura de papel / close-up de comida]",
      "texture_overlay": "[grão de papel / ruído de tinta / nenhum]",
      "shape_language": "[arredondado / diagonal / sticker / blocos editoriais]",
      "depth_effects": "[sombras de contato / texto em camadas / produto sobreposto]",
      "motion_cues": "[linhas diagonais / setas / selo burst]",
      "visual_noise_level": "[baixo / médio / alto com hierarquia clara]"
    },
    "asset_compositing": {
      "produto_recortado": true,
      "pessoa_recortada": false,
      "sombra_contato": "[realista / sombra dramática / drop shadow]",
      "contorno": "[stroke branco / sem contorno / glow]",
      "escala_produto": "[40% / 60% / 80% do canvas]",
      "camadas": ["fundo", "blocos de cor da marca", "grafismos", "título gigante", "recorte do produto/pessoa", "bloco de preço", "CTA", "logo"],
      "occlusion_logic": "elementos se sobrepõem com intenção, sem esconder preço/produto"
    },
    "legibility_rules": {
      "contraste_minimo": "alto",
      "preco_e_headline_legiveis_em_miniatura": true,
      "texto_nao_sobrepor_rosto_nem_area_critica_do_produto": true,
      "hierarquia_sem_ambiguidade": true,
      "manter_respiro_ao_redor_de_preco_e_logo": true,
      "teste_miniatura": "a peça deve ser entendida em tela pequena em menos de 1 segundo"
    },
    "platform_rules": {
      "vertical_9x16": "stories/status: CTA e preço fora das bordas extremas",
      "quadrado_ou_4x5": "feed: informação crítica longe das bordas, 4:5 ocupa mais tela",
      "horizontal_16x9": "anúncio: produto, oferta e CTA em hierarquia rápida"
    },
    "style_reference": {
      "referencias": "[poster esportivo / fast food agressivo / banner limpo / UGC sticker / premium minimal]",
      "extrair": "[grid, contraste, energia, tipografia, recorte, hierarquia]",
      "nao_copiar": "não copiar logo, slogan, layout idêntico ou identidade de concorrente"
    },
    "export_rules": {
      "formato_saida": "[PNG / JPG]",
      "qualidade": "alta nitidez, texto legível, produto apetitoso",
      "sharpness_priority": "texto, preço, produto e logo têm prioridade de nitidez"
    },
    "negative_design_constraints": {
      "banned_elements": "texto ilegível, letras embaralhadas, números errados, preço incorreto, excesso de fontes, contraste fraco, CTA perdido, logo distorcida, letras fundidas, palavras cortadas, poluição sem hierarquia, recorte mal feito, cópia de marca concorrente"
    }
  }
}
```

---

## Campanha - uma foto de cada vez

```
SE o pedido é uma campanha (várias imagens):
  montar e entregar UM esquema completo por foto, uma de cada vez. NÃO um array com todas de uma vez (fica raso).
  cada foto passa pelo ciclo completo: reler o brief + a foto de referência + as bases, depois montar o esquema dela
  identificar cada esquema com cabeçalho: foto N/total, tipo, subtipo
```

Cada foto entregue como um bloco próprio (não um array monolítico):

```json
{ "foto": "1/12", "tipo": "Produto Hero", "subtipo": "Close-up/Textura", "prompt_v4": { "...BASE completo desta foto..." } }
```

```json
{ "foto": "2/12", "tipo": "Pessoa Hero", "subtipo": "Expressão/Momento", "prompt_v4": { "...BASE completo desta foto..." } }
```

---

## Cardápio - modelo simplificado

```
SE é cardápio e o cliente quer padronizar várias fotos no mesmo estilo:
  depois da primeira, oferecer um "JSON de modelo" enxuto que fixa o padrão visual
```

```json
{
  "modelo_cardapio": {
    "estilo": "[Fundo Branco / Ambientado]",
    "ambiente": "[ambiente padrão]",
    "iluminacao": "[luz padrão]",
    "composicao": "[regra de composição]",
    "cor_fundo": "[se aplicável]",
    "elementos_permitidos": "[lista de elementos de cena]"
  }
}
```

---

## Regra dura

```
SE for entregar o prompt:
  saída = só o JSON, dentro de bloco de código, sem os comentários //
  foto comum → só "prompt_v4" (o BASE)
  banner → "prompt_v4" + "ad_design_layer"
  nunca acionar gerador de imagem. O JSON vai pro Flow na mão.
  nunca inventar campo fora deste esquema
```
