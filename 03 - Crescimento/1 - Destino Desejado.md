---
tags: crescimento, fundacao, destino-desejado
Data de Criacao: 2026-11-27
Ultima Atualizacao: 2026-11-27
connects_to:
  - {doc: '01 - Sistema/Usuario.md', why: 'nao negociaveis pessoais e operacionais do usuario'}
  - {doc: '2 - Situacao Atual', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '3 - Gaps', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '4 - Caminho', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
  - {doc: '5 - Sequencia', why: 'um dos cinco documentos da fundacao; responde outra pergunta'}
---

SE tomando decisao de direcao, avaliando proposta nova ou resolvendo conflito de caminho:
  ler este documento
SENAO:
  nenhuma acao necessaria

> Escopo: responde a pergunta "o que eu quero" (pra onde vamos e por que) | nao responde as outras quatro; cada uma tem o seu documento em `03 - Crescimento/`

# 1 - Destino Desejado

Status: rascunho preenchido na pesquisa inicial (aguardando revisao final dos cinco documentos).

## A vontade

Ter um sistema completo para gerenciar a Pizzaria Monavi, centralizando em um unico lugar (o ERP Gestao Certa) todos os dados dos canais de venda e entrega — iFood, 99Food, Cardapio Web e Foody Delivery — para extrair dados, controlar o negocio e automatizar, com seguranca, as tarefas hoje feitas manualmente (lancamentos em planilhas, analises de dados, comparativos, abertura e fechamento de caixa, conferencia de pagamentos, conferencia de CMV e conferencia de cardapio), que atualmente consomem horas diarias e chegam a ficar 1 a 2 meses paradas por falta de tempo. `[usuario]`

Ao mesmo tempo, ter soberania total sobre o sistema de agentes de IA: agentes, arquivos, contexto e dados guardados localmente na propria mao, no PC via T3 Code, usando IA do jeito mais barato e inteligente possivel (Gemini e Grok), sem depender do OpenBot (licenca nao comercial), sem ficar preso a plataforma propria do Grok e sem depender de assinaturas caras (ChatGPT e Claude). A estrutura deve ser portavel: se trocar o aplicativo de agente no futuro, o proximo agente continua exatamente de onde o anterior parou. `[usuario]`

Consolidar o trabalho em **um nucleo unico de agente operacional** (saindo do modelo anterior de dezenas/centenas de agentes fragmentados gastando credito sem necessidade), mantendo o banco de dados de clientes seguro e protegido, e evoluindo depois da base segura para **inteligencia proativa de gestao e comercial** (como a skill semanal de analise do iFood da mentoria, alertas de onde esta levando prejuizo ou ganhando dinheiro, avaliacao de promocoes, qualidade de cardapio e fotos fora de padrao, e oportunidades de desconto na 99Food chegando prontas ate o Leonardo). `[usuario]`

## O que muda para quem

- **Para o Leonardo (dono):** deixa de gastar horas por dia em lancamentos e conferencias manuais e para de acumular atrasos de 1 a 2 meses em controles criticos (CMV, caixa, pagamentos, cardapio e analises); passa a ter dominio real sobre agentes, arquivos e dados da pizzaria. `[usuario]`
- **Para a Pizzaria Monavi:** dados de iFood, 99Food, Cardapio Web e Foody Delivery passam a convergir para um canal unico de gestao (Gestao Certa), sustentando decisoes melhores sem interromper a operacao diaria (abertura as 18h). `[usuario]`
- **Para a continuidade com IA:** o conhecimento e a memoria do negocio deixam de ficar presos em ferramentas de terceiros e viram ativos locais portaveis. `[usuario]`
- **Para a operacao de agentes:** sai de multiplos agentes espalhados e caros em credito para um unico operador principal que resolve e orquestra as frentes com skills reutilizaveis; oportunidades e alertas de lucro/prejuizo chegam prontos em vez de dependerem de busca manual. `[usuario]`

## Nao negociaveis

```
SE criando ou armazenando agentes, arquivos, memoria ou dados do sistema:
  manter tudo localmente no PC em formato portavel, sem prender historico ou operacao em plataformas de terceiros (OpenBot ou sistema proprio do Grok)
SENAO:
  seguir normalmente

SE alterando codigo, banco ou configuracao do ERP Gestao Certa:
  desenvolver e validar localmente antes de subir para a VPS, preservando a operacao diaria da pizzaria (abertura as 18h) sem interrupcao
SENAO:
  seguir normalmente

SE escolhendo ferramentas, modelos ou provedores de IA:
  priorizar o menor custo viavel com os provedores disponiveis (Gemini e Grok via T3 Code) e evitar ferramentas sem licenca comercial (como OpenBot) ou assinaturas caras (ChatGPT/Claude) sem autorizacao explicita do Leonardo
SENAO:
  seguir normalmente

SE executando tarefas com contas Google/Gmail, definindo papel da VPS ou propondo rotinas automaticas:
  respeitar os nao negociaveis pessoais registrados em `01 - Sistema/Usuario.md` (protecao das 2 contas Google dedicadas sem agentes simultaneos, e-mail principal mantido desconectado por seguranca, nao misturar GPT/curso do Dellamarque agora, VPS exclusiva para hospedar a aplicacao web, nenhuma rotina automatica antes da base segura)
SENAO:
  seguir normalmente

SE surgindo nova demanda, rotina ou automacao de IA:
  absorver pelo operador principal e skills reutilizaveis no T3 Code, sem proliferar agentes isolados que desperdicam credito
SENAO:
  seguir normalmente

SE lidando com banco de dados ou relatorios que contem dados sensiveis de clientes:
  verificar protecao, controle de acesso e backup antes de expandir exposicao ou automacoes
SENAO:
  seguir normalmente
```

Origem dos nao negociaveis acima: `[usuario]`.

## Criterio de fim

O destino e considerado alcancado quando os Gaps ficarem vazios nos quatro pilares abaixo `[usuario]`:

1. **Soberania local concluida:** OpenBot aposentado; agentes, arquivos, memoria e codigo do projeto 100% locais, versionados e portaveis no PC via T3 Code, rodando com provedores de baixo custo (Gemini/Grok).
2. **Dados unificados e producao estavel:** ERP Gestao Certa rodando de forma estavel na VPS (com deploy controlado a partir do PC), consolidando os dados de iFood, 99Food, Cardapio Web e Foody Delivery sem quebrar a operacao diaria.
3. **Controles operacionais em dia:** as tarefas manuais priorizadas (caixa, conferencia de pagamentos, CMV, cardapio, lancamentos e analises) operando pelo sistema/automacoes seguras, sem ficarem meses sem execucao.
4. **Seguranca de dados e inteligencia proativa:** protecao e backup do banco de dados de clientes auditados, layout do ERP limpo do excesso de informacao, e primeiras analises proativas da mentoria (ex.: analise semanal do iFood, alertas de margem/cardapio/oportunidades 99Food) ativas apos a base local estar consolidada.

Pendencia de refino: transformar os quatro pilares em medidas objetivas verificaveis ao fechar `03 - Crescimento/3 - Gaps.md`.
