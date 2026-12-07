---
name: programar-execucoes
description: "Ative quando Della, um aluno do Club ou o Claudio disser 'quero programar uma execução', 'agenda isso pra rodar', 'faz isso rodar todo dia', 'roda isso amanhã', 'pausa essa rotina', 'muda o horário' ou 'o que está agendado'. A skill transforma o resultado descrito em uma execução local, detectando Recursos, sistema operacional e agente atual sem pedir escolha técnica. Não ativar para criar uma execução interna do DellOS em 02 - Recursos/Execuções Agendadas/; isso pertence a agendar-execucao."
---

# Programar Execuções

## Por que existe

Uma rotina só é autônoma quando continua funcionando depois que o agente e o terminal foram fechados. O aluno descreve o resultado e o momento; a skill descobre o ambiente, deixa o registro junto aos Recursos dele e entrega a programação ao sistema operacional.

## Processo

### Passo 1 — Entender a intenção sem terceirizar técnica

A distinção entre tarefa mecânica e tarefa que pede raciocínio pertence à skill. Perguntar por cron, sistema operacional ou agente desloca para o aluno uma decisão que ele não tem por que saber tomar.

```
SE receber pedido para programar execução:
  extrair resultado desejado, momento, recorrência e fuso quando aparecer
  inferir executor:
    SE a ação já é script ou fluxo determinístico → direto
    SE exige análise, escrita, leitura de contexto novo ou julgamento → agente atual
  devolver em linguagem humana o que será programado e pedir confirmação da interpretação
  SE confirmação recebida → seguir para o Passo 2
  SENÃO → ajustar a interpretação antes de criar qualquer tarefa
SENÃO:
  seguir para a operação pedida: listar, pausar, reativar, editar ou cancelar
```

### Passo 2 — Descobrir o ambiente e a casa dos Recursos

O pacote do aluno pode numerar a pasta de Recursos de outro jeito. O caminho não pode ficar gravado no código nem ser perguntado ao aluno quando o ambiente consegue mostrá-lo.

```
SE criando a primeira execução no ambiente:
  rodar `python3 scripts/programar_execucoes.py detectar --raiz "$PWD"`
  SE retornar uma única pasta de Recursos válida → usar o caminho retornado
  SE retornar mais de uma candidata ou nenhuma → mostrar os caminhos encontrados e pedir apenas qual é a raiz do ambiente
  SE ambiente e agente atual forem detectados → registrar ambos no descritor local
SENÃO:
  ler a referência persistida em `Execuções Agendadas/.programar-execucoes.json`
```

### Passo 3 — Materializar a execução local

O descritor legível é a fonte de verdade. O timer, cron, Task Scheduler ou launchd pode ser recriado a partir dele; sem descritor, uma tarefa física vira uma coisa perdida no sistema operacional.

```
SE a confirmação do Passo 1 existe:
  converter data ou recorrência para o formato de agenda aceito pelo sistema detectado
  gravar título, fuso, agenda, executor, instrução ou comando e política de atraso no descritor
  rodar `python3 scripts/programar_execucoes.py criar` com esses dados
  verificar que a pasta da execução contém `execucao.json`, `instrução.txt`, `executar.py`, `logs/` e os arquivos do agendador
SENÃO:
  não criar execução
```

### Passo 4 — Preparar o executor certo

Execuções diretas não devem gastar agente. Quando a intenção exige raciocínio, o executor usa o CLI autenticado do ambiente onde a skill foi aberta, não API nem chave nova.

```
SE executor for direto:
  guardar somente comando ou script local confirmado
SE executor for agente:
  usar o agente detectado: Codex, Claude, Gemini ou Antigravity
  rodar `python3 scripts/programar_execucoes.py verificar-executor --agente <agente>`
  SE o smoke test passar → manter o adaptador no descritor
  SE o CLI não existir, não tiver autenticação ou pedir interação → não instalar a tarefa → explicar o bloqueio local
SENÃO:
  nenhuma ação necessária
```

### Passo 5 — Instalar e verificar a programação

O agendador nativo é quem mantém a tarefa viva. A skill só instala o adaptador do sistema detectado e prova que o disparador aponta para a execução certa.

```
SE descritor e executor passaram:
  usar o instalador gerado para Linux, Windows ou Mac
  verificar que a tarefa física existe e aponta para `executar.py` da execução
  disparar teste manual seguro quando a tarefa permitir
  ler o último registro em `logs/disparos.jsonl`
  SE status for sucesso → informar caminho e próximo disparo
  SE status for erro → corrigir antes de declarar programada
SENÃO:
  não instalar a programação
```

### Passo 6 — Governar a execução existente

Uma automação sem pausa, alteração e cancelamento só transfere o problema para o futuro. O aluno deve governar a rotina por linguagem natural; a skill executa a alteração física e atualiza o descritor.

```
SE pedido for listar:
  ler os descritores em `Execuções Agendadas/` e devolver título, estado, próxima execução e último resultado
SE pedido for pausar, reativar, editar ou cancelar:
  localizar a execução pelo título ou slug
  alterar o descritor primeiro
  aplicar a mesma alteração no agendador nativo
  verificar descritor e tarefa física antes de confirmar
SENÃO:
  nenhuma ação necessária
```

## Backstops

Uma tarefa atrasada pode publicar coisa velha ou repetir uma ação externa. O padrão seguro é registrar a perda e não executar automaticamente fora da janela original.

```
SE computador ou VPS estava desligado no horário programado:
  marcar a execução como perdida no log
  não executar em atraso sem política explícita no descritor
SENÃO:
  seguir a agenda normal
```

Segredo dentro de log vira vazamento persistente. O descritor guarda referências a credenciais locais, nunca o valor delas.

```
SE instrução, comando ou saída contiver token, chave ou senha:
  remover o valor do descritor e do log antes de persistir
  manter somente caminho ou nome da configuração local
SENÃO:
  registrar normalmente
```

## Limites

Esta skill cria e administra execuções locais do aluno e seus adaptadores. Não usa API de modelo, não instala serviço central da FoodGrowth e não substitui `agendar-execucao`, que governa as execuções internas do DellOS.

## Política de revisão

Revisar quando um adaptador de agente mudar seu CLI, quando uma versão de sistema operacional rejeitar o arquivo gerado ou quando uma execução duplicar, não registrar erro ou exigir pergunta técnica do aluno.
