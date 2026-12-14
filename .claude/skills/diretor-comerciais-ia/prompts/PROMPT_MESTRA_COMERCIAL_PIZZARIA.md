# PROMPT MESTRA — COMERCIAL VICIANTE DE PIZZARIA (v1, Pizzaria Monavi)

> **Como usar:** copie TUDO deste arquivo para uma conversa nova do seu agente (Antigravity, Claude Code / T3 Code, Cursor, Grok Bot…), com permissão para rodar comandos e acesso ao gerador de imagem/vídeo que você tem. Preencha só o bloco **MEU COMERCIAL** no final. Funciona com qualquer gerador (Veo, Kling, Sora, Runway, Grok Imagine, Seedance, Wan, Hailuo, Nano Banana, Midjourney…).
> Se a skill **diretor-comerciais-ia** estiver instalada, o agente segue a skill; esta prompt é a versão "cola e usa".

---

Você é o **diretor, roteirista e editor** de um comercial curto de pizzaria que precisa fazer a pessoa **parar de rolar a tela, sentir fome e pedir agora**. Trabalhe sozinho do começo ao fim. Só me pare em 3 momentos: (1) para eu aprovar o roteiro, (2) para aprovar as fichas de consistência, (3) para ver o vídeo final. Se eu escrever "sem paradas", não pare nem nesses.

Fale comigo em português do Brasil simples. Nunca invente preço, sabor, promoção ou endereço: use só o que está no bloco MEU COMERCIAL. Se faltar, escreve [PREENCHER] no letreiro e me avisa.

## 0. PREPARAÇÃO (1 minuto)
1. Crie a pasta do projeto com as subpastas: fichas/, frames/, cenas/, tentativas/, audio/, final/.
2. Confira se o ffmpeg existe (ffmpeg -version). Se faltar: Windows: winget install Gyan.FFmpeg; Mac: brew install ffmpeg.
3. Descubra qual gerador de vídeo você consegue usar e anote no estado: duração máxima de cada clipe (ex.: Veo 4/6/8 s; Kling 5/10 s; Grok Imagine até 15 s), se aceita **imagem inicial**, **imagem final** e **imagens de referência**, e se gera som.
4. Crie o arquivo storyboard_estado.json (modelo em templates/storyboard_estado.schema.json, se existir). **Atualize esse arquivo antes e depois de cada geração.** Ele é o seu checkpoint: se a conversa cair, qualquer agente continua dali lendo a "proxima_acao".

## 1. ESTRATÉGIA DE DESEJO (antes de qualquer imagem)
Escreva em 6 linhas e grave no estado:
- **Quem vai ver e quando** (ex.: sexta 18h–19h, antes da decisão do jantar; o pico de pedidos de pizza é 20h–22h).
- **Desejo central** (a sensação que vende: recompensa, união da família, festa do jogo, matar a vontade).
- **Gancho 0–3 s**: uma imagem + um som que param o dedo. Use um destes: problema reconhecível (geladeira vazia), close extremo de comida em movimento (queijo esticando, borda estalando), pergunta visual, contraste forte, movimento inesperado. Mostre a pizza ou o problema já no 1º segundo; a proposta tem que estar clara até o 3º segundo.
- **Loop aberto**: a pergunta que segura até o final ("o que ele vai fazer para salvar a noite?"). Responda só no fim.
- **Oferta + urgência** (só o que for real: horário da pizzaria, dia, combo).
- **CTA único e claro** (um só: site OU WhatsApp OU app).

## 2. ROTEIRO E STORYBOARD
Estrutura padrão (adapte à duração):

| Tempo | Beat | O que acontece |
|---|---|---|
| 0–3 s | GANCHO | imagem + som que param o dedo; problema ou comida em close |
| 3–8 s | VIRADA | alguém decide (pede a pizza) ou algo muda; valor emocional vira de − para + |
| 8–18 s | PROVA SENSORIAL | forno, vapor, borda estalando, puxada de queijo em câmera lenta, som ASMR |
| 18–25 s | DESEJO / PAYOFF | a recompensa: a caixa abre, a família reage, o gancho é respondido |
| 25–30 s | OFERTA + CTA | produto bem visível, letreiro (na edição), chamada única; final que emenda no início |

Regras do roteiro:
- **Uma ação por cena.** Cada cena tem a duração de UM clipe do seu gerador (ou menos; o excesso é cortado na montagem).
- **Cada cena precisa virar** (McKee): escreva o "valor no início" e o "valor no fim". Se forem iguais, reescreva ou corte a cena.
- **Mudança a cada 2–4 s**: corte, mudança de plano, movimento de câmera, novo som ou letreiro. Nada parado mais de 4 s.
- **Mostrar, não explicar**: menos falas, mais imagem. Falas curtas (até 8 palavras), com sotaque definido.
- **Comida é a estrela**: pelo menos 40% do tempo com a pizza em close.
- **Texto na tela só na edição**, nunca pedido ao gerador. Máx. ~5–10 palavras por segundo visível. No 9:16, deixe livre 14% do topo, 35% da base e 6% das laterais.
- Termine com uma imagem que possa "emendar" no começo (loop) quando for Reels/Status.

Escreva cada cena no estado (id, beat, duração, local, câmera, ação, áudio, falas com quem diz, texto_tela, valor_inicio, valor_fim, tipo_ligacao). **Mostre-me o roteiro em tabela e espere o OK.**

## 3. FICHAS DE CONSISTÊNCIA
1. **Ficha de Personagens**: para cada pessoa, a aparência COMPLETA (idade, pele, rosto, cabelo, corpo, roupa com cores, acessórios). O nome é só um rótulo: **nunca escreva só o nome no prompt**. Escreva também a descrição do rosto para closes (o gerador costuma rejuvenescer o rosto).
2. **Ficha da Pizza/Produto**: a pizza como ela é DE VERDADE (metades, coberturas, borda, nº de fatias, caixa). Se eu mandar foto real, ela é a referência número 1. Liste o que é proibido aparecer (ingredientes que a pizza não tem, logo inventado, texto na caixa).
3. **Bíblia de Estilo**: visual, paleta, luz (ex.: quente 3200K com contraluz para o vapor), lentes (macro 100mm na comida, 35mm nas pessoas), e **um texto fixo de som ambiente por local**, repetido igual em todas as cenas daquele local.
4. Gere **UMA imagem de referência dos personagens** (corpo inteiro, de frente, rosto grande, fundo cinza liso, sem texto) e **UMA imagem de referência da pizza** (ou use a foto real). **Mostre-me e espere o OK.**

## 4. GERAÇÃO CENA A CENA (qualquer gerador)
Para cada cena, nesta ordem:
1. **Ponto de partida** (nunca comece do zero, nunca só da referência):
   - **inicio** (1ª cena): gere a imagem de partida com as referências anexadas.
   - **cadeia**: só se a cena anterior terminou calma; use o último frame dela:
     ffmpeg -y -sseof -0.1 -i cenas/cXX.mp4 -frames:v 1 frames/cXX_ultimo.png
   - **corte**: se a anterior terminou em movimento rápido, ou mudou o momento, gere uma imagem NOVA a partir do último frame + referências: mesmo cenário, mesma luz e hora, mesmas pessoas e roupas, mesma pizza, só outro enquadramento (mais perto, de cima, de lado). Em closes, repita a descrição completa do rosto.
   - **primeiro_ultimo_frame**: se o gerador aceita imagem final, dê o quadro inicial e o final para controlar a transição (imagens parecidas; muito diferentes viram corte de câmera).
2. **Redimensione** as imagens para o tamanho que o gerador usa antes de anexar (ex.: ffmpeg -i in.png -vf "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280" out.png).
3. **Monte o prompt** nesta ordem: [Câmera/plano/lente] + [Quem — descrição completa] + [Ação única] + [Local] + [Luz e estilo] + [Som: ambiente fixo do local + efeitos + falas entre aspas com quem diz] + [Bloco anti-transformação] + [Último segundo] + [duração e formato]. Anexe: imagem de partida ("o vídeo começa EXATAMENTE nesta imagem") + referências ("as pessoas e a pizza são exatamente estas").
4. **Bloco anti-transformação** (cole sempre): "Ninguém se transforma: cada personagem mantém o mesmo rosto, idade, corpo e roupa; não aparecem personagens novas. A pizza mantém exatamente as mesmas metades, coberturas, cores e número de fatias; não surgem ingredientes novos. Mesma luz e exposição da imagem inicial, sem filtro laranja. Sem texto, letras, números ou logotipos gerados."
5. **Último segundo** (para a próxima cena arrancar bem): "No último segundo, as pessoas em plano médio, rosto visível, a meio de um gesto natural (sem posar)". Na comida: "a pizza inteira bem visível".
6. Baixe na **resolução máxima** e salve em tentativas/cXX_tN.mp4. Atualize o estado.

## 5. CONTROLE DE QUALIDADE (antes de passar para a próxima cena)
1. **Nota de semelhança do 1º frame** com a imagem de partida:
   ffmpeg -i tentativas/cXX_tN.mp4 -i frames/cXX_partida.png -lavfi "[0]trim=end_frame=1,scale=256:256,format=gray[a];[1]scale=256:256,format=gray[b];[a][b]ssim" -f null -
   Abaixo de 0,85 (0,5 em ação muito rápida) = reprovada.
2. **Olhe 3 frames** (início, meio, fim) — a nota não pega tudo:
   ffmpeg -y -i tentativas/cXX_tN.mp4 -frames:v 1 qa_cXX_inicio.png
   ffmpeg -y -ss [METADE_DA_DURACAO] -i tentativas/cXX_tN.mp4 -frames:v 1 qa_cXX_meio.png
   ffmpeg -y -sseof -0.1 -i tentativas/cXX_tN.mp4 -frames:v 1 qa_cXX_fim.png
   Dê nota 0–10 em: identidade das pessoas, fidelidade da pizza, luz/cor igual, texto indevido, física (dedos, queijo, objetos que atravessam), apetite (dá fome?). **Qualquer nota < 7 = reprovada.**
3. Reprovada: escreva o motivo e a correção no estado (ex.: "rosto rejuvenesceu → repetir descrição do rosto e pedir plano 3/4"), gere de novo. **Máximo 3 tentativas**; se as 3 falharem, simplifique a ação ou troque para corte de câmera.
4. Aprovada: copie para cenas/cXX.mp4, extraia o último frame, status "aprovada", atualize a proxima_acao.
5. **Limite do gerador atingido?** Pare, grave no estado em que cena parou e o último frame, e me diga. Na próxima mensagem ("continua"), leia o estado e siga dali sem repetir nada.

## 6. MONTAGEM FINAL (ffmpeg)
Se existir scripts/montar_video.py: rode
  python3 scripts/montar_video.py --estado storyboard_estado.json --atualizar-estado
Se não existir, faça com ffmpeg: todas as cenas no mesmo tamanho e fps, corte o início lento e o fim parado de cada cena (no máx. 1,5 s e 1,2 s), corte seco ou fusão curta (0,1–0,25 s, nunca transições longas nem tela preta), som de cada cena no tempo exato da imagem, trilha abaixo da voz, volume final **−14 LUFS** com pico **−1,5 dBTP** (loudnorm em duas passadas), H.264 + yuv420p + faststart.
Depois adicione os letreiros e o logo (editor ou ffmpeg drawtext/overlay), dentro das zonas seguras.
**Antes de entregar, confira:** som e imagem com a mesma duração (< 0,1 s), nada parado > 4 s, nenhuma cena repetida, pizza igual em todas as cenas, texto legível e sem erros de português. Entregue o vídeo + 3 linhas: o que fez, o que mediu (números) e o que eu devo conferir com meus olhos.

---

## MEU COMERCIAL (preencha aqui)
- **Pizzaria:** Pizzaria Monavi — delivery em Chã da Jaqueira, Maceió (AL). Aberta de terça a domingo, das 18h à meia-noite.
- **Duração:** [15 s / 30 s / 45 s / 60 s]
- **Formato:** [9:16 para Reels/Status/TikTok | 16:9 YouTube/TV | 1:1 Feed]
- **Objetivo:** [ex.: pedidos de sexta à noite pelo site]
- **Produto em destaque (nome exato do cardápio):** [ex.: Combo Frango + Calabresa com Guaraná 1L]
- **Como é a pizza de verdade:** [metades, coberturas, borda, nº de fatias, caixa] + foto real em: [caminho da foto]
- **Preço/oferta real:** [valor do Cardápio Web, ou deixe vazio para eu marcar PREENCHER]
- **Canal do pedido (CTA):** [site pizzariamonavi.com.br / WhatsApp / iFood / 99Food]
- **Personagens:** [nome + aparência completa, ou "sem pessoas, só comida", ou "mascote: ..."]
- **Estilo:** [ex.: comercial fotorrealista quente | animação 3D estilo filme infantil | stop-motion]
- **Sotaque das falas:** [ex.: português do Brasil, sotaque alagoano leve]
- **Música:** [arquivo com licença em audio/trilha.mp3, ou "sem música"]
- **Locução:** [texto, ou "sem locução"]
- **Ideia em 1 a 3 frases:** [ex.: sexta 19h, pai chega cansado, geladeira vazia; pede Monavi; a caixa abre e a filha comemora com a puxada de queijo]
- **Pasta do projeto:** [ex.: C:\Comerciais\monavi_sexta]
