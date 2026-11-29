#!/usr/bin/env python3
"""Guarda e documenta preco, custo, ficha tecnica e investimento do dono. Nao calcula nada.

  dados.py ver
  dados.py loja 'NOME' [--trocar]
  dados.py guardar --tipo precificacao|custo|ficha_tecnica|investimento
                   --como arrastado|planilha|aplicativo|digitado|nao-tem [--arquivo CAMINHO]
  dados.py ler ARQUIVO
  dados.py registrar ENTRADA.json
Rodar a partir da pasta de trabalho do dono (ou usar --pasta antes do comando).
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

PASTA = os.path.join("Recursos", "Rotinas", "Rotina de Fruta Baixa", "Meus Dados do Negocio")
TIPOS = {"precificacao": "precificação", "custo": "custo", "ficha_tecnica": "ficha técnica", "investimento": "investimento"}
COMO = {"arrastado": "arquivo arrastado", "planilha": "planilha", "aplicativo": "exportado de aplicativo",
        "digitado": "digitado", "nao-tem": "nao tem"}
LIMITE_LINHAS = 2000


def pare(texto):
    sys.exit("PARE: " + texto)


def chave(texto):
    t = "".join(c for c in unicodedata.normalize("NFD", str(texto)) if not unicodedata.combining(c))
    return " ".join(t.lower().split())


def vazio():
    return {"atualizado_em": "", "loja": "", "fontes": [], "itens": [], "investimentos": [], "faltando": []}


def carregar(pasta):
    caminho = os.path.join(pasta, "dados-do-negocio.json")
    if not os.path.exists(caminho):
        return vazio()
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            dados = json.load(f)
        base = vazio()
        base.update(dados)
        return base
    except (ValueError, TypeError):
        pare("o arquivo %s esta com defeito. Nada foi gravado. Veja a pasta Anteriores." % caminho)


def falta(dados):
    saida = []
    for tipo, nome in TIPOS.items():
        respostas = [f for f in dados["fontes"] if f.get("tipo") == tipo]
        if not respostas:
            saida.append(nome + ": sem resposta")
        elif all(f.get("como_chegou") == COMO["nao-tem"] for f in respostas):
            saida.append(nome + ": o dono não tem")
    if not dados["itens"]:
        saida.append("nenhum produto documentado")
    for campo, nome in (("preco_venda", "preço de venda"), ("custo", "custo"), ("ficha_tecnica", "ficha técnica")):
        for item in dados["itens"]:
            if item.get(campo) in (None, ""):
                saida.append("%s de: %s" % (nome, item["nome"]))
    if not dados["investimentos"]:
        saida.append("nenhum investimento documentado")
    return saida


def dinheiro(v):
    if v is None:
        return "falta"
    return "R$ " + format(v, ",.2f").replace(",", "_").replace(".", ",").replace("_", ".")


def celula(v):
    return " ".join(str(v if v not in (None, "") else "falta").split()).replace("|", "/")


def texto_md(d):
    s = ["# Meus Dados do Negocio", "", "Loja: %s" % (d["loja"] or "não informada"),
         "Atualizado em: %s" % d["atualizado_em"], "",
         "Os números foram copiados do material ou ditos pelo dono. A rotina não calcula lucro nem margem.", "",
         "## De onde vieram", ""]
    for f in d["fontes"]:
        s.append("- %s: %s%s, em %s" % (TIPOS.get(f["tipo"], f["tipo"]), f["como_chegou"],
                                        " (%s)" % f["arquivo"] if f.get("arquivo") else "", f["data"]))
    s += ["", "## Produtos (%d)" % len(d["itens"]), "",
          "| Produto | Preço de venda | Custo | Ficha técnica | Fonte |", "|---|---|---|---|---|"]
    for i in d["itens"]:
        s.append("| %s | %s | %s | %s | %s |" % (celula(i["nome"]), dinheiro(i.get("preco_venda")),
                 dinheiro(i.get("custo")), celula(i.get("ficha_tecnica")), celula(i.get("fonte"))))
    s += ["", "## Investimentos (%d)" % len(d["investimentos"]), ""]
    for i in d["investimentos"]:
        s.append("- %s: %s, %s. Fonte: %s" % (celula(i["descricao"]), dinheiro(i.get("valor")),
                 celula(i.get("periodo")), celula(i.get("fonte"))))
    s += ["", "## O que falta (%d)" % len(d["faltando"]), ""] + ["- " + celula(x) for x in d["faltando"]]
    return "\n".join(s) + "\n"


def trocar(caminho, texto):
    with open(caminho + ".novo", "w", encoding="utf-8") as f:
        f.write(texto)
    os.replace(caminho + ".novo", caminho)


def gravar(pasta, dados):
    os.makedirs(pasta, exist_ok=True)
    dados["atualizado_em"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    dados["faltando"] = falta(dados)
    caminho = os.path.join(pasta, "dados-do-negocio.json")
    if os.path.exists(caminho):
        antes = os.path.join(pasta, "Anteriores")
        os.makedirs(antes, exist_ok=True)
        marca = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        shutil.copy2(caminho, os.path.join(antes, "dados-do-negocio-%s.json" % marca))
    trocar(caminho, json.dumps(dados, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
    trocar(os.path.join(pasta, "Meus Dados do Negocio.md"), texto_md(dados))
    print("GRAVADO:", caminho)


def conteudo(caminho):
    with open(caminho, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def guardar(pasta, a):
    dados = carregar(pasta)
    nome = ""
    if a.arquivo:
        if a.como in ("nao-tem", "digitado"):
            pare("com --como %s nao vai --arquivo." % a.como)
        if not os.path.isfile(a.arquivo):
            pare("nao achei o arquivo: " + a.arquivo)
        destino = os.path.join(pasta, "Arquivos")
        os.makedirs(destino, exist_ok=True)
        base, ext = os.path.splitext(os.path.basename(a.arquivo))
        n, alvo = 1, os.path.join(destino, base + ext)
        while os.path.exists(alvo) and conteudo(alvo) != conteudo(a.arquivo):
            n += 1
            alvo = os.path.join(destino, "%s (%d)%s" % (base, n, ext))
        if not os.path.exists(alvo):
            shutil.copy2(a.arquivo, alvo)
        nome = "Arquivos/" + os.path.basename(alvo)
        print("COPIA:", alvo)
    elif a.como not in ("nao-tem", "digitado"):
        pare("com --como %s falta o --arquivo." % a.como)
    nova = {"tipo": a.tipo, "arquivo": nome, "como_chegou": COMO[a.como], "data": datetime.date.today().isoformat()}
    dados["fontes"] = [f for f in dados["fontes"]
                       if (f.get("tipo"), f.get("arquivo"), f.get("como_chegou")) != (a.tipo, nome, COMO[a.como])] + [nova]
    gravar(pasta, dados)


def ler_xlsx(caminho):
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(caminho) as z:
        if sum(i.file_size for i in z.infolist()) > 100_000_000:
            raise ValueError("planilha grande demais")
        textos = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
                textos.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
        abas = sorted((n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", n)),
                      key=lambda n: int(re.findall(r"\d+", n)[-1]))
        for aba in abas:
            yield ["== " + aba.rsplit("/", 1)[-1]]
            for linha in ET.fromstring(z.read(aba)).iter("{%s}row" % ns["m"]):
                saida = []
                for c in linha.findall("m:c", ns):
                    v = c.find("m:v", ns)
                    if c.get("t") == "s" and v is not None:
                        valor = textos[int(v.text)]
                    elif c.get("t") == "inlineStr":
                        valor = "".join(t.text or "" for t in c.iter("{%s}t" % ns["m"]))
                    else:
                        valor = (v.text or "") if v is not None else ""
                    if valor != "":
                        saida.append("%s=%s" % (c.get("r", "?"), valor))
                if saida:
                    yield saida


def linhas_do_arquivo(caminho):
    ext = os.path.splitext(caminho)[1].lower()
    if ext == ".xlsx":
        return list(ler_xlsx(caminho))
    if ext not in (".csv", ".tsv", ".txt"):
        raise ValueError("tipo nao lido por este programa")
    with open(caminho, "rb") as f:
        cru = f.read()
    try:
        texto = cru.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = cru.decode("cp1252", errors="replace")
    if ext == ".txt":
        return [[x] for x in texto.splitlines()]
    primeira = texto.split("\n", 1)[0]
    sep = "\t" if ext == ".tsv" else max(";,\t", key=primeira.count)
    return list(csv.reader(texto.splitlines(), delimiter=sep))


def numeros_do_arquivo(caminho):
    achados = []
    for linha in linhas_do_arquivo(caminho):
        for c in linha:
            c = re.sub(r"^[A-Z]+\d+=", "", c)
            for t in re.findall(r"\d[\d.,]*", c):
                t = t.rstrip(".,")
                for opcao in (t.replace(".", "").replace(",", "."), t.replace(",", "")):
                    try:
                        achados.append(float(opcao))
                    except ValueError:
                        pass
    return achados


def numero(v, onde):
    if v is None or v == "":
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
        pare("%s precisa ser numero com ponto ou null; veio %r. Nada foi gravado." % (onde, v))
    return v


def registrar(pasta, caminho):
    dados = carregar(pasta)
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            entrada = json.load(f)
        itens, invest = entrada.get("itens") or [], entrada.get("investimentos") or []
        if not all(isinstance(x, dict) for x in itens + invest):
            raise ValueError
    except (OSError, ValueError, AttributeError, TypeError):
        pare("o arquivo de entrada nao esta no formato pedido. Nada foi gravado.")
    conferir, mudou = [], []
    vistos = {}
    for f in dados["fontes"]:
        if f.get("arquivo"):
            try:
                vistos[os.path.basename(f["arquivo"])] = numeros_do_arquivo(os.path.join(pasta, f["arquivo"]))
            except Exception:
                vistos[os.path.basename(f["arquivo"])] = None

    def olhar(valor, fonte, onde):
        if valor is None or fonte == "digitado":
            return
        lista = vistos.get(os.path.basename(fonte))
        if lista is None:
            conferir.append("%s = %s: o programa nao consegue conferir na fonte %r" % (onde, valor, fonte))
        elif not any(abs(valor - x) < 0.005 for x in lista):
            conferir.append("%s = %s: numero nao aparece em %s" % (onde, valor, fonte))

    atuais = {chave(i["nome"]): i for i in dados["itens"]}
    for item in itens:
        nome = str(item.get("nome") or "").strip()
        fonte = str(item.get("fonte") or "").strip()
        if not nome or not fonte:
            pare("todo item precisa de nome e fonte. Nada foi gravado.")
        novo = atuais.get(chave(nome))
        if novo is None:
            novo = {"nome": nome, "preco_venda": None, "custo": None, "ficha_tecnica": None, "fonte": ""}
            dados["itens"].append(novo)
            atuais[chave(nome)] = novo
        trouxe = False
        for campo in ("preco_venda", "custo", "ficha_tecnica"):
            valor = item.get(campo)
            if campo != "ficha_tecnica":
                valor = numero(valor, "%s de %s" % (campo, nome))
                olhar(valor, fonte, "%s de %s" % (campo, nome))
            if valor in (None, ""):
                continue
            if novo[campo] not in (None, "", valor):
                mudou.append("%s de %s: %s -> %s" % (campo, nome, novo[campo], valor))
            novo[campo] = valor
            trouxe = True
        partes = [p for p in novo["fonte"].split("; ") if p]
        if (trouxe or not partes) and fonte not in partes:
            novo["fonte"] = "; ".join(partes + [fonte])
    atuais = {(chave(i["descricao"]), chave(i.get("periodo") or "")): i for i in dados["investimentos"]}
    for inv in invest:
        desc = str(inv.get("descricao") or "").strip()
        fonte = str(inv.get("fonte") or "").strip()
        if not desc or not fonte:
            pare("todo investimento precisa de descricao e fonte. Nada foi gravado.")
        valor = numero(inv.get("valor"), "valor de " + desc)
        olhar(valor, fonte, "valor de " + desc)
        periodo = str(inv.get("periodo") or "").strip()
        k = (chave(desc), chave(periodo))
        if k in atuais:
            if valor is not None:
                if atuais[k].get("valor") not in (None, valor):
                    mudou.append("investimento %s: %s -> %s" % (desc, atuais[k]["valor"], valor))
                atuais[k].update(valor=valor, fonte=fonte)
        else:
            atuais[k] = {"descricao": desc, "valor": valor, "periodo": periodo, "fonte": fonte}
            dados["investimentos"].append(atuais[k])
    gravar(pasta, dados)
    print("ITENS:", len(dados["itens"]), "| INVESTIMENTOS:", len(dados["investimentos"]))
    for x in mudou:
        print("MUDOU:", x)
    for x in conferir:
        print("CONFERIR:", x)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pasta", default=PASTA)
    sub = p.add_subparsers(dest="acao", required=True)
    sub.add_parser("ver")
    nl = sub.add_parser("loja")
    nl.add_argument("nome")
    nl.add_argument("--trocar", action="store_true", help="so com o sim do dono: mesma loja, nome corrigido")
    g = sub.add_parser("guardar")
    g.add_argument("--tipo", choices=list(TIPOS), required=True)
    g.add_argument("--como", choices=list(COMO), required=True)
    g.add_argument("--arquivo")
    sub.add_parser("ler").add_argument("arquivo")
    sub.add_parser("registrar").add_argument("entrada")
    a = p.parse_args()
    if a.acao == "ver":
        d = carregar(a.pasta)
        if not d["atualizado_em"]:
            print("AINDA SEM DADOS em", a.pasta)
        else:
            print(texto_md(d))
    elif a.acao == "loja":
        d = carregar(a.pasta)
        if d["loja"] and chave(d["loja"]) != chave(a.nome) and not a.trocar:
            pare("esta pasta ja e da loja %r. Esta versao guarda uma loja so; se for a mesma loja e o dono disser sim, repetir com --trocar." % d["loja"])
        d["loja"] = a.nome.strip()
        gravar(a.pasta, d)
    elif a.acao == "guardar":
        guardar(a.pasta, a)
    elif a.acao == "ler":
        caminho = a.arquivo
        if not os.path.isfile(caminho):
            caminho = os.path.join(a.pasta, caminho)
        try:
            linhas = linhas_do_arquivo(caminho)
        except Exception as e:
            print("NAO LIDO:", e)
            return
        for linha in linhas[:LIMITE_LINHAS]:
            print(" | ".join(linha))
        if len(linhas) > LIMITE_LINHAS:
            print("AVISO: mostrei %d de %d linhas" % (LIMITE_LINHAS, len(linhas)))
    else:
        registrar(a.pasta, a.entrada)


if __name__ == "__main__":
    main()
