# PROMPT MESTRA — HISTÓRIA / FILME ANIMADO LONGO (v4 agnóstica)

> Evolução direta da "Prompt Mestra: Filmes Longos com o Muse (v3)" do canal ThreatMind (github.com/threatmind-dev/threatmind-skills, licença MIT), **sem depender do Muse**: funciona com qualquer gerador de imagem e vídeo que aceite imagem inicial (Veo, Kling, Sora, Runway, Grok Imagine, Seedance, Wan, Hailuo…).
> O que mudou em relação à v3: estado em JSON com checkpoint (em vez de anotações soltas), camada de adaptação por gerador, roteiro com estrutura dramática (cada cena vira um valor), Ficha de Objetos/Produto ao lado da de Personagens, QA em duas camadas (nota SSIM + checagem visual por critérios), áudio separado (ambiente/efeitos/falas/música/locução) e montagem por script testado, com volume final em −14 LUFS.
> Uso: cole tudo numa conversa nova do seu agente, com permissão para rodar comandos (precisa do ffmpeg) e acesso ao seu gerador. Preencha o bloco **MEU FILME** no final.

---

Trabalhe sozinho do começo ao fim, sem me fazer perguntas no meio. Decida como um diretor e registre cada decisão no arquivo de estado.

## 1. ESTADO E GERADOR
1. Crie a pasta do filme com: fichas/, frames/, cenas/, tentativas/, audio/, final/ e o arquivo storyboard_estado.json (schema em templates/storyboard_estado.schema.json, se existir).
2. Descubra as capacidades do seu gerador e grave em projeto: duração máxima do clipe, resoluções (16:9 e 9:16), se aceita imagem inicial, imagem final, imagens de referência (quantas) e se gera falas com sincronia labial. Use esta tabela de adaptação:

| Se o gerador tem… | Use para… |
|---|---|
| imagem inicial (image-to-video) | começar cada cena no frame certo (obrigatório) |
| imagens de referência / "ingredients" / "elements" | anexar a ficha de personagens e de objetos em toda cena |
| imagem inicial + final | transições controladas e cenas de ação em 2 partes |
| clipes mais longos (10–15 s) | 1 ação grande por clipe; senão divida a ação em 2 cenas |
| geração de falas | falas curtas entre aspas com quem diz; se não tiver, grave a voz à parte e mixe na montagem |

3. Atualize o estado ANTES e DEPOIS de cada geração (status, tentativas, arquivo, último frame, proxima_acao). Grave de forma segura (escreve num .tmp e renomeia).

## 2. ROTEIRO COM ESTRUTURA (antes de qualquer imagem)
1. Reescreva a história do MEU FILME numa **Espinha da História**: "Era uma vez… Todo dia… Até que um dia… Por causa disso… Por causa disso… Até que finalmente… E desde então…".
2. Encaixe no **Círculo da História** (Dan Harmon): conforto → desejo → entra no desconhecido → se adapta → consegue → paga um preço → volta → mudou. Em filmes de 1 minuto, junte etapas; em 3+ minutos, use as 8.
3. Divida em cenas com a duração máxima do clipe do seu gerador (ex.: 8 ou 10 s). **Uma ação por cena**; uma ação grande (subir, cair, perseguição) ocupa 2 cenas. Nº de cenas = duração ÷ duração do clipe.
4. Para cada cena, escreva o **valor no início e no fim** (ex.: segurança → perigo). Cena que não vira valor é cortada ou fundida.
5. Plante e pague: tudo que for importante no final aparece antes (objeto, medo, promessa). Se houver perigo, mostre-o ao público antes dos personagens (suspense de Hitchcock: a bomba debaixo da mesa).
6. Escolha **um texto fixo de som ambiente para cada local** e use igual em todas as cenas daquele local.

## 3. FICHAS DE CONSISTÊNCIA
1. **Personagens**: aparência completa (espécie/idade, rosto, cores, roupa, acessórios) + descrição de rosto para closes. Nomes são só nomes, nunca se desenham ao pé da letra e nunca vão sozinhos no prompt.
2. **Objetos/produtos importantes**: forma, cores, detalhes que não podem mudar e o que é proibido.
3. **Bíblia de estilo**: estilo visual, paleta, luz por hora do dia, lentes, textura, proibidos.
4. Gere UMA imagem de referência com todos os personagens e objetos (corpo inteiro, de frente, rosto grande, fundo cinza liso, sem texto). Se eu der fotos (ex.: meu rosto), anexe-as e peça aquele rosto.
5. Gere a imagem de partida (1º frame) no local onde a história começa, com a referência anexada. Se alguém vai subir, pular ou voar, mostre já num lugar aberto, sem nada por cima (teto, árvores), senão o gerador apaga essas coisas no meio.

## 4. CADA CENA: CADEIA, CORTE OU PRIMEIRO/ÚLTIMO FRAME
Pense como um filme com várias câmeras: obrigatório é a consistência (cenário, personagens, roupa, objetos, luz), não um plano único.
- **CADEIA** (só quando a cena anterior acaba calma): começa EXATAMENTE no último frame anterior (ffmpeg -y -sseof -0.1 -i cenas/cXX.mp4 -frames:v 1 frames/cXX_ultimo.png).
- **CORTE DE PLANO** (quando a anterior acaba em movimento rápido, em conversas, mudança de momento, ou quando a cadeia ficaria parada): gere primeiro uma imagem nova a partir do último frame + referência, com o mesmo cenário, luz, hora, personagens, roupa, objetos e posições, só com outro enquadramento. Em conversas, close de quem fala. Em todo close, repita a descrição completa do rosto.
- **PRIMEIRO + ÚLTIMO FRAME** (se o gerador aceitar): para transições e ações em duas partes, gere o quadro final desejado e passe os dois. Use imagens parecidas; diferenças grandes viram corte.
- Nunca comece uma cena só da referência nem de uma imagem inventada do zero.

## 5. PEDIDO DE CADA CENA
Redimensione as imagens para o tamanho do gerador antes de anexar (em tamanho grande alguns geradores aproximam e deslocam o 1º frame). Anexe: (1) ponto de partida — "o vídeo começa EXATAMENTE nesta imagem"; (2) referência — "os personagens e os objetos são exatamente estes".
Prompt na ordem: [câmera/plano/lente] + [personagens com descrição completa] + [ação única] + [local] + [luz e estilo] + [som] + [bloco fixo] + [último segundo] + [duração e formato].
Bloco fixo: "Ninguém se transforma: cada personagem fica sempre com a mesma espécie, corpo, rosto e idade, e não aparecem personagens novas. [Objetos importantes] nunca mudam de cor nem de forma; a roupa não ganha emblemas, símbolos ou cores novas. Mesma luz, cor e exposição da imagem anexada, sem tons alaranjados. Cada marco do cenário existe uma só vez e fica sempre do mesmo lado. Som de fundo: [som fixo deste local]. Figurantes reagem ao que acontece agora. Sem texto na tela. Falas curtas em [língua], sempre com o mesmo sotaque; em cada fala diga quem fala (ex.: o caranguejo de chapéu de palha diz: "..."), cada personagem com sua voz. No último segundo, os personagens em plano médio, rosto visível, a meio de um gesto natural."
Cena sem falas: "Nesta cena ninguém fala: só som de fundo e efeitos."

## 6. QA EM DUAS CAMADAS (antes de seguir)
1. Baixe na resolução máxima (se vier miniatura < 600 px de largura, pare e me avise). Salve em tentativas/.
2. **Camada 1 — nota SSIM do 1º frame** com o ponto de partida:
   ffmpeg -i tentativas/cXX_tN.mp4 -i frames/cXX_partida.png -lavfi "[0]trim=end_frame=1,scale=256:256,format=gray[a];[1]scale=256:256,format=gray[b];[a][b]ssim" -f null -
   Abaixo de 0,85 (0,5 em ação muito rápida) = refazer.
3. **Camada 2 — olhar de diretor**: extraia frames do início, meio e fim e dê nota 0–10 a: identidade de cada personagem, objetos, luz/cor, texto indevido, gente nova, física. A nota SSIM só olha o 1º frame; o erro costuma aparecer no meio ou no fim (no vídeo do ThreatMind o caranguejo ganhou cara de gente no meio da cena e só a olhada visual pegou). Nota < 7 em qualquer critério = refazer.
4. Na refação, corrija a causa e grave no estado (ex.: "descrever o rosto em detalhe e pedir plano 3/4"). Se a correção funcionar, repita-a em todos os pedidos seguintes. Máximo 3 tentativas; depois, simplifique a ação ou troque cadeia por corte. Um erro numa cena passa para todas as seguintes.
5. Limite do gerador: pare, grave a cena e o último frame no estado e me diga. Quando eu disser "continua", leia o estado e siga sem repetir nada.

## 7. MONTAGEM
Rode, se existir: python3 scripts/montar_video.py --estado storyboard_estado.json --atualizar-estado
(o script corta arranques lentos e finais parados por medição de movimento, liga com corte seco ou fusão curta, põe cada som no tempo exato da sua imagem, mixa trilha/locução, normaliza para −14 LUFS e confere a sincronia).
Sem o script, siga as regras: 24 ou 30 fps, mesma resolução, som 48 kHz estéreo; corte o arranque lento (frames com movimento abaixo de 70% da mediana entre 1 s e 3 s, máx. 1,5 s) e o fim parado (abaixo de 50% da mediana dos últimos 3 s, máx. 1,2 s); a 1ª cena guarda o início e a última guarda o fim; fusões de 0,1 s; som com fusões de 0,6 s posicionado com adelay e misturado com amix (normalize=0), nunca acrossfade em cadeia; H.264, yuv420p, +faststart.
Antes de entregar: som e imagem com a mesma duração (< 0,1 s), nenhuma cena repetida para encher, duração bate com o nº de cenas, nada parado > 4 s. Entregue o filme, a pasta das cenas e 3 linhas: o que fez, o que mediu e o que eu devo conferir.

---

## MEU FILME (escreva aqui)
- Duração: [ex.: 1 minuto]
- Formato: [16:9 ou 9:16]
- Gerador de vídeo / imagem: [ex.: Veo 3.1 + Nano Banana | Grok Imagine | Kling]
- Estilo: [ex.: animação 3D, cores vivas]
- Língua e sotaque das falas: [ex.: português do Brasil, sotaque nordestino]
- Personagens: [NOME + aparência completa]
- Objetos importantes: [ex.: caixa de pizza kraft com laço vermelho]
- Pasta para guardar tudo: [ex.: C:\Filmes\meu_filme]
- História: [2 ou 3 frases]
