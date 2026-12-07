SE conectando uma conta profissional do Instagram para a Máquina de Post ou renovando a autorização dessa conta:
  aplicar este documento do início ao fim até a verificação real retornar a identidade e as duas permissões exigidas
SENAO:
  nenhuma acao necessaria

> Escopo: manual auto-suficiente para o agente do aluno configurar Instagram API with Instagram Login, obter token longo e ID, guardar a configuracao e validar a conexao. NAO cobre Fanpage, Business Manager, System User, anuncios, Direct, comentarios, webhook, WhatsApp, App Review, servidor nem publicacao de conteudo.

# Manual - Conexao Instagram

> Versão liberada para validação com a turma do Club em 13-07-2026. Se um rótulo da Meta mudar, preserve o objetivo e o sinal de sucesso descritos no passo e registre a divergência para correção do manual.

Este manual é para você, agente de terminal, conduzir o dono da conta. O resultado é uma conexão mínima para a Entrega 4 publicar na conta dele: `instagram_user_id`, `access_token` e `token_expires_at` guardados localmente.

O caminho principal é **Instagram API with Instagram Login**. Ele autoriza o Instagram diretamente, por isso não precisa de Página do Facebook, Business Manager, System User ou servidor.

## Resultado observável

A conexão está pronta quando uma chamada real à API:

- retorna o ID, o nome de usuário e o tipo da conta profissional;
- mostra `instagram_business_basic` como concedida;
- mostra `instagram_business_content_publish` como concedida;
- deixa um `config.json` local com os três campos do `config.exemplo.json`;
- não deixa token, senha ou App Secret no chat, no repositório ou na saída do terminal.

A chamada de identidade prova autenticação real. A consulta de permissões prova que o token está apto a chegar à publicação; publicar uma foto pertence à Entrega 4 e não faz parte deste manual.

## Fronteira entre agente e dono da conta

O agente opera o terminal, o navegador e os arquivos locais. O dono da conta entra somente onde a Meta exige uma pessoa: login, autorização da conta e autenticação em dois fatores.

```
SE a Meta pedir usuário, senha, código de autenticação ou confirmação de autorização:
  pausar a automação → entregar o controle desse campo ao dono da conta → esperar a confirmação → retomar
SENAO:
  o agente executa a etapa sem transferir a operação ao dono
```

```
SE o agente não consegue operar o navegador autenticado desta sessão:
  PARAR → informar que falta controle de navegador → retomar em uma sessão que permita ao agente operar a interface
SENAO:
  continuar
```

Essa barreira existe porque transformar o dono em operador de painel recria o problema que o manual deveria resolver. A variação visual da Meta fica com o agente; o dono cuida apenas da própria identidade.

## Segurança antes de abrir a Meta

Senha, token e App Secret são credenciais. O token permite agir em nome da conta, por isso não pode aparecer em conversa, commit, print, e-mail ou planilha.

```
SE um campo contém senha, código 2FA, token ou App Secret:
  capturar pelo navegador autenticado ou por entrada local mascarada → manter apenas em memória ou arquivo temporário com permissão `600`
  não imprimir o valor → não colar no chat → não inserir o valor literal em comando salvo no histórico
SENAO:
  registrar apenas o dado operacional necessário
```

```
SE algum segredo apareceu no chat, em saída pública do terminal ou em arquivo rastreado pelo Git:
  PARAR → apagar a exposição local → revogar ou regenerar a credencial na Meta → só então continuar
SENAO:
  seguir
```

## Parte 1 - Confirmar os pré-requisitos

### 1.1 Conta profissional

A API aceita contas profissionais do Instagram. Este processo já foi testado com conta **Business**. A documentação oficial também aceita conta **Creator**, mas esse tipo ainda está em validação prática com a turma.

```
SE a conta está como Business:
  registrar `tipo_testado: Business` apenas no relatório de execução local → continuar
SE a conta está como Creator:
  avisar que a documentação aceita o tipo, mas ele ainda está em validação prática neste processo → continuar sem prometer equivalência prática
SENAO (conta pessoal):
  abrir as configurações do Instagram → localizar o objetivo "mudar para conta profissional"
  considerar também rótulos como "Tipo e ferramentas da conta", "Para profissionais" ou "Mudar tipo de conta"
  escolher Business como rota já testada
  sinal de sucesso: o Instagram passa a exibir ferramentas profissionais ou o tipo `Business`
```

### 1.2 Acesso do dono

```
SE o dono consegue entrar no Instagram correto e concluir 2FA:
  continuar
SENAO:
  PARAR → pedir que ele recupere o acesso à conta → retomar somente depois do login funcionar
```

### 1.3 Ambiente local

```
SE a pasta onde a Máquina de Post será instalada contém `config.exemplo.json`:
  usar essa pasta como destino do `config.json`
SENAO:
  copiar o molde desta entrega para a pasta local da Máquina de Post antes de guardar a configuração
```

```
SE o destino está dentro de um repositório Git:
  executar `git check-ignore -q config.json`
  SE o comando retorna sucesso:
    continuar
  SENAO:
    PARAR → escolher um diretório local fora do repositório para o `config.json`
SENAO:
  continuar
```

O pacote não inclui `config.json` real. O teste de ignore continua obrigatório no ambiente do aluno antes de qualquer token ser gravado.

## Parte 2 - Criar o aplicativo Meta

Os nomes e a posição dos itens mudam. A leitura de cada tela se apoia no **objetivo** e no **sinal de sucesso**, porque um único rótulo não sobrevive às mudanças da interface.

### 2.1 Entrar no painel de aplicativos

```
SE o navegador ainda não está em uma sessão Meta autenticada:
  abrir `https://developers.facebook.com/apps/`
  entregar ao dono somente os campos de login e 2FA
  retomar quando a lista de aplicativos ou o painel de criação aparecer
SENAO:
  abrir a lista de aplicativos
```

### 2.2 Criar o app com o caso de uso do Instagram

```
SE ainda não existe um app exclusivo para esta conexão:
  iniciar a criação do aplicativo
  procurar o objetivo "usar a API do Instagram" ou "acessar a Instagram API"
  aceitar rótulos equivalentes como "Create app", "Criar aplicativo", "Use cases", "Other" ou "Business" quando levarem ao produto Instagram
  preencher nome legível e e-mail de contato do dono
  concluir a criação
  sinal de sucesso: o painel mostra um App ID e permite adicionar ou configurar o produto Instagram
SENAO (já existe app do próprio dono com Instagram Login):
  abrir esse app → confirmar que o Instagram usa login direto → continuar
```

```
SE a interface oferecer somente Facebook Login, Pages ou Marketing API:
  voltar à seleção de caso de uso → localizar Instagram API with Instagram Login
SENAO:
  continuar
```

Business Manager, System User e Página não destravam essa tela. Esses elementos pertencem ao caminho antigo de Facebook Login e não são requisitos deste fluxo.

### 2.3 Adicionar e reconhecer o produto correto

```
SE o painel ainda não mostra a configuração do Instagram:
  adicionar ou personalizar o caso de uso Instagram
  procurar rótulos como "Instagram", "Instagram API", "API setup with Instagram login" ou "Configuração da API com login do Instagram"
  sinal de sucesso: aparece uma área para adicionar conta e gerar token do Instagram
SENAO:
  continuar
```

```
SE o painel mostrar um Instagram App ID e um Instagram App Secret próprios:
  associar esses valores ao produto que emitirá o token
  manter o secret fora do `config.json`
SENAO:
  usar o App ID e o App Secret que a própria tela relaciona ao fluxo Instagram Login
```

O secret precisa pertencer ao mesmo cliente que emitiu o token temporário. Este processo já encontrou erro 401 quando um secret do app pai foi usado no lugar do secret específico do Instagram.

## Parte 3 - Adicionar a conta do Instagram

```
SE ainda não aparece uma conta na seção de geração de token:
  acionar o objetivo "adicionar conta do Instagram"
  aceitar rótulos como "Add account", "Adicionar conta", "Instagram accounts", "Generate access tokens" ou "Gerar tokens de acesso"
  entregar ao dono somente o login, o 2FA e a tela de autorização
  pedir autorização somente para:
    `instagram_business_basic`
    `instagram_business_content_publish`
  retomar depois da autorização
  sinal de sucesso: o usuário da conta aparece no painel e existe uma ação para gerar token
SENAO:
  confirmar que o usuário exibido é a conta correta → continuar
```

```
SE a autorização mostrar permissão de mensagens, comentários, insights, anúncios ou Páginas:
  voltar → remover o caso de uso excedente → repetir com somente as duas permissões mínimas
SENAO:
  autorizar
```

```
SE a conta não aparece ou a Meta informa que ela não é elegível:
  confirmar no Instagram que a conta é profissional
  confirmar que o login pertence ao usuário correto
  refazer a adição da conta
SENAO:
  continuar
```

## Parte 4 - Gerar e transformar o token

### 4.1 Gerar o token temporário

```
SE a conta correta aparece na área de tokens:
  acionar "Generate token", "Gerar token" ou ação equivalente
  entregar ao dono somente a reautenticação, o 2FA e a autorização quando a Meta pedir
  capturar o token temporário sem exibi-lo na conversa ou no terminal
  sinal de sucesso: a Meta retorna um token e não mostra permissão recusada
SENAO:
  voltar à Parte 3
```

### 4.2 Trocar por token de longa duração

A troca oficial usa o token temporário e o App Secret correspondente ao Instagram Login. O retorno inclui `access_token`, `token_type` e `expires_in`; `expires_in` é a fonte para calcular a data real de expiração.

```
SE o token temporário e o App Secret correto estão disponíveis em memória segura:
  fazer uma requisição local a `https://graph.instagram.com/access_token` com:
    método: GET
    `grant_type=ig_exchange_token`
    `client_secret=<Instagram App Secret>`
    `access_token=<token temporário>`
  salvar a resposta em arquivo temporário com permissão `600`, sem imprimir o corpo
  validar que a resposta contém `access_token` e `expires_in`
  calcular `token_expires_at` em UTC no formato ISO 8601 a partir do instante atual + `expires_in`
  remover o token temporário e o App Secret da memória → apagar o arquivo temporário depois de gravar o `config.json`
SENAO:
  PARAR → voltar à tela do produto Instagram → obter o par correto sem pedir que o dono cole segredo no chat
```

O token longo normalmente chega com validade próxima de 60 dias. O valor autoritativo é `expires_in` recebido nesta troca, não uma data presumida.

```
SE a troca retorna `Invalid client secret`, OAuthException ou erro 401:
  comparar o App ID do fluxo que gerou o token com o App Secret usado
  SE o painel possui secret específico em "API setup with Instagram login":
    usar esse secret → repetir a troca
  SENAO:
    regenerar o token temporário no mesmo app → repetir a troca
SENAO:
  continuar
```

## Parte 5 - Obter a identidade e validar as permissões

As chamadas usam o token no cabeçalho `Authorization: Bearer`, porque esse formato evita deixá-lo na URL, no histórico ou em logs de proxy.

### 5.1 Identidade real

```
SE o token longo foi obtido:
  fazer `GET https://graph.instagram.com/v25.0/me?fields=user_id,username,account_type`
  enviar o token somente no cabeçalho `Authorization: Bearer`
  não imprimir cabeçalhos nem a requisição completa
  validar resposta HTTP 200 com um item em `data[]` contendo `user_id`, `username` e `account_type`
  guardar `data[0].user_id` como `instagram_user_id`
SENAO:
  voltar à Parte 4
```

```
SE `data[0].username` não corresponde à conta autorizada:
  revogar o token recém-gerado → voltar à Parte 3 → autorizar a conta correta
SENAO:
  continuar
```

```
SE `data[0].account_type` retorna `Business`:
  registrar que o tipo já foi testado neste processo → continuar
SE `data[0].account_type` retorna `Media_Creator`:
  registrar que a documentação aceita o tipo, mas ele ainda está em validação prática → continuar
SENAO:
  comparar o valor sem diferenciar maiúsculas e minúsculas para diagnosticar mudança de formato
  PARAR → não presumir equivalência → conferir a referência oficial atual antes de gerar nova autorização
```

### 5.2 Permissões reais

```
SE a identidade retornou HTTP 200:
  fazer `GET https://graph.instagram.com/v25.0/me/permissions`
  enviar o token somente no cabeçalho `Authorization: Bearer`
  validar na resposta:
    `instagram_business_basic` com status `granted`
    `instagram_business_content_publish` com status `granted`
SENAO:
  corrigir a identidade antes de consultar permissões
```

```
SE uma das duas permissões está ausente, recusada ou com status diferente de `granted`:
  voltar à autorização → pedir somente as duas permissões mínimas → gerar novo token longo → repetir as duas chamadas
SENAO:
  considerar a conexão tecnicamente validada
```

## Parte 6 - Guardar somente o que a Entrega 4 usa

O `config.json` real leva só três campos porque a Entrega 4 não precisa do App ID, App Secret, senha, código 2FA nem token temporário.

```
SE identidade e permissões passaram:
  criar `config.json` no mesmo diretório operacional de `config.exemplo.json`
  aplicar permissão de arquivo `600`
  gravar exatamente:
    `instagram_user_id`: ID retornado por `/me`
    `access_token`: token longo atual
    `token_expires_at`: expiração UTC calculada a partir de `expires_in`
  validar o JSON localmente sem imprimir o campo `access_token`
  SE o destino está dentro de um repositório Git:
    executar `git check-ignore -q config.json`
    sinal de sucesso: o arquivo existe, tem três campos, é válido e está ignorado pelo Git
  SENAO:
    sinal de sucesso: o arquivo existe, tem três campos, é válido e está fora de qualquer repositório
SENAO:
  não criar configuração parcial
```

Formato esperado:

```json
{
  "instagram_user_id": "17841400000000000",
  "access_token": "TOKEN_LONGO_GUARDADO_SOMENTE_NA_MAQUINA_LOCAL",
  "token_expires_at": "2026-09-11T18:00:00Z"
}
```

Os valores acima são ilustrativos. O arquivo versionável desta entrega é `config.exemplo.json`, que contém somente placeholders.

## Parte 7 - Diagnóstico por sinal observado

### Conta ou botão de token não aparece

```
SE o painel não oferece adicionar conta ou gerar token:
  confirmar que o produto é Instagram API with Instagram Login
  confirmar que a conta é profissional
  confirmar que o app está associado ao caso de uso Instagram
  recarregar a área de API Setup e procurar rótulos equivalentes
SENAO:
  seguir
```

### Autorização volta sem as duas permissões

```
SE `/me/permissions` não retorna as duas permissões como `granted`:
  remover a autorização anterior na área de apps e sites do Instagram quando a interface oferecer essa opção
  repetir a autorização marcando somente `instagram_business_basic` e `instagram_business_content_publish`
  gerar novo token longo
SENAO:
  seguir
```

### Erro 400, 401 ou OAuthException na troca

```
SE a resposta cita token inválido, código expirado ou OAuthException:
  gerar token temporário novo → repetir a troca imediatamente
SE a resposta cita client secret inválido:
  usar o secret pareado com o Instagram App ID do mesmo fluxo
SENAO:
  preservar o corpo do erro sem credenciais → comparar com a referência oficial
```

### Erro 190, 102, 463 ou 467 ao validar

```
SE a API retorna erro de token expirado, revogado ou inválido:
  não insistir com o mesmo token
  SE o token longo ainda está dentro de `token_expires_at`:
    tentar uma renovação pela Parte 8
  SENAO:
    voltar à Parte 3 → autorizar novamente → substituir o token local
SENAO:
  seguir
```

### HTTP 403 ou permissão insuficiente

```
SE a identidade funciona, mas a API retorna 403 ou permissão insuficiente:
  consultar `/me/permissions`
  SE `instagram_business_content_publish` não está `granted`:
    repetir a autorização → trocar por token longo → revalidar
  SENAO:
    registrar o corpo do erro sem token → conferir restrição da conta no painel do Instagram
SENAO:
  seguir
```

### Limite temporário

```
SE a Meta retorna erro de limite, excesso de chamadas ou pedido para tentar mais tarde:
  parar novas tentativas → preservar o horário e o código do erro → aguardar a janela indicada pela própria resposta → repetir uma única vez
SENAO:
  seguir
```

## Parte 8 - Renovar antes de 60 dias

Tokens longos podem ser renovados enquanto ainda são válidos. A documentação da Meta informa que a renovação fica disponível depois de pelo menos 24 horas e devolve nova validade; token já expirado exige login e autorização novamente.

```
SE faltam 10 dias ou menos para `token_expires_at` E o token ainda está válido:
  fazer `GET https://graph.instagram.com/refresh_access_token` com:
    `grant_type=ig_refresh_token`
    `access_token=<token longo atual>`
  não imprimir a resposta
  validar novo `access_token` e novo `expires_in`
  recalcular `token_expires_at` em UTC
  substituir os dois campos no `config.json` de forma atômica
  repetir as chamadas `/me` e `/me/permissions`
SENAO (faltam mais de 10 dias):
  nenhuma renovação agora
```

Dez dias é margem operacional do manual, não prazo imposto pela Meta. Ela evita descobrir a expiração no momento de publicar.

```
SE o refresh falha porque o token expirou ou foi revogado:
  voltar à Parte 3 → pedir ao dono login, autorização e 2FA → gerar novo token longo → substituir a configuração → revalidar
SENAO:
  manter o token renovado
```

## Checklist de encerramento

```
SE todos os itens abaixo são verdadeiros:
  `data[0].account_type` retornou `Business` ou `Media_Creator`
  `/me` retornou o usuário correto e um ID
  `/me/permissions` retornou as duas permissões como `granted`
  `config.json` contém somente os três campos do molde
  `config.json` tem permissão local restrita e não está rastreado pelo Git
  `token_expires_at` veio de `expires_in`
  nenhuma credencial apareceu no chat ou no repositório
ENTAO:
  registrar "Conexão Instagram validada" e entregar o caminho local do `config.json` à Entrega 4
SENAO:
  não declarar a Entrega 3 pronta → corrigir o item observável que falhou → repetir a verificação
```

## Fontes oficiais

- [Instagram API with Instagram Login](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/)
- [Get Started](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/get-started)
- [Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/)
- [Access Token](https://developers.facebook.com/docs/instagram-platform/reference/access_token/)
- [Refresh Access Token](https://developers.facebook.com/docs/instagram-platform/reference/refresh_access_token/)
- [App Review](https://developers.facebook.com/docs/instagram-platform/app-review/)

As páginas da Meta mudam de rótulo e posição com frequência. Os objetivos e sinais de sucesso deste manual governam a execução quando a interface visual divergir.
