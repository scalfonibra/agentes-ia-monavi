"""Mede antes e depois de uma acao. So le; nao grava nada.

Tres jeitos de medir, escolhidos pelo indicador:
  semana  - bloco de 7 dias da coleta (o de promocoes cobre 8)
  retrato - foto do dia da coleta (janela_fixa e janelas moveis): nao isola a semana
  regiao  - foto do dia do estudo da regiao
"""
import inspect
import re
from datetime import timedelta

import indicadores as ind
from comum import Parar, data_br, dia_de, n

# numero que melhora quando CAI; os demais conhecidos melhoram quando sobem
MENOR_E_MELHOR_FUNCAO = {"inscricoes_ci_fora", "dias_verba_acabou_antes", "itens_comida_sem_pessoas"}
MENOR_E_MELHOR_TRECHO = ("chamados_pct", "cancelamentos_pct", "custo_", "em_alerta")


def tipo_de_medida(spec):
    f, p = spec["funcao"], spec.get("parametros", {})
    if f in ind.DA_REGIAO:
        return "regiao"
    if f in FOTOS or str(p.get("caminho", "")).startswith("janela_fixa."):
        return "retrato"
    return "semana"


def em_semanas(spec):
    """Troca o periodo do indicador por 7 dias. Devolve (spec, periodo original)."""
    p = dict(spec.get("parametros", {}))
    original = p.get("periodo")
    if "caminho" in p:
        m = re.match(r"periodos\.([^.]+)\.(.+)", p["caminho"])
        if m:
            original, p["caminho"] = m.group(1), "periodos.7d." + m.group(2)
    elif "periodo" in p:
        p["periodo"] = "7d"
    return {"funcao": spec["funcao"], "parametros": p}, original


BLOCOS = {"funil_razao": "cardapio", "item": "cardapio", "vendas_por_palavra": "cardapio",
          "pedidos_de_grupo": "marketing", "pedidos_hits_faixa_5": "marketing",
          "pedidos_das_promocoes": "marketing", "retorno_das_promocoes": "marketing",
          "vendas_no_dia_da_semana": "vendas", "dias_verba_acabou_antes": "anuncios"}
FOTOS = {"inscricoes_ci_fora", "perfil_atual"}
COPIE = " Copie de novo os programas da skill de análise antes de medir."


def conferir(spec):
    """Para quando a analise pede uma conta que esta copia nao conhece. Nunca vira 'sem dado'."""
    f = spec.get("funcao")
    if f not in ind.FUNCOES:
        raise Parar(f"esta skill não conhece a conta '{f}'." + COPIE)
    try:
        inspect.signature(ind.FUNCOES[f]).bind(None, None, **spec.get("parametros", {}))
    except TypeError:
        raise Parar(f"a conta '{f}' pede um dado que esta skill não conhece." + COPIE)
    if f != "campo" and f not in BLOCOS and f not in FOTOS and f not in ind.DA_REGIAO:
        raise Parar(f"esta skill não sabe o período da conta '{f}'." + COPIE)


def bloco_de(spec):
    f, p = spec["funcao"], spec.get("parametros", {})
    if f == "campo":
        partes = p["caminho"].split(".")
        return partes[2] if len(partes) > 2 else "vendas"
    return BLOCOS[f]


def janela(coleta, bloco):
    """(inicio, fim, estimada) do bloco de 7 dias. Sem data no bloco, usa a de vendas ou estima."""
    base = ind.pegar(coleta, "periodos.7d") or {}
    for nome in (bloco, "vendas"):
        b = base.get(nome) or {}
        if b.get("inicio") and b.get("fim"):
            return dia_de(b["inicio"]), dia_de(b["fim"]), False
    fim = dia_de(coleta["coletado_em"]) - timedelta(days=1)
    return fim - timedelta(days=6), fim, True


def calcular(spec, coleta, rodada):
    try:
        return ind.calcular(spec, coleta, rodada)
    except (KeyError, TypeError, IndexError, ValueError, ZeroDivisionError, AttributeError):
        return None  # campo em formato que o programa nao le: sem dado, nunca zero


def pontos(spec, tipo, coletas, rodadas):
    """Uma medida por coleta (ou rodada) que tem o numero."""
    saida = []
    if tipo == "regiao":
        for r in rodadas:
            v = calcular(spec, None, r)
            if v is not None:
                d = dia_de(r["coletado_em"])
                saida.append({"valor": v, "inicio": d, "fim": d, "coletado_em": r["coletado_em"],
                              "origem": r.get("rodada_id") or r["coletado_em"], "estimada": False})
        return sorted(saida, key=lambda x: x["coletado_em"])
    for c in coletas:
        v = calcular(spec, c, None)
        if v is None:
            continue
        if tipo == "semana":
            ini, fim, est = janela(c, bloco_de(spec))
        else:
            ini = fim = dia_de(c["coletado_em"])
            est = False
        saida.append({"valor": v, "inicio": ini, "fim": fim, "coletado_em": c["coletado_em"],
                      "origem": c.get("coleta_id") or c["coletado_em"], "estimada": est})
    return sorted(saida, key=lambda x: x["coletado_em"])


def dias(p):
    return (p["fim"] - p["inicio"]).days + 1


def repetidos(a, b):
    return max(0, (min(a["fim"], b["fim"]) - max(a["inicio"], b["inicio"])).days + 1)


def para_gravar(p):
    return p and {"valor": p["valor"], "inicio": p["inicio"].isoformat(), "fim": p["fim"].isoformat(),
                  "origem": p["origem"], "janela_estimada": p["estimada"]}


def medir(spec, dia_da_acao, dias_para_medir, hoje, coletas, rodadas, analisada=None):
    """Compara o ultimo periodo inteiro ANTES da acao com os periodos inteiros DEPOIS dela."""
    tipo = tipo_de_medida(spec)
    original = None
    if tipo == "semana":
        spec, original = em_semanas(spec)
        if original and original != "7d":
            dias_para_medir = 8
        dias_para_medir = max(dias_para_medir, 8)
    D = dia_de(dia_da_acao)
    minimo = D + timedelta(days=dias_para_medir)
    todos = pontos(spec, tipo, coletas, rodadas)
    # a coleta analisada veio antes da acao, mesmo quando as duas sao do mesmo dia
    antes = [p for p in todos if p["fim"] < D or (p["fim"] == D and p["origem"] == analisada)]
    antes = max(antes, key=lambda p: (p["fim"], p["coletado_em"])) if antes else None
    bons = [p for p in todos if p["inicio"] > D and dia_de(p["coletado_em"]) >= minimo
            and (antes is None or antes["inicio"] == antes["fim"] or dias(p) == dias(antes))]
    # semanas que nao se repetem (o bloco de promocoes divide 1 dia com a semana vizinha)
    por_janela = {}
    for p in bons:
        por_janela[(p["inicio"], p["fim"])] = p  # a coleta mais nova da mesma janela vale
    semanas = []
    for p in sorted(por_janela.values(), key=lambda x: (x["fim"], x["coletado_em"])):
        if not semanas or repetidos(semanas[-1], p) <= 1:
            semanas.append(p)
    r = {"tipo": tipo, "dia_da_acao": D, "periodo_original": original, "antes": antes, "semanas_depois": semanas,
         "depois": semanas[-1] if semanas else None, "data_minima": minimo, "avisos": []}
    novas = [p for p in todos if dia_de(p["coletado_em"]) > D and p not in bons]
    if novas and not semanas:
        u = novas[-1]
        quando = data_br(u["coletado_em"])
        if tipo == "semana" and u["inicio"] <= D <= u["fim"]:
            r["avisos"].append(f"A coleta de {quando} mistura dias de antes e de depois da ação.")
        if tipo == "semana" and antes and repetidos(antes, u):
            r["avisos"].append(f"A coleta de {quando} repete {repetidos(antes, u)} dia(s) da semana de antes. "
                               f"Não comparei.")
        if antes and u["inicio"] > D and dias(u) != dias(antes):
            r["avisos"].append("Os períodos têm tamanhos diferentes. Não comparei.")
    if not semanas:
        if hoje < minimo:
            r["situacao"] = "ainda e cedo"
            r["explicacao"] = f"Colete de novo a partir de {data_br(minimo.isoformat())}."
        else:
            r["situacao"] = "falta dado depois"
            r["explicacao"] = (("Falta um estudo da região" if tipo == "regiao" else "Falta uma coleta")
                               + " com o período inteiro depois da ação. Se já fez, o número não veio.")
    elif not antes:
        r["situacao"] = "sem antes"
        r["explicacao"] = "Não há número de antes da ação. Mostro só o depois."
    else:
        r["situacao"] = "medido"
        r["explicacao"] = ""
    if antes and antes["fim"] == D:
        r["avisos"].append("O número de antes é do mesmo dia da ação. Só vale se a ação veio depois da coleta.")
    for p in [antes] + semanas[-1:]:
        if p and p["estimada"]:
            r["avisos"].append(f"A coleta de {data_br(p['coletado_em'])} não diz as datas. Considerei os "
                               f"7 dias anteriores.")
    if tipo != "semana":
        r["avisos"].append("Este número é a foto de um dia ou de um período longo. Ele não mostra o efeito "
                           "só da ação.")
    if tipo == "semana" and bloco_de(spec) == "marketing":
        r["avisos"].append("O número de promoções de uma semana cobre 8 dias.")
    if original and original != "7d":
        r["avisos"].append(f"A análise usou {original.replace('d', ' dias')}. Aqui comparei semanas.")
    if antes and semanas:
        buraco = (semanas[0]["inicio"] - antes["fim"]).days - 1
        if buraco > 7:
            r["avisos"].append(f"Há {buraco} dias entre o antes e o depois. Outras coisas podem ter mudado.")
    return r


def direcao(spec):
    """+1 se subir e melhor, -1 se cair e melhor."""
    p = spec.get("parametros", {})
    alvo = str(p.get("caminho", "")) + " " + str(p.get("grupo", ""))
    if spec["funcao"] in MENOR_E_MELHOR_FUNCAO or any(t in alvo for t in MENOR_E_MELHOR_TRECHO):
        return -1
    return 1


def valor(v, unidade):
    if v is None:
        return "sem dado"
    if unidade == "R$":
        return "R$ " + n(v, 2)
    return n(v) + (unidade if unidade == "%" else " " + unidade)


def diferenca(antes, depois, unidade):
    d = round(depois - antes, 2)
    if d == 0:
        return "ficou igual"
    verbo = "subiu" if d > 0 else "caiu"
    if unidade == "%":
        return f"{verbo} {n(abs(d))} pontos"
    texto = f"{verbo} {valor(abs(d), unidade)}"
    if antes:
        texto += f" ({n(round(abs(d) / abs(antes) * 100, 1))}%)"
    return texto
