Manual Monavi — Versão 6.0
Data: 16/11/2026 (segunda-feira) · Versão anterior: 5.0 (09/11/2026)


Este manual tem dois usos:


1. Para o Leonardo: explicar, em linguagem simples, como funciona o sistema da Pizzaria Monavi.
2. Como backup (ponto de restauração): se a Lumi ou outro agente for apagado, um assistente novo consegue continuar o trabalho seguindo este documento e o pacote de scripts desta versão (snapshot_v6.0.tar.gz, na mesma pasta do Drive). Antes de perguntar qualquer coisa ao Leonardo, consultar também a Base de Conhecimento Monavi (/workspace/base_conhecimento/base_monavi.md, seção 3.16).


Onde aparece "a confirmar", a informação não foi encontrada nos arquivos ou na memória e precisa ser confirmada com o Leonardo. Este documento não tem nenhuma senha, PIN, token, chave Pix ou número de conta.


________________


0. O que mudou desde a versão anterior (5.0 → 6.0)
Data: 16/11/2026 (segunda-feira). Baseado na memória compartilhada (perfil e diário) de 09 a 16/11/2026, na Base de Conhecimento Monavi (atualizada em 15/11) e nos scripts alterados na semana. O crontab continua sem poder ser lido nesta box (comando crontab indisponível); a seção 4.1 segue a referência de 31/10.


1. Base de Conhecimento Monavi (15/11): arquivo único /workspace/base_conhecimento/base_monavi.md, com fornecedores.csv ao lado: fornecedores e o que cada um vende, contas e maquininhas, receitas por canal, despesas fixas, dívidas, regras do Leonardo, quem faz o quê, o que só ele sabe e as lacunas. Todo agente consulta a base antes de perguntar ao Leonardo e, quando aprende algo novo, atualiza a base com data e fonte. O Leonardo não quer ser perguntado de novo sobre o que já explicou (ex.: Asa Branca = frango e molho; Pena/Expofrios = calabresa e frango; Santa Maria = laticínios). Nova seção 3.16.
2. Conciliação semanal dos boletos de fornecedores recorrentes (15/11): Santa Maria, Pena/Expofrios e Asa Branca não se perguntam ao Leonardo. Cada pagamento é batido com as fotos das notas que ele manda; atraso gera juros, então o valor pode não bater exato. Ao Leonardo vai só a lista "teve nota / não teve nota". Seção 3.17.
3. Notas de compra vão direto à Lumi (11/11; substitui a regra de 08/11): o Leonardo manda os QR codes e as fotos das notas para a Lumi, que puxa os itens na Sefaz, mostra para ele confirmar e só depois lança na Base Monavi. Não passam mais pelo Compras Monavi. O site da Sefaz AL costuma ficar desligado à noite e no fim de semana: tentar de segunda a sexta, de dia (por volta das 10h). Rotina nova "Checar volta da Sefaz AL" (dias úteis, 10h) para as notas pendentes (seção 4.2).
4. Financeiro (15/11): a 99Food não tem conta a pagar (só repasse; o relatório do que a 99 pagou não é fatura). Dados que estão nos portais (repasse da 99, arquivos do iFood etc.) a Lumi pede à Lua (só leitura), nunca ao Leonardo. Os R$ 4.000 de 11/11 na Conta iFood são empréstimo no cartão de crédito iFood, 12x na fatura, repassado ao Leonardo: é dívida da empresa, não despesa. Equatorial e BRK podem ser da pizzaria ou da casa e os valores são lidos no extrato do mês (não são fixos); Agroboyz não tem valor fixo. Seções 3.9, 3.12 e 3.17.
5. Painel e contagem (15 e 16/11): os cards dos entregadores mostram, ao lado do nome, "N entregas · X min por entrega", como parâmetro, sem texto depreciativo embaixo (painel/cards.py, 15/11). Na contagem de pedidos vendidos e na média por dia vendido ficam fora os pedidos do lanche da equipe, do Leonardo e da Jasmim. Hudson Rafael está na lista de entregadores.
6. Scripts alterados na semana: painel/cards.py (parâmetro neutro ao lado do nome, só recado positivo), painel/gerar_painel.py (lê min_trecho e recalcula a pontuação que faltar, inclusive o "Entregador da semana", correção de 10 e 15/11), painel/folha_diaria.py (12/11: fiado já abatido ou já listado não é descontado de novo), painel/entregadores_meianoite.py (12/11: caminho dos relatórios). Novo estudo só de leitura: relatorios/diagnostico_queda_vendas_2026-11-14.md (queda forte da 99, seção 7).
7. Rotinas (seção 4.2): a lista foi conferida com a agenda atual. Entraram na tabela: Atualizar planilha da Base Monavi (diária 8h), Rechecagem CardapioWeb 7 dias (06:09), Entregadores à meia-noite (00:05), Checar volta da Sefaz AL (dias úteis 10h, nova) e o lembrete das notas em observação (pausado). A rotina de avaliações tem horário confirmado: 14h, domingo e terça a sábado.
8. Itens "a confirmar" resolvidos: horário da rotina de avaliações (14h); "Pedro" dos entregadores é o Pedro Bueno (Base de Conhecimento); diária da Nini é R$ 85 no sábado e no domingo (não só no domingo); o fornecedor da muçarela é Anderson de Andrade Justino ("Anderson Serra" é só o nome de uma linha antiga em contas_pagar.csv). Seguem em aberto os demais da seção 7.
9. Esta geração: crontab não capturado (o crontab.txt do pacote registra a indisponibilidade; referência em crontab_ref_painel.txt) e os textos salvos das rotinas não puderam ser lidos (a ferramenta de leitura de rotinas não estava disponível nesta execução; o pacote traz nome, agenda e função de cada uma, seção 4.2).
0.00 O que mudou na 5.0 (09/11/2026)
Data: 09/11/2026 (segunda-feira). Baseado na memória compartilhada (perfil e diário) de 02 a 09/11/2026. O crontab não pôde ser lido nesta geração (comando crontab indisponível na box); a seção 4.1 segue a da 4.0 e o horário novo do dia (abaixo) vem da memória.


1. Autonomia dos agentes (08/11): o Leonardo só quer ser chamado para (a) mexer em site/plataforma (iFood, 99, CardapioWeb: continua proibido sem ordem dele; só leitura/coleta) e (b) marcar pagamento como pago. Coleta, apuração, painel, arquivos e leituras são feitos direto. Ordem da Lumi vale como ordem dele; dúvidas entre agentes vão para a Lumi. O que não puder ser confirmado entra como provisório e não bloqueia a publicação. Falar sempre em português simples, sem mensagens cheias de código.
2. Vocabulário e janela do dia: o processamento diário se chama "apuração do dia" (não "fechamento"). O dia vai das 18:00 às 05:59:59. Dados/Lua coleta às 00:09 e 06:09 e é o único agente nos portais; Financeiro/Estrela faz a prévia ~01:39 (só leitura) e reapura ~07:39 sem publicar. Toda apuração cruza CardapioWeb (origem principal) com iFood, 99, Rede, Stone/Ton, Pluxee e extratos; o Revisor audita isso.
3. Entregadores (08 e 09/11): a apuração só dos entregadores é publicada no painel todo dia logo após a meia-noite (~00:05) como prévia, para saber quanto pagar de diária; o Leonardo autorizou publicar essa parte sem pedir OK (script painel/entregadores_meianoite.py). O Foody só envia a localização durante uma entrega e não informa online/offline; quando faltar tempo online/GPS ativo, o ranking ignora esse critério e o entregador do dia recebe os R$ 10 normalmente. A checagem de GPS ativo deve rodar no Google Apps Script da planilha, não no computador da Lumi. Foody sem lançamento no período = sem adiantamento (zero, não é pendência).
4. Compras e notas fiscais (07/11): a pizzaria não tem e-CNPJ; as notas são puxadas no site da Sefaz/NF-e, resumidas e só lançadas na Base Monavi depois do OK do Leonardo; nada duvidoso ou ilegível é lançado. Notas antigas problemáticas são ignoradas; a partir de novembro vale a foto de cada nota. (Quem recebe as notas mudou em 11/11: agora é a Lumi; ver item 3 da 6.0.)
5. Base Monavi (07/11): banco de dados próprio no computador do assistente é a fonte oficial; a planilha Base Monavi é cópia diária (~8h), somente leitura. O CMV fica na mesma base, na corrente notas → insumos (preço vigente por data) → receitas → fichas técnicas → pedidos, sem banco novo. Preços dos insumos vêm das fotos das notas; receitas só mudam quando o Leonardo mudar. Financeiro (compras, gastos, extratos) conversa com vendas e CMV na mesma base, sem crescer demais.
6. Padrão financeiro Monavi (07/11): compra com nota lançada no dia (após OK), contas a pagar com valor e vencimento, conciliação diária de extrato, dinheiro da empresa separado do pessoal (pró-labore/dividendo), caixa físico contado toda noite, estoque contado.
7. Outros: o ponto da pizzaria é próprio (sem aluguel nem IPTU). Apuração histórica de vendas desde o primeiro registro do CardapioWeb (~2 anos, cruzando iFood e 99; extratos depois, em etapas) para acompanhar o crescimento e montar balancete mês a mês; o Leonardo mandará materiais antigos. Economia de uso (08/11): a Lumi verifica agentes por amostra ou pelos arquivos, pede respostas curtas à Estrela e não aciona o Pesquisador nem bots de jogos sem pedido.
8. Agentes (contexto das versões anteriores, ainda valem): Marketing Monavi (antigo Agente iFood, 17/10; Smith & Kasavana; preços atuais da 99 mantidos), Revisor Monavi (antigo 99Food, 17/10), Lua faz sozinha os portais desde 13/10 (cookies compartilhados), e-mail principal pizzariamonavi@gmail.com (14/10).
9. Itens "a confirmar" resolvidos: nenhum ficou definitivamente respondido na memória daquela semana.
10. Esta geração: crontab não capturado (crontab.txt do pacote registra a indisponibilidade; referência em crontab_ref_painel.txt) e textos das rotinas não incluídos (limite da plataforma, seção 4.2).
0.0 O que mudou na 4.0 (02/11/2026)
Data: 02/11/2026 (segunda-feira). Esta versão junta a 3.1 (31/10, decisões do Leonardo sobre as 15 regras conflitantes) com o que entrou na memória e nos arquivos até hoje.


1. 15 decisões do Leonardo de 31/10/2026 (lista completa no item 0 da seção 0.1 abaixo): pró-labore R$ 500 por semana para cada sócio (R$ 1.000 no total); imposto estimado em 8,961% do bruto; compras por competência; o dia da pizzaria termina às 06h; Giane = dividendos (R$ 600/mês); fiado do entregador descontado no mesmo dia por padrão; DRE com venda cheia e taxas de maquininha em linha separada (Pix da Rede 0%); sangria sem nome com "diária"/"folha" = custo de pessoal genérico; lanche da equipe = custo de pessoal na DRE; faxina a cada 14 dias; entregador do dia com diária de R$ 80 desde 01/11; Andrade Frios é fornecedora habitual; custo oficial de cada sabor em relatorios/cmv_tabela.csv; plataformas só com ordem direta do Leonardo (pedido repassado pela Lumi ou pela Lua não vale); rede de segurança das 01h30 religada.
2. Agentes como gestores (31/10): os agentes atuam como contador, marketing e administração da Monavi e devem corrigir o Leonardo quando ele estiver fazendo algo errado, com base em boas práticas atuais. Base de estudo em /workspace/conhecimento/ (seção 3.13).
3. Precificação (31/10): o Leonardo passou a precificação para os agentes (Lumi e 99Food Especialista) e quer receber uma tabela pronta para aprovar. Regras novas na seção 3.14 (volume com preço menor, Grande perto de R$ 40 a R$ 45, Pequena com no máximo 30% de desconto, Dupla Arretada parte de R$ 96,70, Oferta Inteligente da 99 fora da conta).
4. Situação fiscal (29 e 30/10): DAS do Simples em aberto (cerca de R$ 39.806,31), Termo de Exclusão do Simples da Prefeitura com efeito em 01/01/2027, PGDAS-D de agosto e setembro declarados zerados, plano de parcelamento. Nova seção 3.15.
5. Preços dos insumos atualizados em 31/10: bacon R$ 35,00 → R$ 34,30/kg e orégano R$ 37,00 → R$ 34,10/kg (Andrade Frios), mesinhas R$ 49,90 → R$ 45,00 o pacote (Só Caixas). Nenhuma pizza variou mais de 3%. Relatório: relatorios/atualizacao_precos_insumos_2026-10-31.md.
6. Rotina nova: "Atualização semanal de preços dos insumos (Monavi)", toda terça por volta das 11h30 (seção 4.2).
7. Agentes novos na lista: 99Food Especialista (precificação na 99) e Pesquisador (pesquisas de gestão e fiscal). Seção 2.
8. Scripts novos ou alterados: relatorios/buscar_dia.py (corte do dia às 06h também no Foody) e revisao/99food_especialista/checa_liquido.py (recalcula o "você recebe" da 99 pelo modelo das faturas).
9. Calendário da Jaciara: faxina corrigida para a cada 14 dias (próxima em 04/11).
10. Pendências: entram o Simples/Prefeitura e a confirmação da comissão da 99 na fatura de 04/11 (seção 7).
0.1 O que mudou na 3.0 e na 3.1 (26 e 31/10/2026)
1. DECISÕES DO LEONARDO DE 31/10/2026 (valem sobre qualquer texto antigo deste manual):
   1. Pró-labore: R$ 500 por semana para cada sócio (Leonardo e Jaciara) = R$ 1.000 por semana no total (≈ R$ 4.430 em um mês de 31 dias).
   2. Imposto (DAS): 8,961% sobre o faturamento bruto (estimativa do Revisor, painel/dados/reserva_imposto_config.json), no lugar dos 5%, até o contador confirmar o RBT12.
   3. Compras por competência: o custo do insumo entra na semana em que foi usado ou vendido, mesmo que o boleto seja pago depois (vale para todos os fornecedores, não só Anderson e Asa Branca).
   4. O dia termina às 06h: pedidos da madrugada contam no dia anterior (vendas, CMV, entregas, pagamentos e ranking).
   5. Giane: os R$ 600 por mês (R$ 150 por semana) são dividendos, não são dívida nem pró-labore.
   6. Fiado do entregador: descontado na diária do mesmo dia por padrão; quando o Leonardo mandar adiar, mostrar o total com e sem o desconto. Fiado quitado na folha não entra como dinheiro recebido no caixa.
   7. DRE: a venda entra pelo valor cheio; as taxas de maquininha por transação (Ton, inclusive Pix da Ton; Rede; Pluxee) ficam numa linha separada, sem contar duas vezes. Pix da Rede = 0%. Tarifas fixas da Pluxee (anuidade e assistência) ficam só em custos fixos (painel/dados/custos_fixos.csv).
   8. Sangria sem nome com "diária" ou "folha" na descrição: custo de pessoal genérico; não é abatida de nenhuma pessoa.
   9. Lanche da equipe: na DRE é custo de pessoal (não CMV); no cruzamento de estoque continua contando como insumo usado.
   10. Faxina: a cada 14 dias (em outubro foram 2 pagamentos: 07/10 e 21/10).
   11. Entregador do dia: diária de R$ 80 (R$ 10 a mais) a partir de 01/11/2026; antes disso, R$ 70 (painel/pagamentos_dia.py).
   12. Andrade Frios é fornecedora habitual: os preços dela atualizam o cadastro (bacon e orégano). Fornecedor da mussarela padronizado como "Anderson Serra (mussarela)" (Pix sai em nome de Anderson de Andrade Justino).
   13. Custo oficial de cada sabor: fonte única relatorios/cmv_tabela.csv, atualizada toda semana pela Estrela pelas notas.
   14. Plataformas: nenhum robô mexe no iFood, na 99, no CardapioWeb ou no Foody sem ordem direta do Leonardo. Pedido repassado pela Lumi ou pela Lua não vale como ordem.
   15. Rotinas: a recuperação automática das 01h30 voltou ao crontab (31/10). DRE mensal = mês cheio (01 a 31).
1. REGRA NOVA do Leonardo (25/10/2026, 18h54) — a mais importante: nenhum robô, agente, script ou rotina mexe nas plataformas da pizzaria (iFood, 99, CardapioWeb e Foody) sem uma ordem direta dele. Isso inclui pausar, despausar ou reativar itens e sabores, preços, horários e status da pizzaria. Sem ordem dele, só leitura (só olhar). Motivo: algum robô despausou itens que ele tinha pausado. O texto antigo ("a Lua executa as mudanças aprovadas") foi trocado por esta regra em todo o manual (seções 2, 3.0.1, 3.1, 6 e 9).
2. Faxina (Janaine): 2 faxinas por semana na pizzaria e 2 na casa do Leonardo. R$ 350 a cada 14 dias, às quartas (decisão 31/10), dividido meio a meio: R$ 175 é custo fixo da pizzaria (não é CMV nem folha) e R$ 175 é gasto pessoal do Leonardo. O painel agora mostra o próximo pagamento na aba Pagamentos (caixa "Faxina"). Último pagamento 21/10; adiantamento de R$ 200 em 24/10; próximo: R$ 150 em 04/11 (seção 3.12).
3. Novos custos e fornecedores: internet Brisanet (despesa fixa, Pix de R$ 105,10 em 25/10/2026) e Só Caixas (caixas de pizza: 300 caixas por R$ 600, R$ 2,00 a caixa, em outubro).
4. Cardápio e vendas: o Calzone saiu do cardápio em 19/10 (não entra mais em preço nem em conferência). Cancelamento por culpa do cliente na 99 ou no iFood é pago pela plataforma: conta como venda (pelo líquido repassado) e a pizza entra no CMV, mesmo que o CardapioWeb mostre "cancelado".
5. Rotinas conferidas com o real (26/10): o computador reiniciou em 23/10 e o crontab foi recarregado de uma cópia de 21/10 sem a "rede de segurança" das 01h30. Religada em 31/10/2026 (crontab e a cópia usada pelo garantir_cron.sh; seção 4.1). Entraram na lista as rotinas de avaliações diárias e o lembrete das caixas de pizza (22/10) (seção 4.2).
6. Pendências atualizadas para 26/10/2026 (seção 7) e pacote novo snapshot_v3.0.tar.gz (seção 8).


As mudanças da 1.0 para a 2.0 estão descritas no próprio Manual 2.0 (pasta do Drive).
0.2 O que mudou na 2.1, 2.2 e 2.3 (21/10/2026)
1. Número oficial só com fonte: nenhum número sai como oficial sem citar o arquivo e o valor da fonte. Os CSV oficiais (painel/dados/dados_pedidos.csv) têm a coluna fonte_arquivo ("arquivo=valor"), preenchida pelos programas quando gravam (ver 3.11).
2. Regra nova apaga a antiga: quando uma regra nova substitui outra, o texto antigo é apagado dos arquivos (manual, regras, SPEC), e não só marcado como antigo.
3. Depois de delegar: rodar python3 /workspace/revisao/checagem_diaria.py e mostrar a saída antes de dizer "pronto".
4. Diferença acima de R$ 50 vira pendência obrigatória em painel/dados/pendencias.csv (status "aberto"), repetida todo dia no ALERTAS.log e na checagem até ser resolvida com nota.
5. Alerta de divergência do manual: revisao/checa_manual.py (commit 8b88a57) compara este manual com o crontab, os scripts e as regras, e roda dentro da checagem diária.
6. Bloqueio da 99 acima de 1,1x: se a contagem de pedidos da 99 de um dia passar de 1,1 vez a fatura ou o CardapioWeb, os números da 99 desse dia não são aplicados como oficiais: o dia vira pendência e aparece no painel como ESTIMADO/PENDENTE.
7. (2.3) Pendência que volta, reabre: uma pendência resolvida reabre sozinha se a diferença acima de R$ 50 (ou o bloqueio da 99) continuar aparecendo.
8. (2.3) Fonte nas linhas antigas: painel/preencher_fonte.py preencheu fonte_arquivo em dados_pedidos.csv com as fontes reais, sem mudar nenhum líquido. As 120 linhas com data 01/01/2026 foram removidas em 21/10/2026 por decisão do Leonardo (o painel conta a partir de 01/09/2026; backup em /workspace/backups/dados_2026-01-01_removidos.tar.gz).
9. Decisões do Leonardo de 21/10 (preço da 99 mantido, Jaciara compra, Lua opera o Foody, escala 6x1 etc.) já estão nas seções abaixo.


________________


1. Visão geral da pizzaria
Item
	Como é
	Nome e local
	Pizzaria Monavi, Chã da Jaqueira, Maceió (AL)
	Público
	Baixa renda (salário mínimo, Bolsa Família). Por isso, os reajustes de preço devem ser moderados.
	Proposta
	Pizza saborosa, uma "experiência de sabor". O objetivo é ter lucro em cada pedido, mesmo vendendo menos.
	Canais de venda
	99Food (o maior canal, cerca de 58% da venda), iFood e CardapioWeb (canal próprio: site, WhatsApp, balcão, portal e extensão). O canal próprio é o mais barato para o cliente e o que deixa mais dinheiro. Meta do canal próprio: passar de 26% para 32% em dezembro e 35% em janeiro.
	Entregas
	Aplicativo Foody Delivery (entregadores, coleta e entrega).
	Imposto
	Simples Nacional: 8,961% sobre o faturamento bruto (estimativa do Revisor até o contador confirmar; decisão 31/10; fica à parte do CMV).
	Custos fixos conhecidos
	Não paga aluguel. Energia em torno de R$ 450 a R$ 460 por mês. Internet: Brisanet, paga por Pix (R$ 105,10 em 25/10/2026). Faxina: R$ 175 a cada 14 dias (metade dos R$ 350; seção 3.12). Tarifas fixas da Pluxee (anuidade e assistência) também são custo fixo.
	E-mail principal
	pizzariamonavi@gmail.com (desde 14/10/2026).
	Dias de funcionamento (hoje)
	terça a domingo, 18h à meia-noite; fechada só na segunda (salvo feriado). Feriados de segunda com a pizzaria aberta ficam em /workspace/painel/feriados.csv.
	Horário
	Das 18h à meia-noite, de terça a domingo. Os relatórios do dia (vendas, caixa, entregas, pagamentos e ranking) contam os pedidos até 06h (o dia termina às 06h; decisão 31/10): um pedido das 01h30 conta no dia anterior. Não mexer no horário das plataformas. O fechamento e a conferência automáticos rodam às 01h00 (desde 18/10/2026).
	Impacto nos cálculos
	O Leonardo quer que os cálculos de preço e de ponto de equilíbrio considerem o horário certo (6 dias por semana, terça a domingo, das 18h à meia-noite) e o impacto financeiro. Refeito em 21/10 (seção 7, item 15).
	Observação técnica
	O crontab está de acordo com o horário: fechamento às 01h00 de quarta a segunda (fecha terça a domingo) e rastreio/coletores de terça a domingo a partir das 18h. A "rede de segurança" das 01h30 (criada em 21/10) voltou ao crontab em 31/10/2026 (seção 4.1).
	Capacidade
	25 a 26 pizzas por hora (não pedidos) para entregar em até 1 hora. O forno faz 40, mas o tempo de entrega corta isso pela metade. Um combo com 2 pizzas leva uns 6 minutos e conta como 2.
	

Pessoas:


* Leonardo (dono) e Jaciara (esposa; faz as compras de estoque; o forno está no nome dela).
* Janaine (faxineira): 2 faxinas por semana na pizzaria e 2 na casa do Leonardo (seção 3.12).
* Equipe fixa: Tales e Pedro Bueno (entregadores), Alessandra (atendimento), Cauã e Humberto (auxiliares), Jamerson (produção, à tarde).
* Chamados toda semana, sem ser fixos: Matheus e Jonas. Só no fim de semana: Suan, John e Alisson. Ninho: sexta a domingo, por diária.
* Outros entregadores que aparecem nos registros: Hudson Rafael (Hudson/Rafa), Igor, Everton, Josias, Victor Vinícius, entre outros (Base de Conhecimento, seção 4.4).
* No cadastro antigo dos scripts, alguns nomes aparecem escritos de outro jeito: Alexandra (Alessandra), Douglas Humberto, Nini/Djeniffer e Mateus. A confirmar se Nini é o Ninho.
* Escala 6x1: a equipe trabalha terça a domingo, das 18h à meia-noite, e folga na segunda (21/10/2026). O corte de 1 entregador no fim de semana ficou para depois. O Leonardo quer manter a equipe atual até jan/fev, quando o movimento melhora.
* Carteira assinada: os funcionários ainda não têm carteira. O plano é registrar Humberto, Alessandra, Pedro e Tales, os 4 juntos, em 06/01/2027, com reunião com o contador em novembro.


________________


2. Os agentes e o papel de cada um
O sistema é um time de assistentes (agentes). Cada um tem uma função. Todos falam com o Leonardo só em português.


Agente
	Papel
	Reporta a
	Lumi
	Secretária e supervisora. Recebe os pedidos do Leonardo, distribui para os outros agentes e devolve o resultado "mastigado". Cuida da arquitetura, do código e da gestão de todos os agentes. O Leonardo só diz o que precisa. Pode criar outro agente financeiro para não sobrecarregar a Estrela.
	Leonardo
	Lua
	Chefe da pizzaria: pedidos, vendas e visão geral. Opera os portais, mas só muda alguma coisa (pausar, despausar, preço, horário, status) com ordem direta do Leonardo (regra de 25/10/2026); sem ordem, só olha. As propostas de preço vêm do Marketing Monavi. Copia as avaliações dos portais uma vez por dia (quem analisa é o Marketing). Desde 13/10/2026, faz sozinha o trabalho dos portais iFood, 99Food, CardapioWeb e Foody, um de cada vez (Foody confirmado pelo Leonardo em 21/10), porque todos os agentes usam o mesmo arquivo de cookies do navegador e o uso ao mesmo tempo derrubava os logins. Os logins que faltam são feitos no chat da Lua. O 1Password está conectado lá, com os logins do iFood, do CardapioWeb e do Foody (o da 99 ainda falta).
	Lumi
	Estrela
	Financeiro e notas: análise dos extratos e da DRE, fechamento de caixa, repasses, custos. Ela não compra (quem compra é a Jaciara); lança o estoque e as contas a pagar das notas que a Lumi já confirmou com o Leonardo (desde 11/11/2026 as fotos e QR codes das notas vão para a Lumi, seção 3.16), salva as fotos na pasta "Notas Monavi" do Drive (por mês e fornecedor), mantém um índice para o Revisor conferir e atualiza os preços na planilha de custos sem perguntar quando a nota vem com preço diferente (exceção: compras de emergência, ver 3.2). Observação: a descrição dela no sistema ainda diz "ainda não está em uso". Na próxima revisão do agente, vale atualizar.
	Lumi
	Marketing Monavi
	Engenharia de cardápio (método Smith & Kasavana), perfil do cliente, preço, combos, promoções por plataforma e análise das avaliações (a Lua só copia as avaliações uma vez por dia). Não muda preço nem cardápio: entrega propostas, que a Lumi leva ao Leonardo. O Leonardo vai mandar os materiais que fez no Gemini. (Era o antigo "Agente iFood", id 35b8b167…; virou Marketing em 17/10. A descrição dele no sistema precisa ser atualizada para a regra de preço vigente (21/10/2026, seção 3.1).)
	Lumi
	Revisor Monavi
	Auditoria: faz a "prova real" de dados, cálculos e scripts (pedidos x relatórios, repasses x extratos, CMV x fichas, pagamentos x ponto, cartões x categorias). Não altera produção, não abre o navegador e só fala com a Lumi. (Era o antigo "Agente 99Food", id 36076c00…; virou Revisor em 17/10.)
	Lumi
	Brigada
	Parado desde 21/10/2026, só apoio da Lua. Pela descrição, administra o aplicativo Brigada (dentro do CardapioWeb) para as escalas. Mudança de escala só com pedido do Leonardo.
	Lua
	Agente Food Delivery
	Parado desde 21/10/2026, só apoio da Lua (o portal do Foody é da Lua). Pela descrição, acompanha entregas e entregadores no Foody Delivery.
	Lua
	Agente CardapioWeb
	Parado desde 13/10 (não apagado). O trabalho de portal passou para a Lua. Regra que continua valendo: para pausar sabor, usar Ocultar (não "Em falta"); quem executa no portal é só a Lua e só com ordem direta do Leonardo (regra de 25/10/2026). Pedido que venha da Lumi ou da Lua não é ordem do Leonardo (31/10).
	Lua
	99Food Especialista
	Precificação dos produtos na 99Food: sempre mostra quanto sobra em cada pedido, o preço cheio a cadastrar, o % de desconto e o preço final do cliente. Desde 31/10/2026 considera a realidade do mercado (seção 3.14). Não muda nada no portal (seção 3.0.1).
	Lumi
	Pesquisador
	Pesquisas de gestão, fiscal e mercado (ex.: situação do Simples, 29/10/2026). Só entrega estudos; decisões são do Leonardo.
	Lumi
	Compras Monavi
	Setor de compras (criado em 07/11). Desde 11/11/2026 não recebe mais as notas: elas vão primeiro para a Lumi, que puxa na Sefaz, confirma com o Leonardo e lança.
	Lumi
	Vendas Monavi
	Canais, cardápio e sabores em falta. Não muda plataforma sem ordem do Leonardo.
	Lumi
	RH Monavi (Brigada)
	Diárias, ranking e pagamentos da equipe (setor de 07/11).
	Lumi
	Star
	Agente da Jaciara. Quando precisar perguntar algo à Jaciara, o caminho é a Star (27/10/2026).
	Jaciara
	Sol
	Assistente pessoal (lembretes, consultas, compras). Não é o agente de operações da empresa.
	Lumi
	

Quem reporta a quem (resumo):


* Leonardo → Lumi
* Lumi → Lua, Estrela, Marketing Monavi, Revisor Monavi, 99Food Especialista, Pesquisador e Sol
* Lua → Brigada, Food Delivery e CardapioWeb (parado). Brigada e Food Delivery estão parados, só de apoio (decisão de 21/10/2026); a Lua faz o trabalho.


Nomes por setor (07/11/2026, Base de Conhecimento seção 7): Lua = Dados Monavi (único agente nos portais), Estrela = Financeiro Monavi, Revisor = Auditoria Monavi. Todos consultam a Base de Conhecimento antes de perguntar ao Leonardo.


O texto de instruções de cada agente (como estava em 19/10/2026; não foi possível ler uma cópia mais nova nesta versão) está no pacote, na pasta agentes/. Ao recriar um agente, acrescentar a regra das plataformas de 25/10/2026 (seção 3.0.1), que ainda não está nesses textos.


________________


3. As regras de negócio
3.0 Como as regras mudam
* O Leonardo costuma mandar pedidos por áudio, e às vezes o áudio chega cortado. Quando o pedido não estiver claro, perguntar a ele antes de agir, em vez de adivinhar.
* Quando o Leonardo começa uma mensagem com "regra nova:", ela substitui a regra antiga do mesmo assunto, deve ser salva na memória e o texto antigo deve ser apagado (manual, regras, SPEC, descrições dos agentes), com a data da regra nova. A Lumi também atualiza os agentes envolvidos e este manual na próxima versão. (Confirmado na memória de perfil, 18/10/2026.)
* O Leonardo não entende de programação. Quando precisar fazer algo técnico (GitHub, Cursor, Apps Script), mande instruções simples, uma de cada vez, em português, com textos prontos para copiar e colar. Ele pode mandar prints quando não entender. Um assunto por vez.
3.0.1 Regra das plataformas (REGRA NOVA, 25/10/2026, 18h54)
* Nenhum robô, agente, script ou rotina mexe nas plataformas da pizzaria — iFood, 99, CardapioWeb e Foody — sem uma ordem direta do Leonardo.
* Vale para: pausar, despausar/reativar itens e sabores, preços, horários e status da pizzaria (aberta/fechada), inclusive dentro de rotinas automáticas.
* Sem ordem dele, só leitura: pode olhar, copiar relatórios, conferir o que está pausado e avisar. Não pode clicar em nada que mude a plataforma.
* Motivo: algum robô despausou itens que o Leonardo tinha pausado.
* Se uma rotina "achar" que algo deveria ser pausado ou reativado, ela só avisa a Lumi/Leonardo e espera a ordem.
* Confirmado em 31/10/2026: pedido repassado pela Lumi ou pela Lua em nome do Leonardo NÃO basta. Só vale a ordem direta do próprio Leonardo (no chat dele). Vale para todos os agentes, skills e rotinas.
3.1 Preços
* Preço 99 x iFood — decisão do Leonardo (21/10/2026): os preços atuais da 99 ficam como estão, mesmo acima do iFood em itens comuns (ex.: Calabresa G R$ 71,90 na 99 x R$ 67,00 no iFood). O cardápio próprio (CardapioWeb) é o mais barato.


* Promoções exclusivas da 99 (pizzas que não existem no iFood) têm preço próprio, ajustado para que o líquido final não fique abaixo do mínimo definido pelo Leonardo.


   * Dupla Arretada: pizza exclusiva da promoção de sexta-feira da 99. Pode ficar ativa na 99 a semana toda.


* "Dobro pela metade": o Leonardo coloca o preço cheio num valor que, depois da promoção, da parte que a plataforma cobre e das taxas, deixa o líquido desejado por pizza. A análise é sempre pelo líquido real e pelo CMV de cada canal, com as promoções.


* Nunca cortar as listas de desconto (30% a 50%, "pizza a partir de R$ 10"). Elas dão visibilidade.


* Pedidos de 2 pizzas e combos têm preço mais alto de propósito: o forno assa uma pizza por vez.


* Qualquer mudança nas plataformas (iFood, 99, CardapioWeb, Foody: preço, pausar ou reativar sabor, cardápio, promoção, horário, status) só com ordem direta do Leonardo (seção 3.0.1).


* Calzone: saiu do cardápio em 19/10/2026. Não entra mais na precificação nem nas conferências de preço.


* Nas listas de desconto forte, colocar só sabores comuns (Calabresa, Frango, Mista, Muçarela, Portuguesa).


* Regra do líquido: o líquido de cada pizza deve ser custo da ficha ÷ 0,43 (o custo de cada sabor é sempre o de relatorios/cmv_tabela.csv, fonte única desde 31/10/2026; ex.: Calabresa G = 2 × meia 8,33 = R$ 16,66 em 31/10, então precisa deixar pelo menos cerca de R$ 38,75 de líquido).


* iFood: em 14/10/2026 o Leonardo subiu os preços das pizzas e pausou os anúncios pagos. Depois ele vai deixar os anúncios em 50%. Hits e Campanha Inteligente continuam, porque dão visibilidade. O próximo passo é avaliar o resultado e montar uma estratégia de posicionamento no iFood.


* Ordem combinada dos reajustes: primeiro o iFood se estabiliza e depois vem a 99, com cautela, porque é o canal que mais vende (um item por vez). O plano de 17/10 também prevê reajuste do CardapioWeb na semana de 24 a 30/10 (proposta em reajuste_precos.csv, aguardando aprovação).


* Ferramenta: calculadora de promoção (/workspace/relatorios/plano/calculadora_promocao.xlsx e plano/calc/calculadora_promocao.py).


* Pedidos cancelados só contam como venda se a plataforma pagou de verdade, conferido no extrato de repasse.


* Cancelamento por culpa do cliente na 99 ou no iFood (19/10/2026): a plataforma paga. O pedido conta como venda, pelo líquido repassado, e a pizza feita entra no CMV, mesmo que o CardapioWeb mostre "cancelado".
3.2 CMV (custo da mercadoria) e preço dos insumos
* CMV realista de 42% a 45% do líquido. Meta do plano: até 45% em dezembro e 44% em janeiro. O imposto do Simples (8,961% sobre o bruto, estimativa) fica à parte.
* Cada 1 ponto a menos de mercadoria vale cerca de R$ 240 por semana (estimativa do plano).
* Fonte única do custo de cada sabor (31/10/2026): relatorios/cmv_tabela.csv, atualizada toda semana pela Estrela pelas notas. As fichas técnicas da planilha de precificação servem para montar essa tabela. Regras fixadas pelo Leonardo: todo sabor com cheddar é Premium; pizza P = metade do recheio da G + 260 g de massa + caixa P; 2 saquinhos de flau por pizza; mesinhas (1 na comum, 2 nas com requeijão, cheddar ou cream cheese); calabresa 200 g na G inteira.
* Atualização pelas notas: a Estrela atualiza o preço do insumo na planilha de custos quando a nota vem com preço diferente, sem perguntar (autorizado em 17/10).
* Exceção (desde 18/10/2026): compras de emergência ou de fornecedor alternativo, fora do preço habitual, entram normalmente como despesa e estoque, mas NÃO mudam o preço de referência. A Andrade Frios NÃO é alternativa: é fornecedora habitual (31/10) e os preços dela atualizam o cadastro.
   * Frango: referência R$ 16,99/kg. A compra do Eliano da Conceição (12 kg por R$ 264, ou R$ 22/kg, em 18/10) foi lançada como compra avulsa.
   * Orégano: referência R$ 34,10/kg (Andrade Frios, NFC-e 67457 de 27/10; atualizado 31/10). A compra no varejo (cerca de R$ 200/kg, em 18/10) foi de emergência.
   * Caixas de pizza — Só Caixas: em outubro/2026, 300 caixas por R$ 600 (R$ 2,00 a caixa), caixa parda nº 35, entregues em 21/10. Está lançada como compra de fornecedor alternativo (o habitual é SMB/APS), então não muda o preço de referência. Forma de pagamento: a confirmar (seção 7).
* CMV real x teórico: o script relatorios/cmv_real_x_teorico.py compara o CMV das fichas com as compras reais dos extratos. Regra de 31/10/2026: compras por competência — a nota entra na semana em que o insumo foi usado/vendido, mesmo que o boleto seja pago depois (hoje o script só faz isso automático para a mussarela; os demais fornecedores ainda seguem o extrato — pendência). Quando são pagas por Pix, contam uma vez só.
3.3 Capacidade da cozinha
* 25 a 26 pizzas por hora para entregar em até 1 hora. O gargalo são os picos (sexta e domingo, das 18h às 20h). A sobra de capacidade medida era de quarta e quinta (6 a 12 pizzas por hora). A terça voltou a abrir e ainda não tem dados. As estratégias de marketing devem espalhar a demanda sem passar desse limite.
3.4 Pagamento da equipe
* A semana vai de segunda a domingo e é paga na quarta-feira seguinte.
* Diárias do cadastro: Alexandra/Alessandra R$ 70, Cauã R$ 70, Jamerson R$ 75, Douglas Humberto R$ 75, Nini (Djeniffer) R$ 70 na sexta e R$ 85 no sábado e no domingo. Mateus/Matheus (eventual) R$ 90, só quando aparece na aba Equipe. (Diárias de Jonas, Suan, John, Alisson e Ninho: a confirmar no cadastro.)
* Entregadores: diária de R$ 70 + taxa por entrega (vinda do Foody). Os adiantamentos (registros financeiros do Foody e adiantamentos manuais) são descontados. Em dia de chuva, a taxa de chuva é de R$ 1 por entrega, lançada à parte.
* Feriado: entregadores R$ 80; equipe fixa = escala de domingo com +R$ 20.
* Faltas marcadas na aba Equipe valem zero.
* O resumo semanal sai do script fechamento_semanal.py. O pagamento é feito pelo Leonardo (o sistema não faz Pix).
* Giane: R$ 150 por semana (R$ 600 por mês) = dividendos (decisão 31/10/2026): não é folha, não é pró-labore e não é pagamento de dívida.
3.5 Ranking dos entregadores
* Pontos por dia e por semana, usando o GPS e os pedidos. O ranking é individual, e a semana soma os dias trabalhados.
* Nota do dia = desempenho × disciplina. Desempenho: rapidez (60), volume (15) e rota limpa (25). Disciplina: GPS ligado, coleta marcada no app e pedido finalizado na porta do cliente.
* Para poder ganhar o prêmio: 5 ou mais entregas, GPS de pelo menos 70%, coleta marcada em pelo menos 90%, finalização na porta em pelo menos 85% e, no dia, nenhum alerta grave de parada ou desvio.
* Prêmios: entregador do dia ganha diária de R$ 80 (R$ 10 a mais que os R$ 70) a partir de 01/11/2026, somado automaticamente em painel/pagamentos_dia.py (1º do ranking do dia); antes de 01/11, R$ 70 para todos. Entregador da semana ganha uma pizza.
* Ocorrência registrada (esquecer refrigerante, maquininha, não receber o pagamento, não finalizar com código no iFood/99, abastecer na hora da diária) = −10 pontos no dia e sem prêmio do dia. Falta na folha = −8 na semana.
* Os cards do ranking (dia e semana) para o WhatsApp saem prontos no painel, com tom positivo, sem acusar ninguém. Desde 15/11/2026, ao lado do nome de cada entregador aparece "N entregas · X min por entrega" (ex.: "22 entregas · 10 min por entrega"), só como parâmetro do que cada um fez, sem nenhum texto embaixo depreciando ninguém (painel/cards.py).
* Quando faltar o dado de tempo online/GPS ativo do dia, o ranking ignora esse critério e o entregador do dia recebe os R$ 10 normalmente (08/11/2026).
3.6 Lanche da equipe
* A pizza da equipe é lançada no CardapioWeb no cliente "Pizzaria Monavi", no fiado.
* Esses pedidos não são venda: ficam fora da receita, do ticket médio e da contagem de vendas, e não viram dívida. No cruzamento de estoque entram no consumo de insumos, numa linha à parte "Lanche equipe"; na DRE o custo do lanche é custo de PESSOAL, não CMV (31/10/2026).
* Dia sem pedido "Pizzaria Monavi": o sistema estima 2 fatias por pessoa que trabalhou (meia frango, meia calabresa). Regra vale desde 17/10/2026.
3.7 Caixa, cartões e cobrança de entregador
* Conferência diária do cartão: quando faltar uma venda em débito ou crédito, conferir também os Pix feitos na maquininha da Rede, porque o pagamento pode ter passado como Pix e sido marcado errado. Olhar também as outras maquininhas (Ton) e a Pluxee. Só depois de olhar tudo cobrar o entregador, para ninguém ser cobrado sem necessidade.
* Rede: paga crédito e débito em D+1 útil; Pix no mesmo dia. Taxas observadas (15/10): crédito Master/Visa 2,54% (+1,52% de recebimento automático), Elo 3,34%; débito 1,40% (Elo 2,21%); Pix e voucher 0%. O script relatorios/rede/leitor_rede.py lê sozinho as planilhas do portal (relatorios/rede/portal/*.xlsx).
* Ton: relatorios/ton/leitor_ton.py casa as vendas da Ton (hoje montadas a partir dos prints do app) com os pedidos que ficaram sem venda na Rede. Taxa da Ton (31/10/2026): a venda entra pelo valor cheio e a taxa da Ton (inclusive no Pix da Ton) vai na linha separada "taxas de maquininha" da DRE, junto com Rede (Pix da Rede 0%) e Pluxee por transação. Tarifas fixas da Pluxee ficam só em custos fixos.
* Tudo é juntado por relatorios/conciliar_recebimentos.py --data AAAA-MM-DD, que nunca quebra o fechamento: o que faltar vira "PENDENTE".
3.8 Gastos pessoais x gastos da empresa
* Os gastos pessoais ficam fora da conta da pizzaria. Os cartões de outubro foram separados linha a linha em "empresa", "pessoal" e "a confirmar".
* Carro do Leonardo: R$ 1.500 por mês, até maio de 2027. É pessoal e fica separado.
* Faxina: metade é da pizzaria e metade é pessoal (seção 3.12).
* Recomendação do plano: parar de pagar gastos pessoais com os cartões da empresa e pagar o total das faturas em dia.
3.9 Pró-labore e dívidas fixas
* Pró-labore: R$ 500 por semana PARA CADA sócio (Leonardo e Jaciara) = R$ 1.000 por semana no total (≈ R$ 4.430 em um mês de 31 dias; decisão 31/10/2026). Os R$ 150/semana (R$ 600/mês) da Giane são dividendos, fora do pró-labore.
* Forno Blips (contrato no nome da Jaciara): R$ 1.319 por mês, 15 de 37 parcelas pagas. A 16ª vence em 15/11/2026 e a última (37ª) por volta de 15/08/2028.
* Empréstimo no cartão de crédito iFood (11/11/2026): os R$ 4.000 que saíram da Conta iFood em 11/11, por Pix para a conta pessoal do Leonardo, são empréstimo parcelado em 12x de R$ 466,83 na fatura do cartão iFood (total R$ 5.601,96). É dívida da empresa, não despesa; o Pix ao Leonardo é repasse ao sócio. As 12 parcelas estão em contas_pagar.csv (nov/2026 a out/2027); o dia de vencimento da fatura está a confirmar (seção 7). Fica fora do CMV.
* O que mais aperta é o fluxo de caixa, quando Santa Maria e Pena vencem juntos. O Leonardo costuma guardar o que entra em dinheiro (reserva investida e em espécie).
3.10 Outras regras
* Feriados ficam na lista /workspace/painel/feriados.csv.
* Contagem de pizzas: só pelo CardapioWeb, pedido por pedido (meia = 0,5 pizza).
* Contagem de pedidos vendidos e média por dia vendido (15/11/2026): ficam fora os pedidos de pizza do lanche da equipe, os do Leonardo e os da Jasmim.
* Só 3 canais nos relatórios: CardapioWeb (todo canal próprio), iFood e 99Food.
* Repasses: iFood e 99 pagam a semana de segunda a domingo na quarta-feira seguinte. O painel calcula o repasse pelas regras de taxa; o extrato oficial serve para conferir. Os repasses do iFood caem na Conta Digital iFood e depois vão para o Itaú (15/11/2026).
* 99Food não tem conta a pagar (15/11/2026): o Leonardo só recebe o repasse. O relatório do que a 99 pagou não é fatura nem conta a pagar; quem puxa é a Lua, no portal, só leitura.
3.11 Números oficiais, pendências e conferência (21/10/2026)
* Fonte obrigatória: nenhum número sai como oficial (painel, relatório, mensagem ao Leonardo) sem citar o arquivo e o valor da fonte. Em dados_pedidos.csv, a coluna fonte_arquivo guarda "arquivo=valor" (ex.: 99_liquido_17-10.csv=52.63; com Pluxee: ifood_conciliacao_...xlsx=-1.23 + pluxee_ifood_credito.csv +49.05=47.82). Quem grava é o dados_io.py (a coluna fica no fim; os leitores antigos continuam iguais). As linhas antigas foram preenchidas em 21/10 por painel/preencher_fonte.py (só onde o valor da fonte bate com o líquido); o fechamento diário (rodar_dia.py) grava a fonte de cada pedido novo.
* Pendência obrigatória (> R$ 50): toda diferença acima de R$ 50 (ex.: 99 painel x plataforma no dia, 99 calculado x fatura na semana) vira linha em painel/dados/pendencias.csv com status aberto. O alerta se repete todo dia no painel/logs/ALERTAS.log (no fechamento) e na checagem diária até alguém resolver: python3 /workspace/painel/pendencias.py resolver ID "o que foi feito (arquivo e valor)". Para ver: python3 /workspace/painel/pendencias.py. Pendência resolvida reabre sozinha se a diferença > R$ 50 (ou o bloqueio) continuar sendo detectada; a nota registra "REABERTA".
* Bloqueio da 99 (1,1x): relatorios/fonte99.py bloqueia o dia se a contagem da 99 passar de 1,1 vez a fatura (Ganhos do pedido) ou os pedidos 99 do CardapioWeb. O bloqueio grava no ALERTAS.log, abre pendência e marca os pedidos 99 do dia como estimados (fonte_arquivo = "PENDENTE: 99 bloqueado..."). O painel mostra um aviso "PENDENTE / ESTIMADO, não é número oficial" no topo enquanto houver pendência aberta.
* Divergência do manual: revisao/checa_manual.py (commit 8b88a57 no git de /workspace/revisao) confere este manual com o crontab, os scripts e as regras, e entra na checagem diária como "manual: ...".
* Antes de dizer "pronto": depois de delegar uma tarefa, rodar python3 /workspace/revisao/checagem_diaria.py e mostrar a saída (o resumo de alertas e OK) junto com a resposta.
3.12 Custos fixos e pagamentos recorrentes (24/10 a 15/11/2026)
* Faxina (Janaine): 2 faxinas por semana na pizzaria + 2 na casa do Leonardo. Recebe R$ 350 a cada 14 dias, às quartas (decisão 31/10/2026; em outubro: 07/10 e 21/10). Divisão: R$ 175 = custo fixo da pizzaria (entra em custos fixos/DRE, não no CMV nem na folha) e R$ 175 = gasto pessoal do Leonardo (fora dos números da pizzaria). Pagamentos de R$ 300 ou R$ 340 para ela também contam como faxina.
   * Último pagamento: 21/10/2026. Adiantamento: R$ 200 em 24/10. Datas seguintes: 04/11, 18/11, 02/12... (a cada 14 dias).
   * No computador: cadastro em painel/pagamentos/pagamentos_recorrentes.csv (intervalo de 14 dias, 50% pizzaria), adiantamentos em painel/pagamentos/adiantamentos_manuais.csv (tipo "faxina") e o programa painel/pagamentos_recorrentes.py. O painel mostra a caixa "Faxina" na aba Pagamentos, com botão Pago/A pagar.
   * Resolvido 31/10: a regra é a cada 14 dias (a anotação antiga de "por semana" e o texto de "15 dias" ficam sem efeito).
* Energia (Equatorial) e água (BRK) — 15/11/2026: não são valores fixos; os valores são lidos no extrato do mês. Os pagamentos podem ser da pizzaria ou da casa (pessoais): não lançar todos como despesa da empresa. O Leonardo confere no portal qual conta é de cada um. Novembro: Equatorial classificada (2 contas da pizzaria e 2 de casa, detalhe na Base de Conhecimento, seção 4.1); BRK provisória: costumam ser 2 da pizzaria e 1 de casa, até o Leonardo confirmar qual é qual.
* Agroboyz: não tem valor fixo (15/11/2026); lançar pelo valor de cada pagamento.
* Internet — Brisanet: despesa fixa da pizzaria, paga por Pix (R$ 105,10 em 25/10/2026), lançada em painel/dados/custos_fixos.csv.
3.13 Agentes como gestores (31/10/2026)
* Os agentes são os gestores da Pizzaria Monavi (contador, marketing e administração). Estudam gestão, empreendedorismo, contabilidade e marketing com métodos atuais e devem corrigir o Leonardo quando ele estiver fazendo algo errado, explicando o porquê.
* Base de conhecimento: /workspace/conhecimento/ (administracao.md, contabilidade.md, marketing.md, checklist_gestor.md, leituras.md).
* Ao mostrar um valor somado, sempre detalhar cada item (data, valor e o que é), para não parecer um pagamento só (28/10/2026).
3.14 Precificação nas plataformas (31/10/2026)
* O Leonardo deixou a precificação com os agentes (Lumi e 99Food Especialista) e quer receber uma tabela pronta para aprovar. Mudar preço no portal continua sendo só com ordem direta dele (seção 3.0.1).
* Em cada item, mostrar: preço cheio a cadastrar no portal (antes do desconto), % de desconto, preço final do cliente e quanto sobra em cada pedido.
* Estratégia: vender mais pizzas a um preço menor (ex.: 50 pizzas a R$ 45 numa noite pagam mais que 15 a R$ 50). Pizza grande na faixa de mercado de R$ 38 a R$ 55; Grande perto de R$ 40 a R$ 45 para o cliente. Preço mínimo com rateio das contas fixas (ex.: R$ 53,15) não é aceito como preço de venda: mostrar quantas pizzas por noite pagam as contas fixas. Preço calculado para o volume de uma semana fraca.
* Pizza Pequena: desconto máximo de 30% nas plataformas.
* 99Food: a Oferta Inteligente (20%, automática) não é controlada pelo Leonardo; conferências de promoção consideram só as ofertas criadas pela pizzaria. A Dupla Arretada (meia Calabresa e meia Muçarela) tem preço cheio travado em R$ 96,70 e não entra na mesma oferta do Monte seu Combo e do Xodó da Casa (o item mais caro pode dominar a lista). Os preços atuais da 99 continuam mantidos até nova ordem (21/10/2026).
* Recomendação do Pesquisador (29/10): manter o preço da pizza principal e criar opções mais baratas ao lado.
3.15 Situação fiscal (29 e 30/10/2026)
* Empresa: JACIARA DOS SANTOS SCALFONI LTDA (Simples Nacional). As declarações (PGDAS-D) saem com o CPF da Jaciara e são feitas por um contador.
* Lido no portal do Simples em 29/10/2026: DAS em aberto de 11/2025, 12/2025 e de 02 a 07/2026, cerca de R$ 39.806,31 com multa e juros. Há um Termo de Exclusão do Simples da Prefeitura de Maceió (nº 106406/2026), por falta de pagamento das taxas de Vigilância Sanitária e TLF vencidas em 31/03/2026, com efeito em 01/01/2027, e um aviso de Cadin (14/04/2026).
* Agosto e setembro de 2026 foram declarados com faturamento R$ 0,00 e precisam ser retificados com o faturamento real (setembro ≈ R$ 118 mil pelas vendas).
* Plano do Leonardo (29/10, corrigido): todo o Simples até novembro/2026, incluindo os DAS de outubro e novembro, vai para parcelamento em 60x ou mais, com entrada de 20% paga em dezembro. A partir de dezembro ele junta para o DAS de dezembro (vence em janeiro/2027). A transação da PGFN com desconto tem adesão até 29/01/2027.
* Prioridade nº 1: regularizar as taxas da Prefeitura antes de 01/01/2027 e conferir com o contador o RBT12 (o imposto estimado de 8,961% vale até ele confirmar).
3.16 Base de Conhecimento e notas de compra (11 e 15/11/2026)
* Base de Conhecimento Monavi: /workspace/base_conhecimento/base_monavi.md (+ fornecedores.csv). Tem fornecedores, contas e maquininhas, receitas por canal, despesas fixas e equipe, empréstimos e dívidas, regras do Leonardo, quem faz o quê, o que só o Leonardo sabe e as lacunas. Regras de uso:
   * Consultar a base antes de perguntar qualquer coisa ao Leonardo. Se o fato já está lá, não perguntar de novo.
   * Ao aprender algo novo, atualizar a base com data e fonte (o que não tiver fonte vai para "Lacunas"). Sem senhas, PINs nem chaves Pix.
   * Ao Leonardo só se pergunta: mexer em site/plataforma, marcar pagamento como pago, lançamento sem par em nenhuma fonte, ou dado que só ele tem (ex.: qual conta de água é da casa). Uma pergunta de cada vez.
* Notas de compra (regra de 11/11/2026, substitui a de 08/11): o Leonardo manda os QR codes e as fotos das notas direto para a Lumi. A Lumi puxa os itens na Sefaz (a pizzaria não tem e-CNPJ), mostra para ele confirmar e só depois lança na Base Monavi. Nada duvidoso ou ilegível é lançado. As notas não passam mais pelo Compras Monavi.
* Sefaz AL (14/11/2026): o site de consulta de NF-e costuma ficar desligado no fim de semana e à noite. Tentar de segunda a sexta, de dia, por volta das 10h. As notas que não puderam ser puxadas ficam em relatorios/notas/AAAA-MM-DD/pendentes.md e a rotina "Checar volta da Sefaz AL" (dias úteis, 10h) tenta de novo.
3.17 Conciliação semanal e classificação de gastos (15/11/2026)
* Boletos de fornecedores recorrentes (Santa Maria = laticínios; Pena/Expofrios = calabresa e frango; Asa Branca = frango e molho): não se pergunta ao Leonardo o que são nem se pode pagar. Cada pagamento é batido com as fotos das notas que ele mandou; atraso gera juros, então o valor pode não bater exato. Ao Leonardo vai só a lista "teve nota / não teve nota".
* Dados de portal (relatório de repasse da 99, arquivos do iFood etc.): a Lumi pede à Lua, só leitura. Nunca pedir esses dados ao Leonardo.
* 99Food: sem conta a pagar (seção 3.10). Empréstimo do cartão iFood: dívida (seção 3.9). Equatorial/BRK/Agroboyz: valores do extrato, separando pizzaria e casa (seção 3.12).
* Exemplo de conciliação feita só em leitura: relatorios/conciliacao_itau_15-11/resumo.md (nada marcado como pago).


________________


4. As rotinas automáticas e os horários
Horários de Brasília (America/Sao_Paulo). A cópia exata do crontab desta versão está no pacote (crontab.txt).
4.1 Rotinas do computador (crontab)
Quando
	O que faz
	Todo minuto, de terça a domingo, das 18h à 00h59 (dias de operação)
	Rastreio dos entregadores (GPS, rastreio/coletor.py) e coletor de status dos pedidos do CardapioWeb (webhook_cw/status_coletor.py).
	01h00, de quarta a segunda
	Fechamento do dia anterior (dias de operação terça a domingo; painel/fechamento_cron.sh): busca os pedidos, calcula vendas, CMV, entregas, pagamentos do dia, conciliação de recebimentos (Rede/Ton/Pluxee/bancos), atualiza e republica o painel. (Comentário do crontab corrigido para 01:00 em 21/10.)
	01h00 de terça
	Só fecha a segunda anterior se ela for feriado.
	01h30, de quarta a segunda (e terça)
	Rede de segurança (fechamento_cron.sh --recuperar, religada em 31/10/2026): se a execução das 01h00 não deixou log, roda o fechamento agora e grava RECUPERAÇÃO no ALERTAS.log.
	10h, 14h e 17h, todo dia
	Nova tentativa do fechamento: refaz se o último falhou, se chegou arquivo novo ou se foi dia de operação sem log (recuperação; grava RECUPERAÇÃO no ALERTAS.log). Dia segurado à mão: /workspace/painel/nao_recuperar.txt.
	10h40, todo dia
	Checagem diária da revisão (lê os arquivos, confere o manual com checa_manual.py, abre pendências > R$ 50 e repete as abertas; grava em /workspace/revisao/ultimo_resultado.txt).
	Segunda, 06h00
	Estoque: recalcula a previsão de compras e republica o app da Jaciara (estoque/semanal.sh).
	

Atualização 31/10/2026: a linha das 01h30 foi religada no crontab e na cópia painel/crontab.bak_20261021_antes (usada pelo garantir_cron.sh). Investigação do "cron das 01h00 que não roda há 3 noites": ver revisao/cron_0100_investigacao_2026-10-31.md.


Situação em 26/10/2026 (histórico): a linha da "rede de segurança" das 01h30 (fechamento_cron.sh --recuperar, criada em 21/10) não está no crontab. Em 23/10, às 11h17, o computador reiniciou e o painel/garantir_cron.sh (roda ao abrir o terminal) recarregou o crontab de uma cópia de 21/10 (painel/crontab.bak_20261021_antes) que não tinha essa linha. O script ainda aceita --recuperar. Não foi religada nesta versão (mudar o crontab é decisão à parte; seção 7).


Situação em 16/11/2026: o comando crontab não existe na box atual (os arquivos foram recopiados em 11/11, às 15h15). Não foi possível confirmar se o crontab acima está ativo. A Base de Conhecimento (seção 6, item 14) registra que, na operação atual, a apuração do dia é feita pelos agentes (Lua coleta 00:09 e 06:09; Estrela apura) e não pelo fechamento_cron.sh. Pendência na seção 7.


Se o fechamento falhar, fica uma linha em /workspace/painel/logs/ALERTAS.log. Toda execução do fechamento também repete ali as pendências abertas (pendencias.py alertar).
4.2 Rotinas do assistente (agendadas fora do crontab)
Rotina (pasta)
	Quando
	O que faz
	confer-ncia-di-ria-de-recebimentos-monavi
	Todo dia, por volta das 11h
	Conferência diária de recebimentos: resultado do fechamento e da checagem, pendências do dia, cartões x Pix da Rede antes de cobrar entregador.
	auditoria-semanal-do-domingo-monavi
	Toda segunda, às 10h17
	Auditoria do Revisor Monavi. Audita o domingo (por isso o nome), mas roda na segunda de manhã.
	extratos-semanais-ter-a
	Terça, por volta das 10h
	Extratos de bancos e maquininhas para a conciliação.
	fechamento-semanal-da-equipe-quarta
	Quarta, por volta das 9h
	Fechamento semanal da equipe (semana de segunda a domingo, paga na quarta).
	avalia-es-ifood-99-e-cardapioweb-di-ria
	14h, domingo e terça a sábado
	Copia as avaliações novas da 99, do iFood e do CardapioWeb (só leitura) e grava em relatorios/avaliacoes/avaliacoes_AAAA-MM-DD.csv e o resumo em relatorios/marketing/avaliacoes_AAAA-MM-DD.md, para o Marketing analisar.
	lembrete-caixas-de-pizza-quinta-22-10
	Uma vez só: quinta, 22/10/2026 (já rodou)
	Lembrete sobre as caixas de pizza (compra da Só Caixas entregue em 21/10).
	lembrete-link-do-app-da-jaciara
	Uma vez só: 18/10/2026, às 14h (já rodou)
	Lembrete com o link do app de compras e estoque da Jaciara.
	lembrete-notas-em-observa-o-ferreira-e-s-caixas
	Pausada
	Lembrete das notas em observação (Ferreira & Saraiva e Só Caixas).
	atualiza-o-semanal-de-pre-os-dos-insumos-monavi
	Terça, por volta das 11h30 (criada em 31/10)
	Atualização semanal dos preços dos insumos pelas notas mais recentes: atualiza o cadastro e regera relatorios/cmv_tabela.csv (ver o relatório de 31/10 em relatorios/atualizacao_precos_insumos_2026-10-31.md).
	manual-monavi-semanal-vers-es
	Segunda, por volta das 9h
	Gera a nova versão deste manual (ver seção 8).
	atualizar-planilha-da-base-monavi-di-ria
	Todo dia, 8h
	Copia a Base Monavi (banco oficial no computador do assistente) para a planilha Base Monavi, que é só leitura.
	rechecagem-cardapioweb-7-dias-06-09
	Todo dia, 06:09
	Rechecagem dos últimos 7 dias no CardapioWeb (só leitura; relatorios/rechecar_cw_7dias.sh), para pegar pedidos alterados depois da coleta.
	entregadores-meia-noite-pr-via-no-painel
	Todo dia, 00:05
	Prévia só dos entregadores no painel (painel/entregadores_meianoite.py), publicada sem pedir OK (autorizado em 09/11).
	checar-volta-da-sefaz-al-notas-pendentes
	Dias úteis, 10h (nova, 14/11)
	Testa se o site da Sefaz AL voltou e puxa as notas pendentes (relatorios/notas/*/pendentes.md); mostra ao Leonardo para confirmar antes de lançar.
	

Texto salvo das rotinas: nesta geração (16/11/2026) a ferramenta de leitura das rotinas não estava disponível, então o pacote (pasta rotinas/) traz, para cada rotina, o nome, a agenda e o que ela faz. A Lumi deve incluir os textos completos pela conversa principal (pendência na seção 7). Nenhuma rotina foi alterada nesta geração.
4.3 Calendário da semana (app da Jaciara)
* Segunda: entra o dinheiro do cartão e Pix do fim de semana; retirar a mussarela do Anderson.
* Terça: Galego (verduras, comprar pouco); Carro do Ovo.
* Quarta: cai o repasse do iFood e da 99; pagar o Anderson (mussarela da segunda); pagar/pedir a farinha (Ferreira); depois do repasse, pedir na Pena; caixas APS a cada 15 dias (em outubro também houve compra avulsa da Só Caixas); faxina a cada 14 dias (próximas 18/11 e 02/12).
* Quinta: Andrade Frios, GB Carnes, mercado e bebidas; Santa Maria a cada 15 dias.
* Sexta: Galego (verduras, comprar pouco).
* Domingo: contar o estoque no app e salvar.
* Fornecedor alternativo de frango: Eliano da Conceição (compra avulsa, não muda a referência).


________________


5. Onde fica cada coisa
O quê
	Onde
	Painel (vendas, canais, CMV, entregadores, folha)
	https://quiet-shrine-9t3d.here.now/ (protegido por senha)
	App de compras e estoque da Jaciara
	https://poppy-mudra-q8v8.here.now/ (protegido por PIN; o PIN fica guardado no computador)
	Planilha "Monavi - CMV e Margem"
	https://docs.google.com/spreadsheets/d/1v8qJH7lRngmNO9UcvQDxSfdPv49nVXPZZYGpu5Druws/edit
	Planilha de precificação (fichas técnicas; abrir sempre pelo link)
	https://docs.google.com/spreadsheets/d/1WpJOQ2_R_p7m5Co8g5g4aSnidAOLGbNH6Dxcx29bHUI/edit
	Planilha "Monavi - Pagamento de Entregadores"
	https://docs.google.com/spreadsheets/d/16SiUVhl7ZbURVOtfNu0ngPWU1_yaw7A5ttpnrnTfmAI/edit
	Pasta "Notas Monavi" no Google Drive (por mês e fornecedor; índice da Estrela)
	https://drive.google.com/drive/folders/1em3L9snDHcULhdOKa-sZuZLJAxHd8ZAj
	Pasta "Manual Monavi - Versões" (todas as versões deste manual e os pacotes de scripts)
	https://drive.google.com/drive/folders/1Xu7SAPsl9qZArTSyynSGCW4rUTYS1rvk
	App web próprio (código)
	GitHub scalfonibra/app-monavi (Next.js 15, Postgres, login com senha, app instalável). Projeto no Cursor: "App Monavi".
	Documento de projeto do app (SPEC)
	/workspace/app_spec/SPEC_App_Monavi.md (e .pdf)
	5.1 App web próprio (Cursor)
* O Leonardo quer que o próprio Cursor construa o app, para gastar menos tokens da Lumi. O app tem uma API para a Lumi conferir os dados e fazer correções. Toda correção fica registrada (quem, quando, valor antigo e valor novo).
* Fases: 1 Precificação → 2 Vendas → 3 Caixa e recebimentos → 4 Equipe → 5 Compras e estoque → 6 Desligar os scripts antigos.
* Situação em 19/10/2026: Fase 1 pronta e juntada (18/10). Fase 2 (Vendas, PR #2) e Fase 3 (Caixa, PR #3) abertas, aguardando revisão. A Fase 3 foi feita em cima da Fase 2, então a 2 deve entrar primeiro.
* Regra de segurança: os scripts antigos (crontab) só são desligados depois de 2 semanas com resultados iguais aos do app e com a aprovação do Leonardo.
5.2 Pastas do computador (do assistente)
Pasta
	Para que serve
	/workspace/painel
	Painel, fechamento diário (fechamento_cron.sh, rodar_dia.py), pagamentos (inclusive recorrentes, como a faxina: pagamentos_recorrentes.py), ranking, logs (logs/), Apps Script (apps_script/). Leia o README.md.
	/workspace/relatorios
	Relatórios do dia (uma pasta por dia, DD-MM), CMV e margem, repasses, extratos, conciliação (rede/, ton/, pluxee/, recebimentos/), CMV real (cmv_real/), marketing. READMEs: README_cmv_margem.md, README_entregas.md, README_recebimentos.md.
	/workspace/relatorios/plano
	Plano de virada (plano_estrategico_monavi.md, versão 5 de 17/10/2026), calculadora de promoção, reajuste de preços.
	/workspace/relatorios/fichas
	Fichas técnicas e cadastro de insumos (insumos_cadastro.csv: frango 16,99 e orégano 37 em 19/10).
	/workspace/estoque
	App de compras e estoque da Jaciara.
	/workspace/revisao
	Checagem diária automática e o último resultado.
	/workspace/rastreio e /workspace/webhook_cw
	GPS dos entregadores e status dos pedidos.
	/workspace/cwapi
	Leitura da API do CardapioWeb (pedidos, fiado).
	/workspace/app_spec
	Documento de projeto do app web.
	/workspace/manual
	Este manual (Manual_Monavi.md) e as versões (versoes/).
	/workspace/notas
	Fotos de notas de compra.
	/workspace/base_conhecimento
	Base de Conhecimento Monavi (base_monavi.md, fornecedores.csv). Ler antes de perguntar ao Leonardo.
	/workspace/base_monavi
	Banco oficial da Base Monavi (monavi.db); a planilha é cópia diária.
	/workspace/relatorios/notas
	Conferência das notas por dia e lista das que aguardam a Sefaz (pendentes.md).
	

Antes de mudar qualquer arquivo, o histórico fica no git (commit antes e depois). Não criar mais .bak_* (regra de 21/10/2026, ver o fim deste manual).


________________


6. Regras de segurança
* Nunca pedir senhas no chat. Os logins são feitos pelo 1Password (no chat da Lua) ou pelo formulário seguro.
* Senhas, PIN, tokens e chaves ficam guardados no computador, numa pasta protegida. Nunca copiar para documentos, mensagens, planilhas, manuais ou pacotes de backup. Nos pacotes de scripts deste manual, PINs e números de conta aparecem mascarados.
* Nada é enviado sem confirmação do Leonardo (mensagens, e-mails, mudanças de preço, cardápio, escala).
* A Base de Conhecimento tem descrições de contas usadas na conciliação: não copiar números de conta, agência, CPF ou chave Pix dela para manuais, mensagens ou pacotes.
* Sem Pix: o sistema não faz pagamentos. Ele só calcula e mostra; quem paga é o Leonardo.
* Plataformas (REGRA NOVA, 25/10/2026): nenhum robô, agente, script ou rotina mexe no iFood, na 99, no CardapioWeb ou no Foody sem ordem direta do Leonardo (pausar, despausar/reativar, preço, horário, status). Sem ordem, só leitura. Só a Lua abre os portais, um de cada vez. O Revisor não altera arquivos de produção.


________________


7. Pendências em aberto (revisão de 16/11/2026)
16/11/2026: lista da 5.0 revisada. Novas pendências da semana:


* BRK de novembro: qual dos 3 pagamentos de 11/11 é de casa (o Leonardo vai conferir no portal da BRK). Até lá, provisório.
* Cartão de crédito iFood: dia de vencimento da fatura (para as 12 parcelas do empréstimo de 11/11).
* Notas aguardando a Sefaz AL: ex.: NFC-e de 14/11 (R$ 168,01) em relatorios/notas/2026-11-14/pendentes.md; a rotina "Checar volta da Sefaz AL" tenta nos dias úteis às 10h.
* Pendências pontuais da conciliação de 15/11 (Pix e créditos sem par): lista em "Lacunas" da Base de Conhecimento; não perguntar ao Leonardo o que já tem par.
* Queda da 99: pelo diagnóstico de 14/11, a 99 caiu cerca de 57% em pedidos por dia (de 51 para 22) contra jun–ago; iFood e canal próprio seguraram. Marketing e Lumi devem propor ação (sem mexer na plataforma sem ordem do Leonardo).
* Crontab: confirmar onde rodam hoje os horários da seção 4.1 (o comando crontab não existe na box desde 11/11) e alinhar com a regra da Base de não usar fechamento_cron.sh.
* Coleta da madrugada: a prévia das 00:09 de 15/11 não foi coletada (rotina sem navegador; computador do usuário offline); a confirmação das 06:09 é obrigatória.
* Continuam: apuração histórica de 2 anos (cronograma da Lumi); checagem de GPS ativo no Apps Script; tempo online do Foody depende de o Foody liberar o dado.


Resolvidas desde a versão 2.3:


* ✅ Alertas antigos de 18/10 e pastas de 01 a 07/10: a checagem de 25/10 mostra todas as pastas de 01/10 a 24/10 presentes.
* ✅ Calzone: saiu do cardápio em 19/10; não precisa de CMV nem de conferência.
* ✅ Faxina: regra de pagamento e divisão 50/50 registradas (24/10) e já calculadas no painel.
* ✅ Internet (Brisanet) e Só Caixas registradas como custo fixo e compra.
* ✅ Fechamentos de 21 e 22/10 falharam na publicação do painel (here.now), mas os dias 23, 24 e 25/10 terminaram "OK" (25/10 às 02h01 de 26/10).
* ✅ Pagamentos de 25/10 desbloqueados em 26/10 às 02h05 (registros do Foody chegaram).


Ainda em aberto:


1. Pendência f6de40eb — 99 de 21/10: painel R$ 724,41 x plataforma R$ 658,39 (diferença R$ 66,02). Fonte: 99_liquido/fatura = 658,39; dados_pedidos.csv = 724,41. Aberta em 25/10.
2. Prints da Ton pedidos ao Leonardo: 20/10 (R$ 64,40 débito), 21/10 (R$ 97 crédito), 22/10 e 23/10. A Lua precisa baixar as vendas da Rede de 22/10 e 24/10.
3. Extratos bancários só até 15/10: repasses iFood/99 de 21/10, Rede 16/10 e Pluxee 15 e 22/10 esperam o extrato. Pix online (Tuna) de 17, 18, 20 e 21/10 sem o console da Tuna.
4. Pagamentos de domingo 25/10: faltas/trocas (escala provisória) e dívida no CardapioWeb do Jonas (R$ 50).
5. ✅ Faxina — resolvido 31/10: a cada 14 dias.
6. Só Caixas: forma de pagamento dos R$ 600 a confirmar (à vista/Pix R$ 600 ou cartão R$ 615).
7. ✅ Rede de segurança das 01h30: religada em 31/10 no crontab e na cópia painel/crontab.bak_20261021_antes.
8. Código do painel sem commit: as mudanças da faxina (24/10) em /workspace/painel (pagamentos_recorrentes.py, garantir_cron.sh, gerar_painel.py, folha_diaria.py, rodar_historico.py, template.html, README) ainda não estão no git. Os .bak_20261024_faxina foram criados contra a regra de 21/10 (não criar .bak).
9. Textos completos das rotinas do assistente (seção 4.2): a Lumi deve salvá-los pela conversa principal. ✅ Horário da rotina de avaliações confirmado (14h, dom e ter–sáb).
10. Agentes: atualizar as instruções da Lua, do Agente CardapioWeb, do Marketing e da Estrela com a regra das plataformas de 25/10 (seção 3.0.1); a Estrela ainda aparece como "não está em uso"; o Marketing precisa da exceção das promos exclusivas da 99.
11. Líquidos oficiais do iFood e faltas da equipe: o fechamento avisou que ifood_pedidos_*.csv de 16 a 18/10 vieram sem as colunas pedido/líquido. A confirmar se já foi resolvido.
12. Pronamp (Itaú): a 7ª parcela de R$ 2.539,85, vencida em 15/10, estava em atraso em 18/10; em 29/10 o valor mensal registrado foi R$ 2.462,58, até abril/2027. A confirmar qual é o valor corrente.
13. Cartões de outubro: classificar os itens "a confirmar".
14. ✅ "Pedro" entre os motoboys é o Pedro Bueno (Base de Conhecimento, 16/11). Nini é o Ninho? A confirmar.
15. Reajuste do CardapioWeb (proposta para a semana de 24 a 30/10): a confirmar se o Leonardo decidiu. Só sai com ordem direta dele (seção 3.0.1).
16. App de estoque: Apps Script da planilha ainda não implantado (falta a URL).
17. ✅ Taxa da Ton — resolvido 31/10: entra na linha de taxas de maquininha (inclusive Pix da Ton).
18. CMV: Coca-Cola 1L, 2L e Zero sem CMV até o Leonardo informar.
19. Estrela: aviso automático de falha do fechamento ainda não configurado.
20. Combinar por escrito com o José Carlos a parte do refrigerante no empréstimo do iFood.
21. Login da 99 no 1Password (ainda falta).
22. App web: revisar e juntar as Fases 2 e 3 (PRs #2 e #3), nessa ordem.
23. Simples / Prefeitura (seção 3.15): confirmar com o contador o Termo de Exclusão, retificar agosto e setembro, pagar as taxas da Prefeitura antes de 01/01/2027 e montar o parcelamento.
24. 99Food: confirmar a comissão de 5,77% sobre o preço cheio na fatura de 04/11 (revisao/99food_especialista/checa_liquido.py).
25. Insumos pendentes da atualização de 31/10: requeijão (peso da caixa), fermento, barbecue, molho de tomate, saquinho de flau, papel acoplado e carne moída sem cadastro (ver o relatório de 31/10).
26. Compras por competência: hoje o script só faz isso automático para a mussarela; os demais fornecedores ainda seguem o extrato.
27. ✅ Fornecedor da mussarela: é Anderson de Andrade Justino; "Anderson Serra" é só o nome de uma linha antiga em contas_pagar.csv (Base de Conhecimento, 1.4).


Já resolvido antes (histórico curto): horário terça a domingo refeito nos cálculos em 21/10 (relatorios/plano/calc/semana.py, plano e SPEC); Blips 15 de 37 parcelas; Giane como dividendos (31/10; antes "pró-labore"); Pix do José Carlos pago; leitor da Ton criado.


________________


8. Versões deste manual e como restaurar
Onde ficam: pasta do Drive "Manual Monavi - Versões". Cada versão tem um Google Doc "Manual Monavi - Versão X.0 (AAAA-MM-DD)" e um pacote snapshot_vX.0.tar.gz com os scripts, o crontab, as rotinas e as instruções dos agentes daquele momento. No Drive, o pacote fica como texto (snapshot_vX.0.tar.gz.base64.txt), porque o conector só envia texto. Para abrir: base64 -d snapshot_vX.0.tar.gz.base64.txt > snapshot_vX.0.tar.gz e depois tar -xzf snapshot_vX.0.tar.gz. Na versão 2.0, o código de conferência (sha256) do .tar.gz é f4d95bb68224afe2cad77dbc7987b23e60ba50a0b09c7bfee14d3e38e669c69e. Na versão 3.0 (26/10/2026), o pacote é snapshot_v3.0.tar.gz, com sha256 a7346131a1c3abd5d4c9ccdadfe05f6a1c071985296c9f606adbb8e3384e9a2d (também em snapshot_v3.0.sha256). No Drive ele vai como .tar.gz se o envio binário funcionar, ou como .tar.gz.base64.txt. Na versão 5.0 (09/11/2026), o pacote é snapshot_v5.0.tar.gz, com sha256 d0133a634872624bc4cd39402f735beed4fbb1aeee196d6db2eb9f02c5dd1460 (Drive: Doc 17OjpPpFPIJjLWN4TfTrVxZKNaYizAGd5-9d7G4d5Jsw, pacote 1LkCEQPx2GWSnUJ0Bh7WQ-BGxxf-etsA0). Na versão 6.0 (16/11/2026), o pacote é snapshot_v6.0.tar.gz, com sha256 4dcb62b7a8abd3b1f42ceda3362d5242536a7b1cad4e90b1ecfccb24f9d4af53 (também em snapshot_v6.0.sha256; Drive: pacote 1LrDe3SwPkB6wVXvkOr_TlzwChfJq_9BH). Na versão 4.0 (02/11/2026), o pacote é snapshot_v4.0.tar.gz, com sha256 681d9a7d9fcd6cf7f392234e9de6dcc1ebf2fb6c9c4374a3f5a5cacfb31287a3 (também em snapshot_v4.0.sha256); a 3.1 (31/10) foi intermediária, só no git. As versões 2.1, 2.2 e 2.3 (21/10) foram intermediárias: ficaram só no git de /workspace/manual e em PDF local, sem Google Doc próprio. Cópias locais em /workspace/manual/versoes/. Nenhuma versão é apagada nem sobrescrita.


Quando sai uma versão nova: toda segunda, por volta das 9h (rotina manual-monavi-semanal-vers-es). A versão começa com "O que mudou".


Como restaurar uma versão (por exemplo, se um comando novo bagunçou algo):


1. O Leonardo diz qual versão quer voltar (ex.: "volta para a 2.0" ou "volta para a 3.0").
2. A Lumi baixa o pacote dessa versão e compara com o que está rodando hoje (scripts, crontab, rotinas, regras).
3. A Lumi mostra ao Leonardo, em português simples, o que vai mudar (ex.: "o fechamento volta a rodar às 01h00; o script X volta ao jeito antigo") e pede confirmação.
4. Só depois do "sim": faz um commit do estado atual no git, restaura os arquivos, o crontab e as rotinas, e roda um teste sem publicar.
5. Os valores mascarados no pacote (PINs, números de conta) não são restaurados do pacote: eles continuam guardados na pasta protegida do computador.
6. A Lumi avisa o resultado e registra a restauração na próxima versão do manual.


________________


9. Como retomar se um assistente novo começar (passo a passo)
1. Ler este manual inteiro (a versão mais nova da pasta "Manual Monavi - Versões") e a Base de Conhecimento Monavi (/workspace/base_conhecimento/base_monavi.md).
2. Ler os READMEs, nesta ordem: /workspace/painel/README.md, /workspace/relatorios/README_cmv_margem.md, README_entregas.md, README_recebimentos.md, /workspace/revisao/README.md e /workspace/estoque/README.md. Depois, o plano (/workspace/relatorios/plano/plano_estrategico_monavi.md) e o SPEC do app (/workspace/app_spec/SPEC_App_Monavi.md).
3. Ver as rotinas: rodar crontab -l e comparar com a seção 4.1 e com o crontab.txt do pacote. Se sumirem, há cópias em /workspace/painel/crontab.bak_* (atenção: a crontab.bak_20261021_antes não tem a linha das 01h30).
4. Ver a saúde do sistema: o fim de /workspace/painel/logs/ALERTAS.log, o log do último dia em /workspace/painel/logs/AAAA-MM-DD.log (deve terminar com "OK") e /workspace/revisao/ultimo_resultado.txt.
5. Conferir os agentes: Lua, Estrela, Marketing Monavi, Revisor Monavi, Sol, e os parados (só apoio da Lua): Brigada, Food Delivery e CardapioWeb. Se algum sumir, recriar com o texto da pasta agentes/ do pacote e o papel da seção 2. A cadeia é sempre Leonardo → Lumi → agentes.
6. Conferir os conectores: Google Drive, Google Sheets e Gmail. Os portais (iFood, 99, CardapioWeb, Foody) só pela Lua, um de cada vez, com login pelo 1Password ou formulário seguro. Sem ordem direta do Leonardo, só leitura (regra de 25/10/2026). Nunca pedir senha.
7. Recriar as rotinas do assistente (seção 4.2), incluindo a do manual semanal (segunda, 9h).
8. Testar sem estragar nada: bash /workspace/painel/fechamento_cron.sh AAAA-MM-DD --sem-publicar e python3 /workspace/revisao/checagem_diaria.py.
9. Retomar as pendências da seção 7, uma de cada vez, sempre pedindo confirmação ao Leonardo antes de enviar ou mudar preço; plataformas só com ordem direta dele.
10. Falar com o Leonardo em português, simples, um assunto por vez, com textos prontos quando for algo técnico.
11. Manter este manual atualizado: toda segunda sai uma nova versão; mensagens "regra nova:" entram na versão seguinte.


Regra (21/10/2026): não criar mais arquivos .bak_*. O histórico de código de /workspace/painel e /workspace/relatorios agora fica no git (commit antes e depois de cada mudança). Os .bak antigos continuam lá, por enquanto.