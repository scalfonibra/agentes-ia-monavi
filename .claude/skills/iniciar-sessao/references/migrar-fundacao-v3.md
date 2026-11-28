# Migrar a fundacao da versao 3

SE o humano aceitou migrar a fundacao antiga para os cinco documentos:
  seguir este roteiro
SENAO:
  nenhuma acao necessaria; a fundacao antiga continua valendo

> Escopo: roteiro de migracao aditiva dos arquivos da versao 3 para os cinco documentos da versao 4 | nao renomeia pastas e nao apaga nada

## Correspondencia

| Versao 3 | Versao 4 |
|---|---|
| Visao (visao em uma frase, nao negociaveis) | `1 - Destino Desejado` |
| Visao, secao Atual | `2 - Situacao Atual` |
| Visao, secao Gaps | `3 - Gaps` |
| Estrategia (caminhos, escolha, renuncias) | `4 - Caminho` |
| Ciclo (marco binario) e Tatica (frentes, sequencia) | `5 - Sequencia` |

## Passos

```
Passo 1 - criar os cinco documentos na pasta de crescimento (sem tocar nos antigos), com o formato de `formato-cinco-documentos.md`
Passo 2 - copiar o conteudo pela tabela acima, reescrevendo cada trecho como resposta da sua pergunta
  SE um trecho antigo nao responde nenhuma das cinco perguntas -> deixar no arquivo antigo; nao forcar
  SE faltar medida num gap -> marcar "sem retrato" em vez de inventar
Passo 3 - mostrar ao humano os cinco documentos e pedir confirmacao
Passo 4 - SE confirmou:
  mover Visao, Estrategia, Ciclo e a pasta de ciclos para `Arquivados/Fundacao v3/` (mover, nao apagar)
  acrescentar o campo `fundacao` ao Estado e registrar a migracao no diario
```

SE o humano desistir no meio:
  manter os arquivos antigos no lugar e remover so os rascunhos novos que ele nao quis, mandando-os para `Arquivados/Lixeira/`
SENAO:
  seguir
