SE prestes a dizer que algo esta provado, funcionando, instalado, corrigido ou pronto:
  aplicar esta rule antes de dizer a frase
SENAO:
  nenhuma acao necessaria

> Escopo: onde se verifica e como se sabe que o ponto escolhido e o certo; a frase honesta para o que ficou fora | nao cobre O QUE verificar (isso e o criterio de pronto de cada trabalho)

# Ponto de Verificacao

Verificar no lugar mais perto de quem construiu, e nao onde a peca e usada, produz a frase "esta provado" sem prova. Essa frase desliga a desconfianca de todo mundo que vem depois.

## O gate

```
SE prestes a dizer "provado", "funcionando", "instalado", "corrigido" ou "pronto":
  Passo 1 - nomear o consumidor: quem le, chama ou executa isto na hora de valer?
    SE nao souber nomear -> nao esta provado; descobrir antes de afirmar
  Passo 2 - achar de ONDE ele le: qual arquivo, caminho, variavel ou processo
    SE ha mais de um candidato com o mesmo nome -> conferir qual e o do consumidor
  Passo 3 - verificar a partir dali, com o que ele recebe de verdade
    nao com a carga que voce montou, nao com o atalho que voce conhece, nao com o relato de uma ferramenta sobre o estado
  Passo 4 - SE o Passo 3 nao for possivel:
    dizer "provado ate aqui" e nomear o que ficou fora
SENAO:
  nenhuma acao necessaria
```

## Os quatro disfarces

- Chamar a peca direto prova a logica, nao o caminho: alguem no meio pode nunca chama-la.
- Usar ferramenta de teste prova o que ela montou, nao o que o consumidor recebe.
- Ler o relato de uma ferramenta responde a pergunta dela, nao a sua.
- Ler um arquivo de configuracao so vale se o consumidor le esse mesmo arquivo.

## A frase honesta

```
SE parte do caminho nao pode ser verificada:
  escrever junto da afirmacao: o que esta provado e por qual caminho; o que nao esta e por que; o que fecharia essa parte
SENAO:
  seguir
```

## Quem confere nao e quem fez

Texto nao segura sozinho. O que pega o erro e outro olhando.

```
SE a entrega e importante ou o erro custa caro:
  a conferencia e feita por outra pessoa ou por um subagente que nao participou da producao
SENAO:
  seguir
```
