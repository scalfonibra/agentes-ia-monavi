# Relatório — O que Deu Certo e o que Deu Errado (06/12/2026)

> **Objetivo:** Registrar com clareza o que funcionou e o que quebrou no primeiro dia ao vivo do Chat Plano A (06/12/2026), para **preservar o que deu certo** e **nunca mais repetir os mesmos erros**.

---

## 1. O QUE DEU CERTO (PRESERVAR!)

### Arquitetura e Conexão
- **Login puro no Chrome (`Conectar_Robo.bat`):** abrir o Google Chrome oficial sem automação (`--user-data-dir`) permitiu logar no iFood, na 99Food e no Gmail sem travar na verificação anti-robô.
- **Execução independente do T3 Code:** rodar no PC da pizzaria via `Ligar_Robo.bat` (ou pelo Agendador de Tarefas do Windows) manteve a ponte estável sem cair quando o T3 Code reinicia.
- **Indicadores no topo do Chat PDV:** `Agente: Ligado/Desligado`, `Ponte: Online/Offline`, `iFood: OK/Deslogado` e `99Food: OK/Deslogado` deram visibilidade imediata do estado real.
- **Prioridade na fila e loop de 1s (`a2af690`):** mensagens digitadas pelo operador passam na frente de avisos automáticos, e o robô consulta a fila a cada 1 segundo.

### iFood (o que funcionou ao vivo)
- **Recebimento em tempo real** via WebSocket do Sendbird (`MESG`) + IndexedDB funcionou sem precisar clicar na tela.
- **Envio real confirmado** (`#8452`, `#3731`, `#9570`, `#6515`, `#9023`) quando:
  - A página está limpa em `#/home/order-display/expedition`;
  - O cabeçalho lê `headerOrderCodePill` / `aria-label="Pedido XXXX"` **ignorando** `"Localizador do pedido"`;
  - O cartão na Expedição aceita o código **sem `#`** (`7453 Emilly C.`);
  - O botão de 1º contato usa `[data-test-id="ORDER_DISPLAY_CONSUMER_CHAT_ENTRY_POINT"] button`;
  - Após cada envio, restaura `#/home/order-display/expedition` antes de pegar o próximo pedido.

### 99Food (o que funcionou ao vivo)
- **Recebimento em tempo real** lendo `IMStorageDB` funcionou mesmo com o chat fechado.
- **Envio real confirmado** (`#700041` às 23:33) quando:
  - A gaveta de chat fecha corretamente (`fecharDrawer99` com 4 fallbacks);
  - Ao abrir a gaveta com conversa antiga, clica em `.im-chat-items-icon-back` antes de buscar o novo pedido;
  - A conta logada no robô é **exclusiva** (sem login simultâneo em outro PC/celular).

---

## 2. O QUE DEU ERRADO (NUNCA MAIS REPETIR!)

1. **Misturar iFood e 99Food no mesmo arquivo (`chat_bridge_plano_a.py`):**
   - **Erro:** Mexer para consertar a 99Food acabou quebrando o iFood (que já tinha funcionado na 1ª versão).
   - **Regra nova:** **CRM iFood** e **CRM 99Food** passam a ser **dois arquivos/robôs completamente separados** (`chat_bridge_ifood.py` e `chat_bridge_99food.py`). Uma alteração em um **nunca** encosta no outro.
2. **Não restaurar a tela após cada envio no iFood:**
   - **Erro:** A 1ª mensagem enviava e a 2ª lia o cabeçalho do pedido anterior (`Cabeçalho iFood (#3731) difere do pedido #2107`).
   - **Regra nova:** Sempre voltar à tela base ao trocar de pedido (só reutiliza o chat se a próxima mensagem for do **mesmo** pedido).
3. **Confundir "Localizador do pedido" com número do pedido no iFood:**
   - **Erro:** O texto `"Localizador do pedido 5926 7763"` fazia o robô rejeitar o botão real de chat do pedido `#7453`.
   - **Regra nova:** Sempre ignorar o localizador e ler apenas o pill oficial do cabeçalho (`headerOrderCodePill` / `aria-label="Pedido ..."`).
4. **Exigir `#` antes do número do pedido nos cards (iFood e 99Food):**
   - **Erro:** Os cards reais mostram `7453` ou `700044` sem `#`, então o robô não encontrava o card em 1º contato.
   - **Regra nova:** `#` é sempre opcional (`#?`).
5. **Erro genérico `Cabeçalho (#ausente)`:**
   - **Erro:** Escondia se o problema era a gaveta não fechando, o botão não encontrado ou o cabeçalho vazio, fazendo perder horas no escuro.
   - **Regra nova:** Cada etapa devolve um erro específico e claro.
6. **Rodar `pythonw` sem log ou como filho do T3 Code:**
   - **Erro:** `pythonw` fechava silenciosamente quando não tinha `stdout`, e processos filhos do T3 Code morriam a cada reinício do servidor.
   - **Regra nova:** Rodar sempre com log em arquivo ou via Agendador/atalho independente no PC da pizzaria.
7. **Atualizar no servidor sem avisar que o PC da pizzaria ainda estava na versão velha:**
   - **Erro:** Às 18:57 subimos correção na VPS, mas o PC da pizzaria continuou rodando o ZIP antigo das 18:49.
   - **Regra nova:** Sempre confirmar versão atualizada no PC da pizzaria após deploy da ponte.
