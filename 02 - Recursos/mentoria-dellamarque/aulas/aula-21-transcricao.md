# Aula 21 - Agente de Atendimento: Arquitetura e Custo da API do WhatsApp

Aula 21 - Atendimento - Agente de Atendimento
Aula do Club — https://youtu.be/3JauhQ3AtNA
Transcricao automatica (legenda do YouTube), extraida em 2026-10-21.

[00:01:02] Que [...] é essa esse barulho? Fala papai, boa tarde. E aí papaio melhor. Meu áudio tá fechado. Consegue me ouvir? Eu sim. Aí sim. Aí podear. Só tem nós dois. Só tem nós dois. Hoje é individual. E aí, conta aí como é que estão as coisas. Tranquilo. Correria como sempre. Tô em obra, tal. Aí é obra de passa. É, tô querendo botar, a gente tá querendo botar, na verdade, a gente

[00:01:43] começou a obra pensando em fazer uma área de produção, né, que o açaí a gente mesmo produz. Aí agora a gente já mudou a ideia de repente botar uma marmitaria. Aí estão vendo. Ah, maneiro. Bom com uma metaria de traz um fluxo. O pedreiro terminou essa semana aí a parte de elétrica, pintura, eu o que vou fazer aí. Pronto. E ess mais alguma coisa por dia. E essa pala da marmitaria, vocês já tem o norte, já tem alguém ajudando? Como é que tá? Não, na realidade minha esposa por muitos anos ela já trabalhou, ela já teve já não assim delivery em si, né? Ela já teve restaurante já por muitos anos.

[00:02:24] Aí ela enjoou, aí foi onde que a gente abriu o açaí. Aí agora pensando em voltar. Mas vocês estão tipo com Eita, travou. Foi eu que travou. Acho que eu que travei. Não sei. Deixa eu fazer um teste. 1 2 3 4 5 6 7 10. Não foi o Douglas L. Então enquanto ele tá lá, vamos esperando aqui a galera. Eu vou continuar e fazendo aqui o o correria, filho. Eu parei para almoçar rapidamente

[00:03:07] e agora já estamos aqui novamente. Esperar o Douglas. Ó, a gente tá aqui, ó. Responder pergunta. A Pop resolve o modelo, mas precisamos de um conector separado para WhatsApp. Pra próxima etapa, você prefere definir esse conector após uma prova técnica, cara. Vamos para os dois caminhos. Tem as duas possibilidades, tanto a API oficial quanto a evolution API. Porém, a API oficial será a principal.

[00:03:51] Caso a pessoa não tenha, ela usa a Evolution API. Dlas caiu. Enquanto isso, eu vou continuar aqui no trabalho. Beleza, turma?

[00:04:37] Ah, passamos e trf dados. Deixa eu ver. Vai definitiva da página de vendas. Checkout da nova imersal. Link produto. Funcionando com ingresso. Lotes e parcelamento VIP. Orçamento. Período da campanha. Horário de virada de lote. Sobre URL. Como estava a das campanhas anteriores? Qual era o link? Como ele era?

[00:05:21] Sobre o checkout. Isso eu coloco direto na página de vendas, não precisa se preocupar. Certo? Ah, orçamento. Qual era o orçamento por criativo? É na ação inferior. Me fala para eu entender. Nesse momento de testes e tal.

[00:06:06] período da campanha, mas que temos dentro do projeto isso sendo falado, as datas e tudo mais, inclusive as viradas de lote e tal, porém os links, o tráfego não muda em nada na virada do lote, certo? E as campanhas vão ser ver para independente do lote.

[00:06:48] Assim conseguimos manter ela ajudando Bora. Agente de atendimento atendida perficial tá rodando. Copia da página. Vamos ver. É crítico entender o fluxo. A quantidade

[00:07:28] de explicação pode cair. Eu manteri os cinco sub blocos comos claros, exemplos visuais curtos. Só dar um OK. Tá, vamos lá. Vou olhando aqui contigo, beleza? Então você começa ali. Agora

[00:08:10] você pode fazer mais, melhor e mais rápido. Eu acho que vale a gente colocar e ainda mais rápido, tá? Porque a gente dá mais destaque, tá? Eh, aá te ajuda a entender o que fazer, ajustar o seu cardápio e criar fotos e vídeos para potencializar suas vendas, tá? Acho que é isso aí. Depois tem outra parte, falta gente no cardápio ou quem chega não pede? Use as informações do iFood do seu cardápio próprio para descobrir o que precisa melhorar primeiro. Perfeito.

[00:08:55] Depois, destaque produtos, monte combos e valorize adicionais. Produtos de primeira compra, destaque. Produtos comprados juntos, novos combos. adicionais com fotos e descrições mais mais atraentes. Suas fotos viram divulgação para aquelação fotos e vídeos do produto, combo ou ofertas. Cara, sabe o que eu tô vendo? Eu tô vendo que, tipo assim, tá [...] gostei. Mas eh tá faltando a conexão entre um e outro, entendeu? Então, por exemplo, quando vem

[00:09:35] fotos e vídeos, combos ou ofertas, tipo assim, quando tá falando das fotos aí do material, é o material do que precisa ser trabalhado, entendeu? Acho que é isso, tá? Eh, vê o que que você consegue pensar ou fazer esse ajuste. E aqui eu vou fazer o seguinte. Aqui eu vou pegar aqui uma outra sessão. Eu vou usar aqui o meu chat.

[00:10:15] Vou abrir aqui o chat no padrão. Eu vou parar de gravar um pouco, né? Porque tô sozinho. Vocês estão OK? Tranquilos? Tão me ouvindo? Bom, espero que estejam me ouvindo. Se não tiver, avisa. Eu tava agilizando aqui umas paradinha enquanto você estava entrando. Douglas entrou e saiu e agora estamos nós. Deixa eu fechar algumas coisas aqui.

[00:11:06] Oi. Alô. Me escutamo.

[00:11:46] Opa, aí sim, pô. E aí, tranquilo? Como é que estão as coisas? Tranquilo. Caminhando, graças a Deus. Só procurando borracharia porque eu acabei de passar em cima de um [...] de um parafuso e eu tô com quatro pecão. [...] que pariu. Daqui a pouco eu tô na roda, [...] [...] vou te falar, tá maneiro, hein?

[00:12:33] Cara, qu bom, não sei se vai entrar geral, vocês querem trocar ideia, querem abrir aí o que que tá rolando? Quer que acelere aqui essa parte aqui do atendimento? Tá, os agentes estão trabalhando em cima do trabalho do atendimento. Me conta aí como é que vocês estão. Felipe deve est sem cabeça, né, irmão? Você tá no no [...] no trânsito com carro sem com pneu furado, fodeu, pô. E tá sem step, não? Ah, essas merdas, esses carro novo não tem step, é aqueles motorzinho. Ah, não tem step, não. É um motorzinho e um chicletinho, sei lá, um troço que você coloca no

[00:13:13] negócio, aí você tem que ficar, isso é mais para usar na viagem, né? É como eu tô aqui na cidade, eu tô, eu queria ir no borracheiro, mas não vou chegar, não vou conseguir chegar nele, não. Vou parar num que tem aqui perto da empresa mesmo, car. Pedir para ele arrumar, pô. Eu não sabia que os carros, que carro é esse que não vem com step? Eu tô por fora. Esse aqui é um Rava, o H6. E aí ele vem sem step. Sem step. Eles mandam um compressor de ar e um produto que veda o o furo. Entendi. Aí tu tu tem que catar essa [...] desse furo, vedar, botar ozinho até conseguir chegar onde tem que chegar. É exatamente.

[00:13:55] [...] que doideira. Que loucura. Com doideira. Mas tá, vou parar aqui na borracharia já. Valeu, irmão. Todo mundo me avisando que o pneu tá mo. Eu tô, tô sabendo, tô sabendo. Vou descer. Ai, [...] Tô tá [...] Eu eu vou dar um mute aqui. Tá suave, tá suave. Bom, galera, estamos aí. Então, estou com vocês. Eu tô mexendo aqui tanto,

[00:14:35] deixa eu tirar essa página aqui minha que tô criando um material de imagem, mas vocês chegaram a a mexer um pouco nesse nessa ferramenta, [...] ficou [...] Vista frontal, vista superior e ângulo de 45.

[00:15:17] Posso clicar aqui para refazer um ângulo trocar de ambiente, cara. Tem um vídeo no Instagram. Esse aqui tá só os o cara. projeto não tem ali a opção

[00:15:57] de informar e substituir pelo produto. Por exemplo, tem um vídeo que o cara tá dançando e do lado dele tem uma sacola plástica. Eu quero substituir o que tem na sacola plástica pelo produto. Ah.

[00:16:46] Produto precisa ser confundo e infinito e sem nada. Por exemplo, os gerados estão ali com uma Ah, aqui apresentação. Deixa eu ver se eu tirar isso aqui. Pô, eu tô montando aqui uma paradinha que é bem na pegada do foto rádio, sendo que feito por aqui. Olha, que aí de uma foto ele já gera três, já gera quatro,

[00:17:27] já gera uma [...] e tu paga a mesma merda. Eu só tô quieto porque eu tenho aqui, ó, a gente trabalhando nessa parte de atendimento, porque como a gente vai fazer uma pequena mudança, em vez de usar o Hermes, usar a PI própria da Openai, então tem que ajustar algumas coisas aqui do projeto. A PI vai funcionar melhor, não vai depender do RMI. Fiz uma pesquisinha para bater justamente o caminho que ia ser melhor. E aqui também a gente tá, eu vou tá

[00:18:07] deixando disponível os dois caminhos, tanto a PI oficial quanto a Evolution, porque a P oficial tá cara para [...] né? E tá tendendo a ficar mais cara ainda, porque agora ela vai começar a cobrar por envio de mensagem, independente da janela ou não, tá? Ó, isso aqui é outra parada. E não sei como é que isso vai ficar. Pode ser que inviabilize alguma coisa. Ele só vai dar uma janela de 1000 mensagens por mês, né, que eles chamam de mensagem de serviço. Depois começa a cobrar toda mensagem como se fosse

[00:18:47] utilidade. Deixa eu, deixa eu até pesquisar aqui melhor. Você já chegou a pesquisar isso a fundo? pesquisei e a partir do dia 1eo de outubro ia ser cobrado tudo, só que aí a meta meio que não voltou atrás, mas abriu essa janela de 1000 mensagens de serviço e depois da milésima começa a cobrar valor de utilidade 3 centavos. [...] por mensagem aí de volta. Ó, quero zap aí oficial do WhatsApp para atender os clientes.

[00:19:30] Sei que tem um custo de envio e agora parece que vai ter um custo de atendimento a cada mensagem enviada. Pode deixar isso. Aham. Deixa eu ver o que. E aí a bosta é que eu tinha programado, por exemplo, minha agente de atendimento para ela ficar o mais humana possível. E o humano digita aqui no que ele fala em várias bolhas. Então ele ele dá vários enters para digitar, dá gloco, né? Então, aí ficou uma merda, tipo, eu vou ter que voltar atrás nisso. Ela vai

[00:20:10] ficar com cara de atendente de a, mas vai mandar uma mensagem só em vez de mandar quatro, cinco. Uhum. Começa primeiro outubro apicial. 1000 mensagens de serviço por mês são gratuitas. Depois a cobrança por mensagem entregue. O valor é divulgado por 3 3.5. Cliente manda mensagem é gratuito. Você responde durante o atendimento. Você tem

[00:20:50] 1000 mensagens. Envio template de utilidade como confirmação de pedido, inclusive dentro das 24 horas. Envia template de marketing como promoção dá 32 centavos por mensagem. A franquia vale para mensagem de serviço não template. A janela de atendimento continua sendo 24 horas desde a última do cliente. Exemplo, um delivery comu atendimento no mês, 10 respostas suas em cada. Então, 10.000 respostas, 1000 gratuitas, 9.000 cobradas. Daí mais ou menos R$ 315

[00:21:32] de atendimento. Cara, ainda assim fica mais barato do que ter uma pagar uma atendente só para isso, né? Sim, ainda assim fica mais barato. Cada envio separado. Oi, tudo bem? Qual o seu pedido? São três mensagens. Isso vale para respostas humanas e automatizadas. Cara, a exceção disso daí é se você fizer tráfego para WhatsApp que você tem uma janela de 72 horas. Perfeito. Para poder conversar independente, né? Ei, e aí, chat, traz o seguinte pra gente também. Eh, eu sei que quando você faz campanha de tráfego pro WhatsApp, você tem uma janela maior. Felipe até falou aqui, 72 horas. Eh, essa janela de

[00:22:14] 72 horas, ainda assim eu tenho o custo de cada mensagem, né? Vamos entender isso, porque a gente tá exatamente nesse ponto de de ação, de campanha, de agente para atend para atendimento e tal. [...] e entender isso é é relevante, não dentro da janela gratuita aberta pelo anos, você não paga a meta por causa da mensagem entrega. A isenção vale para todas as categorias de mensagem, incluindo atendimento template. A própria página oficial confirma 72 horas. Para abrir essa janela, o cliente precisa mandar mensagem após clique de WhatsApp e você responder até 24 horas.

[00:22:57] Você continua pagando pelo anúncio por eventual de plataformas. A tarifa da meta, uma atualização. Fornecedores já informam que ela foi ampliada de 72 para até 7 dias, tá, cara? Eh, o que que eu quero saber de você e na verdade eu preciso até da tua ajuda. A gente tá desenvolvendo um sistema de atendimento aqui, na verdade não é um sistema, né? Um agente para atender WhatsApp simples, pro delivery, tá? Então, receber a pessoa, atender a pessoa por trás, isso aí tá sendo salvo no banco de dados. Eh, a ideia é usar realmente essa conexão via API do da API oficial, né? Não API não oficial. Eh,

[00:23:37] sendo que sempre teve essa preocupação de deixar mais humanizado, né, de de fazer o agente ali que tá atendendo falar como um humano. E normalmente o humano ele fala em blocos, né? Então, fala uma coisa, pula a linha, fala outra coisa, pula a linha. Inclusive, quando eh a gente vai receber alguma coisa de algum cliente, eh manter uma conversa, a gente até a espera um pouco antes de processar a mensagem dele para ver se vai vir alguma outra mensagem também, porque às vezes ele vai mandando a mensagem quebrada em blocos, né? Então, geralmente a gente acaba esperando ali 5 ou 10 segundos para ver se tem alguma outra mensagem que vai vir pra gente pegar, juntar tudo isso e mandar pro

[00:24:17] agente responder. Eh, e aí o agente ele também acaba seguindo esse fluxo de atendimento, ele também tende a falar como humano, porque é algo que a gente quer desenvolver. Como que tá? Bom, para isso a gente vai acabar gastando ainda mais, usando a API agora dessa forma. Eh, quando você para para ver mundo afora e tudo mais, por que que estão falando sobre prática de atendimento com o agente de IA? Ele tem que sim parecer humano, não? O que que a gente pode fazer? O que que estão fazendo? O que que tá validado? Que que você consegue me ajudar?

[00:25:08] Vamos ver que assim ainda assim é barato, né? Mas 1000 atendimentos, 10 respostas em cada um, é, manteria o tom humano e mudaria a forma de viar. Dá para ser simpático, entender mensagens picadas e conversar naturalmente usando uma única mensagem que palavra querba de linha não é um novo envio. Vocês podem preservar blocos sem criar três ou quatro balões. O que está sendo não existe uma regabilidade de quanto mais para semana mar vende? Um estudo com entrevista experimenta independente do

[00:25:48] asações mais converte em práticas úteis. Resposta curta contexto clareza sobre a função do agente, perguntas específicas e possibilidade de ajuda humana. Minha recomendação para vocês é naturalidade na linguagem, transparência na identidade e eficiência no atendimento. Como eu desenharia o atendimento de vocês? Parte: cliente envia mensagem picada, continuar grupando te responder. O agente responde um envio por resposta com pequenos parágrafos. perguntas. Pedir o próximo dado necessário, aproveitar tudo que já foi informado. Saudação. Juntar resposta útil sem o envio de só oi. Ã, mensagens adicionais. Quando houver

[00:26:29] um uma função real, foto, pagamento, atualização posterior, confirmação de pedido, mostrar resumo e pedir confirmação de concluir, problema ou pedido humano, encaminhar contexto. Por exemplo, se o cliente mondar, quero 2 x bacon, um sem cebola, entrega na freguesia. A gente pode responder em um único envio fechado, 2 x, um deles com cebola, qual é rua, endereço para conferir entrega. Continua leve, tem blocos e mostra que entendeu. Eu não transformaria economia em testão. Uma janela curta por etapa. Juntar 10 perguntas e um balão. Pode diminuir os envios. Sobe esperar 5 a 10 segundos. Agrupar a

[00:27:09] entrada faz sentido. O tempo ideal precisa ser testado no atendimento de vocês. Não encontra evidência de que vale de tal. Como configuração inicial, testaria 3 segundos sem novas mensagens antes de processar. Reinicie essa espera quando outra mensagem chegar. Um limite de 10 segundos por lote para dar uma sessão. Impacto no custo. Três balões separados, um balão com parágrafo. Acaba tendo impacto assim. 67% como validade de verdade. Perfeito. É, cara. Então é sempre tá trazendo uma resposta com o próximo passo.

[00:27:49] Vamos ver como é que vai andar isso aqui. Deixa eu ver o que que tá rodando de subagente trabalhando. Acabou. Eu, antes da gente começar aqui, eu peguei pra gente ver como é que tá o andamento do projeto aqui dessa parte de de agente de atendimento. Tava com as os documentos estavam espalhado, pô. Documento espalhado é uma merda. Então a gente acabou agrupando, ó. Agrupamos a parte de produção aqui que tá sendo testada,

[00:28:31] o que temos aqui de fundação. Então tá aqui organizado novamente porque não dá ficar bagunçado, cara. [...] isso é uma parada que eu vou vou falar para vocês, hein? de novo, busca sempre manter organizado. Eu fiz, eu fiquei usando aqui dentro do aplicativo do Codex, dentro do aplicativo do cloud e naturalmente você perde um pouco o controle dessa organização. [...] faz muita diferença essa organização, muita. Tu tá ali sabendo o que tá acontecendo, onde que salvou, o que não salvou, o que já subiu pro GitHub, o que não subiu, tá? Vamos trazer aqui, cara.

[00:29:14] Cara, vamos lá. A gente tá a gente tá montando tudo isso em código, tá? Usando API. Vamos colocar esse código na VPS. E o processinho é esse sobre a arquitetura disso, como que a gente pode organizar até mesmo em pastas, em arquivo ou como que eu posso montar essa arquitetura desse agente?

[00:29:56] organizar arquitetura. Cáo, montaria o único projeto organizado por responsabilidade com dois processos rodando na VPS, a PI que recebe os eventos e um worker que que executa o atendimento. Para esse início, isso permite crescer sem espalhar o sistema de várias peças. Vou usar Python como exemplo, mas a organização vale vale para node também. Como atendimento passa WhatsApp mensagem status API valia valida e salva evento. Tipo de evento, status atualizar entrega mensagem agendar atendimento. O que agrupa entrada e carrega o contexto. O agente interpreta e solicita as ações.

[00:30:36] Código para validar pedido e executarção. Saída, preparar e registrar resposta. WhatsApp, enviar e entregar e conseguir entrega. A PI recebe, salva, o work pensa e age. Assim, uma resposta lenta da IA não não perde o recebimento. Como eu organizaria as pastas? Cada linha com W, com a barra representa uma pasta. delivery agent, app, API, canal conversação, agente ordem, mensagem, storage, jobs. Não precisa criar todos os arquivos imediatamente. Essa é uma divisão que eu manteria. O que cada

[00:31:16] pasta faz? O orquestrador condena essas pastas. Ele não vai virar um arquivo gigantesco. A separação mais importante é a regras do negócio. A interpreta conversa e o código controla as operações. A IA interpreta conversa e o código controla as operações. Aá pode solicitar adicionar 2x. O código precisa garantir produto. Existe? Está disponível. Tem preço correto. Remover cebola. Modificação permitida. Consultar entrega. O endereço está fora. Tã. As ferramentas seriam funções específicas, como consultar cardápio, consultar entrega, atualizar carrinho,

[00:31:57] confirmar, calcular pedido e transformar. O agente solicita essas funções com dados estruturados. Ele não recebe excesso livre para executar o SQL, nem o que salva no banco, restaurante, custó, tal, tal. Como tratar de mensagens picadas, eu colocaria essa lógica em betting. Como organizar os eventos, como rodar na VPS. Cara, um ponto é o seguinte, a gente vai fazer uma versão inicial e uma versão avançada. Qual que é a diferença da versão inicial para avançada? é que a versão inicial ela não executa eh o pedido do cardápio. Então, imagina

[00:32:38] que a pessoa tá tá falando aqui. Então, a a versão inicial ela basicamente ela faz um atendimento, sim, mas toda parte do pedido ela direciona pro cardápio. Então, ela tira dúvida, ela fala sobre o produto, ela vê o que tem, o que não tem, eh dá sugestão, atende a pessoa, mas ela não realiza o pedido. o pedido ainda é feito no cardápio, tá? Então essa é a versão inicial. Depois que a gente já validou isso, aí a gente vai para uma próxima etapa que é realmente dar acesso a essas funcionalidades, né? Você até chamou aqui de ferramenta como atualizar um carrinho, calcular o total, enfim,

[00:33:18] confirmar um pedido, né? Agora, o transferir para humano vale, o consultar o cardápio eh vale. A gente só tem que entender como que como que faz isso, tá? Mas eu tô te trazendo aqui um pouco mais para você sacar. E a gente precisa ter um lugar de ajuste humano. Como assim? [...] um lugar onde eu vou ajustar ali o system prompt desse agente, né? Eu vou ajustar o tom que ele fala, a forma como fala. eh como que ele se comunica. Eh, e a gente tem que ter um lugar também que é como se fosse regras,

[00:33:59] que são coisas que já aconteceram antes. Então, toda vez que ele for executar algo, antes, ele dá uma lida nessas regras e aí depois ele avança para executar, sabe? Porque ele tem ali regras do que do que fazer ou como fazer, enfim. Eh, e como a gente tá falando de API, então o a o a própria PIN, ela ela acaba tendo um ID de sessão para cada conversa, não tem? Então, às vezes a gente ter isso em contexto acaba ajudando, né? E uma outra coisa que é uma outra camada que a gente pode colocar e isso na próxima versão, na

[00:34:39] versão mais completa, é justamente dele pegar o entendimento do que tem sobre esse comprador já dentro da plataforma. Então, além do que ele tem de sessão, então tô começando uma sessão com Douglas. [...] beleza. Esse número do Douglas, ele já tá cadastrado como cliente? Deixa eu dar uma olhada para entender o que que tem ele de cliente. [...] entendi. Show de bola. Agora vou iniciar o atendimento porque eu já entendi o contexto normal do Douglas. O que que é o contexto normal do Douglas? Geralmente, pô, se ele já fez um pedido, quantos pedidos ele fez, que produto ele comprou, então aí é é um outro acesso, sabe?

[00:35:25] Feito dela, revisei, encadei visão, estratégia, tática, plano, estado e painel. A direção atual ficou registrada. Serviço próprio, VPS usando API, Openai. Meta oficial como canal próprio, evolut para quem não tiver oficial. Atendente diretor separado com permissões e e ações controladas pelo backend. Histórico e conhecimento do supabase e do aluno com orçamento explícito. Preservei os contatos e relases hérmes como legada. Os aceites antigos ficaram separados das provas. A revisão independente. Tá, cara. O que que eu quero? Eu quero criar duas versões. Eu não sei se você já tem aí uma versão onde o agente onde não tem

[00:36:06] o diretor, por exemplo, e o a gente não tem a capacidade de de executar um pedido, implementar um pedido sem, quer dizer, da pessoa se virar sozinha, perdão, de pegar o que a pessoa tá falando e jogar isso dentro da plataforma, né, da plataforma de pedidos, imputar o pedido. O que a gente tem nessa primeira versão é um atendente sem o diretor, ele tem sim a capacidade de buscar coisas que tem dentro da dentro da plataforma ali dentro do cardápio, mas ele não realiza o pedido. A realização do pedido, ele acaba

[00:36:46] passando o link pra pessoa pedir, entendeu? H, que que você acha disso? Já tava com isso previsto? Não, porque a gente consegue criar uma versão que libera logo pra galera e uma outra que ela acaba tendo um pouco mais de perigo, mas é a gente refina antes de liberar. Então, pensa, por exemplo, a versão inicial não precisaria ter um super base. Ele pode ter ali, sei lá, uma parte um um documento de banco de dados, sei lá, alguma coisa mais simplificada, você entende? Ai, agora sim são duas versões do mesmo

[00:37:27] jeito com capacidade diferente, estrutura de atendimento e performa e atendimento permanece. Vocês habilitam novas ferramentas conforme validam um produto. Eu ajustaria a arquitetura anterior. Ã, capacidade de dúvida. Sim, sim, sim. Encaminhar. Encaminhar pro cardápio. Sim. Transferir para o mano. Sim. Ajustar um comportamento e regra. Sim. Manter o contexto da conversa, sim. Consultar históricos de compras, depois montar carrinho, não. Sim. Confirmar pedido não. E sim. Na inicial, as ferramentas de realizar pedido nem devem estar disponíveis para Iar. Isso precisa ser uma restrição de código, além de instrução do prompt. Separar comportamento, regra e

[00:38:08] informação. Essas três coisas merecem lugares próprios. Então, tem a camada de comportamento, identidade, tom e forma de conversa. Seja informal, breve, use poucos emojis, as regras, condutas e procedimentos, quando não conseguir verificar a disponibilidade, blá blá blá, e informações de restaurante, dados atos para responder. Isso evita colocar tudo em um sistema prop gigante, preço e disponibilidade da vir da fonte show. O lugar de ajuste humano, eu criei um painel administrativo simples na versão inicial, comportamentos, regras, restaurantes, testes, conversar com uma versão de rascunho antes de publicar. As configurações ficam no banco, mudar o tom e tal. Como funcionam as regras que

[00:38:49] surgem de situações anteriores? Se derida, organizaria cada etapa como nome, quadro, conduta. Sim. Tá, cara. Vamos fazer o seguinte, eu já tô com um projeto eh que eu tô rascunhando isso e sendo que ele eu tô com agente que tá trabalhando aqui dentro comigo na minha VPS. Enfim, você aqui comigo, eh, passou mais do que só arquitetura. A gente acabou entendendo a situação do que tá tendo no WhatsApp. Eh, você montou para mim uma arquitetura entendendo e até mesmo estilo de comunicação, eh, de custo. Você viu como

[00:39:31] que montaria o sistema, o fluxo do sistema com worker e a e toda a parte de organização de pastas e o que tem que tem cada pastas, o que cada parte acaba fazendo. Eh, você viu sobre a parte de salvamento de banco. Ah, a gente acabou passando para você também sobre essas duas versões, uma versão inicial, uma versão mais avançada. Então assim, você consegue montar um briefing bem completo, um documento completo, quase que um PRD para eu enviar pro meu agente, para ele dar uma olhada do que a gente conversou, do que você tá trazendo para mim, porque já tem coisa acontecendo lá para ele ver

[00:40:13] como que ele adapta isso, como que ele implementa, o que que tá faltando, o que não tá faltando, o que tá errado, o que tá certo, que aí esse documento completo você pode trazer para mim markal que eu já mando para ele, mas eu gostei muito da forma como você organizou aqui essa arquitetura. Cara, esse esses agentes agora tão muito fortes, né, cara? Ã, então vamos embora. Faz sentido. Vou encaminhar pro link sem pedir. Tava previsto. Vamos organizar sim. Capacidade de ajudar a escolher, consultar preços, realizar pedido da plataforma. Diretor não. Melhorar regras

[00:40:53] pelo histórico. Atualização manual propostas avançadas. Armazenamento SK local pode continuar local. Usou para base. V10 SK Lite V2. Tamb já tá próximo. Conversa, conhece o negócio, encaminha sem diretor integrado. Mas a diferença importante hoje ele usa catálogo carregado nos documentos. A consulta ao cardápio da plataforma em tempo real ainda precisa existir implementada. Cara, pensa o seguinte. Eh, tu consegue fazer um teste? Bom, eu não sei se a gente tem nenhuma conexão aqui com cardápio web pra gente fazer essa busca. Eu acho que eu consigo catar um MCP aqui rapidinho paraa gente testar, porque a

[00:41:34] gente tem que ver qual é o tempo mais ou menos que demora nessa busca, nessa consulta da plataforma, porque dependendo de como for, em vez dessa consulta ser literalmente em tempo real, a gente pode fazer com que, sei lá, eh, uma vez por dia e criado um documento de um Jzon, sabe, com o que tem lá de produto, eh, entender quais são os produtos, a categoria descrição, preços adicionais, enfim. E aí o agente, em vez dele consultar toda vez eh a plataforma, ele consulta ali esse arquivo, entendeu? E aí todo dia ao iniciar a operação é

[00:42:14] atualizado aquele arquivo. Mas aí vai depender. A gente tem que entender o quanto isso ajuda com custo e o quanto isso ajuda com processo a mais, rotina a mais para ser executada e quanto que isso acaba ajudando a respeito de velocidade, sabe? E outra coisa, eu tava já organizando um pouco a arquitetura com uma outra conversa do chat. Eh, lógico que ele tem uma visão mais limitada do que você porque não conhece o projeto, mas eu vou trazer aqui para você ver mais ou menos, entender se faz sentido com o que a gente tá fazendo, se tem algum ponto que ele trouxe que você não tava olhando, eh se o que a gente já

[00:42:56] tem tá melhor. E aí é a gente mantendo isso organizado, é documentação alinhada, congruente. Aí a gente volta pro processo de execução. Pronto. Vamos ver aqui. Vou mandar o brief completo em MarkD com duas versões, arquitetura e tal. Pererê. Então ele vai montar esse briefing aqui. Então assim, olha, uma uma forma de uso para vocês pegarem que eu tenho tem me ajudado bastante a ter mais velocidade é quando eu tô em modo conversa, eu uso o baixo,

[00:43:38] médio, tá? Quando eu começo a entrar no modo de planejamento, aí eu começo a botar aqui um modo alto, um extra alto, porque aí ele ele organiza melhor o pensamento. Se eu boto o modo extra alto numa conversa, [...] demora para [...] para responder. Ô Deli, deixa eu tirar uma dúvida. Por exemplo, numa skill, que óbvio, skill é um processo que tem lá os seus passo a passo, tudo para fazer uma leitura de, sei lá, do financeiro, aí ele puxa os dados todos do meu cardap e tal, usar o médio também dá ou não? Porque, tipo, é um passo a passo bem delimitado.

[00:44:18] Dá, dá. O negócio é o seguinte, o que você vai ter que ver é o tamanho dos passos, é a quantidade de espaço de passos que tem. Porque o que que quando eu coloco aqui um um um leve, um médio, um alto, um extra alto, o que que acaba acontecendo? É meio que ele tá escrevendo a saída e depois que ele escreve a saída, ele para e fala: "Porra, mas calma aí, deixa eu dar uma olhada lá na skill se realmente tá assim". Aí quanto mais passos você tem, mais complexo acaba sendo o processo. Então, muit das vezes, [...] com o médio você vai conseguir fazer muita coisa, cara. O médium já é [...]

[00:44:58] O médio já é [...] O leve já é [...] Então assim, a não ser que você esteja fazendo um trabalho que tem muito processo, muito processo, muita etapa e aí pode correr o risco dele pular alguma das etapas, aí você coloca ali um processo mais alto, um extra alto. Cara, o máximo, irmão, o máximo só se você for montar, sei lá, alguma coisa, sei lá, algum código, alguma programação diferente e tal. Normalmente nem tem nem tem a possibilidade de usar o máximo, entendeu? Assim, não tem não tem a necessidade. Possibilidade tem, né? Mas não tem necessidade, cara. Ó, se a gente for puxar aqui, por exemplo, VBMAR, ó, aqui

[00:45:38] abrir um próprio chat, cara, tu consegue trazer para mim os principais modelos que tiveram em gerações da Open. Aí, ó, vou botar no no no leve ainda. Vou botar rápido, mais rápido, cara. O o chatpt ele tá mudando o o o sistema de cota, sabia? O uso vai cair pela metade. Agora

[00:46:20] o uso do chatpt, por exemplo, eu pago o plano de 1000, né? Acho que eu pago o plano de 1000. Cadê planos? plano de patronamento. Ó, eu tô nesse plano aqui de de 200. Agora tem o plano de 500, [...] Agora tem um plano de 500, né? Que ele acaba tendo um uso um pouco maior. É, a grande diferença dele é só mais uso e tem uma um ponto de velocidade que ele consegue ser mais rápido ainda. Esse acaba pagando mais por isso. O meu é de 200, mas caiu pela metade o o

[00:47:01] a capacidade, né? o o os tokens em si, mas tá, [...] mas tá muito mais eficiente. Ó, vamos pegar aqui os os principais, ó. O principal é o 4o. 4 foi Vamos embora. Desses aí, desses modelos, quais são os principais? Se eu não me engano, o 4o foi um muito forte, sem ser o mini, né? Ã, o GPT5 também. Agora a gente acaba tendo o 6.1. Me me traz assim, sei lá, o top cinco eh que teve assim no tempo que ficou, sei

[00:47:41] lá, que ficou no top de linha na sua época. Cara, o negócio é tão dinâmico, meo. Olha quantos modelos já lançaram. A gente a gente a gente acompanha modelo pon1, pon3.5. É doideira. O GPT veio 5.1, 5.2, 5.3, 5.4, 5.5. Cara, ó, o GPT4O foi um dos grandes destaques da época. Pensando nos cinco, teve 3.5, 4, 4, o 5 e o 6 Astra. O GPT um só 6.1 só é o destaque atual,

[00:48:21] cara. O que que eu quero? provavelmente deve ter bentch e que todos eles chegaram a passar, deve ter alguma certa pontuação ou tipo de trabalho, enfim, eh, você consegue pontuar cada um deles, colocar uma tabelinha aqui, mostrando a pontuação ou em estrelas mesmo que cada um teve, eh, e colocando todos eles na capacidade máxima, tá? Então, tipo, sei que tinha alguns que nem tinham muito modelos de raciocínio, né, igual a gente tem hoje, mas pode considerar como se todos tivessem na capacidade máxima e coloca eles comparado com o GPT 6.1 Sol

[00:49:03] no mínimo pra gente ver, ó. Tá, eu tô usando aqui o leve, ó. Vamos ver. Vou procurar a conexão que já temos. Não encontrei MCP do cardápio AB configurado. Aí podemos ver o cardápio tamis. Estamos essa aí como de teste. Se conseguir acesso responder pergunta. Não encontrei CP eh MCP do cardápio web. Podemos usar o cardápio do Tam Piloto. Pô, Douglas, se tu tiver aí eh acesso do teu cardápio web, tu conseguiu me passar no WhatsApp

[00:49:45] só para eu fazer essa conexão aqui, senão a gente vai sem conseguir consultar o catálogo público do T Exponente Ponte usando a própria página. Retornou de Zon, cerca de 400, primeira chamada. Vou usar esse cardápio como primeira amostra, medir a leitura. Isso mede a consulta pública. O MCP autenticado ainda precisa ser conectado para medir esse caminho. Cara, tô buscando essa parte de MCP e configuração tal. Por enquanto vai pelo caminho de buscar via web, igual está fazendo.

[00:50:26] O ponto é entender que tem adicionais, que tem áreas de entrega, os produtos, categorias, descrições. Tem que ter, tem que ter algo que consiga fazer essa extração completa. [...] aqui eu tô no extra alto, não tinha nem reparado, por isso tá demorando ele para [...] aqui. Vamos ver aqui que que se ele trouxe um documento pra gente.

[00:51:06] Aí, ó, trouxe um documento. E aí é aquilo, ó. Quando eu tô trabalhando no alto, quando eu vou gerar uma documentação ou algo, aí eu acabo puxando, por exemplo, para um auto PRB, briefing, tal, destinatário, objetivo. Olha aqui, quando eu coloco no alto, olha como é que ele ele detalha muito. Olha, na minha conversa inteira não teve esse nível de detalhe, tá vendo? Então aqui ele acaba detalhando muito, muito. Conversa sobre comportamento, tá trazendo fonte, referência. Então ele acabando aqui, eu já mando esse documento para ele. Perfeito. Sigo pela letra pública, pela leitura pública

[00:51:48] web. Cara, eu vou tirar esse aqui do extra alto, vou deixar aqui no médio, senão fodeu. Isso é um erro meu aqui, assim, eh, eu como usava muito cloud, eu já tava é engraçado, né, cara? Porque você se habitua a plataforma que você tá usando. Então assim, essa plataforma do cloud, deixa eu ver aqui, meu fone. A plataforma do cloud, eh, cara, eu já tava muito acostumado com o que cada modelo faz, o que que eu consigo usar, o que que ele é bom, o que que ele é ruim. E aí eu me coloquei para usar o Codex. Então são o quê?

[00:52:28] Deixa eu ver aqui meu uso, ó. Meu meu uso análise 30 dias. Subagente desconhecido. Tarefa. Eu uso subergente para [...] Tá vendo? O custo caiu muito também, né? É assim, é, por mais que eu esteja usando para [...] ainda, ele gasta menos, gasta bem menos. aqui não tava separado.

[00:53:08] Deixa eu ver anteriormente. Júlio. É, então aqui, ó, junho. Usei um pouco em julho, mas eu comecei mais usar agora em agosto. Então, agosto e setembro foi quando eu comecei a usar mais do que o Cloud. Cláudio, tô usando bem pouquinho e só por causa dos modelos novos. Então assim, um erro muito grande meu aqui era, por exemplo, lá no cloud eu usava muito, ó, modelo alto, extra alto, máximo, direto.

[00:53:48] Poucas vezes eu usava médio, [...] baixo nunca. E com o GPT, eu entendi que o GPT ele é mais assertivo, ele demora para ali o [...] ele demora mais. Tanto que esse plano de 500 que eles estão lançando lá, ó, 2500 conto, quase três pau. Três pau, né? Porque imposto tudo dá dá uns três pau. Eh, eles estão dando muito vantagem porque você consegue usar, sei lá, acho que três vezes mais rápido. Ele consegue ser muito mais veloz. Mas o formato aqui, o modelo que você seleciona, [...] muda tudo. Muda tudo na na IA. Então, quando que você vai usar o modelo mais alto aqui de

[00:54:28] raciocínio? Quando você for tirar uma conversa, que uma resenha, peguei essa resenha que eu comecei e transformar isso numa documentação para um próximo passo, né? Então aqui, ó, aí veio objetivo desse repasso que eu tô buscando, como interpretar, plá blá blá, piriri. Aí ele vem completíssimo, né? Ó, ele tá lá mandando bala. Tem aqui um plano que ele seguiu resultados, subir agente trabalhando. E aí, para vocês entenderem o meu uso aqui também, ó, eu quando eu tenho meus suagentes, ó, eles funcionam no Luna. Então, eu tenho a minha sessão principal que eu trabalho no Sol, mas o meu

[00:55:10] subgente geralmente eu coloco no Luna. Tanto que quando para para ver o meu uso, ó, de novo, eu vou vir aqui pro meu uso, ó. Deixa eu ver se eu consigo mostrar aqui por modelo, ó. Você vai ver. Cadê? Agora tá aparecendo muito mais o sol. Sol 5.6. Sol. Poxa, é que o Luna, por mais que você manda muito, ele gasta pouco. Eu uso mais o Luna do que o Sol, né? O Sol é o que eu uso como principal de orquestração.

[00:55:50] O Terra não usa nunca. E o Luna tá dando aqui o 5.6, mas na verdade é que a gente usa mais aqui até o seis, né? Ó, tanto que aqui era o modelo anterior e aqui agora quando eu paro para ver esse essas últimas datas, cinco e seis estamos usando muito, ó. Ó, 7% do Luna, 8% do Luna. Tá vendo? Já esse 5.6, então já praticamente cortamos de vez. Mas quando eu venho aqui para baixo, ó, volume de mensagem enviada, histórico do plano por modelo, por modelo,

[00:56:30] sei lá, 30 dias. Aqui, volume de mensagem. Ótimo. Aqui por modelo 30 dias, ó. Quando para para ver aqui volume de mensagens, eu tenho aqui, olha, primeiro Luna, ó. Eu tenho muito mais mensagem sendo enviada pro Luna. Aqui eu acabo tendo aqui um meio a meio. Luna de novo, ó. Luna. Luna, Luna. Luna, Luna, Luna, Luna, Luna, Luna, Luna, Luna. E aí só dá Luna.

[00:57:13] Usando muito Luna. Então eu coloco ele para sabe que hoje não tá nem porque eu não abri nenhuma conversa com ele, né? Mas eu uso bastante dessa forma aqui como subreagente. E deixa eu ver se dá para ver aqui. Olha como que eu gasto para vocês entender. Cadê os principais chats que eu gastei de limite? Hum. habilidade. [...] aqui não aparece,

[00:57:53] mas eu eu uso bastante assim, eu tenho uma uma sessão sessão trabalho no sol, ele vai criando subagentes para executar coisas. Então, por exemplo, aqui, engraçado que aquele mesmo que tá buscando, deixa eu ver se aparece alguma outra execução, ele abre um suagente, ele cria um esse suagente e bota ele para executar. E aí todos eles, ó, no Luna. Então com isso aí, tipo, eu dou uma economizada, melhor o uso de tokens, né? Economizo um pouco, ainda consigo usar o melhor modelo para orquestrar e os outros para ir executando. Então aqui ele tá vendo aqui como é que

[00:58:34] busca. Já vou colocar já esse essa documentação aqui ali. Deixa eu já baixar. Já vou baixar, vou colocar aqui na mesa mesmo para ele ao terminar eu já mandar. Vocês estão tão usando o GPT, cara? Quem tiver usando GPT, teve mais coisas que eles atualizaram aqui na plataforma em si, que ajuda, né? ser mais rápido. Eu acabo tendo aqui, [...] um

[00:59:17] uma plataforma aqui para eu fazer site, né? Então eu consigo ver a parte de site, eu consigo abrir aqui também uma um rascunho, coisa que, pô, para mim faz a diferença do [...] Aquela página aqui, ó, página é agente de WhatsApp. Ah, aqui eu quero tacar uma imagem, então quero gerar uma imagem. OK. um robô de WhatsApp eh em pixel art. E aí você joga a imagem para cá. Ah, eu quero aqui criar uma visualização interativa. Quero mostrar o fluxo de trabalho

[01:00:01] do WhatsApp e do Word. Deixa eu catar aqui que ali a mulher, ele tinha me mandado um negocinho bonitinho, né? Ó, aqui esse aqui, ó. Vou copiar como podem animada, é claro. E dá para ir aquela colando na porrada de coisa instrução da gente igual go no not, né?

[01:00:41] Destaque o [...] Show de bola. Ó, aí é bonitinho. Robozinho de atendente do WhatsApp, pixel art, tá vendo? Então é legal que você consegue estar agora criando várias paradinhas aqui, documentando aqui do lado bonitinho. Subente foi a gente atendimento aqui. A gente tá usando, ó, 5.6 Luna. Agora a gente já pode usar o 6 Luna. Tá

[01:01:21] melhor do que o 5.6. Ver aqui como é que ficou. É aqui. Eu tô aguardando. Tem que vir para cá, pro lado. Isso aqui é a página de venda nossa. Vamos jogar para cá para não atrapalhar a galera.

[01:02:46] Nada aqui ainda. Então, como tentar trabalhando, esse aqui a gente puxou, esse aqui trabalhando, né? Ah, uma outra parada da maneira para vocês, sempre que vocês estiverem trabalhando com um agente, por exemplo, eh, e aí pode ser, ó, vou até renomear aqui, olha, não vou nem renomear, não. Pode ser, por exemplo, isso acontece comigo direto. Eu tô, por exemplo, eu tô nesse agente aqui, tô nessa sessão, cara. E essa sessão aqui para mim foi bem legal porque eu tava arrumando uma forma de colocar

[01:03:28] eh um agente aqui cuidado de fazer a parte visual de publicação de carrossel, enfim, né? Então eu acabei dando para ele aqui algumas coisas para ele fazer e aí eu vim refinando na conversa. Então eu passei a conversa inteira aqui refinando. Então no início ele tava me entregando coisas assim e eu vim explicando, falando, tá tal tal tal, eu tava levantando e eh direcionando até o ponto que chegou dele começar a entender mais ou menos o tipo de coisa que eu queria, né? E aí eu trouxe cor, trouxe formas, então ele acabou refinando ainda mais. Então a gente começou a chegar dentro de um ponto onde eu queria. Ó, ó

[01:04:10] aqui o tipo de material visual, [...] maneiro, né? Ó, se você for olhar isso daqui, comparar com a primeira coisa que ele me trouxe, visualmente falando, né? [...] é, é bem diferente, ó. Tá vendo? Ainda [...] tá perfeito, lindo e maravilhoso. Com certeza não. Sempre tem coisa para ajudar, né? Para ajustar, ó, proposta, enfim. E aí eu tô nessa, eu tô pedindo aqui para ele para ele me ajudar, montar, organizar e tal. Então, show. Então, visualmente eu consegui avançar com ele. Então, ele tava preparado aqui para

[01:04:54] atuar para criar os carrossetes para mim. Então, eu venho, trago, boto e segue o baile, né? Porém, o que que rolou aqui? Eu tinha um outro trabalho para executar também visual que eu queria testar. E eu falo: "Pô, mas se eu mandar para ele, ele vai perder o contexto." Aí que tu faz, tu vem aqui na resposta dele, ó, e bota aqui em ramificar em um novo chat. E aí, o que que eu faço? Eu meio que eu duplico essa conversa. Então, eu consigo ter o meu que eu tava usando já e continuar aqui um outro lado de conversa. [...] eu uso muito isso. Então, pô, tô trabalhando lá com tô tô fazendo, tô com um agente definindo o tráfego pago, pô. Show de bola. Aí agora chegou o momento em de fazer a página.

[01:05:36] Aí o que que eu faço? Eu vou lá e crio uma ramificação. E aí eu acabo pegando o contexto que ele já tinha. Você pode compactar se quiser ou continuar direto e aí ele já vem meio que vai pré-contextualizado em cima do trabalho que tava sendo feito. Entenderam? Bom, acho que acho que sim. Acho que sim. Tá. Eh, pô, isso foi ótimo, pô. Isso daqui, por exemplo, eu tô querendo botar uma sessão na nossa página e a sessão tava muito texto. Eu falei: "Cara, tá muito texto, eu preciso deixar alguma coisa com visual melhor por que faça mais

[01:06:16] sentido com visual. Pô, trouxe aí, ficou isso tudo você tá fazendo no próprio site do GPT, você não tá fazendo no Codex, né?" É, mas cara, mas vou te falar, é porque agora com a última atualização o o chatpt ele meio que virou o codex já. Hum. Eu não tava sabendo não. Eu vou começar a sinalpt essa semana. Ele meio que virou o Codex, tá vendo? Se tu for ver aqui, por exemplo, eu tô no aplicativo e vou abrir aqui o aplicativo do Codex, ó, mesma merda, tá? Inclusive as sessões eu vejo por ali. É porque muit das vezes, como eu tô trabalhando uma sessão em um lugar, eu vou, abro outro e faço em outro lugar e tal. E aqui, aí, por exemplo, eu tô montando uma página aqui, por exemplo, tô

[01:06:57] montando a página. O que que acaba acontecendo com a página? Deixa eu, deixa eu minimizar isso aqui. O naturalmente ela fica muito texto, então por mais que você queira colocar eh blocos de imagem, ele fica [...] não fica muito legal. Eu eu pelo menos, eu não tenho muita visualização. Aí que que que eu faço agora? Eu eu pré-separo bloco. Então, tipo, eu construo os blocos em cima dessa separação dos blocos. Aí depois eu escrevo a copy. Então, aqui, por exemplo, ó. Então, aqui eu escrevi os blocos. Aqui eu determinei quais são os blocos que que tem que ter

[01:07:37] no bloco um, no bloco dois, bloco três, o que vai ter, o que não vai ter e o [...] e pereré. Aí no outro que aí eu tava aqui nesse, isso aqui aconteceu, tá? Exatamente isso. Deixa eu ver se aparece aqui alguma coisa mostrando isso. Mas, por exemplo, eu tava aqui trabalhando na estratégia da campanha. Então, eu tava numa sessão montando a estratégia. Aí depois que eu montei a estratégia, ah, cara, já vai, já vou emendar logo pra página. Aí eu emendei pra página. Depois eu cheguei numa parte que é o seguinte, cara, eu tenho que tá montando a COP dessa página. E se eu for montar a COP junto com a parte visual que eu vou arrumando, fodeu. Porque até porque hoje, gente, vocês sabem bem, né, cara?

[01:08:17] A gente a gente vai fazendo tantas coisas ao mesmo tempo que ele demora e a gente tem que esperar ele terminar, né? Não tem jeito. E aí nessa eu criei um fork, vim aqui, olha, ó, ramificar em um novo chat. ramifiquei. E aí eu peguei esse novo chat para escrever a cópia. E aí nessa que eu escrevi a copia, por exemplo, ó, aqui tá a copy desse bloco, [...] Aí tu vê fica tipo um textão feio do [...] e tal. Aí eu acabei usando ali o outro agente, [...] para trazer e peguei a cópia e joguei para cá e falei para ele: "Cara, bota essa [...] visual para mim aí, como é que fica melhor?"

[01:08:57] Então ele acaba deixando [...] ainda melhor, né? Pode é que as imagens estão ruim para [...] mas tá tudo bem. As imagens que tá usando, mas ele consegue pegar aquilo e e tornar melhor. E aí quando eu vou criar algo, aí eu peço para ele criar em torno disso. Quer ver? Ó, vou dar um exemplo aqui, cara. Faz o seguinte, agora que tem a COP e o visual, eu posso criar, ó. Muito bem, ó. Vou vir aqui, vou até fazer igual igual eu tava mostrando para vocês, ó. Então, vamos botar aqui que eu vou botar aqui, vou renomear aqui, olha. Criar blocos

[01:09:41] ã da página. Então, vou usar aqui para me dar ideias de bloco da página. Então, show de bola, ó. Vou botar aqui em cima, criar blocos da página e posso vir aqui, ó, ramificar em um novo chat. Então, aqui ele abriu o novo chat, cara. Agora faz o seguinte, cria um HTML justamente com essa pegada que tu montou e que seja possível eu substituir as fotos que aparecem.

[01:10:26] E aí eu não preciso usar nenhum pesado, vou deixar aqui. Posso usar o próprio leve, que já é surreal. Eu vou botar o o médio e vou botar aqui com velocidade mais rápida. E aqui, vamos ver, ó. E aqui ele tá trabalhando. [...] que hou parar. Mas ele vai salvando, tipo, as coisas nos seus arquivos, igualzinho. Era para salvar, né? Então, aí aqui, por exemplo, eu consigo abrir ele pelo meu computador também, ó. Eu troco aqui de codex para chat. Olha, tá vendo aqui em cima, ó? Eu vou fingir que eu tô vendo, mas é porque eu tô dirigindo, tá? Então assim, lá em cima do Acredito que tá aí, lá em cima do lado esquerdo tem um

[01:11:06] negocinho que eu tipo sub troco de de codex pra chat e aí eu posso realmente abrir aquela conversa. Sim. E vamos dizer que eu não documentei nada, vamos dizer que eu não salvei, eu só tô na conversa. Eu falo para ele, cara, salva no meu computador, ele salva ou salva na minha VPS, ele salva. Aham. Entendeu? Entendi. Nossa, cara, o de falando de ferramenta, né, de de o chat EPT, ele é ele tá bom, que era uma coisa que eu sentia do cloud Code. O Cloud Code ele, como ferramenta era boa, sabe? Agora o

[01:11:46] [...] o shortpt ele tá tá incrível, cara. Aqui eu pedi para ele fazer uma busca desse tempo e ele tá tá lá segurando. Pode dei mole ter colocado no alto. Ele tava no extra alto até, não tava nem só no alto. E aí demora mesmo. Ó, vamos voltar aqui. Vou criar o HTML para secular para para celular. sequência visual. Vou usar os sites para montar prévia, vou entregar o HTML e blé blé blé. E ele usa as skills também. Então você pode tem, tu pode instalar as skills que você tem normalmente.

[01:12:33] E aqui aquele flowzinho, né? [...] aí ó, cara. Flor, é muito prático. Eu tô fazendo uma página agora que tá estamos saindo do laranja para indo pro para um para esse tom aqui meio azul, meio verde. Cara, eu só falei, irmão, troca a [...] da iluminação lá. Ele trocou lá, ó. Tipo, isso aqui é o poder do dele. Eu fico, eu fico bobo cada vez. E aqui essa parte do da da dos vídeos, vocês chegaram a usar a parada do vídeo? Nem fizeram, né? Essa semana não tive tempo para isso não. Tá corrido para [...] né, papai?

[01:13:15] Mas tá aqui o o link tá salvo aqui para poder acessar. Eu tentei usar, não gostei não. Hã, do vídeo não conseguiu sair não. Ah, não, não. Mas do que que que tu não gostou? enrolado. Você colocava um vídeo lá, aliás, colocava as fotos, preparava tudo, dava tudo errado. Eu não tinha mexer com isso agora, não. Vou resolver outra coisa aqui. Aí eu tava vendo outras coisas lá das campanhas lá e eu fui terminar minhas as campanhas da semana. E aí, como as campanhas de tráfego? Não, não, disparo. Aí tem também a só o o feed do Instagram mesmo, uns

[01:13:56] instros também. Tava fazendo tudo junto. Legal, legal. Esse aqui dos vídeos é novo, né, cara? Então é, é, eu acredito que tem que dar uma parada melhor e tal para poder aprimorar isso aí. É, esse do vídeo aqui sai, só dá um trabalhinho, mas sai. Mas se parar para pensar que a gente fez isso com, sei lá, quatro prompt. É, exatamente. E aqui parar dar uma atenção a mais é capaz de fazer um troço da hora. Mais da hora. É, não. Eu, eu tô me colocando nessa

[01:14:36] situação aqui porque eu vou vou vender uma imersão ensinando a mexer nessa [...] né? Então, vou ter que fazer aqui pelo menos uns aqui e botar para rodar. Mas mexendo no no na ferramenta de criação, né, do do do que seria o o tipo vídeo ou então fazer o vídeo mesmo, criar realmente o o a cópia do vídeo, é, entendeu? Criar a própria cópia do vídeo, entendeu? Então é que acaba que a gente quando a gente faz, a gente quer complicar o negócio inteiro, quer mudar a pessoa, quer mudar o cara, quer mudar pereré, né? a gente acaba querendo mudar tudo, mas ó, esse motion aqui

[01:15:18] e é, se vocês não não usaram, tipo assim, cara, usem um pouco para explorar. Eu quero mudar o mot para produto. Penso o seguinte, eu não quero substituir a pessoa e sim o produto que aparece. com a pessoa, entende? E aí fica eh relativamente simples. Deixa eu até catar aqui um também. Eu quero até catar que eu tenho até que fazer um vídeo

[01:15:58] mesmo para aproveitar que vocês estão aqui, vão até catar um vídeo desse. Deixa eu fechar nove. Ah. Copo da felicidade. Ч.

[01:17:09] Tem pouca curtidinha, né? Tem como eu filtrar essa [...] aqui? Os melhores é pouco. Como que eu cato aqui os melhores vídeos de copo da felicidade? Ó. Is aqui é com isso daí é iá nervosa, né? É. Opa. Aqui, ó.

[01:17:53] Eu gosto desses aqui, ó, de gente comenda. Bora com Nossa, esse é muito bom, cara. Isso aí, aqueles copo de açaí aí. Aí, ó, vamos baixar. Quero baixar esse vídeo aqui. Oi, tá top.

[01:18:40] Para baixar tem que clicar no anúncio, né? Tem que baixar. Vou até jogar aqui para mim. referência copo da felicidade. Tá, deixa eu ver a foto do copo da felicidade que a gente tem aqui, ó. Eu tenho uma foto, ó. É esse aqui. Eu quero usar esse daqui.

[01:19:26] Salvar a imagem. Como copo da felicidade. Eu preciso fazer um vídeo. Vamos ver se eu consigo. Até porque eu vou show de bola. Vamos embora lá no flow. Cadê? Vamos ver primeiro aqui o assunto principal. Assunto principal da fazenda. Estação trouxe adicionais com preços, regras. Já uma entrega tem limitação importante. A página calculadora coberta preço. Tá, tá se virando aí

[01:20:09] a foto. Já peguei. Vai para lá. Sai daqui. Ofant flow production motion lab. seu produto. Imagem enviar mesa. Isso. É, não tá saindo a foto. Ah, cena com modelo com movimento. Vou enviar o vídeo. Referência do copo

[01:20:50] da felicidade. Direito de uso. Concordo. Eu quero, ó, só aqui, ó. Só até aqui. Vou botar aqui, ó. E 5 segundos. É só esse pedacinho aqui. Tá bom. Vamos

[01:21:30] trabalhar aqui mais 5 segundos. 5 segundos de vídeo. Precisa de muito mais do que isso não.

[01:22:16] Vou tá aqui. Vamos carregar.

[01:23:23] integrando produto. Um negócio aqui que eu já vi. Se eu quiser ficar mexendo aqui, aí fodeu, não

[01:24:03] rola. Tem que ficar quieto. Perfício textura integrada no produto na cena do modelo.

[01:24:59] ver esse vídeo e aqui. Ah, agora foi. Fiz o teste, validei o extrator reutilizável. No caso, a consulta 159 msundos. É isso. Mesmo no local com arquitetura C extração 23 categorias, 45 produtos, 31 grupos adicionais, 79 opções distintas. Se ganha da consulta ainda. Nossa, esse é muito bom. Que que houve? Esse ganha da consulta ainda não tem problema da resposta. Nossa, esse é muito bom.

[01:25:54] É, fez um aqui, trocou geral. Tem ajuste para fazer. Tem ajuste para fazer. Vocês estão vendo? Nossa, esse é muito bom. Cara, cara, então eu acabei de fazer um teste, uma geração. O que que eu reparei, por exemplo, que no caso aqui é um produto

[01:26:35] que ele tá comendo, né? Então isso aqui é muito voltado para produtos de comida. Então, estamos falando aí para doce, hambúrguer, pizza, marmita, refeição. Então, um dos pontos importantes é o seguinte, é entender essa essa física da comida, é entender essa dinâmica da comida. Então, por exemplo, eu tenho um vídeo que é de referência de uma pessoa comendo um copo da felicidade, tá? Então, naturalmente, ele dá uma colherada ali dentro e a partir do momento que dá colherada, o que que acontece? o copo interno ele fica com menos produto, né? Então aquela colerada ela ela ocupa um espaço ali, né? Então

[01:27:18] eh quando eu fui gerar o vídeo, o que que aconteceu? Eh ele deu essa colerirada, mas a física ficou estranha, o copo ainda ficou ainda ficou vazio, ainda ficou cheio dentro, sabe? Então é é entender essa previsão de física. E você acabou me dando ali um modelo, por exemplo, que nem tu falou que tem o modelo flash, mas tem algum modelo que eu tem alguma forma que eu possa, por exemplo, selecionar um outro modelo? Vamos dizer o seguinte, pô, eu gerei a imagem, eu gerei esse vídeo com flash, pô, eu achei que ficou interessante, pô. Eu clico ali para gerar, talvez com, então, tipo, eu primeiro gero para eu clico para gerar um rascunho e ver como

[01:27:58] fica. E aí, se eu gostei do rascunho ou o rascunho acabou trazendo um ou outro problema, eu posso clicar para gerar uma versão final, por exemplo. E aí essa versão final, sim, ela acaba tendo o eh mais qualidade como um todo. Então, vê o que que é possível. [...] eu eu eu achei [...] gente, pelo amor de Deus. Não sei vocês. Então, realmente ele pegou o produto. Nossa, esse é muito bom.

[01:28:46] Nossa, esse é muito bom, cara. Eu gostei. A tem engenheiro de promos para incluir instruções explícitas de preservação de volume. Agora é instruído entender ações como colherada, mordida. Tá vendo, Carlos? Aí é de boa. Se a gente vem aqui, ó, dando umas, ó, vem trazendo, falando o que quer, o que não quer. Ó, vou botar para fazer outro. Esse copo, aquele vídeo, nem esse eu trocar. Esse aqui que é o vídeo original.

[01:29:27] Esse aqui gerar a versão final. E ele acabou colocando um outro aqui. Detalhe do modelo, alta qualidade cinematográfica, tal, tal, tal, 3.1 pereré até 10 segundos, outro até 8 segundos. Deu um erro aqui. Vamos ver. E aqui a gente pode continuar

[01:30:09] o ganho da consulta ainda não mede tempo total da resposta na economia de toques. A entrega parcial a página calculada e coberta não significa entrar em qualquer lugar, mas também 12 produtos sem inscrição na própria fonte. Minha recomendação provisória é avaliar catálogo local com autorização automática consulta direta. Perfeito. A pesa ficou conectada ao projeto. Quando trouxe arquitetura, comparo com esses. Ah, o MCP do CW foi pra casa do [...] Acho que o caminho nosso é esse aí mesmo, de buscar cartalogar

[01:30:50] e depois o agente tem isso como consulta e acaba fazendo esse processo diariamente, sempre buscando atualizações ou mudanças. E sobre o documento vou trazer aqui agora. Primeiro leia e me fala o que acha. Eu já botei o documento aqui e use pasta PRD. Tá aqui.

[01:31:30] Eu vou botar no médio mesmo, mas vou botar com uma velocidadezinha aqui. Quando que vence o meu? Tem tempo. Ah, vamos ver. Geralmente ocorre quando servidores de estão so altíssima demanda passando por manutenção para resolver isso mais flexibilidade do produto fescente melhorias. Tá apemorada sugar

[01:32:21] aqui ultra rápido.

[01:33:22] Olhe perder primeiro comparar com B principalmente um atualização no catálogo devolitura cara documento. Faz sentido ajudar bastante fechar a primeiração se inscreveu três requisitos e testes na arquitetura já temos a proposta sentar aliada atende consulta cadastra comenda caminha o link tem mais capacidade gostei especialmente que a verdade não tem criação de pedido e tal tal tal ele trouxe alguns pontos importantes para detalhar melhor mensagens explicadas concorrência atendimento,

[01:34:02] recuperação, esquisitão. Bom, seor que temos não comprova essa operação pelo WhatsApp já tá pronta eu faria quase ajuste no documento de adotá-lo. Deixar explícito V diretor preservar a base node simplifica a estrutura. Não vejo motivo para trocar para pipo nem tomar sua vez obrigatório. Minha proposta continua sendo o serviço próprio PSar diretamente para cá logo. Esse aqui é muito bom.

[01:34:52] Esse aqui é muito bom. Olha, já gostei. E eu girei sim ultra rápido. Deixa eu botar esse aqui de alta qualidade. Deixa eu ver se de alta qualidade ri era. É, esse aqui não roda. Vamos ver esse video light. Então,

[01:35:35] esse de alta qualidade não roda. Ah, eu acho que para isso teria que usar aquele Rigs Field. Motor selecionando agora. Parece que somente esse homem 1.1 rola. os outros toda hora dá erro de conexão.

[01:36:21] Especificar atualização de ar no canal.

[01:38:24] Logo restrito. Migsfield não banana duis. 1. Já tem isso.

[01:39:14] [...] acabou de lançar. Será que é por causa disso?

[01:40:08] E aí, ó, lançou. agora com a gente aqui ao vivo. Não, no banana 2.1.

[01:40:48] Deixa eu ver se muda. Да.

[01:42:16] Pô, acabou de falar que era de graça para testar.

[01:43:45] 55% off 29 créditos, 30 free, 10 não sei o que lá. Isso anual, a gente muda pro mensal, vai lá pra casa do [...] Ó, esse outro aqui é o dobro.

[01:44:25] Porém, me dá o triplo. 7 dias ilimitado. Não, não era essa ofertal. É R 1000. É 1000 coisas para gerar um objeto swap. Adicionar mídia referência do copo. 5 segundos.

[01:45:12] 42. Se eu jogar a imagem. Show de bola. Qualidade 66.

[01:46:35] Quero ver como é que vai ficar essa [...] aqui. Cara, essa ferramenta aqui eu sou doido para assinar, mas já assinei uma vez e aí eu me senti enganado, porque na página falava uma parada, depois eu vi era outra, tipo aqui, [...] você tem acesso ilimitado, aí eu peguei logo o plano carado, [...] Então vai pro carão, vou fazer vídeo infinito, [...] Mas quando eu vi era ilimitada por sete dias, eu falei: "Vai tomar no cu". Então não é ilimitada. Eu me senti enganada, cancelei. Mas eu sou doido para assinar essa ferramenta aqui de novo, porque ela ela para essa parte de vídeo e ela tem conexão com MCP, né? Então,

[01:47:16] né? No banana. Vamos ver como é que ficou lá. Mesma merda. Gerou bem. Não mudou nada não. Deixa eu abrir um outro para esse. Mudou nada. Um pouco mais natural. Essa aqui com a luz mudou só a iluminação. É, esse daqui foi que eu tinha feito antes e esses aqui foi os que eu fiz agora com esse nano banana 2.1. É [...] nenhuma diferente. Esse daqui sai ou não sai? Demora, hein?

[01:48:00] Já vi que para mostrar isso com a galera, né? Eu vou ter que começar já mostrando o vídeo, deixando o vídeo fazendo e depois a gente volta. Deixa eu duplicar aqui MCP.

[01:49:05] preço mesmo. Tirando plão de 200 créditos. Isso aqui é nada, dura [...] nenhuma. 30 gerações grátis, 10 gerações grátis, duas gerações

[01:49:45] grátis. Modelo limitado. Nano banana 2 7 dias limitado. Ainda assim tá mais barato que o editor. Marque o que interessa. Integrar o projeto e fechar ponto principal confirmado os documentos exigem diretor e supabas na primeira liberação.

[01:50:26] Preservar vou usar verificação de corrência está definida essa inquid de capacidade. Estão materializando o contrato critério e validação. Ele será testado sem chamar os modelos de me atual perd já foi incorporado ao contrato preparado a V1. Também tô verificando os cuidados de um código integração foi aprovada. A primeira entrega foi choc documental. Contrato que atual implementação integrada WhatsApp real. Tá tá avançando quanto tá gastando 87.

[01:51:06] Social mídia Talking Avatar UGC. Sem imagem do Nano Banana dá 220 créditos, 980 créditos. MC C.

[01:51:55] $ créditos por vídeos. 70 vídeos. Dá 980 créditos. Yeah.

[01:52:41] Dá para pegar esse plano de 50, hein? [...] saiu hoje isso tem que gravar rápido. O meu do flow ficou mais rápida.

[01:53:47] Não vai não. Só o Flash. Então a gente entendeu que dos modelos ele usa um. Ô, e aí vem o ponto, por exemplo, Dougler tá aí. Dougler, tu pagaria ã 50. Faço 55 convite. Vou fazer 30. Vamos lá. 490

[01:54:35] contto. Se alguém te cobrasse 250 conto para te para fazer 30 vídeos, tu pagaria? Acho que é muito carão. Só 30. R$ 250, 30 vídeos. Não, perguntando só para só para entender mesmo. Tu acha caro? Eu acho. Eu acho que que sim, pô. R$ 10 por vídeo. Isso. Pensando que, pô, pensando em tráfego pago, seria um vídeo por dia praticamente, né, no Instagram, né?

[01:55:16] É. Poste todo dia R$ 10 por vídeo. Tu acha caro? Eu acho que sim, Dela. Eu não sei, eu nunca pesquisei preço de vídeo, né? A gente olhando mais ou menos pelo preço que da foto, sai um pouquinho. Tanto que vídeo ele também é mais Quanto em média me cobram? para fazer 30 vídeos de 5 segundos. Um videomaker e tal,

[01:55:59] me traz eh variações de nível profissional. Vou botar aqui no no rápido só para ter ideia. Eu quero saber quanto que custa, que é claro que aí não, tipo, R$ 10 pro vídeo só paga o custo. Ah, vá que vender R$ 30, R$ 40 por vídeo. 30 vídeos. Nossa, esse é muito bom. R$ 1500 a R$ 3.000.

[01:57:19] Dá nem para pausar essa [...] Nossa, esse é muito boca, ó, que tá botando aqui como se fosse tipo uns três pau. 1500 a 3.000. Iniciante te cobraria 20 a 50 por vídeo. Edição simples, modelo pronto, texto e música. O intermediário 1500 a 3.000. Especialista 7.500. Como referência concreta, encontrei um editor de vídeo anunciando R$ 65 por vídeo em um estúdio cobrando 200 por rio

[01:58:01] avulso. É que não é caro não. Olhando assim, [...] só não entrega esse, né? Botei para fazer esse teste aqui, mas muito demorado. Esse aqui já foi. Vamos ver como é que tá aqui.

[01:58:43] Testes do catálogo. de preservação do último arquivo. Mudança. A lacuna de entrega começa explícita não tem uma tabela completa. A revisão depende contas falhas de teste iniciar não combado pode válido. [...] tá demorando hoje esse esse trabalho aqui do nosso gente, hein? [...] que o pariu.

[02:01:21] E é esse daqui. Olha, eu acho que eu vou assinar essa [...] aqui. Que que esse não banana não faz? Esse Rigfield aí foi o que eu vi todo

[02:02:01] mundo falando de criação de víde e tal. É, cara, isso daqui é [...] Eu só acho caro, mas mas quer dizer, é caro até a gente usar, né? Até tem a necessidade, tipo, parando para ver R$ 250, não é? para fazer 50 vídeos. É foto. Nego fala que é de Nego fala que é de graça, né? Mas não é de graça não. Não é de graça não, pô. Acho que falam que é de graça, não sei quê. Não, tanto que eu fui, eu falei tipo assim que eu fico puto com essa empresa aqui que uma vida eu for assinar aí tinha lá irmão, tô assino plano no áudio, não sei que nada, [...] que tu

[02:02:41] tem tipo uso ilimitado. Eu falei ih, irmão, ilimitada. Limitado é o que eu mais quero, [...] Quando eu fui ver, meu irmão, era limitado por uma semana. Eu falei: "Ah, vai tomar no cu". Aí é [...] pô. Eu paguei pro carão. E ó, mas não tem nenhuma, não tem nenhuma cota gratuita para teste? Nada. Ó, se tu for botar aqui, não se assina nada anual aqui assim, né, hoje em dia, né? Vamos tudo, tudo a gente joga pro mensal. Ó, se tu for pegar aqui para ver o mais baratinho aqui, esses aqui nem dá para fazer nada. Isso aqui é só para fazer foto. Para fazer foto eu uso lá o gratuito. Então

[02:03:22] aqui que pega aqui dá para fazer 11 vídeos, [...] Muito caro. E mesmo assim videozinho meio, não é nem os modelos [...] que fazem vídeo. Aqui é o 2.0 [...] é o 2. É o 2.5. Enfim, ó, o mais barato aqui é 50. Mais barato, ó. Dá para fazer 22 vídeos de 1080. Cling faz 100 e tantos vídeos. É que

[02:04:02] varia, dependendo do modelo que você usar, gasta mais, outro gasta menos. F de Sora. Ó, Vio 3.1, 62 vídeos. Ah, dependendo do modelo, dá para fazer bastante vídeo. Lip, será que não tem nenhuma ferramenta open source que separe só o uso dos modelos? Não, cara, eu acho que sei lá. Acho que não,

[02:04:44] porque o porque a capacidade de computação o computador tem que ter para poder fazer geração de vídeo e imagem é alta para [...] É, é alto. Então, tipo, até o computador normal eu acho que nem nem rende isso, nem funciona assim. E o [...] do Google aqui é que ele trabalha quando ele quer, né? Então eu tô tentando aqui fazer uma geração com vídeo diferente, mas com modelo diferente, ó. Vio 3.1

[02:05:24] quality. Vamos ver se tem isso aqui. Olha, 3.1, ó. Viu? 3.1. Fest. Fest. Só tenho fest. Então nem dá. 16 créditos, 4 segundos. Não preciso de mat 4 segundos, não. Vio 3.1 1080 F. Eu tô querendo só usar o basiquinho mesmo. 3.1 Lite nem aparece.

[02:06:04] Light. Não tem nem aqui, nem aparece. Não é isso que atrapalha. Agente trabalhando. Vou revisar. Companha de catálogo foi incorporado a projeto. Vou registrar o fechamento.

[02:06:53] Essa [...] tá no tá fazendo a imagem. Isso aqui tá para entregar o vídeo. Achei como a gente botou no gratuito.

[02:07:38] Ó, tem a PI dele aqui, ó. Mas eu acho que não, cara. Trabalho aí.

[02:08:29] 4 1,70 por segundo. R$ 10. Aqui, Lucas até perguntou, ó. Ele tem aqui a PI, ele tem API aqui. Tu paga por uso.

[02:09:12] Ele mesmo, o próprio Rickfield. Ó, esse aqui que eu quero usar. Objeto Swap. Emotion Transfer. É, vi um vídeo falando desse Gjudon ontem também. É que é isso que troca, né? Troca o a pessoa, troca o negócio. É, o cara falando que ele criou um criou um personagem no Rio Field e aí usou o Gjut para ele, tipo assim, ele ele fazer o movimento e uma coisa assim, sei lá. Uhum. É tanto vídeo que parece toda hora já

[02:09:53] gravando a pi muito louco, parece muito real. É, pô, tem um que eu acompanho que a Bárbara fica falando: "Pô, tá vendo de novo o dedão? Que ele parece um dedão, o cara já viu?" Com certeza eu vou abrir aqui, ele vai aparecer para mim. Vi hoje um do Johnny Bravo, só parece musculação. Cadê? Cadê maluco, cadê? Cadê?

[02:10:36] Ó, olha esses aqui, ó. Bizar. Tem muito desses maluco aqui. Olha, é esse cabelinho bizarro. É muito. Tá vendo? É, já é eu esses dois da esquerda ali, ó. O lour. Esse aqui aparece direto. Esse aí do dedão.

[02:11:18] Monday. 20 million 20 million Cara, tá muito real

[02:12:01] paradas estão muito real, né? Se não fosse esses cabelos muito escrotos, quê? Canal real. Se não fosse esses cabelos muito escrotos, ia ficar mais difícil de identificar. Pô, eu vou te falar, teve um que eu vi, meu irmão, que é essa pegada desses desses malucos. Olha aí, pô. O cabelo escroto que entrega, né, cara?

[02:12:41] Mas acho que ao mesmo tempo é o que faz as pessoas assistir, que você bate que [...] é essa? É porque tem a estranheza, né? Uhum. Pô, mas tá muito real. É muito real. Deixa eu ver se eu acho aqui o que eu tava vendo. Tá vendo a hora que tava almoçando. Eu sou gorda. Deixa ver se aparece. Não vai aparecer agora.

[02:13:24] aqui. Salmos. Olha isso aqui. Que doideira. E ele cria um pessoal diferente, né, cara? Pessoal é diferente. Botou um gordinho

[02:14:06] fortão com uma orelha de elfo, [...] com cabelo grande. [...] Eu acho que tá [...] demais isso, pô. Botei para fazer aqui um videozinho aqui nesse pra gente não tá indo não. Por incrível que pareça, o do Flow ele, ó. Esse aqui é muito bom.

[02:14:48] Nossa, esse aqui, esse aqui é muito bom. Nossa, esse aqui, cara, esse aqui de graça, né? Esse aqui sai de graça pra gente, mas também não já é bom. Eu quero gerar um no outro. Que que eu mudar ali, né? Então os três copos iguais, né? Quê? Os três copos estão iguais. É, acabou que eu coloquei um copo e mandei substituir tudo, né? Eu quero,

[02:15:30] vou até botar aqui, cara. Coloca um campo que eu possa dar alguma orientação, tipo um prompt. Sei que já tenho o promprão, mas

[02:16:29] Mas eu já acho que já fica doideira. Nossa, esse aqui, esse aqui é muito bom. Nossa, como TV agora. Por que que eu tô não tô podendo fazer nesses aqui que é sacanagem? Acabou, graças a Deus. Integrei o projeto, avancei na implementação. Visão estratégia de estratado painel. Agora segue na mesma. Atendente comercial, catálogo, encaminhamento humano, sem diretor, pedido superabase fechei o contrato com incorporei os componentes.

[02:17:11] 20 testes locais passaram com revisão bloqueante. Ele valida compar mudança. registrada completar BF por sequência

[02:17:54] Pô, fiquei interessado por essa fala dessa PI aqui. Eu quero entender como é que funciona. Não.

[02:19:32] dólares. Aí, Lucas, esse daqui que tem esse fall aqui, ele era um outro lugar, acho que de pegar API de pagar por uso. Что?

[02:20:35] É, acho que é recente que lançou essa PI, ó. Hã, modelos. Esse aqui do Genjutson, né? Esse aqui é de vídeo, mas não traduz essa [...] não. Pedi influenciador

[02:21:16] 0.50 por men por imagem. Pode gerar por aqui mais modelos. Veja,

[02:21:59] por segundo que cobra, pai. E workflow. Foto de produto, foto de anúncio, game judson, marketplace, design.

[02:22:43] Era foto seu produto. O promp imagem. Pronto. M. a definição da avião fechada. Componentes úteis comprovados e parte do código pronto. Ainda falta montar e

[02:23:23] provar o produto integrado VPS do aluno. Retrato atual, desculpe, arquitetura. Catálogo. Open aí o orçamento. Para completar V1, montar base VPS. Você vou de independente. Configurações segredo. Light antes precisamos configurar número canal credencial orçamento.

[02:31:29] Cara, eu vou investigar mais dessa parada aqui, porque eu acho que isso aqui vai, isso aqui é caro, hein? Que que isso aqui é 40 centavos?

[02:33:35] Ponto estranhe. Nossa, esse aqui do vídeo eu desisti. Vamos ter que fazer aqui no flow mesmo.

[02:35:00] deixa eu avisar aqui o a gente fez o teste lá na no site que eu tinha mandado semana passada. E aí agora o que que eu vou botar para fazer aqui? Ele já já tá liberando. Colocar no meu WhatsApp para atender vocês como se fosse lá do Douglas, como se fosse o Tames a saír. Então vou mandar o número para vocês, que é o número que eu já tenho conectado a PI oficial. Eh, ele tá configurando aqui só pra gente fazer esse uso agora, então, no meu WhatsApp, tá? E aí eu vou mandar lá no grupo logo quando ele finalizar essa essa etapa

[02:35:42] aqui. Então, a gente já manda no grupo o número e aí vocês falam pelo WhatsApp porque ele vai responder pelo meu número mesmo, tá? Aí falta falta o quê? Pra gente finalizar esse teste final. Cara, é agora é só tipo assim, se jogar pro WhatsApp, fazer o teste pelo WhatsApp e aí depois, tipo, validou, vocês instalam, entendeu? Aí já libera essa primeira versão que é versão que não necessariamente ele vai fazer o pedido lá no cardápio, né, que é a versão que o atendente fala,

[02:36:22] tira dúvidas e tal. E aí, eh, e é isso, demorou. E aí depois que vocês já estão usando esse, aí a gente coloca aquele para fazer pedido, porque o de fazer pedido é um pouco mais perigoso. A gente vai ter que definir mais coisas, mas já andou bem. Então, aqui do meu lado, ó, ó, a base na VPS já tá. A parte de controle de conversa, guardar mensagem, agrupar, a gente já tem. Eu só vou criar uma separada aqui desse para que seja fácil de vocês instalarem também. O, a parte de conhecimento e configuração a gente já tá puxando, a

[02:37:03] gente já consegue puxar catálogo, botar para atualizar todo dia o que que tem dentro desse catálogo ali, para a gente saber responder em cima do que tem do catálogo. Ah, o as pessoas que vão ter acesso são vocês, somente a galera que é do club vai ter acesso a esse número liberado. Eh, o WhatsApp, eu já tenho o meu WhatsApp ali conectado, então agora fazer essa integração com o meu WhatsApp, que é o número que eu tenho de oficial, sem ser o meu número pessoal. E aí, nessa versão já vai est funcionando o atendimento e esse direcionamento pro humano. Então, se alguém precisar falar com o humano e vai apitar o meu telefone e vamos fazer esse teste eh pelo WhatsApp mesmo e aí a gente vai

[02:37:43] conseguir identificar o que que tem de problema, o que que tá acontecendo, como que tá fluindo no WhatsApp em si, tudo certinho. Aí semana que vem vocês têm um pacote que aí vocês instalam esse pacote e aí vocês acabam tendo a gente atendendo para vocês, tá? Então, já botei aqui para ele ver o número, para ele já começar a fazer essa configuração aqui para mim. Show. Sobre o vídeo, cara, a gente já viu que dá para fazer os vídeos aqui dentro do flow. Eh, tá funcionando legal, não é [...] [...] Meio maravilha, porque a gente não consegue ter as melhores capacidades aqui. O modelo com mais capacidade, por parecer ele tá funciona.

[02:38:23] O modelo com mais capacidade tem demanda, então vai depender de demanda. Aqui no caso a gente não quer ficar dependendo de demanda. E aí, de qualquer forma, eu também vou fazer uns testes desse game jutso aqui. Eh, vou ver se eu assino esse API, essa API aqui para fazer esses vídeos de swap, né? Então aqui eu, por exemplo, até vou vou buscar entender melhor como que eu que eu vou fazer esse aqui, ó, de restilizar. Objeto swap. Vou até abrir a documentação e motion transfer. Vou até abrir a

[02:39:03] documentação pro pra gente buscar aqui entender, porque isso aqui me interessa. Essa parte de API aqui da gente entender como é que funciona o uso. Demorou. Então é isso, rapaziada. Ah, então já já tá liberado. Eu mando para vocês a mensagem do pelo WhatsApp lá falando, tá liberado para vocês chamarem. Eh, de vídeo também já mandei a ferramenta e tamos junto. Demorou. Boa semana para geral e valeu.

[02:39:45] Tá gravando, tá gravando. Não fodeu.
