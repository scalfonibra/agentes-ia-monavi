SE um documento vai virar fonte para outros agentes (citado por skill, prompt ou contrato de trabalho) OU a sessao esta fechando E o documento recebeu 3 ou mais edicoes nesta sessao:
  aplicar esta rule antes de tratar o documento como fechado
SENAO:
  nenhuma acao necessaria

> Escopo: auditoria de coerencia interna em documento que acumulou varias edicoes na mesma sessao | nao cobre o processo da auditoria (ver a skill `verificar-coerencia-documento`) nem a criacao de documentos (ver `documentos.md`)

# Coerencia de Documento

Cada edicao, isolada, pode estar certa e o conjunto ficar contraditorio: uma secao diz uma coisa, outra secao do mesmo documento diz o oposto, o mesmo numero aparece com dois valores. Quem escreve nao ve a propria contradicao, porque cada edicao parece coerente com a intencao daquele momento.

```
SE quem vai verificar e quem escreveu ou editou o documento nesta sessao:
  PARAR; nao autoverificar
  despachar a skill `verificar-coerencia-documento` a um subagente novo (`agente-sonnet`) que recebe so o caminho do documento
SENAO:
  seguir

SE a skill devolveu achados:
  o documento NAO esta fechado
  reportar os achados ao humano; quem decide o que fazer com cada um e quem fecha o documento, nao o verificador
SE a skill devolveu lista vazia:
  documento aprovado
```

O verificador le o documento inteiro de uma vez. A falha nasce da relacao entre trechos escritos em momentos diferentes.
