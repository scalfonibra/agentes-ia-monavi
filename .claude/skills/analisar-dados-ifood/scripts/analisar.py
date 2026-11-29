#!/usr/bin/env python3
"""Analisa o historico de uma loja e grava Analise/acoes-<coleta>.json e o relatorio.

Uso: python3 analisar.py --pasta "<pasta da loja>" [--coleta ID] [--rodada ID]
So le a coleta e o estudo da regiao. Nao fala com o iFood.
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import achados  # noqa: E402
import indicadores as ind  # noqa: E402
import pratos  # noqa: E402
import quadros  # noqa: E402
import relatorio  # noqa: E402
from comum import (Parar, blocos_que_faltam, coleta_anterior, coleta_completa, coleta_fechada,  # noqa: E402
                   escolher_coleta, escolher_rodada, gravar, ler_json, somar_dias)

VERSAO_FORMATO = 1
# campos que a decisao do dono fixa: uma nova rodada sobre a mesma coleta nao mexe neles
DA_DECISAO = ("decisao_do_dono", "data_da_acao", "nota_do_dono", "registro_de_decisoes",
              "data_de_medir", "data_de_medir_e_prevista")


def decisoes_antigas(pasta, arquivo_atual):
    """Decisoes ja gravadas: as desta mesma coleta sao mantidas; as de outras viram historico."""
    mesmas, historico = {}, {}
    for f in sorted(Path(pasta, "Analise").glob("acoes-*.json")):
        for a in ler_json(f).get("acoes", []):
            if not a.get("decisao_do_dono"):
                continue
            if f.name == arquivo_atual:
                mesmas[a["chave"]] = a
            else:
                historico.setdefault(a["chave"], []).append(
                    {"id": a["id"], "arquivo": f.name, "decisao_do_dono": a["decisao_do_dono"],
                     "data_da_acao": a.get("data_da_acao"), "valor_de_partida": a.get("valor_de_partida")})
    return mesmas, historico


def analise_anterior(pasta, coleta):
    """A analise gravada mais recente feita sobre uma coleta mais velha que esta. None se nao ha."""
    antes = [d for d in (ler_json(f) for f in Path(pasta, "Analise").glob("acoes-*.json"))
             if d.get("coletado_em", "") < coleta["coletado_em"]]
    return max(antes, key=lambda d: d["coletado_em"]) if antes else None


def analisar(pasta, pedido_coleta=None, pedido_rodada=None):
    pasta = Path(pasta)
    ficha = ler_json(pasta / "loja.json")
    historico = ler_json(pasta / "Coleta" / "historico-ifood.json")
    coletas = historico.get("coletas") or []
    if not pedido_coleta and coletas and not any(coleta_completa(c) for c in coletas):
        ultima = max(coletas, key=lambda c: c.get("coletado_em", ""))
        raise Parar(f"nenhuma coleta completa. A mais nova tem o codigo {ultima.get('coleta_id')}, de "
                    f"{ultima.get('coletado_em')}; conferencia final: {'sim' if coleta_fechada(ultima) else 'nao'}; "
                    f"faltam: {', '.join(blocos_que_faltam(ultima)) or 'nada que a analise le'}. Completar a coleta, "
                    f"ou, com o sim do dono, rodar com --coleta {ultima.get('coleta_id')}")
    coleta = escolher_coleta(historico, pedido_coleta)
    nomes = {ind.norm(ficha.get(k)) for k in ("nome_no_portal", "nome_no_app", "nome_do_negocio") if ficha.get(k)}
    if coleta.get("loja") and nomes and ind.norm(coleta["loja"]) not in nomes:
        raise Parar(f"a coleta e da loja '{coleta['loja']}' e a ficha da pasta e de outra. Nada foi gravado.")
    cid = coleta.get("coleta_id")
    if not cid:
        raise Parar("a coleta escolhida nao tem codigo (coleta_id); escolher outra com --coleta")
    rodada, rodada_ant, sem_regiao = escolher_rodada(pasta, pedido_rodada)
    an = achados.Analise(coleta, rodada, rodada_ant, coleta_anterior(historico, coleta), ficha, historico).rodar()
    quadros.anexar(an)
    anterior = analise_anterior(pasta, coleta)
    coleta_da_anterior = anterior and next(
        (c for c in historico.get("coletas", []) if c.get("coleta_id") == anterior.get("coleta_id")), None)
    avisos = []
    mais_novas = [c for c in historico.get("coletas", []) if c.get("coletado_em", "") > coleta["coletado_em"]]
    if mais_novas:
        ultima = max(mais_novas, key=lambda c: c["coletado_em"])
        avisos.append({"tipo": "coleta mais nova " + ("completa" if coleta_completa(ultima) else "incompleta"),
                       "coleta_id": ultima.get("coleta_id"), "coletado_em": ultima["coletado_em"],
                       "faltam": blocos_que_faltam(ultima), "fechada": coleta_fechada(ultima)})
    if not coleta_completa(coleta):  # so acontece quando o dono escolhe a coleta com --coleta
        avisos.append({"tipo": "coleta usada incompleta", "coleta_id": cid, "coletado_em": coleta["coletado_em"],
                       "faltam": blocos_que_faltam(coleta), "fechada": coleta_fechada(coleta)})

    nome_json = f"acoes-{cid}.json"
    mesmas, antigas = decisoes_antigas(pasta, nome_json)
    base = coleta["coletado_em"][:10]
    # frutas mais baixas primeiro; no mesmo nivel a base nao traz desempate: fica a ordem das perguntas
    # o anuncio que ja da resultado e so falta durar vem na frente das frutas
    ordenadas = sorted(an.acoes, key=lambda a: (not a["fruta_baixa"], a["chave"] != quadros.ANUNCIO,
                                                a["nivel"], a["pergunta"]))
    saida = []
    for a in ordenadas:
        registro = {"id": f"{cid}:{a['chave']}"}
        registro.update(a)
        registro.update({"data_de_medir": somar_dias(base, a["dias_para_medir"]),
                         "data_de_medir_e_prevista": True,
                         "decisao_do_dono": None, "data_da_acao": None, "nota_do_dono": None,
                         "registro_de_decisoes": [],
                         "decisoes_em_analises_anteriores": antigas.get(a["chave"], [])})
        velha = mesmas.pop(a["chave"], None)
        if velha:
            # a acao decidida fica como o dono a viu; o texto novo nao reescreve o que ele aceitou
            registro = {**velha}
        saida.append(registro)
    for velha in mesmas.values():  # decisao tomada nunca se perde, mesmo que a regra nao dispare mais
        saida.append({**velha, "a_regra_nao_disparou_nesta_rodada": True})
    for numero, a in enumerate(saida, 1):
        a["numero"] = numero

    documento = {
        "versao_do_formato": VERSAO_FORMATO,
        "loja": ficha.get("nome_no_portal") or coleta.get("loja"),
        "segmento": ficha.get("segmento"),
        "coleta_id": cid,
        "coletado_em": coleta["coletado_em"],
        "rodada_da_regiao": rodada and (rodada.get("rodada_id") or rodada["coletado_em"]),
        "regiao_coletada_em": rodada and rodada["coletado_em"],
        "sem_regiao_porque": sem_regiao,
        "avisos": avisos,
        "faltas_da_coleta": quadros.faltas_da_coleta(coleta, coleta_da_anterior),
        "o_que_esta_saudavel": quadros.saudavel(an),
        "o_que_mudou": anterior and quadros.o_que_mudou(an, saida, anterior, coleta_da_anterior),
        "perguntas": an.respostas,
        "perguntas_ao_dono": an.perguntas_ao_dono,
        "acoes": saida,
    }
    gravar(pasta / "Analise" / nome_json, json.dumps(documento, ensure_ascii=False, indent=2) + "\n")
    md = pasta / "Analise" / relatorio.nome(documento)
    negocio = relatorio.ler_negocio(pasta / "Analise")
    gravar(md, relatorio.resumo(documento, negocio))
    gravar(pasta / "Analise" / relatorio.nome_detalhe(documento), relatorio.detalhe(documento, nome_json, negocio))
    return documento, pasta / "Analise" / nome_json, md


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pasta", required=True)
    p.add_argument("--coleta", help="codigo da coleta; sem ele, a ultima completa")
    p.add_argument("--rodada", help="rodada do estudo da regiao; sem ele, a ultima completa")
    a = p.parse_args()
    try:
        doc, j, m = analisar(a.pasta, a.coleta, a.rodada)
    except Parar as e:
        print("PARE:", e)
        sys.exit(1)
    situacoes = [q["situacao"] for q in doc["perguntas"]]
    print(f"PRONTO coleta {doc['coleta_id']} de {doc['coletado_em']}")
    print("REGIAO:", doc["regiao_coletada_em"] or doc["sem_regiao_porque"])
    print("PERGUNTAS: " + ", ".join(f"{situacoes.count(s)} {s}" for s in ("respondida", "com ressalva", "sem dado")))
    frutas = [x for x in doc["acoes"] if x["fruta_baixa"]]
    print(f"ACOES: {len(doc['acoes'])}, das quais {len(frutas)} frutas baixas")
    for x in doc["acoes"]:
        print(f"  {x['numero']}. nivel {x['nivel']}{' FRUTA' if x['fruta_baixa'] else ''} P{x['pergunta']} "
              f"{x['chave']} | partida {x['valor_de_partida']}")
    for aviso in doc["avisos"]:
        print(f"AVISO: {aviso['tipo']} ({aviso['coleta_id']}, {aviso['coletado_em']}); fechada: "
              f"{'sim' if aviso['fechada'] else 'nao'}; faltam: {', '.join(aviso['faltam']) or 'nada que a analise le'}; "
              f"esta analise usa a de {doc['coletado_em']}")
    for q in doc["perguntas"]:
        if q.get("erro"):
            print(f"AVISO: pergunta {q['pergunta']} nao foi lida: {q['erro']}")
    negocio = relatorio.ler_negocio(m.parent)
    if negocio and not negocio.get("defeito") and not negocio.get("outra_loja"):
        try:
            novos, duvidas, revisar, _ = pratos.pendentes(a.pasta)
            if novos or duvidas or revisar:
                print(f"AVISO: pratos a cruzar: {len(novos)} novos, {len(duvidas)} em duvida, "
                      f"{len(revisar)} sem par com prato novo no iFood (ver pratos.py pendentes)")
        except Parar as e:
            print("AVISO: pratos nao cruzados:", e)
    print("ARQUIVO:", j)
    print("RELATORIO:", m)
    print("DETALHE:", m.parent / relatorio.nome_detalhe(doc))


if __name__ == "__main__":
    main()
