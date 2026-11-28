"""
Consolidacao de VENDAS POR PEDIDO - Pizzaria Monavi
Fonte unica: historicos de pedidos do CardapioWeb baixados a mao (xlsx)
Pasta de entrada: E:/Banco de Dados Monavi/relatorio_manual/cardapioweb
Banco novo e limpo: C:/Users/Home/OpenBot/Shared/Monavi/auditoria/vendas.db

Regras:
- Nenhum valor e calculado ou corrigido. Cada coluna e copiada do arquivo.
- Chave do pedido = "Id do pedido" (o "Numero do pedido" reinicia todo dia).
- dia_operacional: o dia vai das 06h as 06h do dia seguinte (usa a hora de criacao).
- Cada linha guarda arquivo de origem e numero da linha no Excel.
- Pedido repetido em dois arquivos: se igual, ignora; se diferente, vai para 'conflitos'.
Uso:  python consolidar_pedidos.py
"""
import glob
import hashlib
import os
import sqlite3
import sys
from datetime import datetime, timedelta

import openpyxl

PASTA_ENTRADA = r"E:\Banco de Dados Monavi\relatorio_manual\cardapioweb"
DB = r"C:\Users\Home\OpenBot\Shared\Monavi\auditoria\vendas.db"
HORA_CORTE = 6
BANCO_GERENTE = "E:/Banco de Dados Monavi/db/monavi.db"  # so leitura, para confronto

COLUNAS = [
    ("numero_pedido", "Número do pedido"), ("id_pedido", "Id do pedido"),
    ("cliente", "Cliente"), ("telefone", "Telefone"),
    ("criado_em", "Data de criação"), ("inicio_preparo", "Início do preparo"),
    ("pronto_em", "Pedido pronto"), ("fechado_em", "Pedido fechado"),
    ("produtos", "Produtos"), ("total_itens", "Total de itens"),
    ("metodo_pagamento", "Método de pagamento"), ("status", "Status"),
    ("tipo", "Tipo"), ("canal", "Canal"),
    ("taxa_entrega", "Taxa de entrega"), ("taxa_servico", "Taxa de serviço"),
    ("taxa_adicional", "Taxa adicional"), ("acrescimo_maquineta", "Acréscimo da maquineta"),
    ("desconto", "Desconto"), ("total_pedido", "Total do pedido"),
    ("troco_para", "Troco para"), ("codigo_externo", "Código externo do pedido"),
    ("rua", "Rua"), ("numero_end", "Número"), ("bairro", "Bairro"),
    ("complemento", "Complemento"), ("cidade", "Cidade"), ("estado", "Estado"),
    ("cep", "CEP"),
]

DATAS = {"criado_em", "inicio_preparo", "pronto_em", "fechado_em"}


def dia_operacional(dt):
    return (dt - timedelta(hours=HORA_CORTE)).date().isoformat()


def iso(v):
    return v.isoformat(sep=" ") if isinstance(v, datetime) else v


def criar_banco(con):
    cols = ",\n  ".join(
        f"{n} {'TEXT' if n in DATAS or n in ('cliente','telefone','produtos','metodo_pagamento','status','tipo','canal','codigo_externo','rua','bairro','complemento','cidade','estado','cep','numero_end') else 'REAL'}"
        for n, _ in COLUNAS if n != "id_pedido" and n != "numero_pedido"
    )
    con.executescript(f"""
    CREATE TABLE IF NOT EXISTS pedidos (
      id_pedido INTEGER PRIMARY KEY,
      numero_pedido INTEGER,
      dia_operacional TEXT NOT NULL,
      {cols},
      arquivo_origem TEXT NOT NULL,
      linha_origem INTEGER NOT NULL,
      hash_linha TEXT NOT NULL,
      importado_em TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS conflitos (
      id_pedido INTEGER, arquivo_a TEXT, arquivo_b TEXT, detalhe TEXT, registrado_em TEXT
    );
    CREATE TABLE IF NOT EXISTS importacoes (
      arquivo TEXT, hash_arquivo TEXT, linhas_lidas INTEGER, novas INTEGER,
      repetidas_iguais INTEGER, conflitos INTEGER, importado_em TEXT
    );
    CREATE INDEX IF NOT EXISTS ix_dia ON pedidos(dia_operacional);
    CREATE INDEX IF NOT EXISTS ix_canal ON pedidos(canal);
    -- Regras editaveis: pedido cujo cliente esta aqui NAO entra nas vendas.
    CREATE TABLE IF NOT EXISTS regras_cliente (
      cliente TEXT PRIMARY KEY, natureza TEXT NOT NULL, observacao TEXT
    );
    INSERT OR IGNORE INTO regras_cliente VALUES
      ('Pizzaria Monavi', 'lanche_entregador', 'Confirmado pelo Leonardo em 19/11/2026');
    DROP VIEW IF EXISTS vw_vendas;
    CREATE VIEW vw_vendas AS
      SELECT * FROM pedidos p WHERE NOT EXISTS (SELECT 1 FROM regras_cliente r WHERE r.cliente = p.cliente);
    DROP VIEW IF EXISTS vw_fora_das_vendas;
    CREATE VIEW vw_fora_das_vendas AS
      SELECT p.*, r.natureza FROM pedidos p JOIN regras_cliente r ON r.cliente = p.cliente;
    DROP VIEW IF EXISTS vw_dia_canal;
    CREATE VIEW vw_dia_canal AS
      SELECT dia_operacional, canal, COUNT(*) AS pedidos,
             ROUND(SUM(total_pedido),2) AS total,
             ROUND(SUM(COALESCE(desconto,0)),2) AS descontos,
             ROUND(SUM(COALESCE(taxa_entrega,0)),2) AS taxa_entrega,
             ROUND(SUM(COALESCE(taxa_adicional,0)),2) AS taxa_adicional
      FROM vw_vendas GROUP BY dia_operacional, canal;
    """)


def hash_arquivo(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def importar(con, caminho):
    agora = datetime.now().isoformat(sep=" ", timespec="seconds")
    nome = os.path.basename(caminho)
    ws = openpyxl.load_workbook(caminho, data_only=True)["Orders"]
    cab = [c.value for c in ws[1]]
    falta = [t for _, t in COLUNAS if t not in cab]
    if falta:
        print(f"[ERRO] {nome}: colunas ausentes {falta}")
        return
    idx = {t: cab.index(t) for _, t in COLUNAS}
    lidas = novas = iguais = confl = 0
    for n_lin, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row[idx["Id do pedido"]]:
            continue
        lidas += 1
        reg = {nome_c: iso(row[idx[t]]) for nome_c, t in COLUNAS}
        criado = row[idx["Data de criação"]]
        reg["dia_operacional"] = dia_operacional(criado)
        reg["arquivo_origem"] = nome
        reg["linha_origem"] = n_lin
        reg["hash_linha"] = hashlib.sha256(
            "|".join(str(reg[c]) for c, _ in COLUNAS).encode()).hexdigest()
        reg["importado_em"] = agora
        ex = con.execute("SELECT hash_linha, arquivo_origem FROM pedidos WHERE id_pedido=?",
                         (reg["id_pedido"],)).fetchone()
        if ex is None:
            ks = list(reg)
            con.execute(f"INSERT INTO pedidos ({','.join(ks)}) VALUES ({','.join('?'*len(ks))})",
                        [reg[k] for k in ks])
            novas += 1
        elif ex[0] == reg["hash_linha"]:
            iguais += 1
        else:
            confl += 1
            con.execute("INSERT INTO conflitos VALUES (?,?,?,?,?)",
                        (reg["id_pedido"], ex[1], nome, "mesmo pedido com dados diferentes", agora))
    con.execute("INSERT INTO importacoes VALUES (?,?,?,?,?,?,?)",
                (nome, hash_arquivo(caminho), lidas, novas, iguais, confl, agora))
    print(f"{nome}: {lidas} lidas | {novas} novas | {iguais} repetidas iguais | {confl} conflitos")


def resumo(con):
    print("\n=== VENDAS POR DIA OPERACIONAL (sem lanche de entregador) ===")
    for d, n, t, ds in con.execute(
            "SELECT dia_operacional, COUNT(*), ROUND(SUM(total_pedido),2), ROUND(SUM(COALESCE(desconto,0)),2) "
            "FROM vw_vendas GROUP BY 1 ORDER BY 1"):
        print(f"{d}  pedidos={n:3d}  total=R$ {t:9.2f}  descontos=R$ {ds:8.2f}")
    print("\n=== FORA DAS VENDAS ===")
    for d, n, t, nat in con.execute(
            "SELECT dia_operacional, COUNT(*), ROUND(SUM(total_pedido),2), natureza "
            "FROM vw_fora_das_vendas GROUP BY 1,4 ORDER BY 1"):
        print(f"{d}  {nat}  pedidos={n}  total=R$ {t:.2f}")
    print("\n=== POR DIA E CANAL ===")
    for r in con.execute("SELECT dia_operacional, canal, pedidos, total FROM vw_dia_canal ORDER BY 1,2"):
        print(f"{r[0]}  {r[1]:8s} pedidos={r[2]:3d} total=R$ {r[3]:9.2f}")
    c = con.execute("SELECT COUNT(*) FROM conflitos").fetchone()[0]
    print(f"\nConflitos: {c}")


def verificar(con, arquivos):
    """Conferencias automaticas. Cada uma imprime OK / ALERTA / FALHA e fica gravada em 'verificacoes'."""
    con.execute("""CREATE TABLE IF NOT EXISTS verificacoes (
        executado_em TEXT, checagem TEXT, resultado TEXT, detalhe TEXT)""")
    agora = datetime.now().isoformat(sep=" ", timespec="seconds")
    res = []

    def reg(nome, ok, detalhe, nivel="FALHA"):
        r = "OK" if ok else nivel
        res.append((agora, nome, r, detalhe))
        print(f"[{r:6s}] {nome}: {detalhe}")

    # 1) Refaz a soma direto do Excel, de forma independente, e compara com o banco
    for a in arquivos:
        nome = os.path.basename(a)
        ws = openpyxl.load_workbook(a, data_only=True)["Orders"]
        cab = [c.value for c in ws[1]]
        i_id, i_tot = cab.index("Id do pedido"), cab.index("Total do pedido")
        linhas = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[i_id]]
        soma_x = round(sum(r[i_tot] or 0 for r in linhas), 2)
        ids = {int(r[i_id]) for r in linhas}
        q = ",".join("?" * len(ids))
        n_db, soma_db = con.execute(
            f"SELECT COUNT(*), ROUND(COALESCE(SUM(total_pedido),0),2) FROM pedidos WHERE id_pedido IN ({q})",
            list(ids)).fetchone()
        reg(f"{nome} - quantidade", n_db == len(linhas), f"excel={len(linhas)} banco={n_db}")
        reg(f"{nome} - soma do total", abs(soma_x - soma_db) < 0.005, f"excel=R$ {soma_x:.2f} banco=R$ {soma_db:.2f}")

    # 2) vendas + fora das vendas = tudo
    t, v, f = con.execute("""SELECT
        (SELECT ROUND(SUM(total_pedido),2) FROM pedidos),
        (SELECT ROUND(COALESCE(SUM(total_pedido),0),2) FROM vw_vendas),
        (SELECT ROUND(COALESCE(SUM(total_pedido),0),2) FROM vw_fora_das_vendas)""").fetchone()
    reg("vendas + fora das vendas = total", abs(t - (v + f)) < 0.005, f"{v:.2f} + {f:.2f} = {v+f:.2f} (total {t:.2f})")

    # 3) Dados que nao podem faltar
    n = con.execute("SELECT COUNT(*) FROM pedidos WHERE total_pedido IS NULL OR total_pedido<=0 OR criado_em IS NULL").fetchone()[0]
    reg("pedidos sem total ou sem data", n == 0, f"{n} pedido(s)")
    n = con.execute("SELECT COUNT(*) FROM pedidos WHERE cliente IS NULL OR TRIM(cliente)=''").fetchone()[0]
    reg("pedidos sem nome de cliente", n == 0, f"{n} pedido(s) (nao e erro; so para voce saber)", "ALERTA")
    n = con.execute("SELECT COUNT(*) FROM conflitos").fetchone()[0]
    reg("conflitos entre arquivos", n == 0, f"{n} conflito(s)")

    # 4) Horario estranho: a loja funciona das 18h a meia-noite
    n = con.execute("""SELECT COUNT(*) FROM pedidos
        WHERE CAST(substr(criado_em,12,2) AS INT) BETWEEN 1 AND 17""").fetchone()[0]
    reg("pedidos criados fora do horario (01h-17h)", n == 0, f"{n} pedido(s)", "ALERTA")

    # 5) Cobertura: o ultimo dia do arquivo esta completo?
    for d, ini, fim, n in con.execute(
            "SELECT dia_operacional, MIN(criado_em), MAX(criado_em), COUNT(*) FROM pedidos GROUP BY 1 ORDER BY 1"):
        completo = fim[11:13] in ("23", "00", "01", "02", "03", "04", "05")
        reg(f"cobertura {d}", completo, f"{n} pedidos, de {ini[11:16]} ate {fim[11:16]}"
            + ("" if completo else " (pode estar incompleto: ultimo pedido antes das 23h)"), "ALERTA")

    # 6) Confronto com o banco do gerente (somente leitura), nos dias em comum
    try:
        g = sqlite3.connect(f"file:{BANCO_GERENTE}?mode=ro", uri=True)
        dias = [r[0] for r in con.execute("SELECT DISTINCT dia_operacional FROM pedidos")]
        q = ",".join("?" * len(dias))
        G = {int(r[0]): r for r in g.execute(
            f"SELECT id_cw, data_operacional, total_centavos, desconto_loja_centavos FROM pedidos WHERE data_operacional IN ({q})", dias)}
        if not G:
            print("[INFO  ] confronto com o gerente: nenhum dia em comum")
        else:
            dias_g = sorted({v[1] for v in G.values()})
            M = {int(r[0]): r for r in con.execute(
                f"SELECT id_pedido, dia_operacional, total_pedido, desconto FROM pedidos WHERE dia_operacional IN ({','.join('?'*len(dias_g))})", dias_g)}
            so_m = [i for i in M if i not in G]
            so_g = [i for i in G if i not in M]
            dif_t = [i for i in G if i in M and (int(G[i][2] or 0) != round(M[i][2] * 100) or G[i][1] != M[i][1])]
            dif_d = [i for i in G if i in M and int(G[i][3] or 0) != round((M[i][3] or 0) * 100)]
            reg("gerente: pedidos que so existem no gerente", not so_g, f"{len(so_g)} {so_g[:5]}")
            reg("gerente: pedidos que so existem aqui", not so_m, f"{len(so_m)} (dias comparados: {', '.join(dias_g)})")
            reg("gerente: total ou dia diferente", not dif_t, f"{len(dif_t)} {dif_t[:5]}")
            reg("gerente: desconto diferente", not dif_d, f"{len(dif_d)} pedido(s) {dif_d[:5]}", "ALERTA")
    except Exception as e:
        print(f"[INFO  ] confronto com o gerente nao feito: {e}")

    con.executemany("INSERT INTO verificacoes VALUES (?,?,?,?)", res)
    falhas = sum(1 for r in res if r[2] == "FALHA")
    alertas = sum(1 for r in res if r[2] == "ALERTA")
    print(f"\nRESULTADO: {len(res)-falhas-alertas} OK, {alertas} alerta(s), {falhas} falha(s)")


def main():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    arqs = sorted(glob.glob(os.path.join(PASTA_ENTRADA, "*.xlsx")))
    if not arqs:
        print("Nenhum arquivo .xlsx em", PASTA_ENTRADA)
        sys.exit(1)
    con = sqlite3.connect(DB)
    criar_banco(con)
    for a in arqs:
        h = hash_arquivo(a)
        if con.execute("SELECT 1 FROM importacoes WHERE hash_arquivo=?", (h,)).fetchone():
            print(f"{os.path.basename(a)}: ja importado (mesmo conteudo), pulei")
            continue
        importar(con, a)
    con.commit()
    resumo(con)
    print("\n=== VERIFICACOES AUTOMATICAS ===")
    verificar(con, arqs)
    con.commit()
    con.close()


if __name__ == "__main__":
    main()
