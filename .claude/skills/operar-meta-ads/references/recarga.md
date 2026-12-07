# Pagamento da conta de anuncios e recarga por Pix

SE a skill esta estudando ou entrevistando um cliente, OU a rotina de recarga ou a conferencia de um Pix disparou, OU o integrante pediu um Pix ou perguntou de uma cobranca:
  aplicar este roteiro
SENAO:
  nenhuma acao necessaria

Conta pre-paga para quando o saldo acaba, e o cliente fica sem anuncio. Por isso o pagamento faz parte do trabalho de trafego [Della].

Requisito [Della, 30-11-2026]: para gerar o codigo do Pix, o navegador do integrante precisa estar aberto e logado na conta da Meta. Isso esta aceito. Dizer isso ao integrante no cadastro: no dia do Pix o navegador precisa estar aberto.

## Descobrir a forma de pagamento

```
ler a conta (regras-de-trafego.md, secao 10b): pre-paga (saldo escrito na forma de pagamento) → sugerir "pix" e confirmar (pode ser boleto)
cartao cadastrado → sugerir "cartao"
a conexao so diz que ha pagamento → perguntar ao integrante
nunca ler, copiar ou gravar numero de cartao
```

Grava em `dados.json`:

```
pagamento = { "forma": "pix" | "cartao" | "boleto" | "nao_informado", "dias_do_mes": [], "dias_cobertos": 21, "ultimo_valor": 0, "navegador_autorizado": false,
              "aviso": { "canal": "whatsapp_cliente" | "so_integrante", "destino": "", "envio_autorizado": false },
              "ultimo_aviso": null, "rotina": null, "cobranca": null }
rotina = null, ou { "nome": "", "criada_em": null, "verificada_em": null, "dispensada_em": null }
```

`rotina` guarda o sim do integrante para a recarga deste cliente. `cobranca` nasce quando ha Pix a receber; a forma dela esta em "Ciclo do Pix".

## Perguntas (so quando a forma e pix ou boleto), uma por vez

```
1. em que dias do mes o cliente recarrega (sugerir dois dias com cerca de 15 dias entre eles, ou o historico da conta)
SE a forma e pix:
  2. quem recebe o codigo e por onde: o cliente no WhatsApp, ou so o integrante; SE for o cliente, pedir e confirmar o numero ou o grupo e gravar em aviso.destino (nao usar o WhatsApp de pedidos sem ele confirmar)
  3. SE o agente tem WhatsApp conectado e o canal e o cliente: "posso enviar o codigo sozinho e, se nao pagar, cobrar uma vez por dia ate o pagamento entrar?" → envio_autorizado so com sim claro
  4. avisar: "no dia do Pix o seu navegador precisa estar aberto e logado, porque o codigo sai por ele"
     e perguntar: "posso abrir a cobranca da conta no seu navegador para ler o saldo e gerar o Pix?" → navegador_autorizado so com sim claro
SE a forma e boleto:
  nao perguntar sobre envio: cliente de boleto nao recebe mensagem de pagamento do pacote (aviso.canal = "so_integrante")
  perguntar: "posso abrir a cobranca da conta no seu navegador para ler o saldo?" → navegador_autorizado so com sim claro
```

O valor nao e pergunta: sai da regra abaixo. Explicar a regra ao integrante em uma frase.

## Cliente de boleto: so aviso ao integrante

Boleto nao e Pix: mandar um codigo a quem paga por boleto gera pagamento em dobro ou errado [padrao Claudio].

```
SE pagamento.forma = "boleto":
  nunca gerar nem mandar Pix, nunca abrir cobranca, nunca mandar mensagem de pagamento ao cliente [padrao Claudio]
  no dia combinado, com o saldo zerado ou cobrindo menos de 7 dias → avisar SO o integrante: saldo, dias que cobre e o valor sugerido pela regra
  SE sobrou cobranca aberta de quando a forma era pix → nao cobrar; pedir que o integrante confirme ou cancele
SENAO:
  seguir
```

## Valor do Pix: sempre 21 dias [Della, 30-11-2026]

O Pix sai a cada quinzena e cobre 21 dias. Por que: se o cliente atrasar, a conta ainda tem folga e nao para. Descontar o que ja esta na conta e leitura do pacote [padrao Claudio]: sem o desconto, o dinheiro se acumula a cada quinzena.

```
diaria = verba.mensal / 30
alvo = diaria x pagamento.dias_cobertos (padrao 21)
valor do Pix = alvo - saldo disponivel na conta, arredondado para cima ate o real inteiro
SE o valor for zero ou negativo:
  sem cobranca aberta → nao gerar; registrar "saldo cobre os 21 dias"
  com cobranca aberta e entrada confirmada (secao "Quando a cobranca fecha") → fechar como paga
  com cobranca aberta e sem entrada confirmada → nao cobrar; avisar o integrante para confirmar ou cancelar [padrao Claudio]
SE a tela da Meta exigir um minimo maior:
  em conversa → mostrar o minimo ao integrante e usar o que ele confirmar
  em rotina → usar o minimo da tela e avisar o integrante [padrao Claudio]
SE a conexao nao leu o saldo E ha navegador autorizado → ler o saldo na tela de cobranca da conta
SE mesmo assim o saldo nao foi lido:
  em conversa → pedir o saldo ao integrante
  em rotina → nao gerar; avisar o integrante
SE o integrante pedir outro valor → mostrar o valor da regra, registrar o motivo dele e usar o dele
o valor nunca muda verba.mensal: quem se ajusta a verba e o Pix
gravar pagamento.ultimo_valor quando o codigo for gerado
exemplo inventado: verba R$ 3.000 → alvo R$ 2.100; com R$ 600 na conta, o Pix e R$ 1.500
```

## Gerar o Pix pelo navegador [testado 30-11-2026]

SE pagamento.forma = "pix" E o navegador do integrante esta aberto, logado e autorizado:
  seguir os passos abaixo
SENAO SE a forma e boleto:
  nao gerar (secao "Cliente de boleto")
SENAO:
  nao ha codigo: avisar o integrante no mesmo dia para abrir o navegador (ou gerar e colar o codigo ele mesmo)

```
1. abrir a cobranca da conta: https://business.facebook.com/billing_hub/accounts/details?asset_id=<id numerico da conta>
2. SE a Meta pedir confirmacao de identidade (chave de acesso, senha, codigo) → parar e pedir ao integrante que confirme; o agente nunca confirma
3. conferir o nome da conta na tela e o saldo; "Adicionar saldo"
4. escolher "Outra", digitar o valor, marcar PIX, "Avancar" (a tela demora alguns segundos)
5. conferir na tela: nome e id da conta, valor e validade do codigo
6. "Copiar codigo"; ler o texto copiado; ele comeca com 000201
7. conferir os 4 ultimos caracteres (verificacao CRC16 do Pix); falhou → gerar de novo
8. fechar a janela; nunca pagar; nunca adicionar cartao ou outra forma de pagamento
```

Valor: sempre pela secao "Valor do Pix: sempre 21 dias", calculado na hora de gerar.
Antes de qualquer envio: ler a conversa do destino.
  SE ha comprovante do valor em aberto → nao cobrar; conferir o saldo e avisar o integrante
  SE ja saiu hoje mensagem de Pix ou de cobranca (do pacote ou de uma pessoa) → nao mandar outra hoje
Mensagem em tres partes: contexto com valor e validade; o codigo sozinho; pedido de comprovante.
Dizer a situacao no presente: "a conta esta sem saldo", nao "ficou sem saldo" [Della, 30-11].
Depois de enviar: conferir no destino que as tres partes chegaram e que o codigo esta identico.
SE o agente nao tem WhatsApp, ou nao consegue ler a conversa do destino → nao enviar; avisar o integrante com a mensagem pronta para ele mandar a mao.
A conexao (MCP ou API) nao tem ferramenta que gere o Pix da Meta; o codigo sai pelo navegador do integrante (requisito).
Nunca inventar, completar ou reaproveitar codigo antigo (vencido, substituido ou de cobranca ja fechada); nunca digitar senha; o agente nunca paga.

Nota: a busca de 30-11-2026 nao achou ferramenta no MCP nem endpoint documentado na API para gerar o Pix. Por isso o navegador e requisito.

## Ciclo do Pix: gerou, mandou, conferiu, cobrou ate pagar [Della, 30-11-2026]

Gerar o codigo nao resolve a recarga: o dinheiro precisa entrar. Por isso todo Pix gerado abre uma cobranca no caso, e ela so fecha depois do pagamento [Della, 30-11-2026]. O ciclo anda sozinho depois do sim dado uma vez [Della, 30-11-2026]; o que ainda depende da pessoa esta em "Excecoes".

```
vale so para pagamento.forma = "pix"
"avisar o integrante":
  em conversa → dizer na conversa
  em rotina → constar em "Avisos" do resumo final e no historico.md do cliente (a proxima conversa mostra)
horario comercial = 8h as 18h, de segunda a sabado, no fuso do config.json [padrao Claudio]
toda mensagem ao cliente respeita o horario comercial, inclusive a de nova data [padrao Claudio]
  unica excecao: em conversa, o codigo recem-gerado, com o sim do integrante na hora, pode sair [padrao Claudio]
```

### Enviar na mesma passada [Della, 30-11-2026]

```
SE em rotina E agora esta fora do horario comercial:
  nao gerar agora (o codigo ficaria parado): abrir a cobranca com gerado_em = null (ou, se ja ha cobranca aberta, preencher nova_data_pendente) e avisar o integrante
  a primeira passada dentro do horario gera e manda [padrao Claudio]
SENAO SE o codigo foi gerado e conferido:
  montar a mensagem curta: cliente, valor, validade, para quantos dias o saldo da, codigo
  abrir ou atualizar a cobranca (abaixo) antes de enviar
  enviar agora, na mesma passada:
    SE modo conversa → mostrar a mensagem antes e esperar o sim
    SENAO SE WhatsApp conectado E canal = "whatsapp_cliente" E envio_autorizado E destino preenchido e confirmado E dentro do horario comercial → enviar ao destino
    SENAO (sem WhatsApp ou sem autorizacao) → avisar o integrante com a mensagem pronta
  gravar enviado_em (so se a mensagem chegou ao destino), ultimo_aviso e a linha no historico.md
  agendar a conferencia (secao "Conferencia no mesmo dia")
A autorizacao dada ao criar a rotina cobre o envio e a cobranca [Della, 30-11-2026]; em rotina nada aqui pede nova aprovacao.
```

### A cobranca no caso

```
pagamento.cobranca = {
  "situacao": "aberta" | "paga" | "cancelada",
  "aberta_em": "",            dia em que a cobranca nasceu; nao muda
  "valor": 0,
  "saldo_na_geracao": null,
  "gerado_em": null,          data e hora do codigo atual
  "enviado_em": null,         data e hora em que o codigo atual chegou ao cliente; null = nao chegou
  "codigo_vale_ate": null,    a validade que a tela da Meta mostrou
  "conferir_em": null,        envio (ou geracao, se nao foi enviado) + 7 horas
  "nova_data_pendente": null, dia de recarga que chegou e ainda nao gerou codigo novo
  "cobrancas": [],            { "em": "", "para": "cliente" | "integrante", "codigo_novo": false }
  "fechado_em": null,
  "fechado_por": null         "saldo" | "integrante"
}
```

```
SE o codigo foi gerado E nao ha cobranca com situacao "aberta":
  criar a cobranca nova no lugar da anterior (a anterior fica no historico.md)
SE ja ha cobranca aberta:
  atualizar a mesma cobranca; nunca abrir a segunda [Della, 30-11-2026]
SE era para gerar (dia combinado, saldo zerado ou pedido do integrante) E o codigo nao saiu (sem navegador ou fora do horario) E nao ha cobranca aberta:
  abrir a cobranca com gerado_em = null, avisar o integrante; as proximas passadas tentam de novo [padrao Claudio]
o codigo em si nao e gravado no dados.json
```

### Conferencia no mesmo dia [Della, 30-11-2026]

Seis a oito horas depois do envio o agente confere se o pagamento bateu. Padrao: 7 horas [padrao Claudio].

```
agendar pela `programar-execucoes`, execucao de UMA vez so, em conferir_em, com o fuso do config.json na agenda
  (regras-de-trafego.md, secao 4b, "Antes de criar qualquer rotina": fuso e proximo disparo conferido em hora local):
  titulo: "Conferir Pix <slug> <AAAA-MM-DD> <HHhMM>" (titulo repetido e recusado)
  pedido: "modo rotina: use operar-meta-ads, references/recarga.md, secao Conferencia no mesmo dia, cliente <slug>.
           Pasta do trabalho: <caminho absoluto de pasta_base>. Codigo gerado em <gerado_em>."
  o sim dado na criacao da rotina de recarga cita esta conferencia e vale como a confirmacao que a programar-execucoes pede [padrao Claudio]
  sem rotina de recarga (pedido avulso em conversa) → pedir o sim na hora
  SE nao deu para agendar (permissao, erro) → registrar "conferencia nao agendada" e avisar o integrante; a rotina diaria confere no dia seguinte
quando a conferencia roda:
  roda so para o cliente do pedido
  SE a cobranca nao esta aberta, OU gerado_em do caso e outro → nao fazer nada (outra passada ja tratou)
  conferir o pagamento (secao "Quando a cobranca fecha")
  pagou → fechar e avisar o integrante
  nao pagou → segue aberta; registrar no historico; NAO cobrar o cliente no mesmo dia
  saldo nao lido → segue aberta; avisar so o integrante
  esta execucao nunca manda mensagem ao cliente, dentro ou fora do horario comercial [padrao Claudio]
```

### Dia seguinte em diante: conferir e cobrar [Della, 30-11-2026]

Roda dentro da rotina diaria de recarga, de manha. Em conversa, quando o integrante pedir. A cobranca segue sozinha, no maximo uma por dia, ate o pagamento entrar [Della, 30-11-2026].

```
SE a cobranca esta aberta E aberta_em e anterior a hoje:
  conferir o pagamento
  pagou → fechar e avisar o integrante
  saldo nao lido → avisar SO o integrante; nao cobrar o cliente
  nao pagou:
    SE hoje e o 3o dia depois de aberta_em, ou mais → alem de cobrar, avisar o integrante: "falar direto com o cliente" [Della, 30-11-2026]
    SE ja ha cobranca registrada hoje, OU o codigo atual foi gerado ou enviado hoje → nada ao cliente hoje (no maximo uma cobranca por dia) [Della, 30-11-2026]
    SENAO SE agora esta fora do horario comercial → so conferir; a cobranca sai na proxima passada dentro do horario [padrao Claudio]
    SENAO:
      SE o codigo venceu OU gerado_em e null:
        navegador aberto, logado e autorizado → recalcular o valor, gerar codigo novo e mandar junto com a cobranca (dizer que ele substitui o anterior, se havia)
        sem navegador → avisar o integrante para abrir; nao cobrar o cliente sem codigo valido [padrao Claudio]
      SENAO (codigo valendo) → cobranca curta com o valor, a validade e o mesmo codigo (copiado da conversa do destino e conferido; se nao achar, gerar outro)
      enviar com as mesmas condicoes de "Enviar na mesma passada"
      registrar em cobrancas[], ultimo_aviso e historico.md
      SE saiu codigo novo → atualizar valor, saldo_na_geracao, gerado_em, enviado_em, codigo_vale_ate, conferir_em e agendar a conferencia
```

### Quando a cobranca fecha

A cobranca fica em aberto e so fecha depois que pagou [Della, 30-11-2026]. A chegada de uma nova data de recarga nao fecha cobranca.

```
conferir o pagamento = ler o saldo e a tela de cobranca da conta
  pagou = a tela mostra o pagamento daquele valor depois de gerado_em,
          OU (saldo de agora + gasto desde gerado_em - saldo_na_geracao) chega ao valor cobrado [padrao Claudio]
  entrou menos que o cobrado → segue aberta; nao cobrar o cliente nesse dia e avisar o integrante
  comprovante ou "ja paguei" do cliente nao fecha: vale o saldo ou o integrante [padrao Claudio]
fechar:
  pelo saldo → situacao "paga", fechado_por "saldo"
  pelo integrante, por escrito: confirmou o pagamento → "paga"; mandou cancelar → "cancelada"; fechado_por "integrante"
  gravar fechado_em; linha no historico.md ("recarga confirmada" ou "cobranca cancelada", com a frase do integrante quando foi ele)
depois de cobranca cancelada, ou fechada pelo integrante por escrito:
  fora dos dias de dias_do_mes, nao gerar nem mandar Pix novo sem o sim dele, mesmo com saldo zerado; avisar [padrao Claudio]
  no proximo dia combinado o ciclo volta ao normal
```

### Nova data com cobranca aberta

```
SE a cobranca esta aberta E (hoje esta em dias_do_mes OU nova_data_pendente esta preenchida):
  conferir o pagamento primeiro; SE pagou → fechar e seguir como data nova, sem cobranca aberta
  SENAO:
    SE em rotina E fora do horario comercial → preencher nova_data_pendente, avisar o integrante; a proxima passada dentro do horario faz
    SENAO SE saldo nao lido ou sem navegador → preencher nova_data_pendente, avisar SO o integrante
    SENAO:
      recalcular o valor, gerar codigo novo e atualizar valor e codigo na MESMA cobranca; nao abrir a segunda [Della, 30-11-2026]
      a mensagem diz que o codigo novo substitui o anterior; ela e a unica do dia
      enviar com as mesmas condicoes de "Enviar na mesma passada"
      registrar em cobrancas[] com codigo_novo = true; limpar nova_data_pendente; aberta_em nao muda
    SE hoje e o 3o dia depois de aberta_em, ou mais → avisar o integrante: "falar direto com o cliente" [Della, 30-11-2026]
```

## Excecoes: o que ainda depende da pessoa

Depois do sim dado na criacao da rotina, nenhum passo do ciclo pede nova aprovacao [Della, 30-11-2026]. As travas continuam: sim por cliente, o agente nunca paga, nada se apaga e mensagem ao cliente so no horario comercial. Estes casos param porque so a pessoa resolve; dizer isso ao integrante na criacao.

```
navegador fechado ou deslogado, saldo que nao da para ler → ele abre o navegador
a Meta pede confirmacao de identidade → ele confirma
sem WhatsApp, sem autorizacao de envio ou sem destino → ele manda a mensagem pronta
cliente de boleto → ele cuida do pagamento
comprovante sem o saldo entrar, valor menor que o cobrado, ou saldo que ja cobre os 21 dias sem entrada confirmada → ele confirma ou cancela
cobranca cancelada ou fechada por escrito → Pix novo fora dos dias combinados so com o sim dele
```

## Criar a rotina (nasce com o cliente)

```
SE a Iniciar terminou de gravar um cliente com pagamento.forma = "pix" ou "boleto":
  antes: cumprir regras-de-trafego.md, secao 4b, "Antes de criar qualquer rotina", e dizer ao integrante o que ELE precisa liberar:
    ferramentas da Meta, navegador e WhatsApp (quando houver) para uso sem conversa; conexao da Meta registrada para o usuario, e nao so para uma pasta;
    no Codex, acesso de escrita a pasta do trabalho; permissao para agendar a conferencia
    o agente nunca libera permissao para si mesmo
  mostrar ao integrante a rotina que vai nascer, em linguagem simples:
    SE pix: dias de recarga, a regra do valor (21 dias menos o saldo), quem recebe, envio automatico sim ou nao
      o ciclo: gera e manda o codigo; cria uma conferencia de uma vez so, umas 7 horas depois do envio; se nao pagou, no dia seguinte confere e cobra,
        uma vez por dia, ate o pagamento entrar; a partir do 3o dia tambem avisa ele para falar direto com o cliente
      o sim dele cobre o envio, a cobranca e o agendamento da conferencia [Della, 30-11-2026]
    SE boleto: nos dias combinados e com saldo baixo, so avisa ele; nao manda nada ao cliente
    as excecoes (secao "Excecoes")
  dizer o requisito: no dia do Pix o navegador dele precisa estar aberto e logado [Della, 30-11-2026]; o computador e o agente precisam estar disponiveis no horario
  esperar o sim
  com o sim, criar pela `programar-execucoes`, uma execucao por dia, de manha (padrao 9h [padrao Claudio]), com o fuso do config.json na agenda, com o pedido:
    "modo rotina: use operar-meta-ads, references/recarga.md, secao Rotina de recarga, para os clientes com o sim registrado. Pasta do trabalho: <caminho absoluto de pasta_base>"
  UMA rotina serve todos os clientes: SE ja existe (pagamento.rotina.criada_em preenchida em qualquer cliente), nao criar outra; mostrar o mesmo resumo para este cliente, pegar o sim, conferir que ele esta ativo no indice e gravar o mesmo nome
  conferir que a rotina aparece na lista de execucoes e que o proximo disparo cai na hora local certa
  gravar pagamento.rotina = { "nome": "", "criada_em": "<hoje>", "verificada_em": null, "dispensada_em": null }
  dizer: "criada, ainda sem prova de que roda sozinha"
  SE nao foi possivel criar → dizer ao integrante, anotar no historico "rotina de recarga pendente" e nao gravar criada_em
SE o integrante dispensar a rotina:
  registrar no historico a dispensa, com a frase dele; gravar pagamento.rotina = { "dispensada_em": "<hoje>" }; sem envio automatico
SE o integrante disser que paga com cartao:
  nao criar rotina de Pix; a Analisar segue conferindo pagamento recusado e limite
  SE ha cobranca aberta → pedir que ele confirme ou cancele
```
Para pix ou boleto, o trabalho do cliente so e considerado iniciado quando a rotina existe ou o integrante dispensou por escrito no historico (as outras condicoes estao na skill Iniciar).

## Rotina de recarga

Agendar uma vez por dia pela `programar-execucoes`, em modo rotina. E uma so: a cobranca em aberto e a data nova passam pela mesma passada.

```
clientes da rodada: status "ativo" E pagamento.forma = "pix" ou "boleto" E pagamento.rotina.criada_em preenchido E dispensada_em vazio [padrao Claudio]
  cliente ativo de pix ou boleto sem o sim (inclusive indicado no pedido) → nao mexer; constar em "Avisos": "fora da rotina de recarga" e o motivo
PARA cada cliente da rodada:
  ler saldo e gasto diario ativo
  fim de semana: na sexta-feira (ou vespera de feriado), SE o saldo nao cobre ate o fim do proximo dia util mais um → tratar como saldo baixo e avisar o integrante no mesmo dia [Della: a conta nao pode parar no fim de semana]
  SE a forma e boleto → secao "Cliente de boleto"
  SENAO SE ha cobranca aberta:
    SE hoje esta em dias_do_mes OU nova_data_pendente esta preenchida → secao "Nova data com cobranca aberta"
    SENAO → secao "Dia seguinte em diante: conferir e cobrar"
  SENAO SE hoje esta em dias_do_mes:
    SE ja houve cobranca paga ou cancelada hoje → nao gerar outra
    SENAO → calcular o valor (21 dias), gerar o codigo pelo navegador e seguir "Enviar na mesma passada"
  SENAO SE o saldo esta zerado:
    SE a ultima cobranca foi cancelada ou fechada pelo integrante → nao gerar; avisar e esperar o sim dele [padrao Claudio]
    SENAO → gerar e seguir "Enviar na mesma passada" [padrao Claudio]
  SENAO SE o saldo cobre menos de 7 dias:
    avisar SO o integrante
  antes de qualquer mensagem: reler pagamento.cobranca no dados.json (outra passada pode ter agido hoje)
  ao fim de cada cliente, escrever no historico.md "rodada da rotina de recarga <data e hora>": o que leu, o que fez e o que foi bloqueado
SE pagamento.forma = "cartao":
  sem rotina de Pix; a Analisar confere status da conta, limite e pagamento recusado
```
