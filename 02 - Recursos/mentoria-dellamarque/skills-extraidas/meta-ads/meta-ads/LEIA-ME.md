# Máquina de Post — Meta Ads

Este pacote entrega três peças para o seu agente:

1. `Manual - Conexao Meta.md` — prepara e comprova a conexão com a Marketing API;
2. `analisar-campanha-meta-ads/` — consulta campanhas, anúncios e resultados sem alterar a conta;
3. `gerenciar-campanha-meta-ads/` — cria e edita estruturas com simulação, leitura de volta e confirmação antes de qualquer gasto.

## Como instalar

1. Descompacte este pacote em uma pasta local.
2. Entregue esta pasta ao seu agente e diga: **“Siga o LEIA-ME e instale o pacote Meta Ads.”**
3. O agente deve ler primeiro `Manual - Conexao Meta.md` e conduzir a conexão.
4. Depois, ele deve copiar as duas pastas de skill para o diretório de skills que o agente usa no seu computador.
5. A configuração real deve ficar fora da skill e fora de qualquer repositório. O arquivo `config.exemplo.json` é apenas um molde, sem credenciais.

## Primeiro teste

Depois da conexão, peça em linguagem natural:

- **“Confira minha conexão com a Meta e analise as campanhas dos últimos 7 dias.”**
- **“Liste minhas campanhas e me mostre o que mudaria, sem executar.”**

O agente executará os checks documentados. A instalação e os testes não fazem escrita nem geram gasto.

## Segurança de gestão

- análise nunca altera a conta;
- toda criação nova nasce pausada;
- mudanças são simuladas antes da execução;
- o agente relê o que a Meta gravou;
- ativação e orçamento exigem confirmação própria;
- não envie token, senha ou código de autenticação em conversas ou grupos.

