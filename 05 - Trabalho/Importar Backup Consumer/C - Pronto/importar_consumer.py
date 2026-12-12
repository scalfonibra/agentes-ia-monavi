"""Gera SQL UTF-8 para psql a partir do SQLite distribuído no pacote."""

import argparse
import csv
import hashlib
import io
import re
import subprocess
import sqlite3
import sys
from pathlib import Path

SOURCE_SHA256 = "408b1e392c0505a90fdec8c712ed5b65d48507a55c4e5ee88d7a3a86521adb8c"
TABLES = {
    "clientes": ("consumer:", """
        id_consumer:i nome telefone_original telefone_normalizado data_nascimento email
        ativo:i qtd_pedidos_validos:i total_gasto_valido:n primeiro_pedido ultimo_pedido
        telefone_status telefone_chave_ddd_8digitos telefone_2_normalizado sexo data_cadastro
    """),
    "clientes_enderecos": ("consumer:end:", """
        id_endereco_consumer:i id_cliente_consumer:i logradouro numero bairro complemento
        ponto_referencia cidade uf cep taxa_entrega:n principal:i descricao_endereco
    """),
    "pedidos": ("consumer:", """
        id_pedido_consumer:i data_hora id_cliente_consumer:i cliente_nome
        cliente_telefone_normalizado origem_canal tipo_entrega subtotal_produtos:n taxa_entrega:n
        desconto:n valor_total:n forma_pagamento_resumo cancelado_ou_excluido:i endereco_entrega_resumo
        observacoes acrescimo_taxa_servico:n valor_pago_registrado:n data_fechamento id_endereco_consumer:i
    """),
    "pedido_itens": ("consumer:item:", """
        id_item_consumer:i id_pedido_consumer:i id_produto_consumer:i produto_nome tamanho
        quantidade:n valor_unitario:n valor_total:n observacoes id_item_pai_consumer:i
        eh_item_raiz:i tipo_item valor_total_origem
    """),
    "produtos": ("consumer:produto:", """
        id_produto_consumer:i nome categoria tipo ativo:i preco_base:n tamanhos_precos descricao
    """),
    "fornecedores": ("consumer:fornecedor:", """
        id_fornecedor_consumer:i nome cnpj_cpf telefone observacoes ativo:i email
    """),
    "contas_pagar": ("consumer:conta:", """
        id_conta_consumer:i data_emissao data_vencimento data_pagamento fornecedor_nome descricao
        valor:n pago:i id_fornecedor_consumer:i categoria valor_pago:n excluido:i observacao
    """),
}
TYPES = {"": "text", "i": "integer", "n": "numeric"}
NULL_TOKEN = "__CONSUMER_SQL_NULL_408B1E39__"


def stage(out, source, table, prefix, fields):
    specs = [token.partition(":") for token in fields.split()]
    columns = [name for name, _, _ in specs]
    key = columns[0]
    column_list = ", ".join(columns)
    definitions = ", ".join(f"{name} {TYPES[kind]}" for name, _, kind in specs)
    print(f"""
CREATE TEMP TABLE stg_{table} ({definitions}, PRIMARY KEY ({key})) ON COMMIT DROP;
CREATE TABLE IF NOT EXISTS consumer_historico.{table} (
    {definitions},
    PRIMARY KEY ({key}),
    origem text NOT NULL DEFAULT 'consumer_historico' CHECK (origem = 'consumer_historico'),
    id_externo text GENERATED ALWAYS AS ('{prefix}' || {key}::text) STORED UNIQUE
);
COPY stg_{table} ({column_list}) FROM STDIN
WITH (FORMAT csv, NULL '{NULL_TOKEN}', FORCE_NULL ({column_list}));
""".lstrip(), end="", file=out)
    writer = csv.writer(out, quoting=csv.QUOTE_ALL, lineterminator="\n")
    # FORCE_NULL interprets o marcador mesmo entre aspas. Cada valor não nulo é
    # conferido contra o marcador, incluindo texto multilinha do SQLite.
    for row in source.execute(f"SELECT {column_list} FROM {table} ORDER BY {key}"):
        if NULL_TOKEN in row:
            raise ValueError(f"Marcador CSV reservado encontrado na tabela {table}")
        writer.writerow([NULL_TOKEN if value is None else value for value in row])
    print(r"\.", file=out)


def insert_and_verify(table, fields):
    columns = ", ".join(token.partition(":")[0] for token in fields.split())
    return f"""
WITH novas AS (
    INSERT INTO consumer_historico.{table} ({columns})
    SELECT {columns} FROM stg_{table}
    WHERE (SELECT primeira FROM pg_temp.execucao)
    RETURNING 1
)
INSERT INTO pg_temp.insercoes SELECT '{table}', count(*) FROM novas;

DO $$
BEGIN
    IF EXISTS (
        (SELECT {columns} FROM consumer_historico.{table}
         EXCEPT SELECT {columns} FROM stg_{table})
        UNION ALL
        (SELECT {columns} FROM stg_{table}
         EXCEPT SELECT {columns} FROM consumer_historico.{table})
    ) OR EXISTS (SELECT FROM consumer_historico.{table} WHERE origem IS DISTINCT FROM 'consumer_historico') THEN
        RAISE EXCEPTION 'Dados de destino divergentes em {table}';
    END IF;
END
$$;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sqlite", type=Path)
    parser.add_argument("--commit", action="store_true", help="Persiste a transação. Sem esta opção, faz rollback.")
    parser.add_argument("--alvo", choices=("homologacao", "producao"), required=True)
    parser.add_argument("--executar", action="store_true", help="Executa via SSH na VPS cadastrada.")
    parser.add_argument("--backup", help="Pasta do backup verificado antes de conectar à produção.")
    parser.add_argument("--sha256-backup", help="SHA-256 do dump de produção restaurado em homologação.")
    parser.add_argument("--clone", help="Socket do PostgreSQL descartável de homologação.")
    args = parser.parse_args()
    if args.executar:
        run_on_server(parser, args)
        return
    if args.backup or args.sha256_backup or args.clone or args.alvo == "producao":
        parser.error("Produção e opções de conexão requerem --executar")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(generate_sql(args))


def generate_sql(args):
    out = io.StringIO()
    source_path = args.sqlite.resolve(strict=True)
    checksum = hashlib.sha256(source_path.read_bytes()).hexdigest()
    if checksum != SOURCE_SHA256:
        raise ValueError("SHA-256 do SQLite diferente do pacote validado")
    sql = Path(__file__).with_name("importar_consumer.sql").read_text(encoding="utf-8")
    inicio, final = sql.split("-- CARGA DAS SETE TABELAS --")
    inicio = inicio.replace("__TARGET__", args.alvo).replace("__SOURCE_SHA256__", checksum)
    final = final.replace("__SOURCE_SHA256__", checksum).replace("__BACKUP_SHA256__", args.sha256_backup or "")
    print(inicio, file=out)
    with sqlite3.connect(source_path.as_uri() + "?mode=ro&immutable=1", uri=True) as source:
        if source.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("Falha na validação estrutural do SQLite")
        for table, (prefix, fields) in TABLES.items():
            stage(out, source, table, prefix, fields)
            print(insert_and_verify(table, fields), file=out)
    if hashlib.sha256(source_path.read_bytes()).hexdigest() != checksum:
        raise ValueError("SQLite alterado durante a leitura")
    print(final, file=out)
    if args.commit:
        print("COMMIT;", r"\echo TRANSACAO_CONFIRMADA", sep="\n", file=out)
    else:
        print("ROLLBACK;", r"\echo TRANSACAO_REVERTIDA", sep="\n", file=out)
    return out.getvalue()


def run_on_server(parser, args):
    command = "sudo -n -u postgres psql -X -q -v ON_ERROR_STOP=1 -d gestaocerta"
    if args.alvo == "homologacao":
        if args.backup or args.sha256_backup or not re.fullmatch(
            r"/tmp/consumer-homolog-[a-zA-Z0-9]{8}", args.clone or ""
        ):
            parser.error("Homologação requer o caminho --clone do socket descartável")
        command += f" -h {args.clone} -p 55432"
    else:
        if args.clone or not re.fullmatch(r"[0-9a-f]{64}", args.sha256_backup or "") or not re.fullmatch(
            r"/var/backups/consumer-historico/pre-carga-[0-9]{8}T[0-9]{6}[+-][0-9]{4}-[a-zA-Z0-9]{8}",
            args.backup or "",
        ):
            parser.error("Produção requer --backup e --sha256-backup do dump restaurado em homologação")
        command = (
            f"cd {args.backup}"
            " && test -O gestaocerta.dump && test -s gestaocerta.dump"
            " && test -n \"$(find gestaocerta.dump -maxdepth 0 -mmin -1440 -print)\""
            f" && echo '{args.sha256_backup}  gestaocerta.dump' | sha256sum --check --status"
            " && sha256sum --check --status SHA256SUMS"
            " && pg_restore --list gestaocerta.dump | grep -Eq '^;[[:space:]]+dbname: gestaocerta$'"
            f" && {command} -p 5432"
        )

    ssh = ["ssh", "-i", str(Path.home() / ".ssh" / "monavi_vps_ed25519"),
           "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "StrictHostKeyChecking=yes",
           "root@189.24.7.6", command]
    session = subprocess.run(ssh, input=generate_sql(args).encode("utf-8"), stdout=subprocess.PIPE)
    stdout = session.stdout
    sys.stdout.reconfigure(encoding="utf-8")
    print(stdout.decode("utf-8"), end="")
    marker = b"TRANSACAO_CONFIRMADA" if args.commit else b"TRANSACAO_REVERTIDA"
    if session.returncode or not stdout.rstrip().endswith(marker):
        raise SystemExit("A sessão não confirmou o resultado esperado. Consulte a carga antes de repetir.")


if __name__ == "__main__":
    main()

