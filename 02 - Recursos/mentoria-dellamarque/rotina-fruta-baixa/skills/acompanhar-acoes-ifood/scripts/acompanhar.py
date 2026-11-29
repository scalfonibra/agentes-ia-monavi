#!/usr/bin/env python3
"""Acompanha as acoes que o dono fez. So le coleta, regiao e acoes; grava so em Analise/Acompanhamento/.

Uso:
  python3 acompanhar.py --pasta "<pasta da loja>" listar
  python3 acompanhar.py --pasta "..." medir [--hoje AAAA-MM-DD]
  python3 acompanhar.py --pasta "..." outra --data AAAA-MM-DD --texto "o que mudou"
  python3 acompanhar.py --pasta "..." regra ver
  python3 acompanhar.py --pasta "..." regra aprovar|recusar --frase "o que o dono disse"
  python3 acompanhar.py --pasta "..." decidir --acao CHAVE --decisao manter|ampliar|trocar|esperar [--nota "..."]

Para dizer que fez uma acao da lista: scripts/decidir.py.
"""
import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import indicadores as ind  # noqa: E402
import medir as md  # noqa: E402
import regra  # noqa: E402
from comum import Parar, coleta_completa, data_br, dia_de, gravar, ler_json  # noqa: E402

DECISOES = ("manter", "ampliar", "trocar", "esperar")
LISTAS = ("rodadas", "decisoes", "outras_mudancas", "regra")


def agora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def dia_valido(texto):
    try:
        d = date.fromisoformat(texto)
    except ValueError:
        raise Parar("data precisa ser AAAA-MM-DD")
    return d


def arquivo_historico(pasta):
    return Path(pasta, "Analise", "Acompanhamento", "historico-acompanhamento.json")


def ler_historico(pasta):
    f = arquivo_historico(pasta)
    if not f.exists():
        return {"versao": 1, **{k: [] for k in LISTAS}}
    h = ler_json(f)  # arquivo ilegivel para aqui: nunca e regravado por cima
    if not isinstance(h, dict) or any(not isinstance(h.get(k), list) for k in LISTAS):
        raise Parar(f"o historico esta em formato inesperado e nao foi alterado: {f}")
    return h


def salvar_historico(pasta, h):
    gravar(arquivo_historico(pasta), json.dumps(h, ensure_ascii=False, indent=2) + "\n")


def ler_acoes(pasta):
    arquivos = sorted(Path(pasta, "Analise").glob("acoes-*.json"))
    if not arquivos:
        raise Parar("a pasta nao tem arquivo de acoes. Rode a analise antes (skill analisar-dados-ifood).")
    docs = []
    for f in arquivos:
        d = ler_json(f)
        if d.get("versao_do_formato") != 1:
            raise Parar(f"formato de acoes desconhecido em {f.name}")
        docs.append((f, d))
    return sorted(docs, key=lambda x: x[1]["coletado_em"])


def acoes_feitas(docs):
    """Uma por chave. Se ha mais de um 'fiz' da mesma chave, vale o registrado por ultimo."""
    por_chave = {}
    for f, d in docs:
        for a in d["acoes"]:
            if a.get("decisao_do_dono") != "fiz":
                continue
            quando = max((r.get("gravado_em", "") for r in a.get("registro_de_decisoes", [])), default="")
            por_chave.setdefault(a["chave"], []).append((quando, f.name, a))
    saida = []
    for lista in por_chave.values():
        lista.sort(key=lambda x: (x[0], x[1]))
        _, nome, a = lista[-1]
        outras = sorted({x[2].get("data_da_acao") for x in lista[:-1]} - {a.get("data_da_acao"), None})
        saida.append({**a, "_arquivo": nome, "_outras_datas": outras})
    return sorted(saida, key=lambda a: (a.get("data_da_acao") or "", a["chave"]))


def mesma_loja(coleta, ficha, nomes):
    pid = str(ind.pegar(coleta, "identidade_da_loja.id_no_portal") or "")
    if pid and ficha.get("id_no_portal"):
        return pid == str(ficha["id_no_portal"])
    return not coleta.get("loja") or not nomes or ind.norm(coleta["loja"]) in nomes


def ler_dados(pasta):
    ficha = ler_json(Path(pasta, "loja.json"))
    todas = ler_json(Path(pasta, "Coleta", "historico-ifood.json")).get("coletas") or []
    nomes = {ind.norm(ficha[k]) for k in ("nome_no_portal", "nome_no_app", "nome_do_negocio") if ficha.get(k)}
    da_loja = [c for c in todas if c.get("coletado_em") and mesma_loja(c, ficha, nomes)]
    coletas = [c for c in da_loja if coleta_completa(c)]  # coleta pela metade nunca entra na medida
    metade = [c for c in da_loja if not coleta_completa(c)]
    rodadas = []
    for f in sorted(Path(pasta, "Regiao").glob("Historico da Regiao*.json"))[-1:]:
        rodadas = [r for r in ler_json(f).get("rodadas", []) if r.get("situacao") == "completa"
                   and any(l.get("loja_do_aluno") for l in r.get("lojas", []))]
    return ficha, coletas, rodadas, len(todas) - len(da_loja), metade


def no_intervalo(dia, m, D):
    """A outra mudanca pesa se caiu depois do comeco do 'antes' e ate o fim do ultimo 'depois'."""
    comeco = m["antes"]["inicio"] if m["antes"] else D
    fim = m["depois"]["fim"] if m["depois"] else None
    d = dia_de(dia)
    return d >= comeco and (fim is None or d <= fim)


def medir_acao(a, feitas, mudancas, hoje, coletas, rodadas, aprovada):
    base = {"chave": a["chave"], "id": a["id"], "arquivo_de_acoes": a["_arquivo"], "acao": a["acao"],
            "data_da_acao": a.get("data_da_acao"), "indicador": a["indicador"], "unidade": a["unidade"],
            "texto_para_o_dono": a.get("texto_para_o_dono")}
    if not a.get("data_da_acao"):
        return {**base, "situacao": "sem data", "explicacao": "Falta o dia em que a ação foi feita.",
                "antes": None, "depois": None, "semanas_depois": [], "avisos": [], "outras_no_intervalo": [],
                "apoios": [], "sugestao": None, "porque_sugestao": "falta o dia da ação", "cuidados": []}
    D = dia_de(a["data_da_acao"])
    analisada = a["id"].split(":")[0]  # codigo da coleta em que a analise viu a acao
    m = md.medir(a["calculo"], a["data_da_acao"], a["dias_para_medir"], hoje, coletas, rodadas, analisada)
    outras = []
    for o in feitas:
        if o["chave"] != a["chave"] and o.get("data_da_acao") and no_intervalo(o["data_da_acao"], m, D):
            outras.append({"o_que": titulo(o), "data": o["data_da_acao"],
                           "mesmo_indicador": o["calculo"] == a["calculo"]})
    for o in mudancas:
        if no_intervalo(o["data"], m, D):
            outras.append({"o_que": curto(o["texto"]), "data": o["data"], "mesmo_indicador": False})
    apoios = []
    for ap in a.get("indicadores_de_apoio", []):
        x = md.medir(ap["calculo"], a["data_da_acao"], ap["dias_para_medir"], hoje, coletas, rodadas,
                     analisada)
        apoios.append({"nome": ap["nome"], "unidade": ap["unidade"], "situacao": x["situacao"],
                       "antes": md.para_gravar(x["antes"]), "depois": md.para_gravar(x["depois"])})
    sugestao, porque = None, "a regra da skill não está aprovada por você"
    if not regra.permitida(a["chave"], a["nivel"]):
        porque = "a regra não vale para este tipo de ação; os números são para você decidir"
    elif aprovada:
        pedidos = {c.get("coleta_id") or c["coletado_em"]:
                   md.calcular({"funcao": "campo", "parametros": {"caminho": "periodos.7d.vendas.vendas"}}, c, None)
                   for c in coletas}
        sugestao, porque = regra.sugerir(m, a, md.direcao(a["calculo"]), outras, pedidos)
    avisos = list(m["avisos"])
    if a["_outras_datas"]:
        avisos.append("Esta ação também foi marcada em " + ", ".join(map(data_br, a["_outras_datas"]))
                      + ". Usei a data registrada por último. Confirme.")
    limite = a["regra_de_leitura"]["texto"] if a["regra_de_leitura"]["tipo"] == "limite oficial" else None
    return {**base, "situacao": m["situacao"], "explicacao": m["explicacao"], "tipo_de_medida": m["tipo"],
            "antes": md.para_gravar(m["antes"]), "depois": md.para_gravar(m["depois"]),
            "semanas_depois": [md.para_gravar(s) for s in m["semanas_depois"]], "avisos": avisos,
            "outras_no_intervalo": outras, "apoios": apoios, "sugestao": sugestao,
            "porque_sugestao": porque, "limite_oficial": limite, "cuidados": a.get("contrapontos", [])}


def redor(resultados, coletas, rodadas, hoje):
    """O que aconteceu em volta, nas mesmas semanas: vendas, visitas e distancia da concorrencia."""
    linhas = (("pedidos na semana", "pedidos", "periodos.7d.vendas.vendas"),
              ("visitas na semana", "visitas", "periodos.7d.cardapio.funil.sua_loja.visitas.qtd"),
              ("visitas comparadas com lojas parecidas", "%",
               "periodos.7d.cardapio.funil.concorrencia.visitas.diferenca_da_loja_pct"))
    for r in resultados:
        r["redor"] = []
        if r["situacao"] != "medido":
            continue
        for nome, unidade, caminho in linhas:
            m = md.medir({"funcao": "campo", "parametros": {"caminho": caminho}}, r["data_da_acao"], 8,
                         hoje, coletas, rodadas, r["id"].split(":")[0])
            if m["antes"] and m["depois"]:
                r["redor"].append({"nome": nome, "unidade": unidade, "antes": md.para_gravar(m["antes"]),
                                   "depois": md.para_gravar(m["depois"])})


def periodo(p):
    if p["inicio"] == p["fim"]:
        return "dia " + data_br(p["inicio"])
    return f"{data_br(p['inicio'])} a {data_br(p['fim'])}"


SITUACOES = {"sem data": "Falta a data", "ainda e cedo": "Ainda é cedo", "falta dado depois": "Falta dado",
             "sem antes": "Sem comparação", "medido": "Já dá para comparar"}


def curto(texto, limite=110):
    """Primeira frase, sem cortar palavra."""
    t = re.split(r"(?<=\.)\s", " ".join(str(texto).split()))[0].rstrip(".:")
    return t if len(t) <= limite else t[:limite].rsplit(" ", 1)[0] + "..."


def titulo(x):
    """Frase curta da analise para o dono; analise antiga nao tem, entao usa a primeira frase da acao."""
    simples = (x.get("texto_para_o_dono") or {}).get("fazer")
    return re.sub(r"^\d+º:\s*", "", simples).rstrip(".") if simples else curto(x["acao"])


def texto_acao(i, r):
    u = r["unidade"]
    s = [f"## {i}. {titulo(r)}", "",
         f"Feita em {data_br(r['data_da_acao'])}. **{SITUACOES[r['situacao']]}.** {r['explicacao']}".rstrip(), ""]
    if r["sugestao"]:
        s.append(f"- **Sugestão: {r['sugestao']}.** Motivo: {r['porque_sugestao']}. "
                 f"Vem da regra da skill que você aprovou.")
    else:
        s.append(f"- **Sem sugestão.** Motivo: {r['porque_sugestao']}.")
    if r["outras_no_intervalo"]:
        s.append("- **Não dá para separar a causa.** No mesmo período:")
        for o in r["outras_no_intervalo"]:
            s.append(f"  - {data_br(o['data'])}: {o['o_que']}"
                     + (" (mexe no mesmo número)" if o["mesmo_indicador"] else ""))
    simples = r.get("texto_para_o_dono") or {}
    nome = (simples.get("medir") or r["indicador"]).replace(", 30 dias", "").replace(" em 30 dias", " em 7 dias")
    nome = nome[:1].upper() + nome[1:]
    if r["antes"]:
        s.append(f"- {nome}, antes: {md.valor(r['antes']['valor'], u)} ({periodo(r['antes'])}).")
    for x in r["semanas_depois"][-2:]:
        s.append(f"- {nome}, depois: {md.valor(x['valor'], u)} ({periodo(x)}).")
    if r["situacao"] == "medido":
        s.append("- Na última semana " + md.diferenca(r["antes"]["valor"], r["depois"]["valor"], u) + ".")
    acima = False
    for a in r["apoios"]:
        if not (a["antes"] or a["depois"]):
            continue
        va = md.valor(a["antes"]["valor"], a["unidade"]) if a["antes"] else "sem dado"
        vd = md.valor(a["depois"]["valor"], a["unidade"]) if a["depois"] else "ainda sem dado"
        s.append(f"- {a['nome'].replace(', 30 dias', '')}: antes {va}; depois {vd}.")
        acima = acima or ("que pediu" in a["nome"] and any(
            x and x["valor"] > 100 for x in (a["antes"], a["depois"])))
    if acima:
        s.append("- Acima de 100% quer dizer que houve venda sem o cliente abrir o item.")
    for a in r.get("redor", []):
        s.append(f"- Na loja toda, {a['nome']}: antes {md.valor(a['antes']['valor'], a['unidade'])}; "
                 f"depois {md.valor(a['depois']['valor'], a['unidade'])}.")
    s += [f"- Atenção: {x}" for x in r["avisos"]]
    cuidados = [simples["cuidado"]] if simples.get("cuidado") else r["cuidados"][:2]
    s += [f"- Cuidado visto na análise: {x}" for x in cuidados]
    if len(r["cuidados"]) > len(cuidados):
        s.append("- A análise tem mais cuidados. Estão no arquivo de detalhe dela.")
    if r["situacao"] == "medido":
        s += ["- A mudança aconteceu no mesmo período. Isso não prova que foi a ação.", "",
              "**Você decide:** manter, ampliar, trocar ou esperar?"]
    s.append("")
    return s


def relatorio(loja, rodada):
    s = [f"# Acompanhamento - {loja} - {data_br(rodada['hoje'])}", "",
         f"Coleta mais nova usada: {data_br(rodada['coleta_mais_nova'])}.", ""]
    metade = rodada["coletas_pela_metade_ignoradas"]
    if metade:
        dias = ", ".join(dict.fromkeys(data_br(x) for x in metade))
        s += [f"Atenção: não usei {len(metade)} coleta(s) pela metade ({dias}). "
              "Número que falta aqui pode estar nelas. Termine a coleta e meça de novo.", ""]
    for i, r in enumerate(rodada["resultados"], 1):
        s += texto_acao(i, r)
    if rodada["a_confirmar"]:
        s += ["## Você disse que ia fazer. Fez?", ""] + [
            f"- {x['acao']} (combinado: {data_br(x['data_da_acao'])})" for x in rodada["a_confirmar"]] + [""]
    return "\n".join(s)


def rodar_medida(pasta, hoje):
    ficha, coletas, rodadas, fora, metade = ler_dados(pasta)
    docs = ler_acoes(pasta)
    feitas = acoes_feitas(docs)
    h = ler_historico(pasta)
    metade = sorted(c["coletado_em"] for c in metade if dia_de(c["coletado_em"]) <= hoje)
    if not coletas:
        raise Parar("nao ha coleta completa e fechada desta loja. Termine a coleta antes de medir.")
    coletas = [c for c in coletas if dia_de(c["coletado_em"]) <= hoje]
    rodadas = [r for r in rodadas if dia_de(r["coletado_em"]) <= hoje]
    if not coletas:
        raise Parar("nao ha coleta completa ate o dia informado")
    futuras = [a for a in feitas if a.get("data_da_acao") and dia_de(a["data_da_acao"]) > hoje]
    if futuras:
        raise Parar("ha acao 'fiz' com data depois de hoje: " + ", ".join(a["chave"] for a in futuras))
    aprovada = bool(h["regra"]) and h["regra"][-1]["resposta"] == "aprovar" \
        and h["regra"][-1]["versao"] == regra.VERSAO
    mudancas = h["outras_mudancas"]
    for a in feitas:
        for x in [a] + a.get("indicadores_de_apoio", []):
            md.conferir(x["calculo"])
    resultados = [medir_acao(a, feitas, mudancas, hoje, coletas, rodadas, aprovada) for a in feitas]
    redor(resultados, coletas, rodadas, hoje)
    ja_fiz = {a["chave"] for a in feitas}
    vou = {a["chave"]: {"chave": a["chave"], "acao": titulo(a), "data_da_acao": a.get("data_da_acao")}
           for _, d in docs for a in d["acoes"]
           if a.get("decisao_do_dono") == "vou fazer" and a["chave"] not in ja_fiz}
    if not feitas and not vou:
        raise Parar("nenhuma acao marcada como 'fiz'. Pergunte ao dono o que ele fez e o dia.")
    rodada = {"hoje": hoje.isoformat(), "coleta_mais_nova": max(c["coletado_em"] for c in coletas),
              "regra_da_skill": regra.VERSAO if aprovada else None, "coletas_de_outra_loja_ignoradas": fora,
              "coletas_pela_metade_ignoradas": metade,
              "resultados": resultados, "a_confirmar": list(vou.values())}
    ultima = h["rodadas"][-1] if h["rodadas"] else None
    repetida = ultima is not None and {k: v for k, v in ultima.items() if k not in ("gravado_em", "relatorio")} \
        == json.loads(json.dumps(rodada))
    if repetida:
        return rodada, Path(pasta, "Analise", "Acompanhamento", ultima["relatorio"]), False
    dia = hoje.strftime("%d-%m-%Y")  # sem barra: e nome de arquivo
    nome, k = f"Acompanhamento - {dia}.md", 1
    destino = arquivo_historico(pasta).parent
    while (destino / nome).exists():  # relatorio antigo nunca e regravado
        k += 1
        nome = f"Acompanhamento - {dia} - {k}.md"
    gravar(destino / nome, relatorio(ficha.get("nome_no_portal") or ficha.get("nome_do_negocio"), rodada))
    h["rodadas"].append({"gravado_em": agora(), "relatorio": nome, **rodada})
    salvar_historico(pasta, h)
    return rodada, destino / nome, True


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pasta", required=True)
    sub = p.add_subparsers(dest="comando", required=True)
    sub.add_parser("listar")
    m = sub.add_parser("medir")
    m.add_argument("--hoje")
    o = sub.add_parser("outra")
    o.add_argument("--data", required=True)
    o.add_argument("--texto", required=True)
    r = sub.add_parser("regra")
    r.add_argument("resposta", choices=("ver", "aprovar", "recusar"))
    r.add_argument("--frase")
    d = sub.add_parser("decidir")
    d.add_argument("--acao", required=True)
    d.add_argument("--decisao", required=True, choices=DECISOES)
    d.add_argument("--nota")
    a = p.parse_args()
    try:
        if a.comando == "listar":
            docs = ler_acoes(a.pasta)
            for f, doc in docs:
                print(f"ARQUIVO: {f}  (coleta de {data_br(doc['coletado_em'])})")
                for x in doc["acoes"]:
                    quando = f" em {data_br(x['data_da_acao'])}" if x.get("data_da_acao") else ""
                    if x.get("decisao_do_dono") or f == docs[-1][0]:
                        print(f"  {x['numero']}. [{x.get('decisao_do_dono') or 'sem resposta'}{quando}] "
                              f"{x['chave']} | {x['acao']}")
            h = ler_historico(a.pasta)
            for x in h["outras_mudancas"]:
                print(f"OUTRA MUDANCA {data_br(x['data'])}: {x['texto']}")
            ultima = h["regra"][-1] if h["regra"] else None
            if not ultima:
                print("REGRA DA SKILL: sem resposta do dono")
            elif ultima["versao"] != regra.VERSAO:
                print("REGRA DA SKILL: sem resposta para a versao atual")
            else:
                print("REGRA DA SKILL:", ultima["resposta"])
        elif a.comando == "medir":
            hoje = dia_valido(a.hoje) if a.hoje else date.today()
            rodada, caminho, nova = rodar_medida(a.pasta, hoje)
            for x in rodada["resultados"]:
                print(f"- {x['chave']}: {x['situacao']}; sugestao: {x['sugestao'] or 'nenhuma'}"
                      f" ({x['porque_sugestao']}); outras no intervalo: {len(x['outras_no_intervalo'])}")
            if rodada["coletas_de_outra_loja_ignoradas"]:
                print(f"AVISO: {rodada['coletas_de_outra_loja_ignoradas']} coleta(s) de outra loja ou sem data ignorada(s)")
            if rodada["coletas_pela_metade_ignoradas"]:
                print(f"AVISO: {len(rodada['coletas_pela_metade_ignoradas'])} coleta(s) pela metade nao usada(s)")
            print("GRAVADO" if nova else "NADA NOVO desde a ultima rodada; nada gravado")
            print("RELATORIO:", caminho)
        elif a.comando == "outra":
            dia = dia_valido(a.data)
            if dia > date.today():
                raise Parar("a mudanca precisa ja ter acontecido")
            h = ler_historico(a.pasta)
            h["outras_mudancas"].append({"gravado_em": agora(), "data": dia.isoformat(), "texto": a.texto})
            salvar_historico(a.pasta, h)
            print("GRAVADO outra mudanca em", data_br(dia.isoformat()))
        elif a.comando == "regra":
            if a.resposta == "ver":
                print(regra.TEXTO)
                return
            if not (a.frase or "").strip():
                raise Parar("informe --frase com o que o dono respondeu")
            ler_json(Path(a.pasta, "loja.json"))
            h = ler_historico(a.pasta)
            h["regra"].append({"gravado_em": agora(), "versao": regra.VERSAO, "resposta": a.resposta,
                               "frase_do_dono": a.frase, "texto_mostrado": regra.TEXTO})
            salvar_historico(a.pasta, h)
            print("GRAVADO regra:", a.resposta)
        else:
            h = ler_historico(a.pasta)
            vistos = [(rod, x) for rod in h["rodadas"] for x in rod["resultados"] if x["chave"] == a.acao]
            if not vistos:
                raise Parar("essa acao ainda nao tem medida no historico. Rode 'medir' antes.")
            rod, x = vistos[-1]
            h["decisoes"].append({"gravado_em": agora(), "chave": a.acao, "data_da_acao": x["data_da_acao"],
                                  "decisao": a.decisao, "nota": a.nota, "rodada": rod["gravado_em"],
                                  "situacao_na_rodada": x["situacao"], "sugestao_na_rodada": x["sugestao"]})
            salvar_historico(a.pasta, h)
            print(f"GRAVADO {a.acao}: {a.decisao}")
    except Parar as e:
        print("PARE:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
