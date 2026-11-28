---
name: Conciliação de pedidos Monavi
description: Concilia pedidos do Monavi entre CardápioWeb, iFood e 99Food pelo
  Código externo, conferindo identificação, campos e valores sem alterar a
  produção. Use quando precisar verificar se o sistema compreende e casa
  corretamente os pedidos de um recorte antes de corrigir scripts ou gerar
  relatórios.
---

# Conciliação de pedidos Monavi

## Procedimento

1. **Delimite o recorte e reúna as fontes.**
   - Use o histórico do CardápioWeb (API ou export), o relatório de pedidos do iFood e o relatório de pedidos da 99Food.
   - Inclua o dia seguinte até o horário de corte quando o recorte terminar perto da meia-noite.
   - Deixe valores para uma etapa separada; primeiro confira identificação e campos.
   - Regra: não use o resumo diário da loja como lista de pedidos, porque ele traz um total por dia e não o repasse por pedido.

2. **Leia os arquivos sem alterar a produção.**
   - Use Python com `pandas`/`openpyxl` (ou `xlrd`) para `.xlsx`/`.xls`; use `sqlite3` com URI `file:<caminho>?mode=ro` para abrir o banco em somente leitura (em testes, use sempre uma cópia isolada de `monavi_novo.db`).
   - Registre o SHA-256 da cópia de `monavi_novo.db` antes e depois.
   - Regra: nunca grave no `monavi_novo.db` de produção durante a auditoria e nunca sobrescreva CMV por ficha com percentual fixo.
   - Regra: não apague arquivos do usuário; mantenha a lógica em script reproduzível em `02 - Recursos/` ou no próprio trabalho e remova apenas artefatos temporários que você mesmo criou.

3. **Padronize as chaves e faça o casamento.**
   - No CardápioWeb, localize `Código externo do pedido`.
   - No iFood, use o ID curto do pedido; na 99Food, use o ID longo.
   - Case primeiro pelo código externo; use canal e hora apenas para confirmar.
   - Regra: nunca use o número diário do CardápioWeb como chave, porque ele reinicia todo dia e se repete entre datas.
   - Regra: aceite diferença de horário de até cerca de 3 minutos entre portal e CardápioWeb, porque o portal registra o horário dele, não o do pedido na origem.
   - Regra: se corrigir o importador, use código externo e data e aceite `.xlsx`; o importador atual casa por número diário sem data e ignora `.xlsx`, o que troca pedidos.
   - Ponto de decisão: se um código não existir de um lado, procure no relatório do dia seguinte e nos cancelados antes de concluir que falta pedido.

4. **Valide a identificação antes dos campos.**
   - Conte por canal: pedidos na origem, pedidos no banco, casados, faltantes, extras, duplicados e códigos vazios.
   - Confirme que iFood e 99Food não têm código vazio e que nenhum código aparece duas vezes.
   - Considere cancelados: a API do CardápioWeb não devolve pedido cancelado, então ele pode existir só no portal.
   - Ponto de decisão: só avance para os campos quando o casamento for 1:1 ou quando cada exceção estiver nomeada e justificada.
   - Regra: não compare contagens brutas sem descontar cancelados e pedidos após a meia-noite, porque a diferença de contagem não indica erro de cadastro.

5. **Confira os campos, separado dos valores.**
   - Hora: compare com o horário do CardápioWeb/API; contra o portal aplique a tolerância acima.
   - Nome do cliente: compare exatamente.
   - Itens: compare o item como a API manda; não compare o texto resumido do Excel com o texto detalhado da API como se fossem iguais.
   - Opções: abra sabores, bebidas e complementos; bebida de combo pode ser opção, não item separado.
   - Endereço: verifique rua, número, bairro, complemento e referência na origem e no banco.
   - Regra: não declare que o script compreende um campo só porque ele existe no arquivo de origem, porque o dado pode não ser gravado.
   - Regra: se o banco não tiver coluna de endereço, diga explicitamente que o dado é descartado e que essa conferência não pode ser feita no banco.
   - Regra: conte também as opções ao conferir itens, porque o CMV por item deixaria a bebida do combo de fora.

6. **Confira valores somente depois dos campos.**
   - Compare o valor pago pelo cliente pedido a pedido.
   - No iFood, use o líquido do portal e valide a fórmula: valor pago + incentivo do iFood + taxas e comissões negativas − taxa de serviço.
   - No iFood, o desconto do CardápioWeb é a soma do incentivo do iFood com o incentivo da loja; o banco de referência pode guardar só o da loja.
   - Na 99Food, use a receita real da loja e valide: receita de vendas = total do CardápioWeb − taxa adicional; receita real = receita de vendas − comissão − taxa de processamento.
   - Regra: não use percentual fixo por canal como valor real, porque ele é uma média e erra por pedido.
   - Regra: não misture conferência de campos com conferência de valores, porque uma conclusão pode contaminar a outra.
   - Regra: não declare dinheiro recebido só com o líquido do portal, porque ele é um cálculo e ainda precisa ser confirmado no repasse e no extrato.

7. **Separe evidência de relato.**
   - Classifique cada achado como confirmado no código, confirmado no banco, confirmado no arquivo de origem ou apenas relatado por terceiro.
   - Antes de propor correção, mostre o que está provado e o que ainda depende de arquivo ou teste.
   - Regra: não apresente hipótese de código como fato sem testar em cópia, porque o teste pode desmentir a leitura.
   - Regra: não proponha alteração em produção enquanto a causa não estiver confirmada, porque corrigir sobre hipótese cria novo erro.

8. **Entregue de forma reexecutável.**
   - Coloque a lógica no `consolidar_pedidos.py` ou script equivalente, para rodar a cada execução e gravar as verificações.
   - Gere um relatório com contagens por canal, tabela campo a campo, exceções e a origem de cada número.
   - Regra: não dependa de script temporário apagado, porque o usuário precisa repetir a conciliação sem IA.

## Formato do resultado

- Comece com a resposta direta: identificação correta, incorreta ou parcial, com a contagem que a sustenta.
- Traga uma tabela por canal com origem, banco, casados, faltantes, extras, duplicados e códigos vazios.
- Traga uma tabela de campos com hora, nome, itens, opções e endereço, marcando compreende, não compreende ou parcial, sempre com a evidência.
- Liste cada exceção pelo código e pelo arquivo de origem, sem esconder cancelados ou pedidos após a meia-noite.
- Declare explicitamente o que o banco não guarda, como endereço, e o que não foi possível conferir.
- Separe as seções Confirmado e Relato; não transforme explicação de terceiro em fato.
- Se valores estiverem no escopo, coloque-os em seção separada, com a fórmula usada e o total; se o pedido for apenas identificação e campos, diga que valores ficaram fora.
- Informe que a produção não foi alterada, o hash da cópia de `monavi_novo.db` e o caminho do script reproduzível.

## Como checar

- Rode o script duas vezes nos mesmos arquivos e compare contagens e exceções.
- Recalcule de forma independente com Python/`pandas`: contagem por canal, soma dos valores pagos e soma dos líquidos quando houver valores.
- Verifique o casamento 1:1 dos códigos, a ausência de duplicados e a ausência de códigos vazios em iFood e 99Food.
- Confira uma amostra campo a campo contra a API ou o arquivo, incluindo um pedido com combo e um de retirada sem endereço.
- Confirme que casados + faltantes = origem e que extras são zero ou estão justificados.
- Confirme o SHA-256 de `monavi_novo.db` inalterado.
- Verifique se cada número do relatório aponta para arquivo, aba, linha ou consulta; sem rastreabilidade, não entregue.
- Classifique sobras como alerta, não como erro, até provar a causa.
