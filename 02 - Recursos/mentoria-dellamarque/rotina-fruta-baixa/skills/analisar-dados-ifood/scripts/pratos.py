#!/usr/bin/env python3
"""Mapa de pratos: liga o nome do prato nos dados do dono ao nome do mesmo prato no iFood.

Quem compara os nomes e o agente (julgamento). Este programa lista o que falta e grava, com travas.

  pratos.py pendentes --pasta "<pasta da loja>"
  pratos.py gravar    --pasta "<pasta da loja>" ENTRADA.json [--dono]
  pratos.py listar    --pasta "<pasta da loja>"

ENTRADA.json: {"pratos": [{"nome_nos_dados": "...", "nome_no_ifood": "..." ou null,
               "situacao": "claro|confirmado|duvida|sem_par", "motivo": "..."}]}
--dono: o que esta na entrada foi dito pelo dono (confirmacao ou correcao). So assim vale "confirmado".
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import Parar, gravar, ler_json  # noqa: E402
from relatorio import VALEM, chave_prato as chave  # noqa: E402

SITUACOES = ("claro", "confirmado", "duvida", "sem_par")


def nomes_do_ifood(pasta):
    """Todo nome de prato visto nas coletas e no cardapio lido pelo estudo da regiao."""
    nomes = {}

    def por(nome, origem):
        if isinstance(nome, str) and nome.strip():
            nomes.setdefault(chave(nome), (" ".join(nome.split()), origem))

    historico = ler_json(Path(pasta, "Coleta", "historico-ifood.json"))
    for c in sorted(historico.get("coletas", []), key=lambda c: c.get("coletado_em", ""), reverse=True):
        for periodo in (c.get("periodos") or {}).values():
            bloco = periodo.get("cardapio") or {}
            colunas = bloco.get("itens_colunas") or []
            for linha in bloco.get("itens") or []:
                por(dict(zip(colunas, linha)).get("nome"), "coleta")
        ci = ((c.get("janela_fixa") or {}).get("campanha_inteligente") or {}).get("itens") or {}
        for linha in ci.get("linhas") or []:
            por(linha[0], "coleta")
    for arquivo in sorted(Path(pasta, "Regiao").glob("Historico da Regiao*.json")):
        for rodada in ler_json(arquivo).get("rodadas", []):
            for loja in rodada.get("lojas", []):
                if loja.get("loja_do_aluno"):
                    for i in loja.get("cardapio") or []:
                        por(i.get("item"), "cardapio do app")
    return nomes


def abrir(pasta):
    pasta = Path(pasta).resolve()
    casa = pasta.parent / "Meus Dados do Negocio"
    if not (casa / "dados-do-negocio.json").exists():
        raise Parar("o dono ainda nao guardou dados do negocio (skill ativar-rotina); nada a cruzar")
    dados = ler_json(casa / "dados-do-negocio.json")
    ficha = ler_json(pasta / "loja.json")
    lojas = [str(ficha[k]) for k in ("nome_no_portal", "nome_no_app", "nome_do_negocio") if ficha.get(k)]
    if not lojas:
        raise Parar("a ficha da loja esta sem nome")
    chaves_loja = {chave(x) for x in lojas}
    if dados.get("loja") and chave(dados["loja"]) not in chaves_loja:
        raise Parar(f"os dados guardados sao da loja '{dados['loja']}', nome diferente desta. Nada foi gravado; "
                    "confirmar com o dono")
    arquivo = casa / "mapa-de-pratos.json"
    mapa = ler_json(arquivo) if arquivo.exists() else {"pratos": []}
    if not isinstance(mapa, dict) or not isinstance(mapa.get("pratos"), list):
        raise Parar(f"arquivo fora do formato: {arquivo}")
    itens = {chave(i["nome"]): " ".join(i["nome"].split()) for i in dados.get("itens", [])
             if isinstance(i, dict) and isinstance(i.get("nome"), str)}
    desta = {chave(p["nome_nos_dados"]): p for p in mapa["pratos"] if chave(p.get("loja")) in chaves_loja}
    return arquivo, mapa, desta, itens, lojas[0], chaves_loja


def medidas(nome):
    """Peso e volume escritos no nome, em gramas e mililitros."""
    achados = set()
    for numero, unidade in re.findall(r"(\d+(?:[.,]\d+)?)\s*(kg|grs|gr|g|ml|litros|litro|lts|lt|l)\b", chave(nome)):
        v = float(numero.replace(",", "."))
        if unidade in ("kg", "litros", "litro", "lts", "lt", "l"):
            v *= 1000
        achados.add(("g" if unidade in ("kg", "g", "gr", "grs") else "ml", v))
    return achados


def tamanhos(nome):
    sem_medida = re.sub(r"\d+(?:[.,]\d+)?\s*(?:kg|grs|gr|g|ml|litros|litro|lts|lt|l)\b", " ", chave(nome))
    return set(re.findall(r"(?<![\w'])(pp|p|m|g|gg|pequen[oa]|medi[oa]|grande)(?![\w'])", sem_medida))


def diferenca_que_pede_pergunta(a, b):
    """Motivo pelo qual o par nao pode entrar como 'claro'. None se o programa nao ve nenhum."""
    if medidas(a) != medidas(b):
        return "o peso ou o volume escrito nos dois nomes nao bate"
    if bool(re.search(r"\bcombo\b", chave(a))) != bool(re.search(r"\bcombo\b", chave(b))):
        return "um nome e combo e o outro nao"
    if tamanhos(a) != tamanhos(b):
        return "o tamanho escrito nos dois nomes nao bate"
    return None


def palavras(nome):
    """Palavras do nome, sem peso, volume, tamanho, pontuacao e ligacao."""
    sem_medida = re.sub(r"\d+(?:[.,]\d+)?\s*(?:kg|grs|gr|g|ml|litros|litro|lts|lt|l)\b", " ", chave(nome))
    fora = {"de", "da", "do", "das", "dos", "com", "e", "em", "ao", "na", "no", "pp", "gg", "kg", "gr", "grs", "ml",
            "pequeno", "pequena", "medio", "media", "grande"}
    return {x for x in re.findall(r"[a-z]{2,}", sem_medida) if x not in fora}


def duvida_pelo_conjunto(dados, par, ifood):
    """Duas travas que olham alem do par: nenhuma palavra em comum, e dois candidatos no iFood."""
    if not palavras(dados) & palavras(par):
        return "os dois nomes nao tem nenhuma palavra em comum"
    for outro, _ in ifood.values():
        if (chave(outro) != chave(par) and medidas(outro) == medidas(par)
                and palavras(outro) in (palavras(par), palavras(dados)) and tamanhos(outro) != tamanhos(par)):
            return f"ha dois candidatos no iFood ('{par}' e '{outro}')"
    return None


def pendentes(pasta):
    _, _, desta, itens, _, _ = abrir(pasta)
    ifood = nomes_do_ifood(pasta)
    novos, duvidas, revisar = [], [], []
    for k, nome in itens.items():
        p = desta.get(k)
        if p is None:
            novos.append(nome)
        elif p["situacao"] == "duvida":
            duvidas.append(p)
        elif p["situacao"] == "sem_par":
            vistos = set(p.get("nomes_ifood_vistos") or [])
            chegaram = [v[0] for c, v in ifood.items() if c not in vistos]
            if chegaram and not p.get("por_dono"):
                revisar.append((nome, chegaram))
    return novos, duvidas, revisar, ifood


def gravar_mapa(pasta, entrada, dono=False):
    arquivo, mapa, desta, itens, loja, chaves_loja = abrir(pasta)
    ifood = nomes_do_ifood(pasta)
    novos = ler_json(entrada).get("pratos")
    if not isinstance(novos, list) or not novos:
        raise Parar("a entrada precisa de uma lista 'pratos'. Nada foi gravado.")
    prontos = {}
    for e in novos:
        if not isinstance(e, dict):
            raise Parar("cada prato precisa ser um objeto. Nada foi gravado.")
        k, situacao = chave(e.get("nome_nos_dados")), e.get("situacao")
        motivo = " ".join(str(e.get("motivo") or "").split())
        if k not in itens:
            raise Parar(f"'{e.get('nome_nos_dados')}' nao esta nos dados do dono. Nada foi gravado.")
        if k in prontos:
            raise Parar(f"'{itens[k]}' veio duas vezes. Nada foi gravado.")
        if situacao not in SITUACOES:
            raise Parar("situacao precisa ser: " + ", ".join(SITUACOES) + ". Nada foi gravado.")
        if not motivo:
            raise Parar(f"'{itens[k]}': falta o motivo. Nada foi gravado.")
        if situacao == "confirmado" and not dono:
            raise Parar(f"'{itens[k]}': 'confirmado' so com --dono, depois de o dono responder. Nada foi gravado.")
        par = e.get("nome_no_ifood")
        if par is not None:
            if chave(par) not in ifood:
                raise Parar(f"'{par}' nao aparece na coleta nem no cardapio lido. Nada foi gravado.")
            par = ifood[chave(par)][0]
        if situacao in VALEM and par is None:
            raise Parar(f"'{itens[k]}': {situacao} precisa de nome_no_ifood. Nada foi gravado.")
        if situacao == "sem_par" and par is not None:
            raise Parar(f"'{itens[k]}': sem_par vai com nome_no_ifood null. Nada foi gravado.")
        velho = desta.get(k)
        if velho and not dono and (velho.get("por_dono") or velho["situacao"] in VALEM):
            raise Parar(f"'{itens[k]}' ja esta gravado ({velho['situacao']}). So muda com o dono (--dono). "
                        "Nada foi gravado.")
        if situacao == "claro":
            porque = diferenca_que_pede_pergunta(itens[k], par) or duvida_pelo_conjunto(itens[k], par, ifood)
            if porque:
                raise Parar(f"'{itens[k]}' e '{par}': {porque}. Gravar como 'duvida' e perguntar ao dono. "
                            "Nada foi gravado.")
        prontos[k] = {"nome_nos_dados": itens[k], "nome_no_ifood": par, "loja": loja, "situacao": situacao,
                      "motivo": motivo, "data": date.today().isoformat()}
        if dono:
            prontos[k]["por_dono"] = True
        if situacao == "sem_par":
            prontos[k]["nomes_ifood_vistos"] = sorted(ifood)
    final = {**desta, **prontos}
    for k, p in prontos.items():
        if p["situacao"] != "claro":
            continue
        outros = [o["nome_nos_dados"] for c, o in final.items() if c != k and o["situacao"] in VALEM
                  and chave(o["nome_no_ifood"]) == chave(p["nome_no_ifood"])]
        if outros:
            raise Parar(f"dois candidatos para '{p['nome_no_ifood']}': '{p['nome_nos_dados']}' e '{outros[0]}'. "
                        "Gravar como 'duvida' e perguntar ao dono. Nada foi gravado.")
    resto = [p for p in mapa["pratos"]
             if not (chave(p.get("loja")) in chaves_loja and chave(p.get("nome_nos_dados")) in prontos)]
    gravar(arquivo, json.dumps({**mapa, "pratos": resto + list(prontos.values())},
                               ensure_ascii=False, indent=1) + "\n")
    return arquivo, list(prontos.values())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="acao", required=True)
    for nome in ("pendentes", "gravar", "listar"):
        s = sub.add_parser(nome)
        s.add_argument("--pasta", required=True)
        if nome == "gravar":
            s.add_argument("entrada")
            s.add_argument("--dono", action="store_true")
    a = p.parse_args()
    try:
        if a.acao == "pendentes":
            novos, duvidas, revisar, ifood = pendentes(a.pasta)
            print(f"PRATOS NOVOS SEM LEITURA: {len(novos)}")
            for x in novos:
                print("  dados:", x)
            print(f"EM DUVIDA (perguntar ao dono, um por vez): {len(duvidas)}")
            for x in duvidas:
                print(f"  dados: {x['nome_nos_dados']} | iFood: {x['nome_no_ifood'] or '?'} | {x['motivo']}")
            print(f"SEM PAR COM PRATO NOVO NO IFOOD: {len(revisar)}")
            for nome, chegaram in revisar:
                print(f"  dados: {nome} | novos no iFood: {'; '.join(chegaram)}")
            if novos or duvidas:
                print(f"NOMES NO IFOOD: {len(ifood)}")
                for nome, origem in sorted(ifood.values()):
                    print(f"  ifood: {nome} ({origem})")
        elif a.acao == "gravar":
            arquivo, gravados = gravar_mapa(a.pasta, a.entrada, a.dono)
            for x in gravados:
                print(f"GRAVADO {x['situacao']}: {x['nome_nos_dados']} -> {x['nome_no_ifood'] or 'sem par'}")
            print("ARQUIVO:", arquivo)
        else:
            desta = abrir(a.pasta)[2]
            titulos = (("claro", "Cruzados (corrija se algum estiver errado)"), ("confirmado", "Confirmados pelo dono"),
                       ("duvida", "Em duvida"), ("sem_par", "Sem prato igual no iFood"))
            for situacao, titulo in titulos:
                lista = [x for x in desta.values() if x["situacao"] == situacao]
                print(f"{titulo}: {len(lista)}")
                for x in lista:
                    print(f"  nos seus dados: {x['nome_nos_dados']} | no iFood: {x['nome_no_ifood'] or '-'} "
                          f"| motivo: {x['motivo']} | {x['data']}")
    except Parar as e:
        print("PARE:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
