"""Leitura dos arquivos da pasta da loja e formatacao."""
import json
import os
import re
import tempfile
from datetime import date, timedelta
from pathlib import Path

DECISOES = ("fiz", "nao fiz", "vou fazer")


class Parar(Exception):
    pass


def ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Parar(f"arquivo nao encontrado: {caminho}")
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise Parar(f"arquivo ilegivel: {caminho} ({e})")


def gravar(caminho, texto):
    """Grava por troca de arquivo, para nunca deixar arquivo pela metade."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=caminho.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(texto)
    os.chmod(tmp, 0o664)
    os.replace(tmp, caminho)


# o que a analise le; o nome em portugues e o que o dono ve quando falta
BLOCOS = {"vendas": "vendas", "cardapio": "cardápio e caminho até o pedido", "operacao": "operação",
          "marketing": "resultado das promoções", "clientes": "clientes", "anuncios": "anúncio",
          "super": "selo Super", "avaliacoes": "avaliações", "base_de_clientes": "base de clientes",
          "promocoes": "promoções", "campanha_inteligente": "Campanha Inteligente",
          "acoes_preventivas": "alertas do iFood"}
DE_PERIODO = ("vendas", "cardapio", "operacao", "marketing", "clientes", "anuncios")
FIXOS = ("super", "avaliacoes", "base_de_clientes", "promocoes", "campanha_inteligente", "anuncios",
         "acoes_preventivas")


def blocos_que_faltam(c):
    """Nomes, para o dono, do que a analise le e a coleta nao trouxe."""
    p, j = c.get("periodos", {}), c.get("janela_fixa", {})
    faltam = [BLOCOS[k] for k in DE_PERIODO if any(k not in p.get(per, {}) for per in ("7d", "30d"))]
    faltam += [BLOCOS[k] for k in FIXOS if k not in j]
    return list(dict.fromkeys(faltam))


def coleta_fechada(c):
    """Coleta com plano so conta depois da conferencia final. As antigas, sem plano, nao tem esse registro."""
    if "plano" not in c:
        return True
    resultado = (c.get("conferencia") or {}).get("resultado")
    return bool(resultado) and resultado != "REFAZER"


def coleta_completa(c):
    return coleta_fechada(c) and not blocos_que_faltam(c)


def escolher_coleta(historico, pedido=None):
    coletas = historico.get("coletas") or []
    if pedido:
        for c in coletas:
            if c.get("coleta_id") == pedido:
                return c
        raise Parar("coleta nao encontrada: " + pedido + ". Existem: " +
                    ", ".join(str(c.get("coleta_id")) for c in coletas))
    completas = [c for c in coletas if coleta_completa(c)]
    if not completas:
        raise Parar("nenhuma coleta completa e fechada no historico; terminar a coleta antes, ou escolher uma "
                    "com --coleta e ler o aviso do que falta")
    return max(completas, key=lambda c: c["coletado_em"])


def dia_de(texto):
    return date.fromisoformat(texto[:10])


def coleta_anterior(historico, coleta, minimo_dias=6):
    antes = [c for c in historico.get("coletas", []) if coleta_completa(c)
             and (dia_de(coleta["coletado_em"]) - dia_de(c["coletado_em"])).days >= minimo_dias]
    return max(antes, key=lambda c: c["coletado_em"]) if antes else None


def escolher_rodada(pasta, pedido=None):
    """Estudo da regiao e opcional. So entra rodada 'completa' que tenha a loja do aluno."""
    arquivos = sorted(Path(pasta, "Regiao").glob("Historico da Regiao*.json"))
    if not arquivos:
        return None, None, "a pasta nao tem estudo da regiao"
    rodadas = ler_json(arquivos[-1]).get("rodadas", [])
    if pedido:
        rodadas = [r for r in rodadas if pedido in (r.get("rodada_id"), r.get("coletado_em"))]
    boas = [r for r in rodadas if r.get("situacao") == "completa"
            and any(l.get("loja_do_aluno") for l in r.get("lojas", []))]
    if not boas:
        return None, None, "o estudo da regiao nao tem rodada completa com a sua loja"
    boas.sort(key=lambda r: r["coletado_em"])
    anterior = boas[-2] if len(boas) > 1 else None
    return boas[-1], anterior, None


def n(valor, casas=None):
    """Numero no jeito brasileiro."""
    if valor is None:
        return "sem dado"
    if casas is None:
        casas = 0 if float(valor).is_integer() else 2
    s = f"{valor:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(valor):
    if valor is None:
        return "sem dado"
    casas = 0 if float(valor).is_integer() else (2 if abs(valor) < 10 else 1)
    return n(valor, casas) + "%"


def reais(valor):
    return "sem dado" if valor is None else "R$ " + n(valor, 2)


def nome_simples(nome, curto=False):
    """Nome de promocao do portal em portugues de dono: sem sigla nem codigo interno."""
    t = " " + str(nome) + " "
    partes = []
    base = t.lower()
    if "hits" in base:
        faixas = sorted(set(re.findall(r"r\$ ?(\d+)(?:,\d\d)?(?: \(\+r\$ ?\d+ ifood\))? off", base)), key=int)
        texto = "Hits" + (" com " + " e ".join("R$ " + f for f in faixas) + " de desconto" if faixas else "")
        if "jantar" in base:
            texto += " no jantar"
        if "entrega gr" in base:
            texto += " e entrega grátis"
        return texto
    # so traduz publico que o nome diz por extenso; sigla do portal sem significado confirmado sai
    publico = ("para clientes novos" if "novos" in base else
               "para clientes que voltaram a pedir" if "reativ" in base else
               "(sempre ativa)" if "sempre ativa" in base else "")
    preco = re.search(r"tudo por r\$ ?(\d+(?:,\d\d)?)", base)
    desconto = re.search(r"(\d+)% ?off", base)
    if base.strip().startswith("ci -") and (preco or desconto):
        partes = ["Campanha Inteligente:",
                  f"itens a R$ {preco.group(1)}" if preco else f"{desconto.group(1)}% de desconto", publico]
        return " ".join(p for p in partes if p)
    return re.sub(r"\s+", " ", re.sub(r"\((\d+%)\)|\bAOV\b|\bCPO ?\d*\b|M\+1", "", str(nome))).strip(" -")


def data_br(iso):
    return "/".join(reversed(iso[:10].split("-"))) if iso else "sem data"


def somar_dias(iso, dias):
    return (dia_de(iso) + timedelta(days=dias)).isoformat()
