---
name: analisar-campanha-meta-ads
description: >-
  Ative quando o dono do negócio pedir para entender desempenho de anúncios Meta,
  comparar campanhas, públicos, posicionamentos ou criativos, descobrir por que o
  resultado piorou, calcular custo por resultado ou decidir se deve observar,
  manter, corrigir, reduzir, pausar ou escalar. Frases comuns: "analisa minhas
  campanhas", "como está o tráfego?", "qual anúncio está melhor?", "meu anúncio
  está caro?", "onde estou perdendo dinheiro?", "compara os públicos", "posso
  escalar?". Usa somente leitura da Marketing API e declara quando o rastreamento
  não permite concluir. Não ative para criar, editar, pausar ou ativar anúncios;
  essas ações pertencem a gerenciar-campanha-meta-ads.
---

# Analisar Campanha Meta Ads

## Por que existe

O painel da Meta entrega dezenas de números, mas número sem objetivo, período comparável e qualidade de rastreamento não vira decisão. CTR alto pode ser irrelevante numa campanha de vendas; ROAS pode estar ausente porque o evento de compra não foi configurado; um anúncio novo pode parecer ruim apenas por ter pouco volume.

Esta skill transforma uma pergunta comum em uma consulta reproduzível, separa fato de hipótese e entrega uma decisão com nível de confiança. Ela é estritamente de leitura: recomendar uma ação não autoriza alterar a conta.

## Ponto de entrada

```
SE a pessoa pergunta pela conta inteira:
  usar modo PANORAMA
  comparar campanhas no mesmo objetivo e depois abrir os maiores desvios

SE a pessoa cita campanha, conjunto ou anúncio:
  usar modo DIAGNOSTICO
  resolver o ID exato antes de consultar métricas

SE a pessoa pergunta por público, idade, gênero, dispositivo ou posicionamento:
  usar modo RECORTE
  consultar breakdown compatível e comparar grupos com volume suficiente

SE a pessoa pede para executar a recomendação:
  encerrar esta skill com o plano recomendado
  ativar gerenciar-campanha-meta-ads somente depois de nova confirmação
```

## Processo

### Passo 1 — Provar a conexão de leitura

Uma análise sem identidade confirmada pode consultar a conta errada. O cliente local valida o token sem exibi-lo e devolve a moeda, o fuso e o estado da conta.

```
SE iniciando qualquer análise:
  executar `python3 scripts/meta_ads_read.py check`
  conferir que token, conta e moeda voltaram sem erro
  SE erro 190 → parar e informar que o token precisa ser renovado
  SE conta não está ativa → continuar somente para diagnóstico e declarar a restrição
  SE a conta resolvida não é a que a pessoa queria → parar e pedir a conta correta
SENAO:
  não consultar desempenho
```

### Passo 2 — Traduzir a pergunta em critério

Campanhas com objetivos diferentes não respondem à mesma métrica. A decisão precisa de uma meta do negócio ou, na falta dela, fica limitada a diagnóstico técnico.

```
SE o objetivo é Vendas:
  procurar meta de custo por compra OU ROAS mínimo de equilíbrio
SE o objetivo é Leads:
  procurar meta de custo por lead e, se existir, qualidade dos leads fora da Meta
SE o objetivo é Tráfego:
  procurar meta de visita à página ou clique de saída; não tratar clique total como visita
SE o objetivo é Engajamento:
  procurar custo por engajamento e frequência; não chamar engajamento de venda
SE o objetivo é Reconhecimento:
  procurar alcance, frequência e CPM; não exigir compra como resultado principal

SE a pessoa informou a meta:
  registrar o valor e a unidade
SENAO:
  perguntar uma vez qual custo por resultado ou retorno mínimo torna a campanha viável
  SE ela não souber → entregar diagnóstico sem ordem categórica de escalar ou pausar
```

Consultar `references/metricas-e-decisoes.md` para o mapa completo entre objetivo, métricas e decisões.

### Passo 3 — Resolver escopo e janelas

Nome parecido não é identidade. Períodos escolhidos só porque “parecem bons” geram comparação oportunista.

```
SE a pessoa forneceu um nome:
  executar a listagem do nível correspondente
  exigir correspondência exata ou mostrar candidatos antes de escolher o ID

SE não forneceu período:
  usar últimos 7 dias contra os 7 dias imediatamente anteriores
  usar últimos 30 dias apenas como contexto de tendência
SE a campanha tem menos de 7 dias:
  usar desde a criação e marcar maturidade baixa
SE a pessoa forneceu datas:
  usar as datas dela e construir uma janela anterior de mesma duração

SE comparar entidades:
  manter objetivo, janela de atribuição e nível iguais
SENAO:
  declarar que a comparação não é equivalente
```

### Passo 4 — Extrair dados com prova

O cliente de leitura padroniza paginação, autenticação e erros. Os comandos completos vivem em `references/comandos-graph-api.md`.

```
SE modo PANORAMA:
  executar dois snapshots no nível campaign, um por janela
SE modo DIAGNOSTICO:
  consultar detalhes da entidade e dois conjuntos de insights no mesmo nível
SE modo RECORTE:
  executar insights com um breakdown compatível por vez
  SE a combinação de breakdowns for rejeitada → dividir em consultas separadas

SE precisa ver tendência diária:
  usar `--time-increment 1`
SE retorno tiver paginação:
  deixar o cliente percorrer todas as páginas
SE alguma chamada falhar:
  guardar código, subcódigo e mensagem sem o token
  não preencher valores ausentes
```

### Passo 5 — Verificar a qualidade do sinal

Zero registrado pode significar zero resultado ou rastreamento ausente. Decidir sem separar essas hipóteses costuma cortar campanha saudável ou escalar campanha cega.

```
SE há gasto e nenhuma ação do objetivo:
  verificar se pixel, dataset ou evento esperado aparece nos dados
  classificar como CORRIGIR RASTREAMENTO quando o evento não está configurado ou não chega
  classificar como SEM RESULTADO somente quando o rastreamento está comprovado

SE vendas ou receita vierem da Meta:
  chamar de resultado ATRIBUÍDO pela Meta
  não chamar de faturamento financeiro confirmado

SE o volume é pequeno:
  baixar a confiança e usar INCONCLUSIVO ou OBSERVAR
SE a análise cruza fontes externas:
  nomear a fonte de cada número e não misturar atribuição com caixa real
```

### Passo 6 — Produzir o veredito

Uma decisão útil mostra o fato, a interpretação e a condição que faria a decisão mudar. A regra detalhada está em `references/metricas-e-decisoes.md`.

```
PARA cada entidade relevante:
  registrar gasto, resultado principal, custo por resultado e tendência
  comparar com a meta e com a janela anterior
  escolher exatamente um veredito:
    SEM DADO | INCONCLUSIVO | CORRIGIR | OBSERVAR | MANTER | REDUZIR/PAUSAR | ESCALAR
  atribuir confiança BAIXA, MÉDIA ou ALTA
  citar a evidência que sustenta o veredito

SE recomendar ESCALAR:
  exigir meta atingida em mais de uma janela, rastreamento válido e ausência de saturação evidente
SE recomendar REDUZIR/PAUSAR:
  exigir volume suficiente em relação à meta de custo e rastreamento válido
SE qualquer requisito faltar:
  não usar ordem categórica; usar INCONCLUSIVO, CORRIGIR ou OBSERVAR
```

### Passo 7 — Entregar em português normal

O dono precisa entender o que fazer sem aprender a operar o Ads Manager.

```
SE a análise terminou:
  entregar nesta ordem:
    1. Resumo em até 3 frases
    2. Tabela: entidade | gasto | resultado | custo | tendência | veredito | confiança
    3. O que explica o resultado, separado entre evidência e hipótese
    4. Próxima ação recomendada e condição de revisão
    5. Limitações dos dados
  traduzir toda sigla na primeira ocorrência
  manter IDs disponíveis para o agente, mas mostrar nomes para a pessoa
SENAO:
  informar exatamente qual dado faltou e como obtê-lo
```

## Backstops

Rastreamento ausente transforma zero técnico em falsa ausência de venda.

```
SE a ação principal não aparece e o rastreamento não foi comprovado:
  não recomendar corte ou escala por conversão
```

Comparar objetivos diferentes produz ranking sem significado.

```
SE entidades têm objetivos ou janelas de atribuição diferentes:
  separar os grupos ou declarar comparação não equivalente
```

Breakdown pequeno pode identificar pessoas ou induzir leitura de ruído.

```
SE um recorte tem volume insuficiente ou a Meta o omite por privacidade:
  agrupar, ampliar a janela ou marcar INCONCLUSIVO
```

O saldo e os campos financeiros da conta têm nomes enganosos.

```
SE precisar falar de saldo disponível:
  usar `funding_source_details.display_string` quando presente
  não interpretar `balance` como saldo disponível
```

Recomendação não é autorização de escrita.

```
SE a pessoa disser "faz isso":
  resumir a mudança proposta
  sair desta skill e iniciar gerenciar-campanha-meta-ads com confirmação própria
```

## Limites

### O que esta skill cobre

- Leitura de conta, campanha, conjunto e anúncio pela Marketing API.
- Comparações temporais e recortes por posicionamento, plataforma, dispositivo, idade ou gênero quando a API permitir.
- Tradução de métricas para diagnóstico e decisão com confiança explícita.
- Uso opcional de uma fonte externa, desde que cada número mantenha sua origem declarada.

### O que esta skill não cobre

- Criar, editar, pausar, ativar ou excluir qualquer peça.
- Confirmar faturamento real apenas com atribuição da Meta.
- Inventar meta financeira para o negócio.
- Corrigir pixel, Conversions API, checkout ou CRM.
- Prometer resultado futuro.

## Política de revisão

Revisar quando a Meta alterar versão, campos, breakdowns, objetivos ou contrato da Insights API; quando um aluno encontrar divergência real entre o comando e a conta; ou quando testes mostrarem que dois agentes chegam a vereditos diferentes com os mesmos dados.

