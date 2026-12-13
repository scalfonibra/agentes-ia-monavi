# Método Monavi — Cardápio e Atendimento

> **Versão 1.0 — Implementada e Publicada na VPS em 13/12/2026** (`paegc/t01-t06`: `c24afaf` e `943d805`, sem alterar a `main`).
> Registra a lógica oficial de cardápio e precificação (`emp_1`) e as 20 regras operacionais aprovadas pelo Leonardo para o atendimento por IA e equipe, já em produção nos 4 serviços Citadel da VPS (`189.24.7.6`).
> A migração automática v4 em `emp_1.atendimento_config` foi validada ao vivo (corrigido o corte antigo em `6000` caracteres em `whatsapp_prompt_regras`, agora com `15.861` caracteres ativos).

---

## Seção 1 — Estrutura e Matemática Oficial do Cardápio (`emp_1`)

### 1.1 Pizzas Pequenas (4 fatias)
- **Regra geral:** sempre **inteira (sabor único)**.
  - Única exceção pronta cadastrada: `id=17` — *Pizza Pequena (4 fatias): Frango c/ Requeijão & Calabresa* — preço normal **R$ 30,00** -> preço promocional ativo **R$ 29,00** (`promocao_ativa=1`).
- **Produto principal (`id=15` — *Pizza Pequena (4 Fatias) - Sabor Único*):**
  - Base: **R$ 3,00** (`promocao_ativa=0`)
  - Complemento `6` (*Escolha um Sabor - Pizza Pequena*, `qtd 1..1`, `regra_preco = media`).
  - Os sabores vêm cadastrados inteiros (sem prefixo `1/2`), variando de `Pizza Mista` (**R$ 26,00**), `Pizza de Calabresa` (**R$ 27,00**), até `Pizza de Carne de Sol c/ Cream Cheese` (**R$ 41,00**).
  - **Preço final ao cliente:** de **R$ 29,00 a R$ 44,00** (base R$ 3,00 + sabor selecionado).

### 1.2 Pizzas Grandes (8 fatias)
- **Regra estrutural do CardápioWeb:** **não existem sabores cadastrados de pizza grande inteira** — **todos** os sabores de Pizza G são cadastrados como **meia pizza (`1/2 - ...`)** com `regra_preco = soma`.
- **Produto principal (`id=16` — *Monte sua Pizza (8 Fatias) - 2 Sabores*):**
  - Base: **R$ 3,00** (`promocao_ativa=0`)
  - Complemento `5` (*Escolha 2 Sabores! (1 Pizza = 2 Sabores) - Pizza (G)*, `qtd 2..2`, `regra_preco = soma`).
  - Cada metade (`1/2 - ...`) custa de **R$ 22,00** (ex.: `1/2 - Mista`, `1/2 - Calabresa`, `1/2 - Brigadeiro`) até **R$ 36,00** (`1/2 - Carne de Sol c/ Cream Cheese`).
  - **Preço final ao cliente:** de **R$ 47,00 a R$ 75,00** (base R$ 3,00 + soma das 2 metades).
- **Matemática oficial para Pizza Grande inteira de 1 sabor / acréscimos (ex.: Premium):**
  - Quando o cliente pede uma Pizza G inteira de um único sabor, no sistema ele escolhe **2 vezes a mesma metade (`1/2 + 1/2`)**.
  - Por conta do `regra_preco = soma`, **cada metade soma o seu próprio acréscimo**:
    - Sabor tradicional (acréscimo `+R$ 0`): **+R$ 0** na pizza inteira.
    - Sabor com acréscimo `+R$ 2` por metade: **+R$ 4** na pizza inteira.
    - Sabor **Premium** (acréscimo **`+R$ 8`** por metade): **1 metade = +R$ 8**, **pizza inteira = +R$ 16** (`2 × R$ 8`).
  - O robô nunca deve informar apenas `+R$ 8` quando o cliente perguntar o adicional para uma pizza **inteira** de sabor Premium.

### 1.3 Combos Ativos, Produtos Prontos e Preços Promocionais (`_preco_efetivo_centavos`)
> No backend (`cardapio_service.py` / `atendimento_service.py`), sempre que `promocao_ativa = 1`, o robô e o sistema utilizam `preco_promocional_centavos` como preço efetivo.

- **`id=21` — *Monte seu Combo: Pizza G + Refri 1l`:**
  - Base normal **R$ 8,00** -> base promocional ativa **R$ 3,00** (`promocao_ativa=1`) + complemento `1` (*Escolha 2 Sabores!*, `qtd 2..2`, `regra_preco = soma`, metades de **R$ 19,00 a R$ 33,00**) + complemento `7` (*Refrigerante - Combo G*, `qtd 1..1`, `regra_preco = soma`: Guaraná 1L **R$ 12,00**, Coca 1L / Coca Zero 1L **R$ 14,00**, Kuat 2L / Coca 2L **R$ 16,00**).
- **`id=20` — *Duas Pizzas Grande (8 fatias) + Refri 2l`:**
  - Base normal **R$ 15,00** -> base promocional ativa **R$ 5,00** (`promocao_ativa=1`) + complemento `9` (*Escolha 4 Sabores! (1 Pizza = 2 Sabores) - 2x Pizza (G)*, `qtd 4..4`, `regra_preco = soma`, metades de **R$ 19,00 a R$ 33,00**) + complemento `11` (*Refrigerante Supremo*, `qtd 1..1`, `regra_preco = soma`: Coca 2L / Kuat 2L **R$ 14,00**).
- **`id=22` — *Duas Pizza Grande (8 Fatias) - Super Desconto!`:**
  - Base normal **R$ 15,00** -> base promocional ativa **R$ 5,00** (`promocao_ativa=1`) + complemento `9` (`qtd 4..4`, `regra_preco = soma`).
- **`id=27` — *Pizza Grande (8 Fatias) + 1x Doce Pequena (4 Fatias) + Refri 2l`:**
  - Base **R$ 1,00** (`promocao_ativa=0`) + complemento `12` (*Escolha 2 Sabores! - Combo Doce*, `qtd 2..2`, `regra_preco = soma`, metades de **R$ 22,00 a R$ 36,00**) + complemento `2` (*Escolha o sabor Doce*, `qtd 1..1`, `regra_preco = soma`: Brigadeiro / Doce de Leite c/ Paçoca **R$ 27,00**, Dois Amores **R$ 30,00**) + complemento `11` (**R$ 14,00**).
- **Pizzas prontas campeãs:**
  - `id=19` — *Combo Pizza (G): 1/2 Frango c/ Requeijão & 1/2 Calabresa + Refri 1l* — base normal **R$ 45,00** -> base promocional ativa **R$ 41,00** (`promocao_ativa=1`) + complemento `7` + complemento `8` opcional (`0..2`).
  - `id=24` — *Pizza Grande (8 fatias): 1/2 Calabresa + 1/2 Frango c/ Requeijão* — preço normal ("de" riscado) **R$ 85,60** -> **preço promocional ativo R$ 47,00** (`promocao_ativa=1`). **Confirmado em 13/12/2026:** não há erro no preço efetivo lido pelo robô (`_preco_efetivo_centavos` já lê **R$ 47,00**). O valor "de R$ 85,60" segue o padrão promocional usado na 99Food/iFood ("dobro pela metade").
  - `id=25` — *Xodó da Casa: 1/2 Calabresa + 1/2 Mista* (**R$ 47,00** direto no CardápioWeb, `promocao_ativa=0`; nos apps 99Food/iFood usa o preço riscado de **R$ 85,60**).
  - `id=26` — *Dupla Arretada: 1/2 Calabresa + 1/2 Muçarela* (**R$ 47,00** direto no CardápioWeb, `promocao_ativa=0`; nos apps 99Food/iFood usa o preço riscado de **R$ 85,60**).
- **Bebidas avulsas:**
  - Guaraná Antarctica 1L (**R$ 12,00**)
  - Coca-Cola Original 1L (**R$ 14,00**)
  - Coca-Cola sem Açúcar 1L (**R$ 14,00**)
  - Coca-Cola Original 2L (**R$ 16,00**)
  - Kuat 2L (**R$ 16,00**; `preco_promocional_centavos` R$ 12,00 está com `promocao_ativa=0`)
- **Disponibilidade verificada ao vivo em `emp_1` (13/12/2026):**
  - **Sabores doces ativos:** `Brigadeiro`, `Doce de Leite c/ Paçoca`, `Dois Amores`.
  - **Sabores doces ocultos:** `Ninho com Chocolate Avelã`, `Ouro Branco`.
  - **Outros itens ocultos:** `Atum` (salgado) e todas as bordas recheadas (`comp 3` e `comp 10` com `status = oculto`), além de `comp 4` (*Deseja Adicionar Mais Molho?* `status = oculto`).

---

## Seção 2 — Regras Operacionais Aprovadas do Método Monavi

### Bloco 1 (aprovado em 13/12/2026)
1. **Aviso proativo de atraso (50 min):**
   - Deve ser enviado **independentemente da etapa do pedido** (entrada, preparo, saiu para entrega) e **independentemente de mensagens anteriores de outro assunto** (inclusive se um humano já respondeu outro tema na conversa).
   - **Trava válida (regra reconciliada no ERP):** além de casos ativos de reclamação grave ou cancelamento (`cancelamento`, `reembolso/estorno`, `pedido_errado_ou_faltando`, `qualidade_ou_avaria`, `reclamacao_grave`), a única trava em conversas normais ocorre quando a própria loja/equipe já enviou nos últimos **20 min** uma mensagem tratando especificamente daquele mesmo assunto (posição da entrega / status da rota).
2. **Recado ou complemento para o entregador** (ex.: *"avisa ao motoboy que é ap 189"*, *"tocar interfone"*, *"portão azul"*):
   - **Nunca** classificar como `alteracao_endereco` grave nem travar a conversa por isso.
   - A IA deve responder com simpatia confirmando que o recado foi repassado ao entregador, gerar **alerta leve** para a equipe e **gravar automaticamente na observação da entrega** visível no app do entregador (e atualizar observação do cliente quando pertinente).
3. **Bairros bloqueados / de exceção (`Vila Almeida`, `Jardim Petrópolis`, `Santo Amaro` e endereços recusados pelo site):**
   - Por regra geral não entregamos nesses bairros (`Vila Almeida` oscila por segurança; `Jardim Petrópolis` foi excluído e só sai em exceção de rota).
   - **Nunca** responder de forma seca nem mencionar "área perigosa" ou risco ao cliente.
   - **Padrão de resposta:** acolher com cordialidade e encaminhar para o setor/atendente responsável avaliar a possibilidade naquele momento (ex.: *"Vou passar para o setor responsável / para uma atendente verificar se conseguimos entregar seu pedido agora, aguarda só um minutinho!"*).
4. **Vale-refeição / Alimentação:**
   - Aceitamos **apenas Pluxee** (`Alimentação` / `Refeição`).
   - Qualquer outra bandeira (`Ticket`, `VR`, `Alelo`, etc.) deve ser recusada educadamente na hora, sem travar nem escalar para humano.
5. **Localização oficial da pizzaria:**
   - Endereço oficial confirmado no Bloco 3: **Rua São João, 4A — Chã da Jaqueira, Maceió - AL** com retirada na loja em **20 minutos** (substitui referências antigas como `Av. Monte Castelo, 140`).
   - Link curto oficial do Google Maps (`Pizzaria Monavi`): pendência opcional para inserir agora ou depois.
6. **Atendimento fora do horário (após 00h):**
   - Já ativo em produção (`412b014`): responder dúvidas do cliente com cordialidade, lembrar educadamente que o expediente já encerrou às 00h, convidar para pedir a partir das 18h e **nunca** fazer perguntas de fechamento de venda (como *"Qual vai ser o sabor de hoje?"*).

### Bloco 2 (aprovado em 13/12/2026)
7. **Formas de pagamento e troca durante o pedido:**
   - Os meios aceitos são **Dinheiro, Débito, Crédito, Vale-refeição Pluxee e Pix**.
   - Quando o cliente pedir para trocar ou confirmar uma forma de pagamento dentro desses meios aceitos, a IA pode **responder tranquilamente confirmando a troca/escolha** (sem travar como erro grave) e gerar **aviso leve** para a equipe atualizar no sistema.
   - Continua proibido confirmar recebimento de comprovante Pix por conta própria ou inventar chave Pix manual (encaminhar conferência de comprovante para a equipe).
8. **Pedido com urgência extrema para adiantar ou cancelar:**
   - Acolher com **empatia**, informar a posição real da entrega e dizer que vamos tentar resolver o problema o mais rápido possível — **sem prometer adiantar nem cancelar sozinho**, escalando imediatamente para a equipe.
9. **Sabores em falta (incluindo doces):**
   - Se **todos** os sabores da categoria estiverem em falta/ocultos no dia, responder diretamente que estão em falta hoje, sem travar a conversa.
   - Quando houver **parte disponível e parte em falta**, responder de forma natural explicando que temos vários sabores no cardápio, mas hoje estamos apenas com os sabores ativos disponíveis (listando os ativos do dia).

### Bloco 3 (aprovado em 13/12/2026)
10. **Respostas curtas de confirmação/agradecimento (`"ok"`, `"obrigada"`, `"tá joia"`, `"tô na porta"`):**
    - Nunca acionar a equipe nem abrir trava humana; ficar em silêncio em `"ok"` / figurinha ou responder curtinho e simpático em agradecimentos / `"tô na porta"`.
11. **Cliente na porta sem encontrar o entregador / casa errada / endereço incompleto:**
    - Acolher e acalmar o cliente na hora, **colher dados complementares** (confirmar se o número/casa está certinho, pedir ponto de referência, bloco/ap ou telefone de contato) e enviar **alerta direto para o entregador da rota** (e equipe) com esses dados — avisando também que o cliente viu a mensagem / está no local — **mesmo se a IA estiver pausada**.
12. **Pendência bloqueante aguardando resposta da equipe (ex.: bairro bloqueado/exceção):**
    - Passar para a equipe, atender o cliente com calma anotando complementos e **não** pressionar para fechar o pedido nem pedir desculpa por demora em poucos segundos.
13. **Contatos internos (entregadores e outros da loja):**
    - Respeitar a separação já feita pelo Leonardo em `atendimento_contatos_internos` (já com 5 contatos de entregadores em `emp_1` + categoria para outros contatos internos da loja), mantendo a IA **100% silenciosa** nesses chats.
14. **Retirada na loja:**
    - Endereço oficial: **`Rua São João, 4A — Chã da Jaqueira, Maceió - AL`** com prazo de **20 minutos** (inclusive em dias de pico).
15. **Previsão dinâmica real de entrega (substituindo o texto fixo "40 a 60 min"):**
    - **Preparo real na cozinha:** **5 minutos** (padrão) a no máximo **10 minutos** estourando.
    - **Estimativa dinâmica calculada pela IA em tempo real** combinando: fila atual de pedidos abertos + entregadores disponíveis/em rota + ritmo recente de entregas concluídas (regra conceitual "última hora", implementada no ERP com janela de **90 min** para manter amostra estatística mesmo fora do pico) + histórico real de entregas (`emp_1`, dez/2026, 706 entregas concluídas: tempo médio em rota `16,2 min`; mediana total `34 min` às 23h, `43–45 min` às 18h/19h/21h/22h e `47 min` / `p80 67 min` às 20h).
    - Em momento tranquilo (ex.: 1–2 pedidos na fila com entregador disponível), usar tempo base curto real (`~20 min`, exibido ao cliente sempre como faixa curta com margem conforme a regra 16, ex.: **`"20 a 30 min"`**, em vez de `50 min`).

### Bloco 4 (aprovado em 13/12/2026)
16. **Margem de segurança na previsão dinâmica:**
    - Exibir sempre uma **faixa curta com pequena folga** (ex.: *"20 a 30 min"* em loja leve, *"45 a 60 min"* em pico) para nunca estourar o prazo e surpreender entregando antes.
17. **Reclamação de qualidade / item errado ou faltando** (pizza fria, sabor trocado, bebida ou item faltando):
    - Acolher imediatamente com **empatia** (pedindo foto só se for sabor/avaria, sem parecer desconfiada), **sem prometer reembolso, cupom ou reenvio por conta própria**, e disparar **alerta urgente** para a equipe resolver.
18. **Cliente pedindo desconto, cupom ou entrega grátis no WhatsApp:**
    - Recusar desconto avulso com simpatia, apresentar os **Combos / Super Desconto** ativos do cardápio que já têm desconto embutido **e destacar o programa de fidelidade/pontos do site (`https://pizzariamonavi.com.br`)**, explicando que a cada pedido pelo site o cliente acumula pontos para trocar por **pizza, refrigerante e cupons de desconto** direto dentro do site (sem travar para humano).
19. **Follow-up automático no WhatsApp (cutucão após 3 minutos):**
    - Manter o lembrete automático após **3 minutos** (`ia_followup_apos_min = 3`) quando o cliente pediu o cardápio / iniciou atendimento e parou de responder (ex.: *"E aí, conseguiu fazer seu pedido? Ficou alguma dúvida ou teve algum problema?"*).
    - **Proibido disparar** quando a conversa estiver aguardando resposta da equipe, em bairro não atendido/bloqueado (ex.: `Vila Almeida`, `Jardim Petrópolis`, `Santo Amaro`) ou já encerrada/desistida — cutucar apenas clientes que realmente dá para atender.
20. **Horário limite do último pedido:**
    - Último pedido aceito até **23:59**; a partir de **00:00** a pizzaria já está fechada (aplicando a regra de atendimento educado fora do horário sem perguntas de fechamento).

---

## Seção 3 — Implementação no ERP (`paegc/t01-t06` — ✅ Publicada na VPS em 13/12/2026)

Todos os **4 pacotes** do Método Monavi v1.0 (commits `c24afaf` e `943d805`, sem alterar a `main`) foram implementados, testados (`test_atendimento_*` + suítes dedicadas: zero falhas em todos os blocos executados) e publicados via Citadel na VPS (`189.24.7.6`) em **13/12/2026**:

1. **Pacote 1 — Base de Conhecimento, Prompt e Cardápio (`atendimento_service.py` + `atendimento_config`) — ✅ Implementado e ativo na VPS:**
   - Matemática oficial das meias-pizzas (`1/2`, Premium `+R$ 8` por metade / `+R$ 16` na inteira).
   - Retirada em `Rua São João, 4A — Chã da Jaqueira, Maceió - AL` em **20 min** (substituindo `Av. Monte Castelo, 140`).
   - Formas de pagamento (`Dinheiro`, `Débito`, `Crédito`, `Pluxee`, `Pix`) + troca tranquila sem trava grave + alerta leve.
   - Sabores em falta listando apenas os ativos do dia; recusa de cupom avulso oferecendo Combos/Super Desconto + programa de pontos do site (troca por pizza, refrigerante e cupons no site, com trava anti-cupom inventado mantida).
   - Urgência empática sem promessa, reclamação de qualidade sem promessa + alerta urgente, e corte exato em `23:59`.
   - Limite de `whatsapp_prompt_regras` ampliado para `24.000` caracteres e hashes legados (inclusive `V2[:6000]` da VPS) adicionados, garantindo migração automática completa em `emp_1` (`whatsapp_prompt_regras` `15.861` chars, `whatsapp_prompt_fatos` `3.102` chars, `instrucoes_atendimento` `6.196` chars).
2. **Pacote 2 — Higiene de Conversas, Travas e Follow-up (`atendimento_service.py` + `atendimento_followup_proativo.py`) — ✅ Implementado e ativo na VPS:**
   - Eliminada trava humana e aviso *"vou confirmar com a equipe"* em respostas curtas (`"ok"`, `"obrigada"`, `"tá joia"`, `"tô na porta"`) e figurinhas/emojis puros.
   - Corrigido loop pós-resumo de pré-pedido (`Ednaldo #458` -> passa prazo dinâmico) e garantido atendimento calmo sem pressão nem desculpas prematuras durante pendência bloqueante em bairro bloqueado (`Araújo Beauty #462`).
   - Silêncio absoluto para contatos em `atendimento_contatos_internos` e inclusão automática dos telefones ativos da tabela `entregadores`.
   - Blindado o follow-up automático de 3 min contra disparo na madrugada (`00h–06h`), em pré-pedido pronto, bairros bloqueados (`Vila Almeida`, `Jardim Petrópolis`, `Santo Amaro`), aguardando equipe ou conversas desistidas/encerradas.
3. **Pacote 3 — Operação na Rua e Entregadores (`atendimento_service.py` + `despacho_service.py`) — ✅ Implementado e ativo na VPS:**
   - Proativo de 50 min universal em qualquer etapa e independentemente de conversa humana anterior sobre outro assunto (bloqueando apenas complaint/cancelamento ou aviso recente <20 min sobre status/rota).
   - Recado ao motoboy gravado automaticamente na observação da entrega no app do entregador (`registrar_observacao_atendimento_pedido`) + alerta leve sem trava grave.
   - Protocolo **cliente na porta / entregador não encontrado / endereço incompleto**: acolhe, colhe referência/bloco/telefone, rompe pausa humana quando aplicável e dispara alerta urgente direto ao entregador da rota + equipe nos 3 canais (incluindo WhatsApp).
4. **Pacote 4 — Previsão Dinâmica Real de Entrega (`atendimento_service.py`) — ✅ Implementado e ativo na VPS:**
   - Cálculo em tempo real (`calcular_previsao_entrega_dinamica_con`) usando preparo real (**5–10 min**) + fila de pedidos abertos + entregadores disponíveis/em rota + ritmo das últimas entregas (90 min), exibindo faixa curta com margem de segurança (com fallback automático para o texto padrão quando o despacho estiver ocioso/zerado).
- **Reconciliação preservada da VPS (`943d805`):** mantida integralmente a aba **⚠️ Atenção / Troco (`atencao_especial`)** subida hoje cedo na VPS (com correção de contador `atencao_total` e guarda para contatos virtuais) e corrigida a ordem da migração SQLite no bootstrap do `backup_diario.sh` (`exportar_espelho_sqlite.py` voltou a passar `134` tabelas / `440.502` linhas / `integridade=ok`).
- **Pendência opcional única:** link curto oficial do Google Maps da Pizzaria Monavi (pode ser inserido depois se o Leonardo quiser).
