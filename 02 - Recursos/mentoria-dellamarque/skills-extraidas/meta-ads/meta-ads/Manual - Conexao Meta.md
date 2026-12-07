# Manual de Conexão Meta

## Prepare Meta Ads para análise e gestão segura

Este manual leva você até uma conexão comprovada para as duas capacidades do Club:

- **analisar campanhas**, com consultas à Marketing API e aos Insights;
- **gerenciar campanhas**, com criação e atualização protegidas por simulação, status pausado e confirmações separadas.

O caminho principal termina quando os checks e smokes **somente de leitura** passam. Criar, editar ou ativar campanha é outro trabalho, conduzido pela skill apropriada depois de autorização.

Instagram orgânico, Direct e WhatsApp Cloud aparecem no fim como trilhas independentes e opcionais. Eles não são requisito para analisar ou gerenciar Meta Ads.

---

## 1. O mapa da conexão

A conexão comum usa:

1. um negócio e uma conta de anúncios na Meta;
2. um App Meta com o produto ou caso de uso **Marketing API**;
3. um token de acesso enviado no header `Authorization: Bearer`;
4. o ID conhecido da conta de anúncios;
5. as permissões e os ativos necessários para a capacidade desejada;
6. uma configuração local protegida;
7. o cliente da skill na versão configurada da Graph API.

A versão padrão atual é `v25.0`. Ela pode ser substituída pela configuração, e todas as operações usam a mesma versão configurada.

### O que é obrigatório, condicional ou fora do fluxo

| Situação | O que precisa | Classificação |
|---|---|---|
| Provar o token | App Meta adequado e token válido | **Obrigatório** |
| Analisar campanhas | `ads_read` e conta de anúncios atribuída; `ads_management` também passa no check de leitura | **Obrigatório para análise** |
| Preparar gestão | `ads_management` e conta de anúncios atribuída | **Obrigatório para gestão** |
| Operar ativos próprios | Standard Access, quando a Meta permite ao app atuar somente nos ativos do próprio negócio | **Conforme o modelo de acesso** |
| Operar contas de terceiros | Advanced Access de `ads_read` e/ou `ads_management`, conforme a operação | **Obrigatório para terceiros** |
| Usar identidade de Página/Instagram | `pages_show_list`, Página atribuída e Instagram profissional vinculado quando necessário | **Condicional** |
| Medir conversão fora da Meta | Pixel/dataset e evento compartilhados com a conta | **Condicional** |
| Usar público personalizado | Público já existente, acessível e apto | **Condicional** |
| Subir imagem | Arquivo de imagem local existente | **Condicional** |
| Publicar e veicular | Conta apta e forma de pagamento válida | **Obrigatório só para ativação/veiculação** |
| Webhook, Conversions API, leads recebidos, Direct ou WhatsApp | Integrações separadas | **Fora do caminho Ads** |

Forma de pagamento não é necessária para provar uma conexão de leitura. Ela passa a importar quando uma campanha será ativada e poderá gerar gasto.

---

## 2. Organize os ativos no portfólio empresarial

Entre nas configurações do negócio da Meta e confirme:

- você está no portfólio empresarial correto;
- a conta de anúncios correta pertence ao negócio ou foi compartilhada com ele;
- o usuário ou usuário do sistema que emitirá o token recebeu acesso à conta;
- o ID da conta de anúncios foi registrado sem suposições;
- a conta não está desativada ou restrita.

O ID da conta é uma entrada obrigatória. As skills **não** procuram contas por `/me/adaccounts`. Durante o `check`, elas normalizam o valor para `act_<id>` e comprovam a conta com `GET /act_<id>`.

Se o plano for apenas analisar campanhas, você pode seguir sem Página, Instagram, pixel ou público personalizado, desde que a consulta não dependa desses ativos.

### Ativos condicionais

Prepare somente o que o uso real pedir:

- **Página e Instagram:** para criativos que usam a identidade da Página, publicação existente ou placements do Instagram. O Instagram deve ser uma conta profissional compatível e estar vinculado à Página usada.
- **Pixel/dataset e evento:** para otimização e medição de conversões fora da Meta. A conexão só lista e referencia o ativo; não cria Pixel nem configura Conversions API.
- **Público personalizado:** apenas quando o plano o referencia. A conexão lista públicos existentes; não cria nem edita públicos.
- **Imagem:** deve existir como arquivo local para o upload feito pela skill. Não há busca em biblioteca de mídia nem upload de vídeo.

---

## 3. Crie ou selecione o App Meta correto

No painel Meta for Developers:

1. crie um App Meta compatível com o seu negócio ou selecione o app já usado por ele;
2. adicione o produto ou caso de uso **Marketing API**;
3. associe o app ao negócio correto quando o fluxo da Meta pedir;
4. mantenha os dados básicos e os contatos do app atualizados;
5. escolha o nível de acesso conforme quem é dono das contas operadas.

### Standard Access e Advanced Access

- **Ativos próprios:** Standard Access é o caminho normal quando o app atua somente nas contas controladas pelo mesmo negócio e a Meta permite esse uso.
- **Contas de clientes ou terceiros:** solicite Advanced Access para `ads_read`, `ads_management` ou ambas, conforme as capacidades oferecidas.

Não existe uma regra universal dizendo que todo app precisa estar em Live Mode, passar por verificação empresarial ou fazer App Review antes de qualquer leitura. Esses requisitos dependem do tipo de app, token, usuário, ativo e modelo de acesso. Use o painel do seu app para tratar as exigências que a Meta mostrar para o caso concreto.

---

## 4. Conceda o menor privilégio necessário

Escolha a permissão pelo trabalho que será feito:

| Capacidade | Permissão mínima |
|---|---|
| Consultar conta, campanhas, anúncios e Insights | `ads_read` |
| Criar ou atualizar campanhas, conjuntos e anúncios | `ads_management` |
| Descobrir Página e Instagram profissional vinculado por `/me/accounts` | `pages_show_list`, quando exigida pelo tipo de token |

Um token com `ads_management` também é aceito pelo check de análise. `pages_show_list` não é requisito global de Ads: ela só entra quando a descoberta de Página/Instagram é necessária.

Depois de conceder as permissões, atribua ao mesmo usuário ou usuário do sistema a conta de anúncios e cada ativo condicional que será usado. Permissão no token e acesso ao ativo são coisas diferentes; ambos precisam estar corretos.

---

## 5. Gere e proteja o token

Gere o token pelo fluxo compatível com o App Meta e com o usuário ou usuário do sistema escolhido. Confirme que ele pertence ao app correto e contém somente as permissões necessárias.

A duração do token depende do fluxo e das políticas da Meta. Não trate nenhum token como “sempre sem expiração”. Registre como renovar ou substituir a credencial e monitore revogação, validade e mudanças de acesso.

### Regras de segurança

- nunca coloque o token em URL ou parâmetro de query;
- nunca cole o token em conversa, chamado, documento ou e-mail;
- nunca versione o token no repositório;
- nunca deixe o token em arquivo aberto ou com leitura ampla;
- use um arquivo fora do repositório com permissão `600`, ou um gerenciador de segredos que injete a variável no processo;
- se houver suspeita de exposição, revogue e substitua o token.

Os clientes das skills enviam a credencial no header `Authorization: Bearer` e não imprimem o valor.

---

## 6. Configure a conexão local

As duas skills aceitam o mesmo contrato. Escolha **uma** das formas abaixo.

### Opção A — variáveis de ambiente

Disponibilize ao processo:

```text
META_ADS_ACCESS_TOKEN=<TOKEN_PROTEGIDO>
META_ADS_ACCOUNT_ID=<ID_DA_CONTA_DE_ANUNCIOS>
META_GRAPH_API_VERSION=v25.0
```

`META_GRAPH_API_VERSION` é opcional; sem ela, o padrão atual é `v25.0`.

Se usar um arquivo de ambiente, mantenha-o fora do repositório e restrinja antes de preenchê-lo:

```bash
chmod 600 /caminho/fora-do-repositorio/meta-ads.env
```

Carregue o segredo sem imprimi-lo no terminal e sem salvá-lo no histórico do shell.

### Opção B — arquivo JSON

Crie um JSON fora do repositório:

```json
{
  "access_token": "<TOKEN_PROTEGIDO>",
  "ad_account_id": "<ID_DA_CONTA_DE_ANUNCIOS>",
  "api_version": "v25.0"
}
```

Proteja o arquivo:

```bash
chmod 600 /caminho/fora-do-repositorio/meta-ads.json
```

Depois, informe ao processo somente o caminho:

```text
META_ADS_CONFIG=/caminho/fora-do-repositorio/meta-ads.json
```

Se variáveis de ambiente e JSON estiverem presentes ao mesmo tempo, as variáveis de ambiente vencem. O host usado é `https://graph.facebook.com`, com HTTPS, timeout de 45 segundos e paginação por cursor.

---

## 7. Prove a conexão de análise

Abra o diretório instalado da skill `analisar-campanha-meta-ads`. Estes são os comandos reais do cliente:

```bash
python3 scripts/meta_ads_read.py check
python3 scripts/meta_ads_read.py snapshot --level campaign --date-preset last_7d
```

O primeiro comando faz somente leitura:

- `GET /me` para provar a identidade;
- `GET /me/permissions` para aceitar `ads_read` ou `ads_management` concedida;
- `GET /act_<id>` para provar a conta, moeda, fuso e estado.

O snapshot consulta Insights da conta no nível de campanha. Não é webhook e não “recebe eventos”: é uma consulta feita naquele momento à Marketing API.

### Análise pronta

Considere a conexão de análise pronta quando:

- o `check` retorna `ok: true`;
- a identidade e a conta são reconhecidas;
- moeda e fuso estão corretos;
- `ads_read` ou `ads_management` aparece como `granted`;
- o snapshot retorna dados ou um conjunto vazio válido, sem erro de autenticação ou permissão.

Um retorno vazio pode significar que não há entrega no período. Ele não prova, sozinho, que pixel, evento ou atribuição estão corretos.

---

## 8. Prove que a credencial está apta para gestão

Abra o diretório instalado da skill `gerenciar-campanha-meta-ads` e rode:

```bash
python3 scripts/meta_ads_write.py check
python3 scripts/meta_ads_write.py list --level campaign
```

Quando os ativos condicionais forem usados, acrescente somente as descobertas aplicáveis:

```bash
python3 scripts/meta_ads_write.py assets --type pages
python3 scripts/meta_ads_write.py assets --type pixels
python3 scripts/meta_ads_write.py assets --type audiences
```

Esses comandos também são somente de leitura. O `check` exige `ads_management`, mas **não faz POST**. Portanto, ele prova uma **credencial apta para gestão**, não uma escrita real.

As descobertas implementadas são exatamente:

- Página e Instagram profissional vinculado: `GET /me/accounts`;
- pixels/datasets acessíveis: `GET /act_<id>/adspixels`;
- públicos personalizados acessíveis: `GET /act_<id>/customaudiences`.

Não existe descoberta de conta por `/me/adaccounts`, nem descoberta de biblioteca de mídia.

### Gestão pronta

Considere a configuração pronta para entrar no fluxo seguro de gestão quando:

- o `check` retorna `ok: true` com `ads_management=granted`;
- a identidade, a conta, a moeda e o fuso são reconhecidos;
- a listagem de campanhas funciona;
- cada ativo realmente necessário aparece na descoberta correspondente;
- a imagem escolhida existe como arquivo local, quando houver upload;
- conta e pagamento estão aptos antes de qualquer ativação.

Pare aqui. Não faça um POST apenas para “testar a conexão”. A primeira escrita deve nascer de um pedido real, de um plano revisado e de autorização explícita.

---

## 9. O que acontece quando a gestão for usada

As operações de escrita são atômicas. Não existe um comando monolítico que cria tudo de uma vez.

Quando uma estrutura nova for autorizada, a skill:

1. executa `check` e descobre os ativos necessários;
2. monta o plano e simula cada comando sem `--execute`;
3. depois da autorização, cria `campanha → conjunto → upload da imagem → criativo → anúncio`;
4. injeta em cada etapa o ID devolvido pela anterior;
5. força campanha, conjunto e anúncio novos para `PAUSED`;
6. para no primeiro erro, mantendo pausado o que já foi criado;
7. relê cada objeto com `details` e compara com o plano.

Ativação é uma segunda decisão financeira. Ela exige confirmação separada e só ocorre depois da leitura de volta. O runtime implementado cobre leitura, Insights e breakdowns, criação, upload de imagem e atualização; não cobre exclusão, upload de vídeo ou criação de Pixel, público, Página ou Instagram.

---

## 10. Consulta não é recebimento por webhook

**Insights** são buscados ativamente pela skill com uma requisição à API. Eles servem para analisar gasto, entrega e resultado atribuído pela Meta.

**Webhook** é um endpoint que recebe eventos enviados pela Meta, como mensagens ou comentários. Webhook, leads recebidos, Conversions API e eventos assíncronos não fazem parte da conexão exigida por estas duas skills de Ads.

Se a análise mostrar zero conversões, não conclua automaticamente que não houve vendas. Primeiro confirme se Pixel/dataset, evento e rastreamento estavam configurados e enviando sinal.

---

## 11. Trilhas opcionais e independentes

### Instagram orgânico e Direct

O DellOS também pode listar e publicar conteúdo, consultar comentários e mensagens e responder por integrações próprias do Instagram. Essa trilha pode exigir Página, Instagram profissional, permissões específicas, token próprio e webhook para recebimento.

Nada disso bloqueia análise puramente Ads. Para identidade e placements de anúncios no Instagram, a trilha Ads precisa apenas da Página atribuída, do Instagram profissional vinculado e da permissão de descoberta quando aplicável.

### WhatsApp Cloud

O DellOS também pode enviar mensagens e templates e tratar eventos do WhatsApp por uma conexão separada. Essa trilha envolve App/caso de uso do WhatsApp, WABA, número, permissões, token, regras de pagamento e webhook próprios.

Não misture o token nem os requisitos do WhatsApp com a Marketing API. WhatsApp Cloud não é requisito para nenhuma das duas skills de Meta Ads.

---

## 12. Problemas comuns

### `CONFIG_ERROR`

Confira se o processo recebeu `META_ADS_ACCESS_TOKEN` e `META_ADS_ACCOUNT_ID`, ou se `META_ADS_CONFIG` aponta para um JSON válido. Confirme também que a versão tem formato `vNN.N`.

### Erro 190

O token está inválido, expirado ou revogado. Substitua a credencial pelo fluxo correto da Meta e rode o `check` novamente. Não cole o token no pedido de ajuda.

### Falta de permissão

- para análise, conceda `ads_read` ou `ads_management`;
- para gestão, conceda `ads_management`;
- para descobrir Página/Instagram por `/me/accounts`, trate `pages_show_list` quando exigida.

Depois, confirme também a atribuição da conta e dos ativos ao usuário que emitiu o token.

### A conta retornada não é a esperada

Pare. Corrija `META_ADS_ACCOUNT_ID`. O cliente não escolhe outra conta automaticamente.

### Página ou Instagram não aparece

Confirme que a Página foi atribuída ao usuário, que o Instagram é profissional e está vinculado à Página correta e que a credencial pode usar `pages_show_list` naquele fluxo.

### Pixel/dataset ou público não aparece

Confirme que o ativo existente foi compartilhado com a conta de anúncios. A skill lista e referencia esses ativos; ela não os cria.

### A conta lê, mas não pode veicular

Leitura e veiculação têm requisitos diferentes. Confira `account_status`, `disable_reason`, limites e `funding_source_details`. Corrija restrições e pagamento no painel antes de autorizar ativação. Não interprete `balance` como saldo disponível.

---

## 13. Definição final de pronto

| Capacidade | Pronto quando | O que ainda não foi provado |
|---|---|---|
| Análise | `meta_ads_read.py check` e um snapshot de Insights passam | Qualidade do rastreamento e presença de conversões reais |
| Gestão | `meta_ads_write.py check`, listagem e descobertas aplicáveis passam | Escrita real |
| Ativação | Conta apta, pagamento válido, plano aprovado e confirmação financeira futura | Aprovação do anúncio, entrega ou resultado |

Este material foi conferido em 17-08-2026 contra a matriz de operações implementadas na Fase 2. A entrega técnica passou por 6 testes offline de análise e 15 de gestão, totalizando 21 testes, validação estrutural com `quick_validate`, compilação dos scripts, exemplo JSON válido e dry-run com status `PAUSED`. **Nenhuma chamada live foi feita nessa verificação.**

### Política de revisão

Revisar este manual quando:

- a versão padrão da Graph API mudar;
- a Meta alterar permissões, níveis de acesso ou endpoints usados;
- as skills mudarem configuração, comandos, campos ou travas;
- um check real divergir do contrato documentado.

Ao atualizar a versão, confira as duas skills e a matriz da Fase 2 antes de mudar o texto. Não misture versões entre operações.
