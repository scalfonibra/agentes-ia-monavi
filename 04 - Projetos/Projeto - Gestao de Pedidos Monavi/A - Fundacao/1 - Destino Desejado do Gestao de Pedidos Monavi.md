---
tags: fundacao, destino-desejado, gpm
Data de Criacao: 2026-12-13
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: 'README', why: 'Vincula a vontade de Leonardo à abertura do GPM'}
---

SE avaliando a direção ou o encerramento do GPM:
  consultar a vontade de Leonardo e conferir os critérios de fim
SENAO:
  nenhuma ação necessária

> Escopo: vontade de Leonardo, efeitos na operação e condições de encerramento | a execução está no Caminho e na Sequência.

# 1 - Destino Desejado do Gestão de Pedidos Monavi

## 1. A vontade

[usuario] Registro do pedido de Leonardo de 2026-12-12.

> Quero que o CardápioWeb fique só como ponte de entrada para o site atual, o iFood e a 99Food. Quero ter controle total do Gestor de Pedidos, do PDV, da impressão térmica na Epson TM-T20 e do Caixa do Dia dentro do Gestão Certa, com todos os dados no nosso banco. Vamos aproveitar tudo que já existe no ERP, sem refazer do zero. O site próprio em `pizzariamonavi.com.br`, os cupons e os pontos ficam para a Etapa 6.

Com o site próprio operando na Etapa 6, o CardápioWeb segue como ponte de iFood e 99Food.

## 2. O que muda para quem

- **Atendente e caixa** acompanham a fila ao vivo, lançam pedidos no PDV, registram retirada, ajustam itens e pagamentos, imprimem no caixa e fecham o dia no Gestão Certa.
- **Cozinha e KDS** veem os pedidos liberados para preparo com sabores, adicionais e observações. A cozinha avança os pedidos no fluxo já usado.
- **Entregadores e despacho** continuam usando o app e as rotas existentes. A conferência mostra o dinheiro ainda em rota e mantém o cálculo de repasse por km.
- **Dono** acompanha pedidos, vendas, formas de pagamento e fechamento pelo banco do ERP. O site, os cupons e os pontos passam ao Gestão Certa na Etapa 6.

## 3. Não negociáveis

- Proteger a operação das 18h. Validar as alterações localmente em SQLite e PostgreSQL, com bases isoladas, antes de publicar.
- Preservar o lanche gratuito da equipe como consumo interno com CMV e o fiado do colaborador como venda em nome próprio com reflexo na Folha.
- Preservar o repasse por km dos entregadores.
- Operar os portais externos em modo leitura. Enviar retornos de status somente pela API e com autorização.

## 4. Critério de fim

O projeto termina com G01 a G06 fechados pelas medidas do documento de Gaps e com o aceite da operação conferido pelo Operador Principal T3 e devolvido a Leonardo. A operação completa deve cobrir um pedido de cada canal ativo, a liberação para cozinha ou retirada, a impressão, o efeito no caixa e, na Etapa 6, um pedido pelo site próprio com os fluxos de cupom e pontos validados.

Âncora do pedido e responsáveis. [README](../README.md)
