"""Catalogo de indicadores. A analise grava o valor de partida com estas funcoes
e o acompanhamento recalcula o mesmo indicador numa coleta nova.

calcular(spec, coleta, rodada) devolve numero ou None (None = dado ausente; nunca zero inventado).
spec = {"funcao": "<nome>", "parametros": {...}}
"""
import re
import unicodedata

DIAS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
ETAPAS = ["visitas", "visualizacoes", "sacola", "revisao", "concluidos"]


def norm(texto):
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", t).strip().lower()


def pegar(obj, caminho):
    """Le 'periodos.7d.vendas.vendas'. Devolve None se qualquer parte faltar."""
    for parte in caminho.split("."):
        if isinstance(obj, dict) and parte in obj:
            obj = obj[parte]
        else:
            return None
    return obj


def razao(a, b, casas=1):
    if a is None or not b:
        return None
    return round(100.0 * a / b, casas)


def linhas_itens(coleta, periodo):
    bloco = pegar(coleta, f"periodos.{periodo}.cardapio") or {}
    colunas = bloco.get("itens_colunas")
    if not colunas or "itens" not in bloco:
        return None
    return [dict(zip(colunas, l)) for l in bloco["itens"]]


def combinacoes(coleta, periodo):
    grupos = pegar(coleta, f"periodos.{periodo}.marketing.por_promocao")
    if grupos is None:
        return None
    return [c for g in grupos for c in g.get("combinacoes", [])]


def loja_do_aluno(rodada):
    for loja in (rodada or {}).get("lojas", []):
        if loja.get("loja_do_aluno"):
            return loja
    return None


def eh_bebida(item):
    texto = norm(item.get("categoria")) + " " + norm(item.get("item") or item.get("nome"))
    return bool(re.search(r"bebida|refrigerante|coca|guarana|suco|agua |h2oh|kuat", texto))


def fins_de_verba(coleta, periodo):
    """Horario (minutos) em que o portal registrou fim do orcamento, um por dia da janela do anuncio."""
    ini = pegar(coleta, f"periodos.{periodo}.anuncios.inicio")
    fim = pegar(coleta, f"periodos.{periodo}.anuncios.fim")
    linhas = pegar(coleta, "janela_fixa.anuncios.atividades.linhas")
    if not (ini and fim and linhas):
        return None
    dias = {}
    for quando, texto in (l[:2] for l in linhas):
        m = re.match(r"(\d\d)/(\d\d)/(\d{4}) .{1,3}s (\d\d):(\d\d)", quando)
        if not m or "fim do orcamento" not in norm(texto):
            continue
        d, mes, ano, h, mi = m.groups()
        dia = f"{ano}-{mes}-{d}"
        if ini <= dia <= fim:
            minutos = int(h) * 60 + int(mi)
            dias[dia] = min(minutos, dias.get(dia, 24 * 60))
    return dias


# --- indicadores -----------------------------------------------------------

def campo(coleta, rodada, caminho):
    v = pegar(coleta, caminho)
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def funil_razao(coleta, rodada, periodo, de, para, quem="sua_loja"):
    base = f"periodos.{periodo}.cardapio.funil.{quem}"
    return razao(pegar(coleta, f"{base}.{para}.qtd"), pegar(coleta, f"{base}.{de}.qtd"))


def item(coleta, rodada, periodo, nome, medida):
    itens = linhas_itens(coleta, periodo)
    if itens is None:
        return None
    achados = [i for i in itens if norm(i["nome"]) == norm(nome)]
    if not achados:
        return None  # item fora da lista do periodo: ausencia nao e zero
    visitas = sum(i["visitas"] for i in achados)
    vendas = sum(i["vendas"] for i in achados)
    return {"visitas": visitas, "vendas": vendas, "pct_pediram": razao(vendas, visitas)}[medida]


def pedidos_de_grupo(coleta, rodada, periodo, prefixo):
    grupos = pegar(coleta, f"periodos.{periodo}.marketing.por_promocao")
    if grupos is None:
        return None
    achados = [g["pedidos"] for g in grupos if norm(g["nome"]).startswith(norm(prefixo))]
    return sum(achados) if achados else None


def eh_faixa_hits_5(nome):
    n = norm(nome)
    return "hits" in n and bool(re.search(r"r\$ ?5\b", n)) and not re.search(r"r\$ ?(8|10)\b", n)


def pedidos_hits_faixa_5(coleta, rodada, periodo):
    combos = combinacoes(coleta, periodo)
    if combos is None:
        return None
    return sum(c["pedidos"] for c in combos if eh_faixa_hits_5(c["nome"]))


def inscricoes_ci_fora(coleta, rodada, so_novos=None, nomes=None):
    p = pegar(coleta, "janela_fixa.campanha_inteligente.promocoes")
    if not p or "linhas" not in p:
        return None
    total = 0
    for linha in p["linhas"]:
        x = dict(zip(p["colunas"], linha))
        novos = "novos" in norm(p["nomes"][x["i_nome"]])
        if nomes is not None and p["nomes"][x["i_nome"]] not in nomes:
            continue
        if so_novos is None or novos == so_novos:
            total += x["nao_participando"]
    return total


def _linhas_citadas(coleta, periodo, nomes):
    combos = combinacoes(coleta, periodo)
    if combos is None:
        return None
    alvo = {norm(x) for x in nomes}
    return [c for c in combos if norm(c["nome"]) in alvo]


def pedidos_das_promocoes(coleta, rodada, periodo, nomes):
    """Pedidos das combinacoes citadas. Zero quer dizer que nenhuma apareceu no resultado do periodo."""
    linhas = _linhas_citadas(coleta, periodo, nomes)
    return None if linhas is None else sum(c["pedidos"] for c in linhas)


def retorno_das_promocoes(coleta, rodada, periodo, nomes):
    """Retorno em venda por real da loja, como a tela calcula: vendas / investimento - 1."""
    linhas = _linhas_citadas(coleta, periodo, nomes)
    if not linhas:
        return None
    investido = sum(c.get("investimento") or 0 for c in linhas)
    return round(sum(c["vendas"] for c in linhas) / investido - 1, 2) if investido else None


def vendas_por_palavra(coleta, rodada, periodo, regex):
    """Vendas dos itens cujo nome ou categoria casa com o padrao. A lista traz todo item vendido."""
    itens = linhas_itens(coleta, periodo)
    if itens is None:
        return None
    return sum(i["vendas"] for i in itens
               if re.search(regex, norm(i.get("categoria")) + " " + norm(i.get("nome"))))


def vendas_no_dia_da_semana(coleta, rodada, periodo, dia):
    for d in pegar(coleta, f"periodos.{periodo}.vendas.dias") or []:
        if d["dia"] == dia:
            return d["vendas"]
    return None


def perfil_atual(coleta, rodada, periodo, grupo):
    par = pegar(coleta, f"periodos.{periodo}.clientes.perfil.{grupo}")
    return par[1] if par else None  # perfil vem [anterior, atual]


def dias_verba_acabou_antes(coleta, rodada, periodo, hora):
    dias = fins_de_verba(coleta, periodo)
    if dias is None:
        return None
    return sum(1 for m in dias.values() if m < hora * 60)


def itens_comida_sem_pessoas(coleta, rodada):
    loja = loja_do_aluno(rodada)
    if not loja or not loja.get("cardapio"):
        return None
    padrao = re.compile(r"pessoa|\bserve\b|individual|casal|familia")
    return sum(1 for i in loja["cardapio"] if not eh_bebida(i)
               and not padrao.search(norm(i.get("item")) + " " + norm(i.get("descricao"))
                                                      + " " + norm(i.get("selo"))))


def itens_com_palavra(coleta, rodada, regex):
    loja = loja_do_aluno(rodada)
    if not loja or not loja.get("cardapio"):
        return None
    return sum(1 for i in loja["cardapio"]
               if re.search(regex, norm(i.get("categoria")) + " " + norm(i.get("item"))))


FUNCOES = {f.__name__: f for f in (
    campo, funil_razao, item, pedidos_de_grupo, pedidos_hits_faixa_5, inscricoes_ci_fora,
    vendas_no_dia_da_semana, perfil_atual, dias_verba_acabou_antes, itens_comida_sem_pessoas,
    itens_com_palavra, pedidos_das_promocoes, retorno_das_promocoes, vendas_por_palavra)}

# indicadores que saem do estudo da regiao (cardapio do app), nao da coleta do portal
DA_REGIAO = {"itens_comida_sem_pessoas", "itens_com_palavra"}


def calcular(spec, coleta, rodada=None):
    return FUNCOES[spec["funcao"]](coleta, rodada, **spec.get("parametros", {}))
