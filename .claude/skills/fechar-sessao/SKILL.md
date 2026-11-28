---
name: fechar-sessao
description: Ative quando o humano disser "fechar sessao", "salva", "encerra", "fecha por hoje", "registra o que fizemos" ou pedir checkpoint de trabalho. Atualiza diario, estado e ponto de reentrada, e salva no GitHub.
---

# Fechar Sessao

## Por que existe

Conversa acabar nao e checkpoint. Sessao fecha quando o sistema sabe o que aconteceu, o que mudou, o que ficou pendente e onde retomar. E o trabalho so esta salvo de verdade quando esta no GitHub: se o computador quebrar, o registro continua la.

## Processo

### Passo 1 - Levantar mudancas

SE a skill foi ativada:
  rodar `date`
  verificar arquivos criados ou alterados nesta sessao quando possivel
  ler `01 - Sistema/Estado.json`
  ler diario do dia se existir
SENAO:
  nenhuma acao necessaria

### Passo 2 - Montar registro

SE houve trabalho real:
  montar registro com:
    - resumo do que foi feito
    - arquivos ou artefatos principais
    - decisoes tomadas
    - pendencias
    - proximo passo
SENAO:
  registrar sessao curta sem mudanca estrutural

### Passo 2b - Conferir a coerencia dos documentos muito editados

```
SE algum documento recebeu 3 ou mais edicoes nesta sessao E vai servir de fonte para outros agentes (regra `coerencia-documento`):
  despachar a skill `verificar-coerencia-documento` a um subagente novo, passando so o caminho do documento
  SE voltaram achados -> reportar ao humano antes de dar o documento como fechado
SENAO:
  nenhuma acao necessaria
```

### Passo 3 - Atualizar diario

SE `01 - Sistema/Diario/` existe:
  criar ou atualizar `Diario - AAAA-MM-DD.md`
  inserir a sessao mais recente no topo, abaixo do titulo do dia
SENAO:
  criar a pasta e o diario

### Passo 4 - Atualizar Estado

SE houver proximo passo claro:
  atualizar `01 - Sistema/Estado.json` com `sessao_corrente.ultima_acao`, `sessao_corrente.proximo_passo` e `atualizado_em`
SENAO:
  atualizar apenas `atualizado_em` e deixar pendencia descrita no diario

### Passo 5 - Salvar no GitHub

SE o Passo 4 salvou:
  rodar `git rev-parse --is-inside-work-tree` na pasta do projeto
  SE a pasta e um repositorio:
    rodar `git remote -v`
    SE existe remoto chamado `origin`:
      rodar `git status --short` e mostrar ao humano o que vai subir
      ANTES de subir, procurar arquivo com segredo: `.env`, chave, senha, token
        SE achar: nao subir; avisar o humano e pedir que ele tire o arquivo do commit
      rodar `git add -A`
      rodar `git commit -m "salva: sessao AAAA-MM-DD, <resumo de uma linha>"`
      rodar `git push`
      SE o push funcionou: guardar a hora e o resultado de `git log -1 --oneline`
      SE o push falhou: nao fingir; mostrar o erro ao humano e dizer que o registro local esta salvo, mas o GitHub nao
    SENAO (sem remoto):
      dizer ao humano: "sua pasta tem Git, mas nao esta ligada a um repositorio no GitHub"
      oferecer o caminho: criar o repositorio no GitHub (privado) e ligar com `git remote add origin <endereco>`
      nao criar repositorio nem ligar remoto sem o humano pedir
  SENAO (pasta sem Git):
    dizer ao humano: "sua pasta ainda nao usa Git, entao nao ha o que subir ao GitHub"
    oferecer o caminho: `git init`, primeiro commit e ligar a um repositorio privado
    nao rodar `git init` sem o humano pedir
SENAO:
  nenhuma acao necessaria

### Passo 6 - Devolver fechamento

SE salvou:
  informar caminho do diario, proximo ponto de reentrada e se o GitHub recebeu (sim, com o resumo do commit; ou nao, com o motivo)
SENAO:
  explicar o bloqueio e o que precisa para salvar

## Backstops

SE nao conseguir escrever:
  nao fingir fechamento
  devolver resumo ao humano e dizer que nao foi persistido
SENAO:
  seguir

SE o push for para um repositorio publico:
  avisar o humano antes de subir
SENAO:
  seguir
