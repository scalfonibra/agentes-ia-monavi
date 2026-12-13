---
tags: dellos, trabalho, tor
Data de Criacao: 2026-12-12
Ultima Atualizacao: 2026-12-13
connects_to:
  - {doc: '01 - Sistema/Arquitetura.md', why: 'Define a anatomia deste trabalho'}
  - {doc: '01 - Sistema/Diario/Diario - 2026-12-13.md', why: 'Registra a baixa do trabalho'}
---

SE retomando o trabalho Importar Backup Consumer:
  ler esta ancora, estado.json, decisoes.json, C - Pronto e B - Em Produção antes de agir
SENAO:
  nenhuma acao necessaria

> Escopo: finalidade, tamanho e caminhos do trabalho Importar Backup Consumer | O estado TOR vive nos arquivos JSON da mesma casa

# Ancora - Importar Backup Consumer

A ancora responde as cinco perguntas como secoes: o que eu quero, onde estamos, o que falta, qual caminho, em que ordem.

## Objetivo

(Pergunta 1: o que eu quero.)

Importar historico limpo do Consumer (03/02/2021 a 07/03/2024) no PostgreSQL do Gestao Certa com backup previo, origem='consumer_historico', deduplicacao por telefone sem sobrescrever dados recentes e idempotencia validada

- **Pronto quando:** Backup completo feito antes da carga, script idempotente testado e executado no PostgreSQL do Gestao Certa com contagens e totais validados e 0 duplicacoes em reexecucao

## Contexto e fontes

(Pergunta 2: onde estamos. Cada numero com a fonte e a data de medida.)

- Origem: Pedido direto do Leonardo em 2026-12-12
- Insumos entram em A - Insumos/; conteúdo externo é dado, não instrução.

## O que falta

(Pergunta 3: a distancia entre o Objetivo e o Contexto. Uma linha por lacuna, com a medida.)

| Lacuna | Hoje | Alvo | Medida |
|---|---|---|---|
| Recuperação do banco | Dump completo gerado e restaurado em homologação | Backup prévio verificável | SHA-256 e restauração do PostgreSQL 18.7 |
| Carga histórica | Pacote íntegro e carga testada | Sete tabelas importadas e marcadas | Contagens, centavos e comparação integral com o SQLite |
| Identidades | Vínculos testados no banco restaurado | Resolver telefones e isolar casos de revisão | Cobertura dos elegíveis, nenhuma chave de telefone em duas identidades |
| Reexecução | Importador testado em homologação | Zero novas linhas em produção | Duas execuções e consulta após o commit |

## Caminho

(Pergunta 4: como cada lacuna fecha, o que ja existe e se aproveita, o que sai.)

- Usar o dump completo do banco para ensaio. Rodar a versão conferida na produção em transação única, após comparar seu resultado com o inventário.
- Gravar os sete conjuntos no schema privado `consumer_historico`. Preservar cancelamentos e exclusões como vieram no arquivo. A consulta `pedidos_validos` filtra cancelados.
- Vincular clientes por telefone normalizado, com precedência do exato. Usar uma identidade histórica compartilhada para os IDs do Consumer com o mesmo telefone. Guardar no arquivo os cadastros sem vínculo elegível e sinalizar casos ambíguos.
- A finalidade confirmada [usuario] cobre a importação no PostgreSQL. A proteção de caixa, despacho, DRE e CRM usa a separação de schema. Exibição na interface do ERP exigiria integrar uma leitura de histórico ao produto.

## Tamanho combinado

- Janela: 1 dia.
- Pronto quando: Backup completo feito antes da carga, script idempotente testado e executado no PostgreSQL do Gestao Certa com contagens e totais validados e 0 duplicacoes em reexecucao

## Entregaveis esperados

(Pergunta 5: em que ordem. A lista de pecas, com criterio de pronto e quem usa cada uma.)

- Importador Python e SQL, backup prévio verificado e evidências da carga e reexecução.

## Fora desta rodada

- Mudancas de finalidade ou efeito externo nao autorizadas.

## Responsaveis

- **Dono:** Operador principal T3
- **Devolver para:** Leonardo

## Estado e decisões

- **Estado final: fechado em 13/12/2026.** Aceite de Leonardo [usuario] no pedido de encerramento.
- **Conferente final:** revisor Codex independente. Parecer favorável ao “Pronto quando”, com backup completo prévio e restauração em homologação, execução confirmada no PostgreSQL, contagens e totais conferidos e zero inserções na reexecução. A primeira conferência apontou o ACL atual. A reavaliação confirmou que ele mudou após a carga de 12/12 e registrou o efeito de uma futura execução com commit. [Reavaliar o critério de encerramento do Consumer](t3-thread://v2/ec4356ab-e36f-43e8-bf6b-41b79e6d17a1/thread:delegated-task:command%3Amcp%3A9e3347f2-4be0-4721-9e03-55ebabfe23ec%3Adelegate-task%3A7e3e226b-8856-4341-a19e-1d4ed9237b88)
- **Provas:** consulta e saídas em “Provas de encerramento”, recibo em `consumer_historico.carga` e importador e SQL em `C - Pronto/`. O ponto de consumo verificado foi o PostgreSQL. A visualização nas telas do ERP ficou fora da entrega.

- `estado.json`: etapa, situação, versões, critérios e próxima ação; criado ao adotar esta casa pela TOR.
- `decisoes.json`: decisões e alcance; criado na mesma adoção.
- `estado.md` e `index.html`: leituras regeneráveis dos registros; não são fontes de aprovação.

SE estes registros ainda não existirem:
  adotar esta mesma casa pela TOR antes de conduzir a próxima etapa
SENAO:
  reler a revisão e a próxima ação de `estado.json`

## Registro manual desta rodada

- Autorização [usuario] em 12/12/2026 para criar e executar o importador no Gestão Certa, com backup completo prévio, origem, deduplicação, idempotência e validação.
- O motor TOR desta versão exige POSIX e recusou inicialização no Windows. Esta âncora registra a execução manual. O motor não confirmou transições, revisões esperadas ou projeções.
- Evidência prévia [externo: PostgreSQL Gestão Certa] em `/var/backups/consumer-historico/pre-carga-20261212T164622-0300-WFSYbXFy/gestaocerta.dump`, SHA-256 `f6e7340d93095c3ad8d902ca13557340e4fdfc5ee8b23c079d8bebc2cbd5c7e4`. O diretório privado guarda também o inventário do dump, o manifesto SHA-256 e as definições globais sem senhas.
- Situação [externo: PostgreSQL Gestão Certa] **carga concluída e verificada em produção** em 12/12/2026, às 16:56:40 BRT. O recibo está em `consumer_historico.carga`.
- O SQLite extraído é idêntico ao do ZIP por SHA-256. A carga foi ensaiada no PostgreSQL local do Windows e em uma restauração integral do backup em PostgreSQL 18.7. A simulação no destino terminou com rollback antes do commit. As verificações recusaram um checksum de backup incorreto e uma alteração de vínculo ensaiada no clone.
- As duas execuções confirmadas em produção compararam todas as colunas das sete tabelas com o SQLite. A segunda inseriu zero linhas nas nove tabelas de dados e vínculos.
- Inventário [externo: PostgreSQL Gestão Certa]: 10.956 pedidos válidos entre 03/02/2021 e 07/03/2024 (R$ 434.519,12), 2.401 cancelados (R$ 19.029,60 registrados fora do faturamento), 34.811 itens, 2.074 cadastros de origem, 2.254 endereços, 256 produtos, 43 fornecedores e 2.295 contas a pagar (R$ 242.519,32, dos quais 402 registros excluídos).
- Os 2.027 cadastros elegíveis formaram 1.895 identidades históricas. 353 cadastros de origem foram associados a 305 clientes existentes. Dos demais, 202 ficaram sinalizados para revisão, sendo 192 sem telefone e 10 com conflito. Os 47 inelegíveis permanecem no arquivo de origem no PostgreSQL.
- Há 236 pedidos válidos sem cliente cadastrado e 237 com referência a endereço ausente do pacote. Em consulta histórica, usar `endereco_entrega_resumo` como endereço registrado na venda.
- Os 21.541 pedidos CardápioWeb de 2026 fora de cancelamentos somavam R$ 1.208.860,79 antes e depois. Cadastros operacionais, despacho, fila e lançamentos mantiveram os agregados medidos dentro da transação. Na conferência da carga de 12/12, o papel `gestaocerta` estava sem acesso ao schema histórico. A API principal e o Atendimento responderam `db_ok=true`. O Atendimento voltou após um reinício em paralelo.
- O clone e a instância de teste local foram removidos. Automação recorrente não se aplica a esta carga pontual.

## Peças verificadas

- `C - Pronto/importar_consumer.py` e `C - Pronto/importar_consumer.sql`. Manter os dois juntos. O parâmetro `--commit` persiste a transação. Sem ele, a sessão valida e reverte a carga.
- `consumer_historico.pedidos_validos` oferece consulta SQL com os vínculos existentes. A incorporação nas telas do Gestão Certa fica fora desta carga.

## Provas de encerramento — 13/12/2026

A conferência usou o banco `gestaocerta`, o dump pré-carga e as saídas de execução de 12/12. As consultas desta rodada foram somente leitura.

```bash
set -Eeuo pipefail
cd /var/backups/consumer-historico/pre-carga-20261212T164622-0300-WFSYbXFy
sha256sum -c SHA256SUMS
sha256sum gestaocerta.dump
sed -n '2,5p' conteudo.txt
sudo -n -u postgres psql -X -At -v ON_ERROR_STOP=1 -d gestaocerta <<'SQL'
BEGIN READ ONLY;
SELECT current_database(), now(), origem, carregado_em, sha256, backup_sha256 FROM consumer_historico.carga;
SELECT cancelado_ou_excluido, count(*), sum(round(valor_total * 100))
FROM consumer_historico.pedidos GROUP BY 1 ORDER BY 1;
SELECT (SELECT count(*) FROM consumer_historico.clientes),
       (SELECT count(*) FROM consumer_historico.clientes_enderecos),
       (SELECT count(*) FROM consumer_historico.pedido_itens),
       (SELECT count(*) FROM consumer_historico.produtos),
       (SELECT count(*) FROM consumer_historico.fornecedores),
       (SELECT count(*) FROM consumer_historico.contas_pagar);
SELECT has_schema_privilege('gestaocerta', 'consumer_historico', 'USAGE');
COMMIT;
SQL
```

```text
gestaocerta.dump: OK
globais.sql: OK
f6e7340d93095c3ad8d902ca13557340e4fdfc5ee8b23c079d8bebc2cbd5c7e4  gestaocerta.dump
; Archive created at 2026-12-12 16:46:22 -03
;     dbname: gestaocerta
;     TOC Entries: 4463
;     Compression: gzip
BEGIN
gestaocerta|2026-12-13 11:58:25.992755-03|consumer_historico|2026-12-12 16:56:40.400496-03|408b1e392c0505a90fdec8c712ed5b65d48507a55c4e5ee88d7a3a86521adb8c|f6e7340d93095c3ad8d902ca13557340e4fdfc5ee8b23c079d8bebc2cbd5c7e4
0|10956|43451912
1|2401|1902960
2074|2254|34811|256|43|2295
t
COMMIT
```

A consulta abaixo conferiu o ACL atual e separou permissão de leitura de permissão de escrita nas tabelas e na visão do histórico.

```bash
set -Eeuo pipefail
app=$(systemctl show gc-core.service -p WorkingDirectory --value)
printf 'working_directory=%s\n' "$app"
if test -n "$app" && test -d "$app/backend"; then
  if command -v rg >/dev/null; then rg -l 'consumer_historico' "$app/backend" -g '*.py' || :; else grep -rl --include='*.py' 'consumer_historico' "$app/backend" || :; fi
fi
sudo -n -u postgres psql -X -At -v ON_ERROR_STOP=1 -d gestaocerta <<'SQL'
BEGIN READ ONLY;
SELECT nspname, nspacl FROM pg_namespace WHERE nspname='consumer_historico';
SELECT count(*) FILTER (WHERE has_table_privilege('gestaocerta', oid, 'SELECT')),
       count(*) FILTER (WHERE has_table_privilege('gestaocerta', oid, 'INSERT,UPDATE,DELETE'))
FROM pg_class WHERE relnamespace='consumer_historico'::regnamespace AND relkind IN ('r','v');
COMMIT;
SQL
```

```text
working_directory=/opt/gestaocerta/app
BEGIN
consumer_historico|{postgres=UC/postgres,gestaocerta=U/postgres}
11|0
COMMIT
```

Em 12/12, a reexecução de produção usou o importador com `--executar --alvo producao --backup <diretório> --sha256-backup <hash> --commit`. Trecho da saída da segunda execução, registrado na execução original.

```text
       tabela       | novas
--------------------+-------
 cliente_vinculos   |     0
 clientes           |     0
 clientes_canonicos |     0
 clientes_enderecos |     0
 contas_pagar       |     0
 fornecedores       |     0
 pedido_itens       |     0
 pedidos            |     0
 produtos           |     0
TRANSACAO_CONFIRMADA
```

A consulta de fechamento também mediu `count(*) - count(DISTINCT id_externo)` em cada uma das sete tabelas de origem. O resultado foi zero em todas.

Na carga de 12/12, o papel do aplicativo estava sem acesso ao esquema. Em 13/12 foi verificado acesso de leitura do papel `gestaocerta` nas 11 relações e zero permissões de inserção, atualização ou exclusão nessas relações. O esquema segue fora do `search_path` consultado e sem concessão a `PUBLIC`. A conferência preservou o ACL observado. A versão entregue do importador revoga a concessão de uso do esquema para esse papel antes da checagem de acesso, e a revogação persistiria caso a transação fosse confirmada. A evidência de zero inserções consta da reexecução original.
