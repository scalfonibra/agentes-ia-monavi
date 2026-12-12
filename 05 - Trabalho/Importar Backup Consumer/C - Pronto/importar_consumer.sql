\set ON_ERROR_STOP on
\set VERBOSITY terse
\encoding UTF8
DO $$
BEGIN
    IF current_database() <> 'gestaocerta'
       OR current_user <> 'postgres'
       OR current_setting('cluster_name') IS DISTINCT FROM (CASE WHEN '__TARGET__' = 'producao' THEN '18/main' ELSE 'consumer_homologacao' END)
       OR current_setting('port') <> (CASE WHEN '__TARGET__' = 'producao' THEN '5432' ELSE '55432' END) THEN
        RAISE EXCEPTION 'Servidor ou banco diferente do alvo __TARGET__';
    END IF;
    IF EXISTS (SELECT FROM pg_event_trigger WHERE evtenabled <> 'D') THEN
        RAISE EXCEPTION 'Trigger de DDL ativo. Verificar o destino';
    END IF;
    IF NOT pg_try_advisory_lock(702541, 1) THEN
        RAISE EXCEPTION 'Outra importação Consumer está em curso';
    END IF;
END
$$;
BEGIN ISOLATION LEVEL REPEATABLE READ;
SET LOCAL search_path = pg_catalog, pg_temp;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '45s';
SET LOCAL idle_in_transaction_session_timeout = '45s';
SET LOCAL TIME ZONE INTERVAL '+00:00' HOUR TO MINUTE;
SET LOCAL jit = off;

DO $$
BEGIN
    IF to_regnamespace('consumer_historico') IS NOT NULL
       AND to_regclass('consumer_historico.carga') IS NULL THEN
        RAISE EXCEPTION 'O schema consumer_historico já existe sem registro deste importador';
    END IF;
END
$$;

CREATE SCHEMA IF NOT EXISTS consumer_historico AUTHORIZATION postgres;
REVOKE ALL ON SCHEMA consumer_historico FROM PUBLIC, gestaocerta;
CREATE TABLE IF NOT EXISTS consumer_historico.carga (
    origem text PRIMARY KEY CHECK (origem = 'consumer_historico'),
    sha256 text NOT NULL CHECK (length(sha256) = 64),
    backup_sha256 text CHECK (length(backup_sha256) = 64),
    sha256_vinculos text NOT NULL CHECK (length(sha256_vinculos) = 64),
    versao integer NOT NULL CHECK (versao = 1),
    carregado_em timestamptz NOT NULL DEFAULT transaction_timestamp()
);
CREATE TEMP TABLE execucao ON COMMIT DROP AS
SELECT NOT EXISTS (SELECT FROM consumer_historico.carga) AS primeira;
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_temp.execucao WHERE primeira)
       AND NOT EXISTS (
          SELECT FROM consumer_historico.carga
          WHERE origem = 'consumer_historico' AND sha256 = '__SOURCE_SHA256__' AND versao = 1
       ) THEN
        RAISE EXCEPTION 'A carga anterior é de outro pacote ou versão';
    END IF;
END
$$;
CREATE TEMP TABLE insercoes (tabela text PRIMARY KEY, novas bigint) ON COMMIT DROP;

CREATE TEMP VIEW indicadores_operacionais AS
    SELECT 'pedidos' AS medicao, count(*) AS linhas, sum(total_centavos) AS centavos
    FROM emp_1.cw_pedidos WHERE dia_operacional >= '2026-01-01' AND dia_operacional < '2027-01-01'
UNION ALL SELECT 'lancamentos', count(*), sum(valor_total_centavos) FROM emp_1.fin_lancamentos
UNION ALL SELECT 'despacho', count(*), NULL FROM emp_1.despacho_pedidos_manuais
UNION ALL SELECT 'fila', count(*), NULL FROM emp_1.fila_tarefas
UNION ALL SELECT 'clientes', count(*), NULL FROM emp_1.clientes
UNION ALL SELECT 'telefones', count(*), NULL FROM emp_1.cliente_telefones
UNION ALL SELECT 'enderecos', count(*), NULL FROM emp_1.cliente_enderecos;
CREATE TEMP TABLE operacao_antes ON COMMIT DROP AS SELECT * FROM indicadores_operacionais;

-- CARGA DAS SETE TABELAS --

DO $$
DECLARE
    tabela record;
BEGIN
    FOR tabela IN SELECT * FROM (VALUES
         ('clientes', 2074), ('clientes_enderecos', 2254), ('pedidos', 13357),
         ('pedido_itens', 34811), ('produtos', 256), ('fornecedores', 43), ('contas_pagar', 2295)
    ) AS v(nome, total) LOOP
        IF NOT EXISTS (
            SELECT FROM pg_temp.insercoes AS i
            WHERE i.tabela = tabela.nome
              AND i.novas = CASE WHEN (SELECT primeira FROM pg_temp.execucao) THEN tabela.total ELSE 0 END
        ) THEN
            RAISE EXCEPTION 'Contagem de inserções inesperada para %', tabela.nome;
        END IF;
    END LOOP;
    IF (
        SELECT count(*) = 13357
           AND count(*) FILTER (WHERE cancelado_ou_excluido = 0) = 10956
           AND count(*) FILTER (WHERE cancelado_ou_excluido = 1) = 2401
           AND sum(round(valor_total * 100)) FILTER (WHERE cancelado_ou_excluido = 0) = 43451912
           AND sum(round(valor_total * 100)) FILTER (WHERE cancelado_ou_excluido = 1) = 1902960
           AND sum(round(valor_pago_registrado * 100)) FILTER (WHERE cancelado_ou_excluido = 0) = 38119097
           AND min(data_hora) FILTER (WHERE cancelado_ou_excluido = 0) = '2021-02-03 20:15:02'
           AND max(data_hora) FILTER (WHERE cancelado_ou_excluido = 0) = '2024-03-07 22:29:28'
        FROM consumer_historico.pedidos
    ) IS DISTINCT FROM true OR EXISTS (
        SELECT FROM consumer_historico.pedidos
        WHERE round(valor_total * 100) IS DISTINCT FROM (
            round(coalesce(subtotal_produtos, 0) * 100) + round(coalesce(taxa_entrega, 0) * 100)
            - round(coalesce(desconto, 0) * 100) + round(coalesce(acrescimo_taxa_servico, 0) * 100)
        )
    ) THEN
        RAISE EXCEPTION 'Pedidos históricos divergentes do inventário';
    END IF;
    IF (
        SELECT count(*) = 2295
           AND count(*) FILTER (WHERE excluido = 1) = 402
           AND count(*) FILTER (WHERE excluido = 0) = 1893
           AND sum(round(valor * 100)) = 24251932
           AND sum(round(valor * 100)) FILTER (WHERE excluido = 0) = 19831037
        FROM consumer_historico.contas_pagar
    ) IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'Contas a pagar divergentes do inventário';
    END IF;
    IF EXISTS (
        SELECT FROM consumer_historico.pedido_itens AS i
        LEFT JOIN consumer_historico.pedidos AS p USING (id_pedido_consumer)
        LEFT JOIN consumer_historico.produtos AS produto USING (id_produto_consumer)
        LEFT JOIN consumer_historico.pedido_itens AS pai
            ON pai.id_item_consumer = i.id_item_pai_consumer AND pai.id_pedido_consumer = i.id_pedido_consumer
        WHERE p.id_pedido_consumer IS NULL
            OR (i.id_produto_consumer IS NOT NULL AND produto.id_produto_consumer IS NULL)
            OR (i.id_item_pai_consumer IS NOT NULL AND pai.id_item_consumer IS NULL)
    ) OR EXISTS (
        SELECT FROM consumer_historico.clientes_enderecos AS e
        LEFT JOIN consumer_historico.clientes AS c ON c.id_consumer = e.id_cliente_consumer
        WHERE c.id_consumer IS NULL
    ) OR EXISTS (
        SELECT FROM consumer_historico.contas_pagar AS conta
        LEFT JOIN consumer_historico.fornecedores AS f USING (id_fornecedor_consumer)
        WHERE conta.id_fornecedor_consumer IS NOT NULL AND f.id_fornecedor_consumer IS NULL
    ) THEN
        RAISE EXCEPTION 'Referência histórica obrigatória ausente';
    END IF;
END
$$;

CREATE FUNCTION pg_temp.telefone_exato(valor text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT AS $$
    WITH digitos AS (
        SELECT ltrim(regexp_replace(valor, '[^0-9]', '', 'g'), '0') AS n
    ), nacional AS (
        SELECT CASE WHEN n ~ '^55[0-9]{10,11}$' THEN substr(n, 3) ELSE n END AS n FROM digitos
    )
    SELECT CASE
        WHEN n ~ '^[1-9][0-9]([2-9][0-9]{7}|9[0-9]{8})$'
             AND n !~ '^[0-9]{2}22980[0-9]{3}$'
             AND n !~ '^(800|4003|4004|3003)'
             AND substr(n, 3, 4) NOT IN ('4003', '4004', '3003')
             AND right(n, 8) <> repeat(right(n, 1), 8)
        THEN n
    END
    FROM nacional;
$$;

CREATE FUNCTION pg_temp.telefone_chave(n text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT AS $$
    SELECT CASE WHEN length(n) = 10 AND substr(n, 3, 1) ~ '[6-9]'
                THEN left(n, 2) || '9' || right(n, 8) ELSE n END;
$$;
CREATE FUNCTION pg_temp.texto_chave(valor text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT AS $$
    SELECT trim(regexp_replace(
        translate(lower(valor), 'áàãâäéèêëíìîïóòõôöúùûüç', 'aaaaaeeeeiiiiooooouuuuc'),
        '[^a-z0-9]+', ' ', 'g'));
$$;
CREATE FUNCTION pg_temp.endereco_chave(valor text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT AS $$
    SELECT regexp_replace(
        regexp_replace(
            regexp_replace(
                regexp_replace(pg_temp.texto_chave(valor), '\m(r|rua)\M', 'rua', 'g'),
                '\m(av|avda|avenida)\M', 'avenida', 'g'),
            '\m(tv|trav|travessa)\M', 'travessa', 'g'),
        '\m(n|no|num|numero)\M +', '', 'g');
$$;

CREATE TEMP TABLE telefones_origem ON COMMIT DROP AS
SELECT DISTINCT c.id_consumer, t.exato, pg_temp.telefone_chave(t.exato) AS chave
FROM consumer_historico.clientes AS c
CROSS JOIN LATERAL unnest(ARRAY[
    pg_temp.telefone_exato(c.telefone_normalizado),
    pg_temp.telefone_exato(c.telefone_2_normalizado)
]) AS t(exato)
WHERE t.exato IS NOT NULL;
CREATE TEMP TABLE elegiveis ON COMMIT DROP AS
SELECT id_consumer FROM consumer_historico.clientes AS c
WHERE qtd_pedidos_validos > 0 OR (ativo = 1 AND EXISTS (
    SELECT FROM telefones_origem AS t WHERE t.id_consumer = c.id_consumer
));
CREATE INDEX ON telefones_origem (id_consumer);
CREATE INDEX ON telefones_origem (chave);
CREATE UNIQUE INDEX ON elegiveis (id_consumer);
ANALYZE telefones_origem;
ANALYZE elegiveis;

CREATE TABLE IF NOT EXISTS consumer_historico.clientes_canonicos (
    id_consumer_representante integer PRIMARY KEY REFERENCES consumer_historico.clientes,
    cliente_id_gestao_certa integer UNIQUE,
    metodo text NOT NULL CHECK (metodo IN ('telefone_exato', 'telefone_nono_digito', 'historico', 'revisao')),
    origem text NOT NULL DEFAULT 'consumer_historico' CHECK (origem = 'consumer_historico'),
    CHECK ((cliente_id_gestao_certa IS NOT NULL) = (metodo IN ('telefone_exato', 'telefone_nono_digito')))
);
CREATE TABLE IF NOT EXISTS consumer_historico.cliente_vinculos (
    id_consumer integer PRIMARY KEY REFERENCES consumer_historico.clientes,
    id_consumer_representante integer NOT NULL REFERENCES consumer_historico.clientes_canonicos,
    cliente_id_sugerido integer,
    revisao text CHECK (revisao IN ('telefones_conflitantes', 'sem_telefone')),
    origem text NOT NULL DEFAULT 'consumer_historico' CHECK (origem = 'consumer_historico'),
    CHECK (cliente_id_sugerido IS NULL OR revisao IS NOT DISTINCT FROM 'sem_telefone')
);
CREATE INDEX IF NOT EXISTS ix_consumer_vinculos_representante
    ON consumer_historico.cliente_vinculos (id_consumer_representante);

-- Rodadas seguintes conferem a carga existente sem reatribuir identidades.
DO $$
BEGIN
    IF NOT (SELECT primeira FROM pg_temp.execucao) THEN
        INSERT INTO pg_temp.insercoes VALUES ('clientes_canonicos', 0), ('cliente_vinculos', 0);
        RETURN;
    END IF;

    CREATE TEMP TABLE clientes_crm ON COMMIT DROP AS
    WITH RECURSIVE cadeias AS (
        SELECT id AS inicial, id, unificado_em_cliente_id AS proximo, ARRAY[id] AS visitados, ativo
        FROM emp_1.clientes WHERE empresa_id = 1
        UNION ALL
        SELECT p.inicial, c.id, c.unificado_em_cliente_id, p.visitados || c.id, c.ativo
        FROM cadeias AS p
        JOIN emp_1.clientes AS c ON c.id = p.proximo AND c.empresa_id = 1
        WHERE c.id <> ALL (p.visitados)
    )
    SELECT inicial, id AS cliente_id FROM cadeias WHERE proximo IS NULL AND ativo = 1;
    CREATE UNIQUE INDEX ON clientes_crm (inicial);
    ANALYZE clientes_crm;

    CREATE TEMP TABLE correspondencias ON COMMIT DROP AS
    WITH RECURSIVE
    grupos(de, membro) AS (
        SELECT e.id_consumer, e.id_consumer FROM pg_temp.elegiveis AS e
        UNION
        SELECT g.de, b.id_consumer
        FROM grupos AS g
        JOIN pg_temp.telefones_origem AS a ON a.id_consumer = g.membro
        JOIN pg_temp.telefones_origem AS b USING (chave)
        JOIN pg_temp.elegiveis AS e ON e.id_consumer = b.id_consumer
    ),
    grupo_origem AS (
        SELECT de AS id_consumer, min(membro) AS grupo FROM grupos GROUP BY de
    ),
    telefones_crm AS (
        SELECT DISTINCT c.cliente_id, t.exato, pg_temp.telefone_chave(t.exato) AS chave
        FROM emp_1.cliente_telefones AS ct
        JOIN pg_temp.clientes_crm AS c ON c.inicial = ct.cliente_id
        CROSS JOIN LATERAL (VALUES (pg_temp.telefone_exato(ct.telefone_norm))) AS t(exato)
        WHERE ct.empresa_id = 1 AND t.exato IS NOT NULL
    ),
    candidatos_por_telefone AS (
        SELECT g.grupo, t.cliente_id, (t.exato = o.exato) AS exato
        FROM grupo_origem AS g
        JOIN pg_temp.telefones_origem AS o USING (id_consumer)
        JOIN telefones_crm AS t USING (chave)
    ),
    prioridade AS (
        SELECT grupo, cliente_id, exato, bool_or(exato) OVER (PARTITION BY grupo) AS tem_exato
        FROM candidatos_por_telefone
    ),
    candidatos AS (
        SELECT grupo, count(DISTINCT cliente_id) AS total, min(cliente_id) AS crm,
               bool_or(exato) AS exato
        FROM prioridade WHERE exato OR NOT tem_exato
        GROUP BY grupo
    ),
    sugestoes AS (
        SELECT o.id_consumer,
               CASE WHEN count(DISTINCT c.cliente_id) = 1 THEN min(c.cliente_id) END AS sugerido
        FROM pg_temp.elegiveis AS v
        JOIN consumer_historico.clientes AS o USING (id_consumer)
        JOIN consumer_historico.clientes_enderecos AS addr ON addr.id_cliente_consumer = o.id_consumer
        JOIN emp_1.clientes AS n ON n.empresa_id = 1 AND n.nome_norm = pg_temp.texto_chave(o.nome)
        JOIN pg_temp.clientes_crm AS c ON c.inicial = n.id
        JOIN emp_1.cliente_enderecos AS e ON e.empresa_id = 1 AND e.cliente_id = c.cliente_id AND e.ativo = 1
        WHERE NOT EXISTS (SELECT FROM pg_temp.telefones_origem AS t WHERE t.id_consumer = o.id_consumer)
          AND length(n.nome_norm) >= 6
          AND nullif(trim(addr.logradouro), '') IS NOT NULL
          AND trim(addr.numero) ~ '^[1-9][0-9]*[a-zA-Z]?$'
          AND e.endereco_chave = pg_temp.endereco_chave(addr.logradouro || ' ' || addr.numero)
          AND pg_temp.texto_chave(e.bairro) = nullif(pg_temp.texto_chave(addr.bairro), '')
          AND coalesce(pg_temp.texto_chave(e.complemento), '') = coalesce(pg_temp.texto_chave(addr.complemento), '')
        GROUP BY o.id_consumer
    ),
    resolvidos AS (
        SELECT g.id_consumer, g.grupo,
               CASE WHEN ca.total = 1 THEN ca.crm END AS crm,
               ca.exato,
               CASE
                   WHEN ca.total > 1 THEN 'telefones_conflitantes'
                   WHEN NOT EXISTS (
                       SELECT FROM pg_temp.telefones_origem AS t WHERE t.id_consumer = g.id_consumer
                   ) THEN 'sem_telefone'
               END AS revisao,
               s.sugerido
        FROM grupo_origem AS g
        LEFT JOIN candidatos AS ca USING (grupo)
        LEFT JOIN sugestoes AS s USING (id_consumer)
    )
    SELECT id_consumer, crm, exato, revisao, sugerido,
           min(grupo) OVER (PARTITION BY crm, CASE WHEN crm IS NULL THEN grupo END) AS representante
    FROM resolvidos;

    WITH novas AS (
        INSERT INTO consumer_historico.clientes_canonicos
            (id_consumer_representante, cliente_id_gestao_certa, metodo)
        SELECT representante, crm,
               CASE WHEN crm IS NOT NULL AND bool_or(exato) THEN 'telefone_exato'
                    WHEN crm IS NOT NULL THEN 'telefone_nono_digito'
                    WHEN bool_or(revisao IS NOT NULL) THEN 'revisao'
                    ELSE 'historico' END
        FROM correspondencias
        GROUP BY representante, crm
        RETURNING 1
    )
    INSERT INTO pg_temp.insercoes SELECT 'clientes_canonicos', count(*) FROM novas;

    WITH novos AS (
        INSERT INTO consumer_historico.cliente_vinculos
            (id_consumer, id_consumer_representante, cliente_id_sugerido, revisao)
        SELECT id_consumer, representante, sugerido, revisao FROM correspondencias
        RETURNING 1
    )
    INSERT INTO pg_temp.insercoes SELECT 'cliente_vinculos', count(*) FROM novos;
END
$$;

CREATE INDEX IF NOT EXISTS ix_consumer_pedidos_cliente
    ON consumer_historico.pedidos (id_cliente_consumer, data_hora);
CREATE INDEX IF NOT EXISTS ix_consumer_itens_pedido
    ON consumer_historico.pedido_itens (id_pedido_consumer);
CREATE INDEX IF NOT EXISTS ix_consumer_enderecos_cliente
    ON consumer_historico.clientes_enderecos (id_cliente_consumer);

DO $$
BEGIN
    IF (SELECT primeira FROM pg_temp.execucao) THEN
        CREATE VIEW consumer_historico.pedidos_validos AS
        SELECT p.*, c.id_consumer_representante, c.cliente_id_gestao_certa,
               CASE
                   WHEN p.id_endereco_consumer IS NULL THEN 'sem_referencia'
                   WHEN e.id_endereco_consumer IS NULL THEN 'ausente_no_pacote'
                   WHEN e.id_cliente_consumer IS DISTINCT FROM p.id_cliente_consumer THEN 'outro_cadastro'
                   ELSE 'vinculado'
               END AS situacao_endereco
        FROM consumer_historico.pedidos AS p
        LEFT JOIN consumer_historico.cliente_vinculos AS v ON v.id_consumer = p.id_cliente_consumer
        LEFT JOIN consumer_historico.clientes_canonicos AS c USING (id_consumer_representante)
        LEFT JOIN consumer_historico.clientes_enderecos AS e USING (id_endereco_consumer)
        WHERE p.cancelado_ou_excluido = 0;
    END IF;
END
$$;
CREATE TEMP VIEW hash_vinculos AS
SELECT encode(sha256(convert_to(
    (SELECT coalesce(string_agg(to_jsonb(c)::text, E'\n' ORDER BY c.id_consumer_representante), '')
     FROM consumer_historico.clientes_canonicos AS c) || E'\n' ||
    (SELECT coalesce(string_agg(to_jsonb(v)::text, E'\n' ORDER BY v.id_consumer), '')
     FROM consumer_historico.cliente_vinculos AS v),
    'UTF8')), 'hex') AS sha256;
INSERT INTO consumer_historico.carga (origem, sha256, backup_sha256, sha256_vinculos, versao)
SELECT 'consumer_historico', '__SOURCE_SHA256__', nullif('__BACKUP_SHA256__', ''), h.sha256, 1
FROM pg_temp.execucao CROSS JOIN pg_temp.hash_vinculos AS h WHERE primeira;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT FROM consumer_historico.carga AS c JOIN pg_temp.hash_vinculos AS h
        ON h.sha256 = c.sha256_vinculos WHERE c.origem = 'consumer_historico'
    ) THEN
        RAISE EXCEPTION 'Vínculos históricos divergentes da carga original';
    END IF;
    IF EXISTS (
        (SELECT id_consumer FROM pg_temp.elegiveis
         EXCEPT SELECT id_consumer FROM consumer_historico.cliente_vinculos)
        UNION ALL
        (SELECT id_consumer FROM consumer_historico.cliente_vinculos
         EXCEPT SELECT id_consumer FROM pg_temp.elegiveis)
    ) OR EXISTS (
        SELECT t.chave FROM pg_temp.telefones_origem AS t
        JOIN consumer_historico.cliente_vinculos AS v USING (id_consumer)
        GROUP BY t.chave HAVING count(DISTINCT v.id_consumer_representante) > 1
    ) OR EXISTS (
        SELECT FROM consumer_historico.clientes_canonicos AS c
        WHERE NOT EXISTS (
            SELECT FROM consumer_historico.cliente_vinculos AS v
            WHERE v.id_consumer = c.id_consumer_representante
              AND v.id_consumer_representante = c.id_consumer_representante
        )
    ) THEN
        RAISE EXCEPTION 'Identidades históricas incompletas ou telefone duplicado';
    END IF;
    IF EXISTS (
        SELECT FROM pg_roles
        WHERE rolcanlogin AND NOT rolsuper AND has_schema_privilege(rolname, 'consumer_historico', 'USAGE')
    ) THEN
        RAISE EXCEPTION 'Schema histórico acessível a conta de aplicação';
    END IF;
    IF EXISTS (
        (SELECT * FROM pg_temp.operacao_antes EXCEPT SELECT * FROM pg_temp.indicadores_operacionais)
        UNION ALL
        (SELECT * FROM pg_temp.indicadores_operacionais EXCEPT SELECT * FROM pg_temp.operacao_antes)
    ) THEN
        RAISE EXCEPTION 'Indicadores operacionais divergiram na transação';
    END IF;
END
$$;

SELECT tabela, novas FROM pg_temp.insercoes ORDER BY tabela;
SELECT c.metodo, count(DISTINCT c.id_consumer_representante) AS identidades,
       count(v.id_consumer) AS cadastros_origem
FROM consumer_historico.clientes_canonicos AS c
JOIN consumer_historico.cliente_vinculos AS v USING (id_consumer_representante)
GROUP BY c.metodo ORDER BY c.metodo;
SELECT revisao, count(*) AS cadastros, count(cliente_id_sugerido) AS sugestoes
FROM consumer_historico.cliente_vinculos WHERE revisao IS NOT NULL
GROUP BY revisao ORDER BY revisao;
SELECT count(*) AS pedidos_validos, sum(round(valor_total * 100)) AS total_centavos
FROM consumer_historico.pedidos_validos;
SELECT * FROM pg_temp.indicadores_operacionais ORDER BY medicao;

