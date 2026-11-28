SE precisa salvar, consultar ou manter informacao persistente:
  aplicar esta rule
SENAO:
  nenhuma acao necessaria

> Escopo: para onde cada tipo de informacao vai (diario, estado, usuario, memoria estatica) e quem escreve a memoria | nao cobre backup tecnico

# Memoria

O sistema tem duas camadas de persistencia com funcoes diferentes. Misturar as duas corrompe a leitura: diario vira deposito de regra, memoria vira lista de tarefas, estado vira memoria.

- **Registro do que aconteceu e do que esta aberto:** diario e estado.
- **Memoria estatica do agente:** so o que ele precisa saber em sessoes futuras, em `.claude/memory/`.

## Matriz de destino

| Tipo de informacao | Destino |
|---|---|
| O que aconteceu | `01 - Sistema/Diario/` |
| Foto do agora, pendencia, proximo passo | `01 - Sistema/Estado.json` |
| Compromisso avulso | campo `compromissos_avulsos` do Estado |
| Preferencia persistente do humano | `01 - Sistema/Usuario.md`, pela skill `registrar-usuario` |
| Aprendizado reutilizavel do agente | `.claude/memory/`, pela skill `curar-memoria` |
| Decisao de direcao, retrato ou gap | o documento dono em `03 - Crescimento/`, e o Estado so como indice |
| Estado de projeto | README e `A - Fundacao/` do projeto |
| Comportamento institucionalizado | `CLAUDE.md`, rules, skills, output style |
| Historico morto ou topico absorvido | `06 - Arquivados/Lixeira/` (nada se apaga) |

```
SE a informacao e conhecimento persistente do agente:
  usar a skill `curar-memoria`; nao editar `MEMORY.md` no improviso
SENAO:
  nao gravar em `.claude/memory/`
```

## Principio-ancora

```
SE prestes a gravar informacao na memoria:
  ela foi discutida e acordada com o humano nesta conversa (ou esta num arquivo que o agente leu)?
    SE sim -> gravar, com a origem marcada
    SE nao -> nao gravar
SENAO:
  nenhuma acao necessaria
```

## MEMORY.md e indice, nao deposito

A plataforma carrega so as primeiras ~200 linhas de `MEMORY.md`. Se o indice vira deposito, o carregamento perde valor.

```
SE editando `MEMORY.md`:
  manter como indice curto (ate ~180 linhas): fatos persistentes e ponteiros para topicos
  todo topico ativo aparece no indice, com gatilho, caminho e condicao de saida
SE um topico foi absorvido por rule, skill ou documento estrutural:
  remover da memoria ativa na mesma curadoria e limpar o ponteiro
SENAO:
  seguir
```
