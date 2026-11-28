SE precisa decidir onde algo vive, ou criou pasta estrutural nova, tipo novo de artefato ou mudou um destino:
  aplicar esta rule
SENAO:
  nenhuma acao necessaria

> Escopo: quando consultar e quando atualizar `01 - Sistema/Mapa Fisico.md` | nao e diario nem lista de arquivos

# Mapa

```
SE precisa decidir onde algo vive:
  consultar `01 - Sistema/Mapa Fisico.md`
SE criou pasta estrutural nova, novo tipo de artefato ou mudou destino canonico:
  atualizar o Mapa Fisico na mesma sessao
SENAO:
  nao mexer no Mapa
```

O Mapa ensina onde procurar e onde criar. Ele nao lista tudo.

```
SE a informacao e historico -> vai para o Diario, nao para o Mapa
SE a informacao e estado atual -> vai para o Estado, nao para o Mapa
SE a informacao e destino estrutural -> vai para o Mapa
```
