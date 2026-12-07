# FotoRAD - Foto de Produto (Máquina de Post)

Transforma a foto amadora do seu produto num **prompt profissional** pra gerar uma imagem com qualidade de estúdio. Você manda a foto, a skill te conduz e te entrega um código (JSON). Você cola esse código no Google Flow e gera a imagem na sua conta, sem depender de ninguém.

A skill **não gera a imagem**: ela monta o prompt certo. Quem gera é o Flow (gratuito, com a sua conta Google).

## Como instalar

1. Descompacte este arquivo.
2. Pegue a pasta `executar-fotorad/` e coloque na pasta de skills do seu agente de terminal (Claude Code, Codex ou Antigravity).
3. Pronto. O agente já reconhece a skill.

## Como usar

1. Ative a skill (peça pro seu agente "gerar uma foto de produto", ou ative `executar-fotorad`).
2. Ela te dá as boas-vindas e pergunta: **redes sociais ou cardápio?**
3. Você manda a foto do seu produto.
4. Responde umas perguntas rápidas (pra quem é, o que quer passar).
5. A skill te entrega o **código (JSON)** da foto.
6. Cola o código no **Google Flow** (`labs.google/fx`) e gera a imagem.

A cada uso, a skill guarda o que fez numa pasta `Recursos/Execucoes de Skill/executar-fotorad/` no seu computador: a foto, o código e um registro ficam salvos. Quer ajustar um código já gerado? É só pedir. Ela mexe no que já está montado, sem refazer do zero.

## O que você precisa

- Um agente de terminal (Claude Code, Codex ou Antigravity).
- Uma conta Google pra usar o Flow.

## O que ela faz

- Foto de produto pra **feed** e **cardápio**.
- **Campanha**: várias fotos, uma a uma, cada uma cuidada.
- **Banner de oferta**: transforma a foto em arte com nome e preço.

---
*Construída ao vivo no Club. by Dellamarque.*
