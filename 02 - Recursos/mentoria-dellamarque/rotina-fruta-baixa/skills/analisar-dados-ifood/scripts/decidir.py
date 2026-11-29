#!/usr/bin/env python3
"""Grava a decisao do dono em cada acao.

Uso:
  python3 decidir.py --arquivo "<pasta da loja>/Analise/acoes-<coleta>.json" listar
  python3 decidir.py --arquivo "..." marcar <numero ou id> "fiz"|"nao fiz"|"vou fazer" [--data AAAA-MM-DD] [--nota "..."]
"""
import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import relatorio  # noqa: E402
from comum import DECISOES, Parar, data_br, gravar, ler_json, somar_dias  # noqa: E402


def marcar(arquivo, qual, decisao, quando=None, nota=None):
    doc = ler_json(arquivo)
    decisao = " ".join(decisao.strip().lower().replace("não", "nao").split())
    if decisao not in DECISOES:
        raise Parar("decisao precisa ser: " + ", ".join(DECISOES))
    alvo = [a for a in doc["acoes"] if qual in (a["id"], a["chave"], str(a["numero"]))]
    if len(alvo) != 1:
        raise Parar(f"nao achei uma unica acao para '{qual}'")
    a = alvo[0]
    if quando:
        try:
            quando = date.fromisoformat(quando).isoformat()
        except ValueError:
            raise Parar("data precisa ser AAAA-MM-DD")
        if decisao == "fiz" and quando > date.today().isoformat():
            raise Parar("'fiz' nao pode ter data no futuro")
    a["decisao_do_dono"] = decisao
    # data da acao: o dia em que foi feito, ou o dia combinado no 'vou fazer'
    if decisao == "fiz":
        a["data_da_acao"] = quando or date.today().isoformat()
    else:
        a["data_da_acao"] = quando if decisao == "vou fazer" else None
    if nota is not None:
        a["nota_do_dono"] = nota
    base = a["data_da_acao"] or doc["coletado_em"][:10]
    a["data_de_medir"] = somar_dias(base, a["dias_para_medir"])
    a["data_de_medir_e_prevista"] = decisao != "fiz"
    a["registro_de_decisoes"].append({"gravado_em": datetime.now().astimezone().isoformat(timespec="seconds"),
                                      "decisao": decisao, "data_da_acao": a["data_da_acao"], "nota": nota})
    gravar(arquivo, json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    negocio = relatorio.ler_negocio(Path(arquivo).parent)
    gravar(Path(arquivo).parent / relatorio.nome(doc), relatorio.resumo(doc, negocio))
    gravar(Path(arquivo).parent / relatorio.nome_detalhe(doc), relatorio.detalhe(doc, Path(arquivo).name, negocio))
    return a


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--arquivo", required=True)
    sub = p.add_subparsers(dest="comando", required=True)
    sub.add_parser("listar")
    m = sub.add_parser("marcar")
    m.add_argument("acao")
    m.add_argument("decisao")
    m.add_argument("--data")
    m.add_argument("--nota")
    a = p.parse_args()
    try:
        if a.comando == "listar":
            for x in ler_json(a.arquivo)["acoes"]:
                print(f"{x['numero']}. [{x['decisao_do_dono'] or 'sem decisao'}] {x['acao']}")
        else:
            x = marcar(a.arquivo, a.acao, a.decisao, a.data, a.nota)
            if x["decisao_do_dono"] == "nao fiz":
                print(f"GRAVADO {x['numero']}: não fiz. Nada a medir.")
            elif x["data_da_acao"]:
                print(f"GRAVADO {x['numero']}: {x['decisao_do_dono']}; data {data_br(x['data_da_acao'])}; "
                      f"medir em {data_br(x['data_de_medir'])}")
            else:
                print(f"GRAVADO {x['numero']}: {x['decisao_do_dono']}, ainda sem data. A medida será marcada "
                      "quando você disser que fez.")
    except Parar as e:
        print("PARE:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
