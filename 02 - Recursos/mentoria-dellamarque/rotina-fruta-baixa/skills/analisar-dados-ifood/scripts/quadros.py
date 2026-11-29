"""Tabelas que sustentam cada acao, o que esta saudavel, as faltas da coleta e o que mudou.

Toda conta do resumo sai daqui. Dado ausente vira "sem dado"; nunca zero inventado.
"""
import re

import indicadores as ind
from comum import data_br, n, nome_simples, pct, reais

ANUNCIO = "anuncio-verba-acaba-cedo"
VISITAS = "visitas-abaixo-da-concorrencia"
MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
         "outubro", "novembro", "dezembro")
COLUNAS_PROMO = ["Pedidos", "Valor médio do pedido", "Retorno por real investido pela loja"]
CONVENCAO = ("Retorno por real investido é a conta do portal do iFood: vendas divididas pelo investimento, menos 1 "
             "(o valor investido sai da conta). É venda, não lucro.")
NOMES_DE_FALTA = {
    "janela_fixa.concorrencia": ("a aba Concorrência, que o iFood não mostra nesta loja (a comparação com lojas "
                                 "parecidas abaixo vem de outra tela, a do cardápio)"),
    "janela_fixa.entrega": "parte da taxa de entrega (a leitura da entrega não é de total confiança)",
    "janela_fixa.super_semanal": "os cancelamentos semana a semana do selo Super",
}


def nome_periodo(p):
    if p.startswith("mes_"):
        ano, mes = p[4:].split("-")
        return f"{MESES[int(mes) - 1]} de {ano}"
    return {"ontem": "ontem", "3d": "3 dias", "7d": "7 dias", "14d": "14 dias", "30d": "30 dias",
            "90d": "90 dias"}.get(p, p)


def tabela(titulo, colunas, linhas, nota=""):
    return {"titulo": titulo, "colunas": colunas, "linhas": linhas, "nota": nota}


def hora(minutos):
    return f"{minutos // 60}h{minutos % 60:02d}"


def retorno(vendas, investido):
    """Retorno por real investido, como o portal: vendas / investimento - 1."""
    return reais(round(vendas / investido - 1, 2)) if vendas is not None and investido else "sem dado"


def media(total, quantos):
    return reais(round(total / quantos, 2)) if total is not None and quantos else "sem dado"


def datas(c, caminho):
    b = ind.pegar(c, caminho) or {}
    if not b.get("inicio"):
        return "sem data"
    return f"{data_br(b['inicio'])[:5]} a {data_br(b.get('fim'))[:5]}"


def anuncio(an):
    c = an.c
    per = ("30d", "7d")
    r = {p: ind.pegar(c, f"periodos.{p}.anuncios.resumo") or {} for p in per}
    linha = lambda rotulo, f: [rotulo] + [f(r[p]) for p in per]
    resultado = tabela("O resultado do anúncio",
                       ["Número"] + [f"Últimos {nome_periodo(p)} ({datas(c, f'periodos.{p}.anuncios')})" for p in per], [
                           linha("Investido", lambda x: reais(x.get("investido"))),
                           linha("Vendas pelo anúncio", lambda x: reais(x.get("vendas"))),
                           linha("Pedidos pelo anúncio", lambda x: n(x.get("pedidos"))),
                           linha("Clientes novos", lambda x: n(x.get("novos_clientes"))),
                           linha("Custo por pedido", lambda x: media(x.get("investido"), x.get("pedidos"))),
                           linha("Custo por cliente novo", lambda x: reais(x.get("custo_aquisicao"))),
                           linha("Retorno por real investido", lambda x: reais(x.get("retorno_por_real")))],
                       CONVENCAO + " O período do anúncio inclui o dia da coleta, que não tinha terminado.")
    corte = int(an.g("periodos.30d.vendas.melhor_horario_sex_a_dom.faixa")[:2])
    colunas = {}
    for p in per:
        dias = ind.fins_de_verba(c, p) or {}
        total = an._dias_janela(p)
        antes = sum(1 for m in dias.values() if m < corte * 60)
        valores = [f"{antes} de {total}" if dias and total else "sem dado",
                   f"{hora(min(dias.values()))} a {hora(max(dias.values()))}" if dias else "sem dado"]
        grupos = [an.g(f"periodos.{p}.vendas.{k}") for k in ("horarios_seg_a_qui", "horarios_sex_a_dom")]
        for alvo in ("18:00 - 20:00", "20:00 - 22:00", "22:00 - 00:00"):
            if not all(grupos):
                valores.append("sem dado")
                continue
            parte = sum(h["vendas"] for g in grupos for h in g if h["faixa"] == alvo)
            todas = sum(h["vendas"] for g in grupos for h in g)
            valores.append(f"{parte} de {todas}")
        colunas[p] = valores
    rotulos = [f"Dias em que a verba acabou antes das {corte}h", "Horário em que a verba acabou",
               "Vendas das 18h às 20h", "Vendas das 20h às 22h", "Vendas das 22h à meia-noite"]
    horario = tabela("Quando a verba acaba e o que a loja vende à noite",
                     ["Número"] + [f"Últimos {nome_periodo(p)}" for p in per],
                     [[x, colunas["30d"][i], colunas["7d"][i]] for i, x in enumerate(rotulos)],
                     "As vendas da noite são de todas as origens, não só do anúncio.")
    return [resultado, horario]


def funil(an):
    etapas = (("visitas", "Visitaram a loja"), ("visualizacoes", "Abriram um prato"),
              ("sacola", "Puseram na sacola"), ("revisao", "Chegaram à última tela"),
              ("concluidos", "Fizeram o pedido"))
    lados = [(p, q) for p in ("30d", "7d") for q in ("sua_loja", "concorrencia")]
    linhas = [[rotulo] + [n(an.g(f"periodos.{p}.cardapio.funil.{q}.{e}.qtd")) for p, q in lados]
              for e, rotulo in etapas]
    ultima = [ind.funil_razao(an.c, None, p, "revisao", "concluidos", q) for p, q in lados]
    linhas.append(["De cada 100 na última tela, fecharam"] + ["sem dado" if v is None else n(v, 1) for v in ultima])
    return tabela("Do primeiro olhar ao pedido: sua loja e lojas parecidas",
                  ["Etapa", "Sua loja, 30 dias", "Parecidas, 30 dias", "Sua loja, 7 dias", "Parecidas, 7 dias"],
                  linhas, "“Parecidas” é a concorrência que o painel do iFood mostra. A última linha é conta desta análise.")


def clientes(an):
    perfil = an.g("periodos.30d.clientes.perfil")
    if not perfil:
        return None
    a, b = perfil.get("comparando", [None, None])
    grupos = (("novos", "Novos"), ("frequentes", "Frequentes"), ("em_alerta", "30 dias ou mais sem pedir"),
              ("sumidos", "90 dias ou mais sem pedir"), ("recuperados", "Voltaram a pedir"))
    return tabela("Seus clientes: antes e agora", ["Clientes", f"Antes ({data_br(a)})", f"Agora ({data_br(b)})"],
                  [[r, n(perfil[k][0]), n(perfil[k][1])] for k, r in grupos if k in perfil],
                  "A tela compara com um mês antes.")


def clientes_novos(an):
    linhas = [[f"Últimos {nome_periodo(p)}", n(an.g(f"periodos.{p}.vendas.clientes_novos")),
               pct(an.g(f"periodos.{p}.vendas.clientes_novos_var_pct"))] for p in ("30d", "7d")]
    return tabela("Clientes novos", ["Período", "Clientes novos", "Contra o período anterior"], linhas,
                  "A aba de vendas e a de clientes contam de jeitos diferentes.")


def prato_hoje(an, nome):
    """O que o cardapio lido mostra hoje deste prato. A qualidade da foto nao e coletada."""
    cardapio = (an.loja_regiao() or {}).get("cardapio") or []
    meus = [i for i in cardapio if ind.norm(i["item"]) == ind.norm(nome)]
    titulo = f"“{nome}”: o que existe hoje"
    if not meus:
        return tabela(titulo, ["Parte", "Hoje"], [["Posição, foto e descrição", "não lidas: abrir o aplicativo como cliente"]])
    linhas = [["Onde aparece", "; ".join(
        f"linha {i['posicao']} de {len(cardapio)}, em “{i['categoria']}”, por {reais(i.get('preco'))}" for i in meus)]]
    fotos = {i.get("tem_foto") for i in meus}
    linhas.append(["Foto", "tem foto; a qualidade não foi avaliada" if fotos == {True} else
                   "sem foto" if fotos == {False} else "há anúncio deste prato sem foto ou foto não lida"])
    textos = list(dict.fromkeys(" ".join((i.get("descricao") or "").split()) or "sem descrição" for i in meus))
    linhas += [["Descrição" + (f" {k}" if len(textos) > 1 else ""), t] for k, t in enumerate(textos, 1)]
    selos = list(dict.fromkeys(i["selo"] for i in meus if i.get("selo")))
    if selos:
        linhas.append(["Selo no aplicativo", ", ".join(selos)])
    junto = ind.norm(" ".join([nome] + textos))
    linhas.append(["O texto diz o peso?", "sim" if re.search(r"\d\s*(g|gr|grs|kg|ml)\b", junto) else "não"])
    return tabela(titulo, ["Parte", "Hoje"], linhas,
                  f"Cardápio lido em {data_br(an.r['coletado_em'])}.")


CONFERIR = [
    ["Posição", "Levar o prato para o topo, os destaques ou logo abaixo do prato mais caro de referência",
     "pesquisa (fonte fraca)"],
    ["Foto", "Foto real, celular com a câmera de trás, luz natural de lado, fundo limpo; hambúrguer e prato alto a 45 graus",
     "o iFood diz"],
    ["Foto", "A foto mostra exatamente o que será entregue", "opinião de Felipe Russo"],
    ["Foto e descrição", "Revisar nome e descrição dos 5 pratos que mais vendem e fotografar os 3 mais pedidos",
     "o iFood diz"],
    ["Descrição", "Usar no nome e na descrição as palavras que o cliente buscaria", "o iFood diz"],
    ["Descrição", "Dizer o peso e quantas pessoas serve", "opinião de Raphael Silva"],
]


def conferir():
    return tabela("O que conferir em cada prato", ["Parte", "O que conferir", "Fonte"], [list(x) for x in CONFERIR],
                  "Guias “Cardápio Topo, Isca e Âncora” e “Diagnosticar o Funil”. O iFood diz que a imagem pesa no "
                  "clique e no pedido; nenhum número daqui promete ganho.")


def por_cem(c, periodo, nome):
    """Vendas por 100 visitas sem arredondar antes: a formatacao arredonda uma vez."""
    visitas, vendas = (ind.item(c, None, periodo, nome, m) for m in ("visitas", "vendas"))
    return 100 * vendas / visitas if visitas else None


def itens(an, nomes, titulo="Seus pratos: quem olha e quem pede"):
    linhas = []
    for nome in nomes:
        v = []
        for p in ("30d", "7d"):
            visitas, vendas = (ind.item(an.c, None, p, nome, m) for m in ("visitas", "vendas"))
            v += [visitas, por_cem(an.c, p, nome), vendas]
        linhas.append([nome] + ["sem dado" if x is None else n(x, 0) for x in v])
    return tabela(titulo,
                  ["Prato", "Visitas, 30 dias", "Vendas por 100 visitas, 30 dias", "Vendas, 30 dias",
                   "Visitas, 7 dias", "Vendas por 100 visitas, 7 dias", "Vendas, 7 dias"], linhas,
                  "“Vendas por 100 visitas” é conta nossa e pode passar de 100: há venda sem abrir o prato.")


def grupo_de(nome):
    """Grupo pelo nome da promocao, nesta ordem. Escolha desta analise: fragil."""
    t = ind.norm(nome)
    if "hits" in t or "entrega gratis" in t:
        return "Hits e entrega grátis"
    if "clube" in t:
        return "Clube"
    if "cupom" in t:
        return "Cupom"
    if "por r$" in t:
        return "Preço fixo (“tudo por”)"
    if "%" in t:
        return "Desconto em porcentagem"
    return "Outras"


def _linha_promo(rotulo, lista):
    pedidos = sum(x["pedidos"] for x in lista)
    vendas = sum(x.get("vendas") or 0 for x in lista)
    investido = sum(x.get("investimento") or 0 for x in lista)
    return [rotulo, n(pedidos), media(vendas, pedidos), retorno(vendas, investido)]


def promocoes_por_grupo(an):
    combos = ind.combinacoes(an.c, "30d")
    if not combos:
        return None
    grupos = {}
    for x in combos:
        grupos.setdefault(grupo_de(x["nome"]), []).append(x)
    linhas = [_linha_promo(g, l) for g, l in sorted(grupos.items(), key=lambda i: -sum(x["pedidos"] for x in i[1]))]
    nota = CONVENCAO + " Os grupos foram montados por nós, pelo nome de cada promoção: são frágeis."
    campanha = next((g for g in an.g("periodos.30d.marketing.por_promocao") or []
                     if ind.norm(g["nome"]).startswith("campanha inteligente")), None)
    if campanha:
        nomes = {x["nome"] for x in campanha.get("combinacoes", [])}
        dentro = [g for g, l in grupos.items() if all(x["nome"] in nomes for x in l)]
        if dentro:
            soma = sum(x["pedidos"] for g in dentro for x in grupos[g])
            nota += (f" Estes grupos estão dentro da Campanha Inteligente do portal: {', '.join(dentro)} "
                     f"({n(soma)} dos {n(campanha['pedidos'])} pedidos dela).")
    novos = [d for d in an.g("janela_fixa.promocoes.minhas_promocoes.destaques") or []
             if "novos clientes" in ind.norm(d[0])]
    if novos:
        nota += (f" O portal aponta “{novos[0][1]}” como a que mais trouxe clientes novos ({novos[0][2]}); "
                 "o período desse destaque não foi conferido contra esta tabela.")
    return tabela("Suas promoções nos últimos 30 dias, por grupo", ["Grupo"] + COLUNAS_PROMO, linhas, nota)


def menores_promocoes(an):
    combos = ind.combinacoes(an.c, "30d") or []
    return sorted((x for x in combos if x["pedidos"] >= 5), key=lambda x: x["retorno"])[:5]


def tabela_menores(an):
    base = menores_promocoes(an)
    if not base:
        return None
    return tabela("As que menos devolvem venda (5 pedidos ou mais, 30 dias)", ["Promoção"] + COLUNAS_PROMO,
                  [_linha_promo(nome_simples(x["nome"]), [x]) for x in base],
                  CONVENCAO + " Nomes iguais são promoções separadas no portal.")


def tabela_hits(an):
    combos = [x for x in ind.combinacoes(an.c, "30d") or [] if "hits" in ind.norm(x["nome"])]
    if not combos:
        return None
    cinco = [x for x in combos if ind.eh_faixa_hits_5(x["nome"])]
    outras = [x for x in combos if not ind.eh_faixa_hits_5(x["nome"])]
    return tabela("Hits nos últimos 30 dias", ["Faixa"] + COLUNAS_PROMO,
                  [_linha_promo("Só R$ 5 de desconto", cinco), _linha_promo("As outras com Hits", outras)],
                  CONVENCAO + " Faixa separada pelo nome da promoção.")


def saudavel(an):
    linhas, alertas = [], []
    nivel = an.g("janela_fixa.super.nivel_atual")
    if nivel and ind.norm(nivel) == "super":
        linhas.append(["Programa Super", "a loja está no nível Super", "dia da coleta"])
    nota = an.g("janela_fixa.avaliacoes.loja.nota")
    if nota is not None and nota >= 4.7:
        linhas.append(["Nota da loja (o iFood pede 4,7 ou mais)", n(nota, 1),
                       f"90 dias ({datas(an.c, 'janela_fixa.avaliacoes.loja')})"])
    for campo, var, rotulo, limite, plural in (
            ("cancelamentos_pct", "cancelamentos_var_pct", "Pedidos cancelados (limite de 1%)", 1, "cancelamentos"),
            ("chamados_pct", "chamados_var_pct", "Pedidos com reclamação (limite de 2,5%)", 2.5, "reclamações")):
        v = an.g(f"periodos.30d.operacao.{campo}")
        if v is not None and v <= limite:
            linhas.append([rotulo, pct(v), "30 dias"])
            muda = an.g(f"periodos.30d.operacao.{var}")
            if muda and muda > 0:
                alertas.append(f"{plural} subiram {pct(muda)}")
    aberta = an.g("periodos.30d.operacao.tempo_aberto_pct")
    nota_final = ("Atenção, contra os 30 dias anteriores: " + " e ".join(alertas) + ".") if alertas else ""
    if aberta is not None and aberta >= 95:
        linhas.append(["Tempo com a loja aberta, do previsto", pct(aberta), "30 dias"])
        nota_final += " O corte de 95% para loja aberta é escolha desta análise."
    return tabela("O que está saudável", ["Item", "Número", "Período"], linhas, nota_final.strip()) if linhas else None


def anexar(an):
    """Pendura em cada acao as tabelas que sustentam a conta."""
    por_chave = {a["chave"]: a for a in an.acoes}

    def por(chave, *tabelas):
        a = por_chave.get(chave)
        boas = [t for t in tabelas if t and t["linhas"]]
        if a and boas:
            a.setdefault("tabelas", []).extend(boas)
        return bool(a)

    if ANUNCIO in por_chave:
        por(ANUNCIO, *anuncio(an))
    subir = [a for a in an.acoes if a["chave"].startswith("subir-item:")]
    pratos = subir + [a for a in an.acoes if a["chave"].startswith("revisar-item:")]
    if pratos:
        por(pratos[0]["chave"], conferir())
    for a in pratos:
        por(a["chave"], prato_hoje(an, a["calculo"]["parametros"]["nome"]))
    if subir:
        topo = max((i for i in ind.linhas_itens(an.c, "30d") if not ind.eh_bebida(i)), key=lambda i: i["visitas"])
        nomes = [topo["nome"]] + [a["calculo"]["parametros"]["nome"] for a in subir]
        por(subir[0]["chave"], itens(an, list(dict.fromkeys(nomes))))
    combo = por_chave.get("combo-do-lanche-campeao")
    if combo and combo["calculo"]["parametros"].get("nome"):
        por(combo["chave"], itens(an, [combo["calculo"]["parametros"]["nome"]], "O combo que já existe"))
    if not por(VISITAS, funil(an)):
        por("revisao-para-pedido", funil(an))
    por("primeira-compra-cupom-novos", clientes_novos(an))
    por("recuperar-clientes-perdidos", clientes(an))
    por("hits-faixa-de-5", tabela_hits(an))
    if not por("conferir-margem-das-promocoes", promocoes_por_grupo(an), tabela_menores(an)):
        por("campanhas-ci-sem-participar", promocoes_por_grupo(an))


def faltas_da_coleta(coleta, anterior=None):
    """Frases, para o dono, do que a coleta usada nao trouxe."""
    s = []
    if anterior:
        sumiram = [nome_periodo(p) for p in ("ontem", "3d", "7d", "14d", "30d", "90d")
                   if p in anterior.get("periodos", {}) and p not in coleta.get("periodos", {})]
        if sumiram:
            s.append(f"Não vieram estes períodos, que a coleta da análise anterior tinha: {', '.join(sumiram)}.")
    conf = coleta.get("conferencia") or {}
    blocos = list(conf.get("faltam") or []) + [a.get("bloco") for a in conf.get("alertas") or []]
    for b in dict.fromkeys(x for x in blocos if x):
        s.append("Faltou ou veio incompleto: "
                 + NOMES_DE_FALTA.get(b, "um quadro do portal marcado na conferência da coleta") + ".")
    return list(dict.fromkeys(s))


def curto(a):
    t = (a.get("texto_para_o_dono") or {}).get("fazer") or a.get("acao", "")
    return re.sub(r"^\d+º: ", "", t).replace(" Fazer só depois de medir o anterior.", "")


def o_que_mudou(an, acoes, antes, coleta_antes=None):
    """Compara com a ultima analise gravada: entrou, saiu e mudou de grupo, com o motivo em numero."""
    velhas = {a["chave"]: a for a in antes["acoes"]}
    novas = {a["chave"]: a for a in acoes}
    entrou = [{"numero": a["numero"], "acao": curto(a), "motivo": a["texto_para_o_dono"]["porque"]}
              for k, a in novas.items() if k not in velhas]
    saiu = []
    for k, a in velhas.items():
        if k in novas:
            continue
        motivo = an.motivos_de_saida.get(k) or next(
            (v for p, v in an.motivos_de_saida.items() if p.endswith("-") and k.startswith(p)), None)
        if not motivo:
            agora = ind.calcular(a["calculo"], an.c, an.r)
            motivo = (f"A condição não se cumpriu nesta coleta. O número que ela acompanha ({a['indicador']}) era "
                      f"{n(a['valor_de_partida'])} e agora é {n(agora)}.")
        saiu.append({"acao": curto(a), "motivo": motivo})
    mudou = [{"numero": a["numero"], "acao": curto(a),
              "motivo": ("Passou para as frutas fáceis. " if a["fruta_baixa"] else "Saiu das frutas fáceis. ")
              + a["texto_para_o_dono"]["porque"]}
             for k, a in novas.items() if k in velhas and velhas[k]["fruta_baixa"] != a["fruta_baixa"]]
    for x in mudou:
        if acoes[x["numero"] - 1]["chave"] != ANUNCIO or not acoes[x["numero"] - 1]["fruta_baixa"]:
            continue
        x["motivo"] = ("Mudamos o critério: anúncio com retorno, cuja verba acaba antes do fim do jantar, agora "
                       "conta como fruta fácil.")
        pedidos = [ind.pegar(c or {}, "periodos.30d.anuncios.resumo.pedidos") for c in (coleta_antes, an.c)]
        if None not in pedidos:
            verbo = "caíram" if pedidos[1] < pedidos[0] else "subiram" if pedidos[1] > pedidos[0] else "ficaram iguais"
            x["motivo"] += (f" Pelo anúncio, os pedidos em 30 dias {verbo}: eram {n(pedidos[0])} na análise "
                            f"anterior e agora são {n(pedidos[1])}.")
    return {"coleta_anterior": antes["coleta_id"], "coletado_em_anterior": antes["coletado_em"],
            "entrou": entrou, "saiu": saiu, "mudou_de_grupo": mudou}
