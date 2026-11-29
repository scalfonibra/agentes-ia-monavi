#!/usr/bin/env python3
"""Calcula o preco do meio e reescreve o acompanhamento da regiao a partir do historico.

Uso: python3 acompanhamento.py "<Historico da Regiao - Negocio.json>"
Grava "Acompanhamento da Regiao - <Negocio>.md" na mesma pasta e atualiza medianas no historico.

Regra 2: rodadas com 8 itens por loja (ate 4 destaques e os primeiros do cardapio).
Regra 3: cardapio inteiro. O campo "itens" continua sendo o recorte de 8, montado igual ao da regra 2, e por isso
"mediana" e "valor_da_regiao" se comparam entre as duas. O cardapio inteiro tem campos proprios
("mediana_cardapio", "valor_da_regiao_cardapio") e so se compara entre rodadas da regra 3.
"""
import json
import os
import re
import statistics as st
import sys
import unicodedata
from decimal import ROUND_HALF_UP, Decimal

REGRAS_DOS_8 = (2, 3)  # nas duas, "itens" e o mesmo recorte de 8
CARDAPIO = 3
LINHAS_POR_LOJA = 25
# categoria de bebida, molho ou adicional em qualquer parte do titulo ("Frango ao Molho" continua na conta)
CATEGORIA_FORA = re.compile(
    r"\b(bebidas?|refris?|refrigerantes?|sucos?|cervejas?|drinks?|extras?|adicional|adicionais)\b"
    r"|(?<!ao )(?<!com )(?<!no )\bmolhos?\b", re.I)
# bebida, molho ou adicional em destaque ou categoria mista, reconhecido pelo nome; combo com "+" continua na conta
ITEM_FORA = re.compile(
    r"^\W*(lata |garrafa )?(coca|pepsi|fanta|sprite|guaran[aá]|refrigerante|refri|suco|[aá]gua|cerveja|heineken|"
    r"brahma|skol|h2oh|energ[eé]tico|molho|adicional)\b", re.I)


def br(v):
    if v is None:
        return "-"
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def nota(v):
    return "-" if v is None else f"{v:.1f}".replace(".", ",")


PALAVRA_BEBIDA = re.compile(r"\b(bebidas?|refris?|refrigerantes?|sucos?|cervejas?|drinks?)\b", re.I)
DESCONTO_DE_AVISO = 0.9  # desconto deste tamanho para cima e aviso da loja ou preco de enfeite, nao oferta (estimativa)


def desconto_demais(i):
    p, antes = i.get("preco"), i.get("preco_anterior")
    return bool(p and antes and p <= antes * (1 - DESCONTO_DE_AVISO) + 1e-9)


def na_conta(i):
    if desconto_demais(i):
        return False
    categoria = i["categoria"]
    if re.match(r"\W*combos?\b", categoria, re.I):  # combo que traz bebida continua sendo combo
        categoria = PALAVRA_BEBIDA.sub(" ", categoria)
    if CATEGORIA_FORA.search(categoria):
        return False
    return "+" in i["item"] or not ITEM_FORA.search(i["item"])


def mediana(valores):
    if not valores:
        return None
    m = st.median(Decimal(str(v)) for v in valores)
    return float(Decimal(m).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def completa(r):
    return r["situacao"].strip().lower().startswith("completa")


def com_preco(itens):
    return [i["preco"] for i in itens if i["preco"] and na_conta(i)]


# palavras do prato por segmento: as da lista "Termos por segmento" do SKILL.md. Em frango frito fica de fora "frito",
# que no nome de um item tambem pega "batata frita" e "ovo frito"
PALAVRAS = {"pizzaria": "pizz", "hamburgueria": "burger hamburg smash", "poke": "poke bowl",
            "culinaria japonesa": "japon sushi sashimi temaki yakisoba", "acai": "acai", "confeitaria": "confeitaria doceria bolo",
            "frango frito": "frang chicken crispy galet", "salgado": "salgado coxinha pastel empada", "feijoada": "feijoada",
            "comida mineira": "mineira mineiro tutu", "comida brasileira": "brasileira caseira",
            "sobremesas": "sobremesa doce sorvete gelato"}
GRUPOS = ("prato", "combo", "acompanhamento", "outro")
ACOMPANHA_CATEGORIA = re.compile(r"acompanh|\bporc(ao|oes)\b|sobremesa|adiciona")
ACOMPANHA_NOME = re.compile(r"^\W*((mini )?porc(ao|oes)|acompanhamento|adicional|extra|mini salada)\b")
COMBO = re.compile(r"\bcombos?\b|\+\s*(\d+\s*)?(coca|pepsi|guara|refri|suco|latao|cerveja|mousse|(mini )?pudim)")


def simples(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t or "").lower()) if not unicodedata.combining(c))


def palavras_do_segmento(doc, r):
    seg = " ".join(simples(r.get("segmento")).split())
    if seg in PALAVRAS:
        return PALAVRAS[seg].split()
    return [simples(x) for x in ((doc.get("negocio") or {}).get("termos") or {}).get("palavras_do_nome") or []]


def separar_pratos(cardapio, palavras):
    """Cada item da conta vai para um grupo. A categoria so vale como nome do prato quando nenhum item dela traz a
    palavra ("Calabresa" em "Pizzas"); com algum trazendo, quem decide e o nome de cada item."""
    tem = lambda t: any(p in simples(t) for p in palavras)
    nomeadas = {i["categoria"] for i in cardapio if tem(i["item"])}
    grupos = {g: [] for g in GRUPOS}
    for i in cardapio:
        if not i["preco"] or not na_conta(i):
            continue
        nome, cat = simples(i["item"]), simples(i["categoria"])
        e_prato = tem(i["item"]) or (i["categoria"] not in nomeadas and tem(i["categoria"]))
        if ACOMPANHA_NOME.search(nome) or (ACOMPANHA_CATEGORIA.search(cat) and not tem(i["item"])):
            g = "acompanhamento"
        elif COMBO.search(nome) or COMBO.search(cat):
            g = "combo"
        else:
            g = "prato" if e_prato else "outro"
        grupos[g].append(i["preco"])
    return grupos


VARIAS_PESSOAS = re.compile(
    r"\b([2-9]|1\d)\s*((a|ou|/)\s*\d+\s*)?pessoas?\b|\b(p/|para|serve|serv\.?)\s*(ate\s*)?([2-9]|1\d)\b"
    r"|familia|\bcasal\b|\bduplo?a?\b|\b(1[.,]\d+|[1-9])\s*(kg|quilos?)\b")


# comeco de nome que e entrada ou petisco, salvo quando a palavra e a do proprio segmento (salgado: coxinha, pastel)
ENTRADA = re.compile(r"^\W*(caldinho|caldo|bolinho|pastel|coxinha|croquete|petisco)s?\b")


def menor_individual(cardapio, palavras):
    """O item mais barato, com a palavra do segmento, que nao diz servir mais de uma pessoa. Vale combo; nao vale
    acompanhamento. A categoria so vale como nome do prato quando nenhum item dela traz a palavra."""
    tem = lambda t: any(p in simples(t) for p in palavras)
    nomeadas = {i["categoria"] for i in cardapio if tem(i["item"])}
    serve = []
    for i in cardapio:
        if not i["preco"] or not na_conta(i):
            continue
        nome, cat = simples(i["item"]), simples(i["categoria"])
        if not (tem(i["item"]) or (i["categoria"] not in nomeadas and tem(i["categoria"]))):
            continue
        if ACOMPANHA_NOME.search(nome) or (ACOMPANHA_CATEGORIA.search(cat) and not tem(i["item"])):
            continue
        entrada = ENTRADA.match(nome)
        if entrada and not any(p in entrada.group(1) for p in palavras):
            continue
        if VARIAS_PESSOAS.search(nome) or VARIAS_PESSOAS.search(cat):
            continue
        serve.append(i)
    if not serve:
        return None
    i = min(serve, key=lambda i: i["preco"])
    return {"item": i["item"], "preco": i["preco"], "a_partir_de": i.get("a_partir_de", False)}


GEMEA_ITENS, GEMEA_PARTE = 5, 0.3  # itens com nome e descricao iguais: minimo, e parte do cardapio menor (estimativas)


def marcar_gemeas(r):
    """So marca. Nao tira ninguem da conta: nomes e descricoes iguais nao provam que e a mesma cozinha."""
    limpo = lambda t: " ".join(simples(t).split())
    itens = [{(limpo(i["item"]), limpo(i["descricao"])) for i in l.get("cardapio") or [] if i.get("descricao") and na_conta(i)}
             for l in r["lojas"]]
    for l in r["lojas"]:
        l["parecida_com"] = []
    for a in range(len(itens)):
        for b in range(a + 1, len(itens)):
            n = len(itens[a] & itens[b])
            if n >= GEMEA_ITENS and n >= GEMEA_PARTE * min(len(itens[a]), len(itens[b])):
                r["lojas"][a]["parecida_com"].append([r["lojas"][b]["nome"], n])
                r["lojas"][b]["parecida_com"].append([r["lojas"][a]["nome"], n])


def calcular(r, palavras=()):
    for l in r["lojas"]:
        cortada = incompleta(l)  # cardapio lido pela metade nao entra em preco nenhum
        precos = com_preco(l["itens"])
        l["precos_na_conta"] = len(precos)
        l["mediana"] = None if cortada else mediana(precos)
        if r.get("regra") == CARDAPIO:  # o cardapio sem os destaques, que repetem itens
            todos = com_preco(l.get("cardapio") or [])
            l["precos_na_conta_cardapio"] = len(todos)
            l["mediana_cardapio"] = None if cortada else mediana(todos)
    topo = sorted((l for l in r["lojas"] if l["nicho"].strip().lower() == "sim" and not l["loja_do_aluno"]),
                  key=lambda l: -(l["quantidade_avaliacoes"] or 0))[:10]
    for l in r["lojas"]:
        l["no_topo"] = l in topo
    r["valor_da_regiao"] = mediana([l["mediana"] for l in topo if l["mediana"] is not None])
    if r.get("regra") == CARDAPIO:
        r["valor_da_regiao_cardapio"] = mediana([l["mediana_cardapio"] for l in topo if l["mediana_cardapio"] is not None])
        marcar_gemeas(r)
        for l in r["lojas"]:
            grupos = separar_pratos([] if incompleta(l) else l.get("cardapio") or [], palavras) if palavras else {}
            l["grupos_de_preco"] = {g: [len(v), mediana(v)] for g, v in grupos.items()}
        for l in r["lojas"]:
            l["menor_individual"] = menor_individual([] if incompleta(l) else l.get("cardapio") or [], palavras) if palavras else None
        menores = [l["menor_individual"]["preco"] for l in topo if l["menor_individual"]]
        r["menor_individual_da_regiao"] = [min(menores), mediana(menores), len(menores)] if menores else None
        pratos = [l["grupos_de_preco"]["prato"][1] for l in topo if l["grupos_de_preco"]]
        r["valor_da_regiao_prato"] = mediana([x for x in pratos if x is not None])
        r["lojas_com_prato"] = sum(x is not None for x in pratos)


def ranking(r):
    lojas = [l for l in r["lojas"] if l.get("no_topo") or l["loja_do_aluno"]]
    return sorted(lojas, key=lambda l: -(l["quantidade_avaliacoes"] or 0))


def texto_ou_traco(v):
    return "-" if v is None or v == "" else str(v)


def preco_txt(i):
    return ("a partir de " if i["a_partir_de"] else "") + br(i["preco"])


def parear(antes, agora):
    """Casa itens pela origem e nome; entre repetidos, casa primeiro os de mesma oferta."""
    livres = list(antes)
    pares = {}
    for exigir_selo, exigir_oferta in ((True, True), (False, True), (False, False)):
        for n, i in enumerate(agora):
            if n in pares:
                continue
            for j in livres:
                if (j["origem"], j["item"]) != (i["origem"], i["item"]):
                    continue
                if exigir_oferta and (j["preco"], j["preco_anterior"]) != (i["preco"], i["preco_anterior"]):
                    continue
                if exigir_selo and j.get("selo") != i.get("selo"):
                    continue
                pares[n] = j
                livres.remove(j)
                break
    return [(pares.get(n), i) for n, i in enumerate(agora)], livres


def id_loja(l):
    link = (l.get("link") or "").split("?")[0].split("#")[0].rstrip("/")
    return link.rsplit("/", 1)[-1].lower() or l["nome"]


def mesmo_item(antes, agora):
    """Casa o cardapio inteiro: categoria e nome; depois so o nome (item que mudou de categoria)."""
    livres, pares = list(antes), {}
    for campos in (("categoria", "item", "preco", "preco_anterior"), ("categoria", "item"), ("item",)):
        for n, i in enumerate(agora):
            if n in pares:
                continue
            j = next((j for j in livres if all(j[c] == i[c] for c in campos)), None)
            if j is not None:
                pares[n] = j
                livres.remove(j)
    return [(pares.get(n), i) for n, i in enumerate(agora)], livres


SEM_PRECO_DEMAIS = 0.2  # acima desta parte do cardapio sem preco, a leitura nao vale (estimativa)


def incompleta(l):
    cardapio = l.get("cardapio") or []
    if cardapio and sum(1 for i in cardapio if i.get("preco") is None) > SEM_PRECO_DEMAIS * len(cardapio):
        return True
    return any(x.startswith(("carregamento nao confirmado", "lidos ", "bloco com cartoes", "cardapio sem itens"))
               for x in l.get("faltas") or [])


def entrega_mudou(v, l):
    """Pedido minimo, taxa e tempo: so compara quando a tela mostrou nas duas rodadas."""
    out = []
    for campo, nome, txt in (("pedido_minimo", "pedido minimo", br), ("taxa_entrega", "taxa de entrega", br),
                             ("tempo_entrega", "tempo de entrega", str)):
        a, b = v.get(campo), l.get(campo)
        if a is not None and b is not None and a != b:
            out.append(f"{l['nome']}: {nome} de {txt(a)} para {txt(b)}.")
    return out


def mudancas_do_cardapio(v, l):
    n = l["nome"]
    if not v.get("cardapio") or not l.get("cardapio"):
        return []
    if incompleta(v) or incompleta(l):
        return [f"{n}: cardapio com leitura incompleta em uma das rodadas; nao comparado."]
    out = []
    if v.get("mediana_cardapio") != l.get("mediana_cardapio"):
        out.append(f"{n}: preco do meio do cardapio de {br(v.get('mediana_cardapio'))} para {br(l.get('mediana_cardapio'))}.")
    pares, sairam = mesmo_item(v["cardapio"], l["cardapio"])
    linhas = []
    for j, i in pares:
        onde = f"{n}, cardapio inteiro, {i['categoria']}, {i['item']}"
        if j is None:
            linhas.append(f"{onde}: item novo ({preco_txt(i)}).")
            continue
        if j["categoria"] != i["categoria"]:
            linhas.append(f"{onde}: antes estava em {j['categoria']}.")
        if (j["preco"], j["preco_anterior"], j["a_partir_de"]) != (i["preco"], i["preco_anterior"], i["a_partir_de"]):
            linhas.append(f"{onde}: de {preco_txt(j)} (riscado {br(j['preco_anterior'])}) "
                          f"para {preco_txt(i)} (riscado {br(i['preco_anterior'])}).")
        if j["descricao"] != i["descricao"]:
            linhas.append(f"{onde}: descricao mudou.")
        if j["tem_foto"] != i["tem_foto"]:
            linhas.append(f"{onde}: {'ganhou' if i['tem_foto'] else 'perdeu a'} foto.")
        if j["selo"] != i["selo"]:
            linhas.append(f"{onde}: selo de \"{j['selo'] or '-'}\" para \"{i['selo'] or '-'}\".")
    linhas += [f"{n}, cardapio inteiro, {j['categoria']}, {j['item']}: saiu." for j in sairam]
    if len(linhas) > LINHAS_POR_LOJA:
        linhas = linhas[:LINHAS_POR_LOJA] + [f"{n}: mais {len(linhas) - LINHAS_POR_LOJA} mudancas no cardapio (ver o historico)."]
    antigas, novas = v.get("categorias") or [], l.get("categorias") or []
    if antigas != novas:
        out.append(f"{n}: categorias do cardapio de \"{' / '.join(antigas)}\" para \"{' / '.join(novas)}\".")
    return out + linhas


QUEDA_MINIMA, QUEDA_PARTE = 10, 0.03  # queda de avaliacoes que merece conferencia (estimativa)


def quedas(rodadas, r):
    """Lojas cuja quantidade de avaliacoes caiu muito desde a ultima leitura, em qualquer rodada anterior."""
    out = []
    antes = rodadas[:rodadas.index(r)]
    for l in r["lojas"]:
        agora = l["quantidade_avaliacoes"]
        velho = next((y["quantidade_avaliacoes"] for x in reversed(antes) for y in x["lojas"]
                      if id_loja(y) == id_loja(l) and y.get("quantidade_avaliacoes") is not None), None)
        if agora is not None and velho and velho - agora >= max(QUEDA_MINIMA, QUEDA_PARTE * velho):
            quem = l["nome"] + (" (sua loja)" if l["loja_do_aluno"] else "")
            out.append(f"{quem}: avaliacoes cairam de {velho} para {agora} ({agora - velho:+d}). O numero vem do dado publico "
                       "da pagina; a causa nao e conhecida. Conferir na tela da loja antes de concluir.")
    return out


def mudancas(antes, agora):
    out = []
    a = {id_loja(l): l for l in antes["lojas"]}
    ids = {id_loja(l) for l in agora["lojas"]}
    pa = {id_loja(l): n for n, l in enumerate(ranking(antes), 1)}
    pb = {id_loja(l): n for n, l in enumerate(ranking(agora), 1)}
    mesma_regra = antes.get("regra") in REGRAS_DOS_8 and agora.get("regra") in REGRAS_DOS_8
    com_cardapio = antes.get("regra") == CARDAPIO and agora.get("regra") == CARDAPIO
    if antes.get("valor_da_regiao") != agora.get("valor_da_regiao") and mesma_regra:
        out.append(f"Valor da regiao: de {br(antes.get('valor_da_regiao'))} para {br(agora.get('valor_da_regiao'))}.")
    if com_cardapio and antes.get("valor_da_regiao_cardapio") != agora.get("valor_da_regiao_cardapio"):
        out.append(f"Valor da regiao pelo cardapio inteiro: de {br(antes.get('valor_da_regiao_cardapio'))} "
                   f"para {br(agora.get('valor_da_regiao_cardapio'))}.")
    pa_, pb_ = antes.get("valor_da_regiao_prato"), agora.get("valor_da_regiao_prato")
    if com_cardapio and "valor_da_regiao_prato" in antes and pa_ != pb_:
        out.append(f"Preco do meio do prato do segmento na regiao: de {br(pa_)} para {br(pb_)}.")
    fora = {id_loja({"link": x, "nome": x}) for x in agora.get("nao_reabertas") or []}
    for k, v in a.items():
        if k in ids:
            continue
        topo = "estava no topo e " if v.get("no_topo") else ""
        if k in fora:
            if v["nicho"] != "nao":
                out.append(f"{v['nome']}: nao foi reaberta nesta rodada (so voltam o topo anterior e ate completar 10); {topo}nao entra no valor da regiao.")
        elif topo:
            out.append(f"{v['nome']}: estava no topo e nao apareceu nesta rodada.")
        else:
            out.append(f"{v['nome']}: nao apareceu nesta rodada.")
    for l in agora["lojas"]:
        n, v = l["nome"], a.get(id_loja(l))
        if v is None:
            out.append(f"{n}: loja nova no estudo" + (" e no topo." if l.get("no_topo") else "."))
            continue
        if v["nome"] != n:
            out.append(f"{n}: antes se chamava {v['nome']}.")
        if v["nicho"] != l["nicho"]:
            out.append(f"{n}: nicho de \"{v['nicho']}\" para \"{l['nicho']}\".")
        if bool(v.get("no_topo")) != bool(l.get("no_topo")):
            out.append(f"{n}: {'entrou no' if l.get('no_topo') else 'saiu do'} topo.")
        qa, qb = v["quantidade_avaliacoes"], l["quantidade_avaliacoes"]
        if qa != qb:
            if qa is None or qb is None:
                out.append(f"{n}: avaliacoes de {'sem leitura' if qa is None else qa} para "
                           f"{'sem leitura' if qb is None else qb}.")
            else:
                out.append(f"{n}: avaliacoes de {qa} para {qb} ({qb - qa:+d}).")
        if v["nota"] != l["nota"]:
            out.append(f"{n}: nota de {nota(v['nota'])} para {nota(l['nota'])}.")
        k = id_loja(l)
        if k in pa and k in pb and pa[k] != pb[k]:
            out.append(f"{n}: posicao de {pa[k]} para {pb[k]}.")
        if com_cardapio:
            out += entrega_mudou(v, l)
        if not mesma_regra:
            continue
        if bool(v["itens"]) != bool(l["itens"]):
            out.append(f"{n}: itens {'lidos' if l['itens'] else 'nao lidos'} nesta rodada.")
            continue
        if v.get("mediana") != l.get("mediana"):
            out.append(f"{n}: preco do meio de {br(v.get('mediana'))} para {br(l.get('mediana'))}.")
        pares, sobraram = parear(v["itens"], l["itens"])
        for j, i in pares:
            onde = f"{n}, {i['origem']}, {i['item']}"
            if j is None:
                out.append(f"{onde}: entrou nos 8 do topo ({preco_txt(i)}).")
                continue
            if j["posicao"] != i["posicao"]:
                out.append(f"{onde}: posicao de {j['posicao']} para {i['posicao']}.")
            if (j["preco"], j["preco_anterior"], j["a_partir_de"]) != (i["preco"], i["preco_anterior"], i["a_partir_de"]):
                out.append(f"{onde}: oferta de {preco_txt(j)} (antes {br(j['preco_anterior'])}) "
                           f"para {preco_txt(i)} (antes {br(i['preco_anterior'])}).")
            # as rodadas antigas nem sempre anotaram o selo: so compara entre leituras do cardapio inteiro
            if com_cardapio and j.get("selo") != i.get("selo"):
                out.append(f"{onde}: selo de \"{j.get('selo') or '-'}\" para \"{i.get('selo') or '-'}\".")
        for j in sobraram:
            out.append(f"{n}, {j['origem']}, {j['item']}: saiu dos 8 do topo.")
        if com_cardapio:
            out += mudancas_do_cardapio(v, l)
    if not mesma_regra:
        out.append("A regra dos itens mudou desde a rodada anterior: itens e preco do meio so se comparam na proxima.")
    elif agora.get("regra") == CARDAPIO and not com_cardapio:
        out.append("A rodada anterior leu so 8 itens por loja. Os 8 itens e o preco do meio continuam comparados; "
                   "o cardapio inteiro, o pedido minimo, a taxa e o tempo passam a ser comparados na proxima rodada.")
    return out


def main(caminho):
    with open(caminho, encoding="utf-8") as f:
        doc = json.load(f)
    negocio = (doc.get("negocio") or {}).get("nome", "").strip()
    if not negocio:
        sys.exit('falta "negocio": {"nome": ...} no historico')
    r = doc["rodadas"][-1]
    if r.get("regra") not in REGRAS_DOS_8:
        sys.exit("a ultima rodada nao segue uma regra de itens conhecida")
    for x in doc["rodadas"]:
        if x.get("regra") in REGRAS_DOS_8:
            calcular(x, palavras_do_segmento(doc, x))
    completas = [x for x in doc["rodadas"] if completa(x)]
    antes = [x for x in completas if x is not r]
    anterior = antes[-1] if antes and completa(r) else None
    rank = ranking(r)
    topo = [l for l in rank if l["no_topo"]]
    poucos = [l["nome"] for l in rank if l["precos_na_conta"] < 3]
    d = r["coletado_em"]
    dia = d[:10]
    o = ["---", "tags: acompanhamento, estudo-da-regiao", f"Data de Criacao: {dia}",
         f"Ultima Atualizacao: {dia}", "connects_to:",
         "  - {doc: '" + os.path.basename(caminho).replace("'", "''") + "', why: 'dado de onde este retrato sai'}", "---", "",
         "SE acompanhando os concorrentes da regiao:", "  ler este documento", "SENAO:",
         "  nenhuma acao necessaria", "",
         "> Escopo: o retrato e a mudanca das lojas do nicho no iFood de cliente | NAO traz sugestao de acao", "",
         f"# Acompanhamento da Regiao - {negocio} - {r['segmento']}", "",
         f"Rodada de {d[8:10]}-{d[5:7]}-{d[:4]} {d[11:16]}. {', '.join(x for x in (r['regiao'].get('bairro'), r['regiao'].get('cidade')) if x)}. "
         f"Situacao: {r['situacao']}.", ""]
    conferir = quedas(doc["rodadas"], r)
    if conferir:
        o += ["## A conferir", ""] + [f"- {x}" for x in conferir] + [""]
    o += ["## O que mudou", ""]
    if not completa(r):
        o.append("Rodada parcial: sem comparacao. Veja \"Falhas\".")
    elif anterior is None:
        o.append("Primeira rodada completa. A comparacao aparece a partir da proxima.")
    else:
        m = mudancas(anterior, r)
        a = anterior["coletado_em"]
        o += [f"Comparado com a rodada de {a[8:10]}-{a[5:7]} {a[11:16]}.", ""]
        o += [f"- {x}" for x in m] or ["Nada mudou."]
    o += ["", "## Ranking de hoje", "",
          f"Concorrentes no topo: {len(topo)}." + (" **Amostra pequena.**" if sum(l["mediana"] is not None for l in topo) < 3 else "")
          + (" Estudo sem loja propria: nao ha comparacao com loja do dono." if r.get("sem_loja_propria")
             else " A sua loja aparece junto para comparar."), "",
          "| Posicao | Loja | Avaliacoes | Nota | Preco do meio (8 do topo) | Precos na conta |", "|---|---|---|---|---|---|"]
    for n, l in enumerate(rank, 1):
        eu = " (sua loja)" if l["loja_do_aluno"] else ""
        o.append(f"| {n} | {l['nome']}{eu} | {'-' if l['quantidade_avaliacoes'] is None else l['quantidade_avaliacoes']} | {nota(l['nota'])} | "
                 f"{br(l['mediana'])} | {l['precos_na_conta']} de {len(l['itens'])} |")
    sem_a_sua = "" if r.get("sem_loja_propria") else ", sem a sua loja"
    o += ["", f"- Valor da regiao por item: **{br(r['valor_da_regiao'])}**{sem_a_sua}."]
    if poucos:
        o.append(f"- Menos de 3 precos na conta: {', '.join(poucos)}.")
    if r.get("novas_sem_abrir"):
        o.append(f"- {r['novas_sem_abrir']} candidatas da busca nao foram abertas. \"Com mais avaliacoes\" vale entre as "
                 "lojas abertas: a lista da busca nao mostra a quantidade.")
    if r.get("nao_reabertas"):
        nomes = {id_loja(l): l["nome"] for x in doc["rodadas"] for l in x.get("lojas") or []}
        fora = [nomes.get(id_loja({"link": x, "nome": x}), "(nome nao lido)") for x in r["nao_reabertas"]]
        o.append(f"- Ja estudadas e nao reabertas nesta rodada ({len(fora)}), fora da conta: {', '.join(fora)}.")
    eu = next((l for l in rank if l["loja_do_aluno"]), None)
    if not completa(r):
        o.append("- **Rodada parcial:** o valor da regiao usa so as lojas lidas"
                 + ("." if r.get("sem_loja_propria") else ", e a sua loja nao e comparada com ele."))
    if completa(r) and eu and eu["mediana"] and r["valor_da_regiao"]:
        dif = (eu["mediana"] / r["valor_da_regiao"] - 1) * 100
        o.append(f"- Preco do meio da sua loja: {br(eu['mediana'])}, {abs(dif):.0f}% "
                 f"{'acima' if dif > 0 else 'abaixo'} do valor da regiao.")
    if r.get("regra") == CARDAPIO:
        o.append(f"- Valor da regiao pelo cardapio inteiro: **{br(r['valor_da_regiao_cardapio'])}**{sem_a_sua}. "
                 "Nao se compara com o valor dos 8 do topo.")
        if any(l.get("grupos_de_preco") for l in rank):
            o += ["", "## Prato do segmento separado do resto", "",
                  f"- Preco do meio do prato do segmento na regiao: **{br(r['valor_da_regiao_prato'])}**, "
                  f"de {r['lojas_com_prato']} loja(s) do topo{sem_a_sua}.",
                  "- Prato do segmento: item com a palavra do segmento no nome (ou na categoria, quando nenhum nome dela a traz), "
                  "fora combos e acompanhamentos. A separacao e feita pelo texto, mistura tamanhos e pode errar.", "",
                  "| Loja | Prato do segmento | Combos | Acompanhamentos e sobremesas | Outros pratos |", "|---|---|---|---|---|"]
            for l in rank:
                g = l.get("grupos_de_preco") or {}
                o.append(f"| {l['nome']} | " + " | ".join(
                    f"{br(g[k][1])} ({g[k][0]})" if g.get(k) and g[k][0] else "-" for k in GRUPOS) + " |")
            m = r["menor_individual_da_regiao"]
            o += ["", "### Menor prato individual do segmento", ""]
            o.append(f"- Na regiao, entre {m[2]} loja(s) do topo{sem_a_sua}: o mais barato e **{br(m[0])}** e o meio dos menores e "
                     f"**{br(m[1])}**." if m else "- Nenhuma loja do topo mostrou um prato individual do segmento.")
            o += ["- E o item mais barato com a palavra do segmento que nao diz servir mais de uma pessoa, fora caldo, bolinho e "
                  "acompanhamento. Pode ser combo com bebida ou tamanho pequeno; conferir o nome.", "", "| Loja | Item | Preco |", "|---|---|---|"]
            for l in rank:
                i = l.get("menor_individual")
                o.append(f"| {l['nome']} | {i['item'].replace('|', '/') if i else '-'} | {preco_txt(i) if i else '-'} |")
        else:
            o += ["", "- Prato do segmento nao separado: o segmento esta sem palavras gravadas ou nao ha cardapio."]
        gemeas = [f"- {l['nome']} e {n}: {q} itens com o mesmo nome e a mesma descricao." for k, l in enumerate(r["lojas"])
                  for n, q in l.get("parecida_com") or [] if n in [x["nome"] for x in r["lojas"][k + 1:]]]
        if gemeas:
            o += ["", "## Lojas parecidas (conferir)", ""] + gemeas + [
                "", "Pode ser a mesma cozinha; nao foi confirmado. As duas continuam contando separadas."]
        o += ["", "## Cardapio e entrega", "",
              "| Loja | Itens no cardapio | Preco do meio (cardapio) | Com preco riscado | Sem foto | Sem descricao | "
              "Pedido minimo | Taxa | Tempo | Aberta |", "|---|---|---|---|---|---|---|---|---|---|"]
        for l in rank:
            c = l.get("cardapio") or []
            o.append(f"| {l['nome']} | {len(c)} | {br(l.get('mediana_cardapio'))} | {sum(1 for i in c if i['preco_anterior'])} | "
                     f"{sum(1 for i in c if not i['tem_foto'])} | {sum(1 for i in c if not i['descricao'])} | "
                     f"{br(l.get('pedido_minimo'))} | {br(l.get('taxa_entrega'))} | {texto_ou_traco(l.get('tempo_entrega'))} | "
                     f"{'nao' if l.get('fechada') else 'sim'} |")
        o += ["", "Traco quer dizer que a tela nao mostrou. Taxa e tempo valem para o endereco do estudo, na hora da leitura.", ""]
    o += ["- Os cardapios misturam produtos diferentes. A diferenca nao compara o mesmo produto.",
          "- Preco e promocao podem mudar com o dia e a hora. Compare rodadas feitas em horario parecido.",
          "- Preco \"a partir de\" entra na conta e aparece marcado. Ficam fora bebidas, molhos, adicionais e item com desconto de 90% ou mais.",
          "- Item repetido no destaque e no cardapio conta duas vezes.",
          "", "## Evolucao das avaliacoes", ""]
    colunas = completas + ([] if r in completas else [r])
    cab = [f"{x['coletado_em'][8:10]}-{x['coletado_em'][5:7]} {x['coletado_em'][11:16]}" + ("" if completa(x) else " (parcial)")
           for x in colunas]
    o += ["| Loja | " + " | ".join(cab) + " |", "|---|" + "---|" * len(cab)]
    for l in rank:
        linha = []
        for x in colunas:
            q = next((y["quantidade_avaliacoes"] for y in x["lojas"] if id_loja(y) == id_loja(l)), None)
            linha.append("-" if q is None else str(q))
        o.append(f"| {l['nome']} | " + " | ".join(linha) + " |")
    o += ["", "## Os 8 itens do topo de cada loja"]
    for l in rank:
        o += ["", f"### {l['nome']}", "",
              "| Posicao | Onde | Item | Descricao (resumo) | Preco | Antes | Desconto | Selo |",
              "|---|---|---|---|---|---|---|---|"]
        for i in l["itens"]:
            desc = f"{(1 - i['preco'] / i['preco_anterior']) * 100:.0f}%" if i["preco_anterior"] and i["preco"] else "-"
            preco = ("a partir de " if i["a_partir_de"] else "") + br(i["preco"])
            onde = "destaque" if i["origem"] == "destaque" else i["categoria"]
            o.append(f"| {i['posicao']} | {onde} | {i['item']} | {i['descricao'].replace('|', '/') or '-'} | "
                     f"{preco} | {br(i['preco_anterior'])} | {desc} | {i['selo'] or '-'} |")
    if r.get("regra") == CARDAPIO:
        o += ["", "## Categorias do cardapio", "",
              "Todos os itens, com a descricao inteira, estao no historico.", "",
              "| Loja | Categoria | Itens | Preco do meio |", "|---|---|---|---|"]
        for l in rank:
            for c in l.get("categorias") or []:
                dela = [i for i in l.get("cardapio") or [] if i["categoria"] == c]
                precos = [i["preco"] for i in dela if i["preco"]]
                o.append(f"| {l['nome']} | {c.replace('|', '/')} | {len(dela)} | {br(mediana(precos))} |")
    avisos = []
    for l in r["lojas"]:
        vistos = []
        for i in (l.get("cardapio") or []) + (l.get("destaques") or []) + (l.get("itens") or []):
            chave_ = (i["item"], i["preco"], i["preco_anterior"])
            if desconto_demais(i) and chave_ not in vistos:
                vistos.append(chave_)
                avisos.append(f"- {l['nome']}: {i['item']} ({br(i['preco'])}, riscado {br(i['preco_anterior'])}).")
    if avisos:
        o += ["", "## Fora da conta por desconto de 90% ou mais", ""] + avisos + [
            "", "Costuma ser aviso da loja ou preco de enfeite. Aparece nas listas e nao entra em preco do meio."]
    o += ["", "## Fora do nicho ou a decidir", "", "| Loja | Situacao | Avaliacoes | Nota | Motivo |",
          "|---|---|---|---|---|"]
    o += [f"| {l['nome']} | {l['nicho']} | {l['quantidade_avaliacoes']} | {nota(l['nota'])} | {l['motivo_nicho']} |"
          for l in r["lojas"] if l["nicho"] != "sim"]
    o += ["", "## Falhas", ""] + ([f"- {x}" for x in r["falhas"]] or ["Nenhuma."])
    with open(caminho + ".novo", "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    os.replace(caminho + ".novo", caminho)
    limpo = re.sub(r'[\\/:*?"<>|]', ' ', negocio).strip()
    saida = os.path.join(os.path.dirname(os.path.abspath(caminho)), f"Acompanhamento da Regiao - {limpo}.md")
    with open(saida, "w", encoding="utf-8") as f:
        f.write("\n".join(o) + "\n")
    for x in conferir:
        print("A CONFERIR: " + x)
    print("valor da regiao:", r["valor_da_regiao"], "| gravado:", saida)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
