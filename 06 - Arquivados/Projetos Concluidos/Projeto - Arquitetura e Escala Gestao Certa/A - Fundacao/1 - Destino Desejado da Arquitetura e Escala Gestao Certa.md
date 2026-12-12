---
tags: projeto, paegc, fundacao, destino-desejado
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-12
connects_to:
  - {doc: 'README', why: 'Pertence a fundacao do Projeto - Arquitetura e Escala Gestao Certa'}
  - {doc: '2 - Situacao Atual da Arquitetura e Escala Gestao Certa', why: 'Proximo documento da fundacao'}
  - {doc: '1 - Destino Desejado', why: 'Ancora o projeto no pilar 2 de 03 - Crescimento (producao estavel e dados unificados)'}
---

SE iniciando trabalho do Projeto PAEGC ou avaliando decisao de arquitetura, banco ou separacao de servicos:
  ler este documento para validar aderencia ao destino definido pelo Leonardo
SENAO:
  nenhuma acao necessaria

> Escopo: vontade do Leonardo, impactos por papel, nao negociaveis e criterio de fim do Projeto - Arquitetura e Escala Gestao Certa | nao descreve diagnostico tecnico nem sequencia de execucao

# 1 - Destino Desejado da Arquitetura e Escala Gestao Certa

## 1. A vontade

`[usuario, 2026-12-11 e 2026-12-12]` Ter um ERP Gestao Certa fluido, sem travamentos de banco (`database is locked`) e sem fragilidade em cascata, onde **KDS, entregas, GPS, chat do iFood/99Food/WhatsApp, robos de IA e o recebimento de pedidos operem simultaneamente sem que um derrube ou trave o outro**. Quando ocorrer uma falha ou manutencao no atendimento, o recebimento de pedidos e a entrega continuam funcionando normalmente; quando ocorrer uma falha na entrega, o atendimento e os pedidos nao param.

Ao mesmo tempo, manter **sinergia de ponta a ponta** no mesmo sistema fechado — da entrada do pedido ate cozinha, rota do motoboy, atendimento, caixa, DRE e retencao de clientes — ja preparado para evoluir com segurança para novas frentes comerciais, incluindo **uma pagina web propria para receber pedidos (como o CardapioWeb) integrada nativamente ao sistema**, e para escalar o sistema para multiplas pizzarias.

Decisoes arquiteturais definidas e fechadas com o Leonardo em `2026-12-12` (`[usuario]`):
1. **Topologia Citadel (DHH + Fowler/Newman):** `2` processos web independentes atras do proxy (`Nucleo Estavel` com Pedidos, KDS, Entregas, Caixa/Gestao e futura pagina web de pedidos + `Atendimento / Chat` isolado) somados a `2` robos de fundo separados (`worker-ia` e `worker-integracoes`), tirando estado operacional da RAM e ligando os dominios por fila/eventos sem chamada direta bloqueante.
2. **Banco definitivo:** **PostgreSQL 16** na propria VPS (`189.24.7.6`), mantendo **isolamento por Schema-por-Empresa** (`public` + `emp_1` para Monavi, `emp_2..emp_N` para novas lojas), preservando todas as tabelas da Monavi juntas para cruzamento rapido e impedindo colisao ou vazamento entre lojas.
3. **Sem Redis agora ("Just Use Postgres"):** usar o proprio PostgreSQL para fila transacional (`FOR UPDATE SKIP LOCKED`), tabelas `UNLOGGED` apenas para rastro/cache descartavel e `LISTEN / NOTIFY` apenas como campainha sobre dado persistido em tabela; deixar Redis somente para eventual necessidade futura multi-servidor.
4. **Principio de fechamento diario ("Fechar o pacote do dia"):** separar o rastro efemero da correria noturna (GPS em alta frequencia, `raw_json` bruto e caches) dos dados definitivos (pedidos, clientes, enderecos corrigidos pelo motoboy, caixa e DRE), realizando limpeza e backup verificado apos o fechamento operacional das `06:00`.

## 2. O que muda para quem

- **Para o Leonardo (dono):** deixa de conviver com travamentos no pico de sexta a domingo, ganha controle previsivel para evoluir o Chat ou lancar a futura pagina web propria de pedidos sem arriscar a operacao da loja e preserva seus scripts locais do PC funcionando diariamente.
- **Para a operacao da loja (cozinha, atendimento e entregadores):** KDS nao congela esperando mapas, GPS dos motoboys e envio de avisos nao competem por lock unico e manutencao ou falha no Chat nao interrompe pedidos nem despacho.
- **Para o sistema multiempresa:** cada nova loja cadastrada no Gestao Certa nasce em schema proprio isolado, com protecao contra mistura de dados ou colisao de chaves no caixa e na configuracao.

## 3. Nao negociaveis

```
SE operando na janela critica de funcionamento da Pizzaria Monavi (18:00 as 06:00, incluindo preparacao a partir das 17:30):
  manter proibicao de deploy, restart ou virada de banco na VPS e restringir alteracoes a desenvolvimento/testes isolados no PC
SENAO:
  aplicar publicacoes somente entre 06:15 e 17:30 mediante backup previo e autorizacao explicita do Leonardo

SE comparando codigo local e VPS antes de editar qualquer arquivo do Gestao Certa:
  partir da versao oficial viva na VPS (/opt/gestaocerta/app) e manter copia de backup de codigo e banco antes da mudanca
SENAO:
  nenhuma acao necessaria

SE considerando escopo proibido do ERP:
  manter intactos extensao_chat/, backend/test_extensao_dom.js, logica de seguranca de auth_service.py e os interruptores whatsapp_ativo / whatsapp_ia_auto_ativo
SENAO:
  nenhuma acao necessaria

SE provisionando PostgreSQL 16 ou novos servicos na VPS (189.24.7.6):
  instalar direto no Linux atual da VPS sem acionar reinstalacao pelo painel da Hostinger e preservar contingencia de volta rapida para SQLite
SENAO:
  nenhuma acao necessaria

SE alterando o armazenamento principal de SQLite para PostgreSQL:
  gerar espelho .db SQLite atualizado diariamente (e sob demanda antes do fechamento) para manter os 6 scripts locais do PC em pleno funcionamento
SENAO:
  nenhuma acao necessaria
```

## 4. Criterio de fim

O projeto e considerado concluido quando os gaps **`G01` a `G06`** estiverem vazios com evidencia medida em teste de estresse automatizado e em operacao noturna real na VPS: zero erros `database is locked`, independencia comprovada entre Nucleo, Atendimento e Robos durante falhas ou reinicios simulados, PostgreSQL 16 em producao com conferencia matematica de `100%` dos registros e centavos, rotina diaria de fechamento das `06:15` ativa e tempo real por SSE operando sem regressao nas telas existentes.
