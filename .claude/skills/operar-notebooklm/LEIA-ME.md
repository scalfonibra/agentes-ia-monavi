# Operar NotebookLM

## Leia isto antes de instalar: existe um risco

Este conector não é oficial. Ele usa rotas internas do Google que o Google não abriu para o público. O Google pode bloquear a conta de quem usar.

No pior caso, você perde o acesso à conta. Por que: o Google não autoriza esse tipo de acesso. Ele pode mudar as regras ou bloquear sem avisar.

Se você não quer arriscar a sua conta principal, use uma conta Google separada. Crie uma conta nova só para isso. O NotebookLM dessa conta começa vazio, e você coloca nele só o que quer testar.

O Club não tem controle sobre isso. O Club não consegue desbloquear conta nenhuma. Instale só se você aceita esse risco.

## O que a skill faz

1. Lista os seus cadernos do NotebookLM e abre as fontes de cada um.
2. Faz perguntas a um caderno e traz a resposta com a citação da fonte.
3. Adiciona fontes novas: link, texto colado ou arquivo.
4. Pesquisa na internet e traz fontes novas para o caderno.
5. Cria relatório, áudio, vídeo, slides, infográfico, quiz, cartões e tabela a partir do caderno.

Ela também organiza notas, etiquetas e coleções. Ela só lê por padrão e só escreve quando você pede.

## O que você precisa

1. Um computador com Windows ou Mac. No celular não funciona. O Windows não foi testado (veja o aviso no passo a passo do Windows).
2. O Google Chrome instalado.
3. Uma conta Google com acesso ao NotebookLM (veja o aviso de risco acima).
4. Um agente de terminal: Claude Code, Codex ou Antigravity.
5. Internet e tempo livre. Estimamos uns vinte minutos, mas não medimos. Você faz isso uma vez.

## Caminho fácil: o seu agente instala quase tudo

Este caminho dá menos trabalho, mas ainda não foi testado em nenhum computador. O agente instala o conector e registra no lugar certo. Você só faz o login.

Por que: só você pode entrar na sua conta Google.

1. Descompacte o arquivo `.zip` que você baixou. Aparece a pasta `operar-notebooklm`.
2. Abra o seu agente.
3. Copie e cole este pedido. (MCP é o nome que o agente usa para esse tipo de conector.)

   `Coloque a pasta operar-notebooklm, que está em [CAMINHO DA PASTA], na pasta de skills do meu agente. Leia o LEIA-ME.md dela e faça a instalação: instale o uv se faltar, instale o notebooklm-mcp-cli e registre o servidor MCP notebooklm-mcp com o nome gemini-notebook-mcp. Me avise quando eu precisar rodar nlm login. Não peça minha senha, cookie ou token.`

4. Troque `[CAMINHO DA PASTA]` pelo lugar onde a pasta está. Por exemplo, a pasta Downloads fica em `/Users/seunome/Downloads` no Mac e em `C:\Users\seunome\Downloads` no Windows.
5. O agente pode pedir permissão. Clique em **Permitir**.
6. Quando o agente avisar, faça o login (veja "Fazer o login", abaixo).
7. Feche o agente e abra de novo.
8. Vá para "Como saber se deu certo".

Se o caminho fácil não funcionar, use o passo a passo abaixo.

## Passo a passo no Mac

Aqui você usa o Terminal. O Terminal é a janela onde se digita comando. Você cola cada linha e aperta Enter.

1. Aperte **Command + Espaço**, escreva `Terminal` e aperte Enter.
2. Confira se você já tem o `uv`. Cole `uv --version` e aperte Enter. Se aparecer um número, pule para o passo 4. Se aparecer erro ou "não reconhecido", vá para o passo 3.
3. Instale o `uv`. Cole `curl -LsSf https://astral.sh/uv/install.sh | sh` e aperte Enter. Feche o Terminal e abra de novo.
4. Instale o conector. Cole `uv tool install notebooklm-mcp-cli` e aperte Enter.
5. Confira a instalação. Cole `nlm --version`. Deve aparecer um número de versão.
6. Faça o login (veja "Fazer o login", abaixo).
7. Registre o conector no seu agente (veja "Registrar no seu agente", abaixo).
8. Coloque a pasta `operar-notebooklm` na pasta de skills do seu agente (veja "Colocar a skill no lugar", abaixo).
9. Feche o agente e abra de novo.

## Passo a passo no Windows

Aqui você usa o PowerShell. O PowerShell é a janela onde se digita comando no Windows. Você cola cada linha e aperta Enter.

1. Aperte a tecla **Windows**, escreva `PowerShell` e aperte Enter.
2. Confira se você já tem o `uv`. Cole `uv --version` e aperte Enter. Se aparecer um número, pule para o passo 4. Se aparecer erro ou "não reconhecido", vá para o passo 3.
3. Instale o `uv`. Cole `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` e aperte Enter. Feche o PowerShell e abra de novo.
4. Instale o conector. Cole `uv tool install notebooklm-mcp-cli` e aperte Enter.
5. Confira a instalação. Cole `nlm --version`. Deve aparecer um número de versão.
6. Faça o login (veja "Fazer o login", abaixo).
7. Registre o conector no seu agente (veja "Registrar no seu agente", abaixo).
8. Coloque a pasta `operar-notebooklm` na pasta de skills do seu agente (veja "Colocar a skill no lugar", abaixo).
9. Feche o agente e abra de novo.

Aviso: o Windows não foi testado. Se um passo der erro, copie a mensagem de erro e cole no seu agente. Peça a ele para explicar o erro em linguagem simples.

Se o passo 3 falhar, confirme o comando no site do `uv`: https://docs.astral.sh/uv/getting-started/installation/

## Fazer o login

1. No Terminal (Mac) ou no PowerShell (Windows), cole `nlm login` e aperte Enter.
2. O Chrome abre sozinho.
3. Entre na conta Google que você escolheu. Se o Google pedir código ou confirmação, faça.
4. Espere a mensagem de sucesso no Terminal ou no PowerShell. Depois você pode fechar a janela do Chrome.
5. Confira. Cole `nlm login --check` e aperte Enter. Deve aparecer "Authentication valid", que quer dizer "login válido".

Se o programa perguntar onde guardar o login, escolha a opção sugerida. No Mac, o sistema pode pedir a senha do Mac e um clique em "Always Allow" (sempre permitir). Faça isso primeiro. Se depois o agente ainda disser que você não está logado, rode estas duas linhas, uma de cada vez:

1. `nlm auth storage set file`
2. `nlm login`

Por que: o modo `file` guarda o login num arquivo comum. O modo padrão usa o cofre do computador e às vezes não funciona.

No modo `file`, o arquivo de login fica em texto simples. Não envie esse arquivo a ninguém.

## Registrar no seu agente

O agente precisa saber que o conector existe. Esse passo se chama registrar.

**Claude Code.** Cole esta linha no Terminal ou no PowerShell:

`claude mcp add --scope user gemini-notebook-mcp -- notebooklm-mcp`

Esse comando só existe no Claude Code de terminal. Se ele não existir no seu computador, use o pedido do caminho fácil, que o seu agente executa.

**Codex e Antigravity.** Escreva este pedido ao seu agente:

`Registre no meu agente o servidor MCP notebooklm-mcp (um comando simples, sem argumentos), com o nome gemini-notebook-mcp. Depois me diga se ele aparece na lista de servidores.`

O próprio conector também tem um atalho. Rode `nlm setup add codex` para o Codex ou `nlm setup add antigravity` para o Antigravity. Esse atalho não foi testado por nós.

Depois de registrar, feche o agente e abra de novo. Por que: o agente só lê a lista de conectores quando abre.

## Colocar a skill no lugar

No Claude Code, a pasta de skills é `.claude/skills`, dentro da sua pasta de usuário. Essa pasta começa com um ponto e fica escondida.

1. No Mac, abra o Finder, aperte **Command + Shift + G**, cole `~/.claude` e aperte Enter.
2. No Windows, aperte **Windows + R**, cole `%USERPROFILE%\.claude` e aperte Enter.
3. Abra a pasta `skills`. Se ela não existir, crie. Se o passo 1 ou 2 der erro porque a pasta `.claude` não existe, abra o seu agente uma vez e tente de novo.
4. Arraste a pasta `operar-notebooklm` para dentro de `skills`.
5. Confira o caminho final: `.claude/skills/operar-notebooklm/SKILL.md`.

No Codex e no Antigravity, peça ao seu agente para colocar a pasta no lugar certo. Não tente adivinhar a pasta.

## Como saber se deu certo

1. Abra o seu agente.
2. Escreva: `Lista os meus cadernos do NotebookLM.`
3. O agente deve chamar o conector e mostrar a lista de cadernos da sua conta.
4. Se a conta é nova, a lista vem vazia. Isso também é sucesso.
5. Para testar mais, escreva: `Cria um caderno chamado Teste e adiciona este link nele: [um link de uma página qualquer].`

Se o agente responder que não encontrou ferramenta do NotebookLM, o registro não pegou. Vá para "Se travar".

## Quando o login expira

O login do Google vence. Ninguém sabe dizer quando. Pode ser em horas ou em dias.

Quando vencer, o agente avisa que o login expirou. Você faz assim:

1. Abra o Terminal (Mac) ou o PowerShell (Windows).
2. Cole `nlm login` e aperte Enter.
3. Entre na conta Google no Chrome.
4. Volte ao agente e peça de novo o que você queria.

Você não precisa instalar nada outra vez.

## Se travar

1. **O comando `uv` ou `nlm` não é reconhecido:** feche o Terminal ou o PowerShell e abra de novo. Se continuar, escreva `uv tool update-shell` (esse comando ensina o computador a achar o programa), aperte Enter e abra de novo.
2. **O login abre o Chrome mas não termina:** feche o Chrome por completo e rode `nlm login` outra vez.
3. **O agente diz que você não está logado, mesmo depois do login:** rode `nlm auth storage set file` e depois `nlm login`.
4. **O agente não vê o NotebookLM:** confira o registro e feche e abra o agente de novo.
5. **O Google pediu verificação, negou acesso ou derrubou o login várias vezes:** pare de usar. Não insista. Use uma conta Google separada.
6. **Nada funcionou:** peça ajuda no grupo do Club. Mande uma foto da tela e diga se o seu computador é Windows ou Mac. Nunca mande o arquivo de login.

## O que foi testado e o que não foi

Testado: o conector foi testado em outubro de 2026, com uma conta real. No Linux, listar cadernos, adicionar fontes, perguntar, pesquisar na internet e criar material funcionaram. No Mac, o autor instalou o conector, fez o login e listou os cadernos pelo Terminal, e funcionou uma vez. O registro no agente e o resto dos testes não foram testados no Mac. O caminho fácil não foi testado em nenhum computador.

Não funcionou no teste: mapa mental, e salvar uma conversa como nota. A tabela baixada como `data_table_xlsx` sai como texto, não como Excel.

Não testado: o Windows inteiro. Também não testamos apagar cadernos, compartilhar cadernos, perguntar a vários cadernos de uma vez e a pesquisa profunda.

A duração do login varia. Nós não medimos por quanto tempo ele dura.

## Segurança: o que você nunca envia

1. Não envie senha, token, cookie ou o arquivo de login no grupo. Nem no privado de ninguém. Cookie e token são dados que provam que você está logada na sua conta.
2. Se alguém pedir esses dados, não envie.
3. O agente nunca deve pedir esses dados a você. Se pedir, pare e feche a conversa.
4. A skill manda o agente pedir o seu sim antes de apagar ou compartilhar. Apagar e compartilhar nunca foram testados.

## O que a skill NÃO faz

1. Não cria a sua conta Google nem assina o plano do NotebookLM.
2. Não faz o login por você. Quem entra na conta é você.
3. Não apaga nem compartilha nada sozinha. A skill manda o agente pedir o seu sim antes.
4. Não funciona sem o computador ligado e com internet.
5. Não garante que o Google mantenha o acesso. O conector não é oficial.
6. Só roda em lote ou em automático se você pedir com clareza. Por padrão ela trabalha uma chamada por vez, no seu ritmo.

---

*Construída ao vivo no Club.*
