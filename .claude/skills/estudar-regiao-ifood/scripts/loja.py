#!/usr/bin/env python3
"""Ficha da loja (loja.json) para o estudo da regiao: loja cadastrada nao responde duas vezes.

Uso (MODELO = caminho com o trecho <Nome da loja> - <Cidade>):
  loja.py listar --caminho MODELO
  loja.py ficha --caminho MODELO --pasta "NOME DA PASTA" [campos]     loja ja cadastrada
  loja.py ficha --caminho MODELO --loja "NOME NO APP" [campos]        procura pelo nome; so cria com --cidade
  loja.py termos --caminho MODELO --pasta "PASTA" --buscas "a, b" --palavras "c, d"   segmento fora da lista
  loja.py ficha --caminho MODELO --sem-loja --negocio "NOME DO ESTUDO" --cidade C [campos]
         estudo sem loja propria (um produto num bairro, ou so olhar uma regiao); --cep opcional
  campos: --cidade --segmento --cep --numero --negocio. Campo preenchido so muda com --trocar
  (com --pasta, --loja --trocar muda o nome no app). Depois de perguntar ao dono: --outra-loja, --mesma-loja "PASTA".

As funcoes de busca e gravacao da ficha sao iguais as do juntar.py da skill de coleta.
Mudou uma, mudar a outra.
"""
import argparse, glob, json, os, re, shlex, sys, unicodedata
from datetime import datetime, timedelta, timezone

# ---------------------------------------------------------------- igual ao juntar.py da coleta
BRT = timezone(timedelta(hours=-3))


def agora():
    return datetime.now(BRT)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).casefold().split())


def pegar(no, caminho):
    for k in caminho.split("."):
        if not isinstance(no, dict) or k not in no:
            return None
        no = no[k]
    return no


def salvar(caminho, dado):
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    novo = caminho + ".novo"
    with open(novo, "w", encoding="utf-8") as f:
        json.dump(dado, f, ensure_ascii=False, indent=1)
    with open(novo, encoding="utf-8") as f:
        json.load(f)
    os.replace(novo, caminho)


CAMPOS_FICHA = "pasta id_no_portal nome_no_portal nome_no_app nome_do_negocio cidade segmento cep numero criado_em atualizado_em".split()


UF = set("ac al ap am ba ce df es go ma mt ms mg pa pb pr pe pi rj rn rs ro rr sc sp se to".split())


ESTADOS = {norm(x) for x in ("Acre|Alagoas|Amapá|Amazonas|Bahia|Ceará|Distrito Federal|Espírito Santo|Goiás|Maranhão|Mato Grosso|"
           "Mato Grosso do Sul|Minas Gerais|Pará|Paraíba|Paraná|Pernambuco|Piauí|Rio de Janeiro|Rio Grande do Norte|Rio Grande do Sul|"
           "Rondônia|Roraima|Santa Catarina|São Paulo|Sergipe|Tocantins").split("|")}


def partes_da_cidade(texto):
    """(nomes que podem ser a cidade, sigla do estado) a partir de qualquer jeito de escrever: "Exemplo",
    "Exemplo - MG", "Centro, Exemplo", "Exemplo - Centro", "Exemplo | MG, Brasil"."""
    texto = re.sub(r"\s*-\s*([A-Za-z]{2})\s*$", r", \1", str(texto or ""))  # "Exemplo-MG"
    pedacos = [p for p in (norm(x) for x in re.split(r"\s+-\s+|[,/|•·()\u2013\u2014]", texto)) if p and p not in ("brasil", "br", "-")]
    uf, resto = "", []
    for p in pedacos:
        palavras = p.split()
        if p in UF:
            uf = p
            continue
        if len(palavras) > 1 and palavras[-1].strip("-") in UF:
            uf, p = palavras[-1], " ".join(palavras[:-1]).strip(" -")
        resto.append(p.strip(" -"))
    return set([p for p in resto if p not in ESTADOS] or resto), uf


def mesma_cidade(a, b):
    """Igual quando um dos textos so acrescenta bairro ao outro. Na duvida diz que difere, e o dono e perguntado."""
    (na, ua), (nb, ub) = partes_da_cidade(a), partes_da_cidade(b)
    if not na or not nb:
        return True  # sem cidade de um dos lados nao ha como discordar
    return (na <= nb or nb <= na) and (not ua or not ub or ua == ub)


def json_ou_nada(caminho):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def dados_da_pasta(pasta, sufixo):
    """O que os arquivos de dentro da pasta ja dizem sobre a loja."""
    d = {}
    h = json_ou_nada(os.path.join(pasta, sufixo)) or {}
    coletas = h.get("coletas") or []
    d["_nomes_portal"] = sorted({c.get("loja") for c in coletas if c.get("loja")})
    d["nome_no_portal"] = next((c["loja"] for c in reversed(coletas) if c.get("loja")), "")
    d["cidade"] = next((c["cidade"] for c in reversed(coletas) if c.get("cidade")), "")
    for caminho in sorted(glob.glob(os.path.join(glob.escape(pasta), "Regiao*", "*.json")), key=os.path.getmtime):
        r = json_ou_nada(caminho)
        if not isinstance(r, dict) or not r.get("rodadas"):
            continue
        d["cidade"] = d["cidade"] or pegar(r, "negocio.cidade") or ""
        d["segmento"] = pegar(r, "negocio.segmento") or d.get("segmento", "")
        d["nome_do_negocio"] = pegar(r, "negocio.nome") or d.get("nome_do_negocio", "")
        for rodada in r["rodadas"]:
            d["cep"] = pegar(rodada, "regiao.cep") or d.get("cep", "")
        for l in r["rodadas"][-1].get("lojas") or []:
            if l.get("loja_do_aluno"):
                d["nome_no_app"] = l.get("nome")
    return d


def ficha_da_pasta(pasta, sufixo):
    """A ficha loja.json, completada na leitura com o que a propria pasta ja diz. A ficha manda."""
    caminho = os.path.join(pasta, "loja.json")
    ficha = {}
    if os.path.exists(caminho):
        ficha = json_ou_nada(caminho)
        if not isinstance(ficha, dict):
            parar("a ficha %s nao abre. Corrigir antes de gravar." % caminho)
    f = dados_da_pasta(pasta, sufixo)
    nomes = [ficha["nome_no_portal"]] if ficha.get("nome_no_portal") else f.pop("_nomes_portal")
    f.update({k: v for k, v in ficha.items() if v})
    f.update(_pasta=pasta, _nomes_portal=nomes, _sem_ficha=not os.path.exists(caminho))
    return f


def parar(texto):
    print("PARE: " + texto)
    sys.exit(3)


def procurar_ficha(fichas, id_portal, nome, cidade, outra_loja=False):
    """Ordem do padrao: id_no_portal -> nome_no_portal -> nome_no_app. Nome comparado por igualdade.
    Devolve (ficha, campo), (None, None) quando nenhuma bate, ou (None, (duvida, fichas, campo)):
    "outra_cidade" = o nome bate e a cidade difere; "duas" = duas fichas batem. Quem chama pergunta ou para.
    outra_loja = o dono ja respondeu que a loja de outra cidade nao e esta."""
    def outro_codigo(f):
        return bool(id_portal and f.get("id_no_portal") and norm(f["id_no_portal"]) != norm(id_portal))

    etapas = [
        ("id_no_portal", lambda f: bool(id_portal) and norm(f.get("id_no_portal")) == norm(id_portal)),
        ("nome_no_portal", lambda f: not outro_codigo(f) and norm(nome) in [norm(n) for n in f.get("_nomes_portal") or [] if n]),
        ("nome_no_app", lambda f: not outro_codigo(f) and norm(f.get("nome_no_app")) == norm(nome)),
    ]
    for campo, bate in etapas:
        achadas = [f for f in fichas if bate(f)]
        if campo != "id_no_portal" and achadas:
            na_cidade = [f for f in achadas if mesma_cidade(f.get("cidade"), cidade)]
            if not na_cidade:
                if outra_loja:
                    continue
                return None, ("outra_cidade", achadas, campo)
            achadas = na_cidade
        if len(achadas) > 1:
            return None, ("duas", achadas, campo)
        if achadas:
            return achadas[0], campo
    return None, None


def duvida_da_loja(duvida, cidade, repetir):
    """Para sem gravar e diz a unica pergunta que resolve, com o comando de cada resposta. repetir(extras) monta o comando."""
    tipo, fichas, campo = duvida
    pastas = " | ".join(f["_pasta"] for f in fichas)
    if tipo == "outra_cidade":
        onde = " ou ".join(sorted({str(f.get("cidade")) for f in fichas}))
        print('PARE: a loja bate pelo %s com a pasta %s, mas a cidade da tela ("%s") difere da cidade da ficha ("%s"). Nada foi gravado.'
              % (campo, pastas, cidade, onde))
        print('PERGUNTAR AO DONO, uma vez: "A loja aberta agora, em %s, e outra loja, diferente da cadastrada em %s?"' % (cidade, onde))
        print("SE o dono disser que e outra loja: " + repetir(["--outra-loja"]))
        for f in fichas:
            print("SE o dono disser que e a mesma loja de %s: %s" % (f.get("cidade"), repetir(["--mesma-loja", os.path.basename(f["_pasta"])])))
    else:
        print("PARE: duas pastas batem com esta loja pelo campo %s: %s. Nada foi gravado." % (campo, pastas))
        if not cidade:
            print('PERGUNTAR AO DONO, uma vez: "Em qual cidade fica a loja aberta agora?"')
            print("COM A RESPOSTA, trocar CIDADE pelo nome da cidade: " + repetir(["--cidade", "CIDADE"]))
        else:
            print("Dizer ao dono quais sao as pastas e encerrar.")
    sys.exit(3)


def comando(*args):
    """Comando pronto para o terminal. Cada pedaco vai protegido: nome de loja com aspas ou $( ) nao executa nada."""
    return " ".join(shlex.quote(str(a)) for a in ("python3", os.path.abspath(__file__)) + args)


def completar_ficha(pasta, base, **novos):
    """Preenche so campo vazio. Nunca troca o que ja esta escrito. A ficha sempre sai com todos os campos."""
    caminho = os.path.join(pasta, "loja.json")
    antes = json_ou_nada(caminho) or {}
    ficha = dict(antes)
    for k in CAMPOS_FICHA:
        if not ficha.get(k):
            ficha[k] = novos.get(k) or base.get(k) or ""
    hoje = str(agora().date())
    ficha["pasta"] = os.path.basename(os.path.abspath(pasta))
    ficha["criado_em"] = ficha["criado_em"] or hoje
    if ficha != antes:
        ficha["atualizado_em"] = hoje
        salvar(caminho, ficha)
    return ficha

# ---------------------------------------------------------------- estudo da regiao
PRECISA = ("nome_no_app", "segmento", "cep", "numero")
PRECISA_SEM_LOJA = ("segmento", "numero", "cidade")  # estudo sem loja propria: "sem_loja" na ficha


def precisa(ficha):
    return PRECISA_SEM_LOJA if ficha.get("sem_loja") else PRECISA


def digitos(v):
    return re.sub(r"\D", "", str(v or ""))


def nome_de_pasta(texto):
    return " ".join(re.sub(r'[\\/:*?"<>|\x00-\x1f]+', " ", texto).split()).strip(". ") or "Loja"


def pasta_do_estudo(pasta, ficha):
    '''A pasta Regiao com historico do mesmo segmento e CEP, ainda aberta. Sem nenhuma: a primeira pasta livre.
    Endereco trocado encerra as pastas antigas (o numero nao fica no historico, entao a marca e que separa).'''
    achadas = []
    for d in glob.glob(os.path.join(glob.escape(pasta), "Regiao*")):
        for arq in glob.glob(os.path.join(glob.escape(d), "*.json")):
            h = json_ou_nada(arq)
            if not isinstance(h, dict) or "rodadas" not in h or pegar(h, "negocio.encerrado"):
                continue
            cep = next((pegar(r, "regiao.cep") for r in reversed(h["rodadas"]) if pegar(r, "regiao.cep")), "")
            if norm(pegar(h, "negocio.segmento")) == norm(ficha["segmento"]) and (not cep or digitos(cep) == digitos(ficha["cep"])):
                achadas.append((bool(h["rodadas"]), os.path.getmtime(arq), d, arq))
    if achadas:
        tem_rodada, _, d, arq = max(achadas)
        return d, arq, tem_rodada
    nome, n = "Regiao", 1
    while glob.glob(os.path.join(glob.escape(os.path.join(pasta, nome)), "*.json")):  # pasta ja usada por outro estudo
        base = nome_de_pasta("Regiao - %s - %s" % (ficha["segmento"], agora().date()))
        nome, n = base if n == 1 else "%s (%d)" % (base, n), n + 1
    d = os.path.join(pasta, nome)
    return d, os.path.join(d, "Historico da Regiao - %s.json" % nome_de_pasta(ficha["nome_do_negocio"])), False


def encerrar_estudos(pasta):
    for arq in glob.glob(os.path.join(glob.escape(pasta), "Regiao*", "*.json")):
        h = json_ou_nada(arq)
        if isinstance(h, dict) and "rodadas" in h and not pegar(h, "negocio.encerrado"):
            h.setdefault("negocio", {})["encerrado"] = str(agora().date())
            salvar(arq, h)


def mostrar(pasta, ficha):
    print("PASTA: " + os.path.abspath(pasta))
    for k in ("nome_no_app", "nome_do_negocio", "cidade", "segmento", "cep", "numero"):
        print("FICHA %s: %s" % (k, ficha.get(k) or "(vazio)"))
    if ficha.get("sem_loja"):
        print("MODO: sem loja propria (nao ha comparacao com loja do dono)")
    falta = [k for k in precisa(ficha) if not ficha.get(k)]
    print("FALTA: " + (", ".join(falta) or "nada"))
    return falta


def termos_de_antes(pasta, ficha):
    """Os termos ja aprovados em outro estudo desta loja no mesmo segmento (endereco trocado nao pergunta de novo)."""
    for arq in sorted(glob.glob(os.path.join(glob.escape(pasta), "Regiao*", "*.json")), key=os.path.getmtime, reverse=True):
        h = json_ou_nada(arq)
        if isinstance(h, dict) and norm(pegar(h, "negocio.segmento")) == norm(ficha["segmento"]) and pegar(h, "negocio.termos"):
            return pegar(h, "negocio.termos")
    return None


def mostrar_estudo(pasta, ficha):
    d, arq, existe = pasta_do_estudo(pasta, ficha)
    os.makedirs(d, exist_ok=True)
    print("PASTA_DO_ESTUDO: " + os.path.abspath(d))
    print("HISTORICO_DO_ESTUDO: %s (%s)" % (os.path.abspath(arq), "ja existe: comparar" if existe else "novo"))
    t = pegar(json_ou_nada(arq) or {}, "negocio.termos") or termos_de_antes(pasta, ficha)
    print("TERMOS GRAVADOS: " + ("buscas %s | palavras do nome %s" % (", ".join(t["buscas"]), ", ".join(t["palavras_do_nome"])) if t else "nenhum"))
    return arq


def main(argv):
    a = argparse.ArgumentParser(prog="loja.py")
    a.add_argument("acao", choices=["listar", "ficha", "termos"])
    a.add_argument("--caminho", required=True)
    a.add_argument("--pasta")
    a.add_argument("--loja")
    for c in ("cidade", "segmento", "cep", "numero", "negocio", "buscas", "palavras"):
        a.add_argument("--" + c, default="")
    a.add_argument("--trocar", action="store_true", help="so quando o dono disse que o dado mudou")
    a.add_argument("--outra-loja", action="store_true", help="o dono respondeu que e outra loja, diferente da de outra cidade")
    a.add_argument("--mesma-loja", metavar="PASTA", help="o dono respondeu que e a loja desta pasta")
    a.add_argument("--sem-loja", action="store_true", help="estudo de uma regiao sem loja propria")
    o = a.parse_args(argv)
    marca = "<Nome da loja> - <Cidade>"
    if marca not in o.caminho:
        sys.exit('O --caminho precisa ter o trecho "%s".' % marca)
    raiz = o.caminho.split(marca, 1)[0].rstrip("/\\") or "."
    coleta = os.path.join("Coleta", "historico-ifood.json")  # so para reconhecer pasta criada pela coleta
    pastas = sorted(p for p in glob.glob(os.path.join(glob.escape(raiz), "*")) if os.path.isdir(p))
    fichas = [ficha_da_pasta(p, coleta) for p in pastas]
    if o.acao == "listar":
        lojas = [f for f in fichas if not f["_sem_ficha"]]  # pasta sem loja.json nao e loja
        print("LOJAS CADASTRADAS: %d" % len(lojas))
        for f in lojas:
            falta = [k for k in precisa(f) if not f.get(k)]
            print('- pasta "%s" | cidade: %s | no app: %s | no portal: %s | falta: %s' % (os.path.basename(f["_pasta"]),
                  f.get("cidade") or "-", f.get("nome_no_app") or ("(sem loja propria)" if f.get("sem_loja") else "-"), f.get("nome_no_portal") or "-", ", ".join(falta) or "nada"))
        return
    novos = {"cidade": o.cidade, "segmento": o.segmento, "cep": o.cep, "numero": o.numero, "nome_do_negocio": o.negocio,
             "nome_no_app": o.loja or ""}
    if o.sem_loja:
        if o.acao != "ficha" or o.loja or o.mesma_loja:
            parar("--sem-loja vale so em ficha, sem --loja e sem --mesma-loja.")
        if not o.pasta:
            if not o.negocio or not o.cidade:
                parar("estudo sem loja propria pede --negocio (nome do estudo) e --cidade.")
            igual = [f for f in fichas if f.get("sem_loja") and norm(f.get("nome_do_negocio")) == norm(o.negocio)
                     and mesma_cidade(f.get("cidade"), o.cidade)]
            if igual:
                o.pasta = os.path.basename(igual[0]["_pasta"])
            else:
                base_nome = nome_de_pasta("%s - %s" % (o.negocio, o.cidade))
                nova, n = os.path.join(raiz, base_nome), 1
                while os.path.isdir(nova) and os.listdir(nova):
                    n += 1
                    nova = os.path.join(raiz, "%s (%d)" % (base_nome, n))
                salvar(os.path.join(nova, "loja.json"), {"sem_loja": "sim"})
                completar_ficha(nova, {}, **novos)
                o.pasta = os.path.basename(nova)
                fichas.append(ficha_da_pasta(nova, coleta))
        elif not any(f.get("sem_loja") and os.path.basename(f["_pasta"]) == o.pasta for f in fichas):
            parar('a pasta "%s" nao e de um estudo sem loja propria.' % o.pasta)
    escolhida = o.pasta or o.mesma_loja
    if escolhida:
        achadas = [f for f in fichas if os.path.basename(f["_pasta"]) == escolhida]
        if not achadas:
            parar('nao existe a pasta "%s". Rodar listar.' % escolhida)
        ficha = achadas[0]
        if ficha.get("sem_loja") and o.loja:
            parar("esta pasta e de um estudo sem loja propria. Para uma loja, criar a ficha dela sem --pasta.")
    elif o.loja:
        ficha, campo = procurar_ficha(fichas, "", o.loja, o.cidade, o.outra_loja)
        if ficha is None and campo:
            def repetir(extras):
                args = ["ficha", "--caminho", o.caminho, "--loja", o.loja]
                for c in ("cidade", "segmento", "cep", "numero", "negocio"):
                    if getattr(o, c) and not (c == "cidade" and "--cidade" in extras):
                        args += ["--" + c, getattr(o, c)]
                return comando(*(args + extras))
            duvida_da_loja(campo, o.cidade, repetir)
    else:
        sys.exit("Informar --pasta ou --loja.")
    if o.acao == "termos":
        if ficha is None or any(not ficha.get(k) for k in precisa(ficha)):
            parar("a ficha precisa estar completa antes de gravar os termos.")
        lista = lambda t: [x.strip() for x in t.split(",") if x.strip()]
        if not lista(o.buscas) or not lista(o.palavras):
            sys.exit("Informar --buscas e --palavras.")
        base = completar_ficha(ficha["_pasta"], ficha, nome_do_negocio=ficha.get("nome_do_negocio") or ficha["nome_no_app"])
        arq = mostrar_estudo(ficha["_pasta"], base)
        h = json_ou_nada(arq) or {"versao": 1, "negocio": {"nome": base["nome_do_negocio"], "cidade": base["cidade"], "segmento": base["segmento"]}, "rodadas": []}
        h["negocio"]["termos"] = {"buscas": lista(o.buscas), "palavras_do_nome": lista(o.palavras)}
        salvar(arq, h)
        print("TERMOS GRAVADOS AGORA em " + os.path.abspath(arq))
        return
    if ficha is None:
        if not o.cidade:
            print("LOJA NOVA: nenhuma ficha bate. Nada foi criado (a pasta nasce com --cidade, no Passo 2).")
            print("FALTA: " + (", ".join(k for k in PRECISA if not novos.get(k)) or "nada"))
            return
        base_nome = nome_de_pasta("%s - %s" % (o.loja, o.cidade))
        pasta, n = os.path.join(raiz, base_nome), 1
        while os.path.isdir(pasta) and os.listdir(pasta):
            n += 1
            pasta = os.path.join(raiz, "%s (%d)" % (base_nome, n))
        ficha, mudou_endereco = {}, False
    else:
        pasta = ficha["_pasta"]
        confirmada = bool(o.mesma_loja)  # o dono confirmou a loja: a cidade da tela passa a valer
        if o.cidade and ficha.get("cidade") and not confirmada and not mesma_cidade(ficha["cidade"], o.cidade):
            parar('a cidade da tela ("%s") difere da cidade da ficha ("%s"). Nada foi gravado. Dizer ao dono e encerrar.'
                  % (o.cidade, ficha["cidade"]))
        conferir = [("segmento", o.segmento), ("cep", o.cep), ("numero", o.numero)] + ([("nome_no_app", o.loja)] if o.pasta else [])
        diferentes = []
        for k, v in conferir:
            antes = ficha.get(k)
            if antes and v and (digitos(antes) != digitos(v) if k == "cep" else norm(antes) != norm(v)):
                diferentes.append(k)
                if not o.trocar:
                    parar('o %s informado ("%s") difere do da ficha ("%s"). Nada foi gravado. Dizer ao dono e encerrar.' % (k, v, antes))
        mudou_endereco = "cep" in diferentes or "numero" in diferentes
    os.makedirs(pasta, exist_ok=True)
    base = dict(ficha)
    gravada = completar_ficha(pasta, base, **{k: v for k, v in novos.items() if k != "cidade" or not base.get("cidade")})
    trocas = {}
    if o.trocar:
        trocas = {k: v for k, v in novos.items() if v and (k != "nome_no_app" or o.pasta)}
    if o.mesma_loja and o.cidade:
        trocas["cidade"] = o.cidade
    if trocas:
        gravada.update(trocas, atualizado_em=str(agora().date()))
        salvar(os.path.join(pasta, "loja.json"), gravada)
    if mudou_endereco:
        encerrar_estudos(pasta)
    if not gravada["nome_do_negocio"] and gravada["nome_no_app"]:
        gravada = completar_ficha(pasta, {}, nome_do_negocio=gravada["nome_no_app"])
    if not mostrar(pasta, gravada):
        mostrar_estudo(pasta, gravada)


if __name__ == "__main__":
    main(sys.argv[1:])
