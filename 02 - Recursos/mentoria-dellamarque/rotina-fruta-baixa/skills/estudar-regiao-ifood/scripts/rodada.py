#!/usr/bin/env python3
"""Grava a rodada do estudo da regiao no historico. O agente nao escreve o historico a mao.

  rodada.py leitor                      mostra como carregar o leitor-loja.js na pagina sem redigitar o arquivo
  rodada.py abrir --historico H --ficha PASTA_DA_LOJA/loja.json --buscas "a, b" [--bairro B]
  rodada.py busca --historico H --rodada ID [arquivos]
  rodada.py gravar --historico H --rodada ID --link L --nicho sim|nao|a-decidir --motivo "..." [--minha] [arquivos]
  rodada.py indisponivel --historico H --rodada ID --link L --motivo "..."
  rodada.py falha --historico H --rodada ID --texto "..."
  rodada.py fechar --historico H --rodada ID --busca-refeita sim|nao [--motivo "..."]

Os blocos RFB-INI que o leitor-loja.js escreve na pagina sao procurados nos registros de sessao do
Claude Code (~/.claude/projects, ultimas 6 horas). Com arquivos, so neles (texto salvo da pagina ou .jsonl):
e o caminho para agente que nao e o Claude Code.
busca e gravar conferem o endereco do topo contra a ficha (PASTA_DA_LOJA/loja.json) e contra a rodada anterior;
--endereco-confirmado so depois de o dono confirmar.
So acrescenta ou completa a rodada ID, enquanto aberta. As rodadas anteriores nao mudam.
"""
import argparse, glob, hashlib, json, os, re, sys, time, unicodedata, urllib.parse
from datetime import datetime, timedelta, timezone

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acompanhamento  # noqa: E402
import loja as ficha_da  # noqa: E402

BRT = timezone(timedelta(hours=-3))
ABERTA = "parcial: em andamento"
TOPO = 10    # o Destino: ate 10 lojas do nicho com mais avaliacoes; vale para todo segmento
LIMITE = 15  # lojas que uma rodada abre, fora a do dono: as que precisam voltar e candidatas novas (estimativa)
PESSOAL = [re.compile(x, re.I) for x in (
    r"[\w.+-]+@[\w-]+(?:\.\w+)+",
    r"(?<![\d.])\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)",
    r"(?<!\d)\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}(?!\d)",
    r"(?<![\d-])(?:\+?55[\s.-]?)?(?:\(\d{2}\)\s?|\d{2}[\s.-])9?\d{4}[\s.-]?\d{4}(?![\d-])",
    r"(?<![\d-])\d{2}9\d{8}(?![\d-])",
    r"(?<![\d-])9\d{4}-\d{4}(?![\d-])",
    r"\b(?:rua|avenida|av\.|travessa|alameda|rodovia|estrada|praça)\s+[^,;|]{2,60},\s*(?:n[º°o.]?\s*)?\d+")]
LINK = re.compile(r"^https://www\.ifood\.com\.br/delivery/[^/?#]+/[^/?#]+/"
                  r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")


def parar(texto):
    print("PARE: " + texto)
    sys.exit(3)


def limpar(s):
    s = " ".join(str(s or "").split())
    for r in PESSOAL:
        s = r.sub("[removido]", s)
    return s


def link_limpo(link):
    m = LINK.match(str(link or "").strip())
    if not m:
        parar("o link precisa ser o endereco da pagina da loja em https://www.ifood.com.br/delivery/...: %s" % link)
    return m.group(0)


def chave(link):
    return acompanhamento.id_loja({"link": link, "nome": link})


def agora():
    return datetime.now(BRT)


def salvar(caminho, doc):
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    novo = caminho + ".novo"
    with open(novo, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    with open(novo, encoding="utf-8") as f:
        json.load(f)
    os.replace(novo, caminho)


def abrir_json(caminho, nome):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        parar("%s nao abre (%s): %s" % (nome, caminho, e))


# ---------------------------------------------------------------- blocos lidos na pagina
def em_ordem(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from em_ordem(x)
    elif isinstance(v, list):
        for x in v:
            yield from em_ordem(x)


def textos(caminho):
    with open(caminho, encoding="utf-8", errors="replace") as f:
        bruto = f.read()
    if not caminho.endswith((".jsonl", ".json")):
        yield bruto
        return
    for linha in bruto.splitlines():  # na ordem do arquivo: a leitura mais nova vence
        try:
            yield from em_ordem(json.loads(linha))
        except ValueError:
            yield linha


def ler_blocos(rodada_id, arquivos):
    """Devolve (blocos inteiros por chave, problemas por chave)."""
    if not arquivos:
        base = os.path.expanduser("~/.claude/projects")
        todos = glob.glob(base + "/**/*.jsonl", recursive=True) + glob.glob(base + "/**/tool-results/*", recursive=True)
        arquivos = [p for p in todos if os.path.isfile(p) and time.time() - os.path.getmtime(p) < 6 * 3600]
    marca = re.compile(r"RFB-INI\|" + re.escape(rodada_id) + r"\|([\w.-]+)\|(\d+)/(\d+)\|(.*?)\|RFB-FIM", re.S)
    abertos, bons, erros = {}, {}, {}
    for caminho in sorted(arquivos, key=os.path.getmtime):
        for t in textos(caminho):
            if rodada_id not in t:
                continue
            for m in marca.finditer(t):
                k, i, n, corpo = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
                if i == 1 or k not in abertos:
                    abertos[k] = {"partes": {}, "n": n}
                b = abertos[k]
                b["partes"][i] = corpo
                if len(b["partes"]) != b["n"]:
                    continue
                try:
                    bons[k] = json.loads("".join(b["partes"][x] for x in range(1, b["n"] + 1)))
                    erros.pop(k, None)
                except (ValueError, KeyError) as e:
                    erros[k] = "bloco cortado ou alterado (%s)" % e
    for k, b in abertos.items():
        if len(b["partes"]) != b["n"] and k not in bons:
            erros[k] = "faltam partes (%d de %d)" % (len(b["partes"]), b["n"])
    return bons, erros


# ---------------------------------------------------------------- loja
def item(cru, categoria):
    """[nome, descricao, preco, riscado, a partir de, selo, tem foto] -> item do historico."""
    if not isinstance(cru, list) or len(cru) != 7:
        parar("item fora do formato do leitor: %r. Nada foi gravado." % (cru,))
    nome, desc, preco, antes, partir, selo, foto = cru
    for v in (preco, antes):
        if v is not None and (not isinstance(v, (int, float)) or v < 0):
            parar("preco fora do formato no item %r. Nada foi gravado." % nome)
    return {"categoria": categoria, "item": limpar(nome), "descricao": limpar(desc), "preco": preco,
            "preco_anterior": antes, "a_partir_de": bool(partir), "selo": limpar(selo), "tem_foto": bool(foto)}


def recorte(destaques, cardapio):
    """Os 8 itens da regra 2, iguais aos das rodadas antigas: ate 4 destaques e os primeiros do cardapio."""
    escolhidos = [("destaque", i) for i in destaques[:4]]
    escolhidos += [("cardapio", i) for i in cardapio][:8 - len(escolhidos)]
    return [{"posicao": n, "origem": o, "categoria": i["categoria"], "posicao_na_categoria": i["posicao_na_categoria"],
             "item": i["item"], "descricao": i["descricao"][:60], "preco": i["preco"],
             "preco_anterior": i["preco_anterior"], "a_partir_de": i["a_partir_de"], "selo": i["selo"]}
            for n, (o, i) in enumerate(escolhidos, 1)]


def montar_loja(dado, completo):
    destaques, cardapio, cats = [], [], []
    if completo:
        cats = [limpar(c) for c in dado["categorias"]]
        for n, cru in enumerate(dado["destaques"], 1):
            destaques.append(dict(item(cru, "Destaques"), posicao=n, posicao_na_categoria=n))
        vez = {}
        for n, cru in enumerate(dado["itens"], 1):
            c = cru[0]
            if not isinstance(c, int) or not 0 <= c < len(cats):
                parar("item com categoria desconhecida. Nada foi gravado.")
            vez[c] = vez.get(c, 0) + 1
            cardapio.append(dict(item(cru[1:], cats[c]), posicao=n, posicao_na_categoria=vez[c]))
    q, nota = dado.get("avaliacoes"), dado.get("nota")
    return {"nome": limpar(dado["loja"]), "quantidade_avaliacoes": q, "nota": nota, "fechada": bool(dado.get("fechada")),
            "pedido_minimo": dado.get("pedido_minimo"), "taxa_entrega": dado.get("taxa"),
            "tempo_entrega": dado.get("tempo"), "lida_em": agora().isoformat(timespec="minutes"),
            "categorias": cats, "destaques": destaques, "cardapio": cardapio,
            "itens": recorte(destaques, cardapio), "faltas": [limpar(x) for x in dado.get("faltas") or []]}


# ---------------------------------------------------------------- rodada
def achar(doc, rodada_id):
    r = next((x for x in doc.get("rodadas") or [] if x.get("rodada_id") == rodada_id), None)
    if r is None:
        parar("a rodada %s nao existe neste historico." % rodada_id)
    if r["situacao"] != ABERTA:
        parar('a rodada %s ja foi fechada ("%s"). Nada foi gravado.' % (rodada_id, r["situacao"]))
    return r


def conhecidas(doc, r):
    """Toda loja ja lida ou anotada como indisponivel em qualquer rodada anterior, com a classificacao mais nova.
    Rodada interrompida ou loja fora do ar uma vez nao tira ninguem da lista."""
    lojas, dono = {}, None
    for x in doc["rodadas"][:doc["rodadas"].index(r)]:
        for l in x.get("lojas") or []:
            if not l.get("link"):
                continue
            k = chave(l["link"])
            lojas[k] = (l["nome"], l["link"], l["nicho"], l.get("motivo_nicho", ""))
            if l.get("loja_do_aluno"):
                dono = k
        for link, _ in x.get("indisponiveis") or []:
            lojas.setdefault(chave(link), ("(nome nao lido)", link, "sem classificacao", "so anotada como indisponivel"))
    return sorted((v + (k == dono,) for k, v in lojas.items()), key=lambda v: not v[4])


def separar(anteriores):
    """(lojas ja estudadas que a rodada precisa reabrir, as que nao precisa), a partir das rodadas anteriores.
    Precisam voltar: a do dono, todo o topo anterior e, se ele tiver menos de 10, outras ate completar 10."""
    todas = conhecidas({"rodadas": anteriores + [None]}, None)
    avaliacoes = {}
    for x in anteriores:
        for l in x.get("lojas") or []:
            if l.get("link"):
                avaliacoes[chave(l["link"])] = l.get("quantidade_avaliacoes") or 0
    com_topo = [x for x in anteriores if any(l.get("no_topo") for l in x.get("lojas") or [])]
    ultima = next((x for x in reversed(com_topo) if str(x.get("situacao", "")).startswith("completa")), None) or (com_topo or [{}])[-1]
    topo = {chave(l["link"]) for l in ultima.get("lojas") or [] if l.get("no_topo") and l.get("link")}
    # ordem: todo o topo anterior, depois as outras "sim", por ultimo as ainda sem decisao; em cada grupo, por avaliacoes
    fila = sorted((v for v in todas if not v[4] and v[2] != "nao"),
                  key=lambda v: (chave(v[1]) not in topo, v[2] != "sim", -avaliacoes.get(chave(v[1]), 0)))
    exigidas = [v for v in todas if v[4]] + fila[:max(TOPO, sum(chave(v[1]) in topo for v in fila))]
    return exigidas, [v for v in todas if v not in exigidas]


def marca_de_texto(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t or "").strip().lower()) if not unicodedata.combining(c))


def a_abrir(doc, r):
    """(lojas ja estudadas, candidatas novas) que ainda nao foram abertas nesta rodada, e todas as novas."""
    feitas = {chave(l["link"]) for l in r["lojas"]} | {chave(x[0]) for x in r["indisponiveis"]}
    velhas, dispensadas = separar(doc["rodadas"][:doc["rodadas"].index(r)])
    ids = {chave(v[1]) for v in velhas + dispensadas}
    novas = [(n, l) for n, l in r["candidatas"] if chave(l) not in ids]
    return [v for v in velhas if chave(v[1]) not in feitas], [n for n in novas if chave(n[1]) not in feitas], novas


def vagas_para_novas(doc, r):
    """Quantas candidatas novas a rodada abre: o limite menos as ja estudadas que precisam voltar."""
    exigidas = separar(doc["rodadas"][:doc["rodadas"].index(r)])[0]
    return max(0, LIMITE - sum(1 for v in exigidas if not v[4]))


def novas_abertas(r, todas_novas, novas):
    """Candidatas novas ja abertas, sem contar a loja do dono."""
    dono = {chave(l["link"]) for l in r["lojas"] if l["loja_do_aluno"]}
    return sum(1 for n in todas_novas if n not in novas and chave(n[1]) not in dono)


def mostrar_falta(doc, r):
    velhas, novas, todas_novas = a_abrir(doc, r)
    vagas = max(0, vagas_para_novas(doc, r) - novas_abertas(r, todas_novas, novas))
    print("JA GRAVADAS NESTA RODADA: %d" % len(r["lojas"]))
    print("FALTA ABRIR DAS JA ESTUDADAS: %d" % len(velhas))
    for nome, link, nicho, motivo, minha in velhas:
        print("- %s | %s | nicho anterior: %s (%s)%s" % (nome, link, nicho, motivo, " | LOJA DO DONO" if minha else ""))
    print("FALTA ABRIR DAS NOVAS DA BUSCA: %d (abrir todas as listadas, mesmo ja havendo 10 do nicho)" % len(novas[:vagas]))
    if len(novas) > vagas:
        print("NAO ABRIR ALEM DAS LISTADAS (limite de %d lojas por rodada): %d ficam sem abrir" % (LIMITE, len(novas) - vagas))
    for nome, link in novas[:vagas]:
        print("- %s | %s" % (nome, link))


# ---------------------------------------------------------------- endereco
def cidade_confere(da_ficha, slug):
    """O link escreve "embu-guacu-sp"; a ficha, "Embu-Guacu - SP". Compara sem acento, hifen, apostrofo e espaco;
    o estado so reprova quando a ficha tambem o traz."""
    junto = lambda t: re.sub(r"[^a-z0-9]", "", ficha_da.norm(urllib.parse.unquote(str(t))))
    m = re.match(r"(.+)-([a-z]{2})$", str(slug))
    nomes, uf = ficha_da.partes_da_cidade(da_ficha)
    return bool(m) and junto(m.group(1)) in {junto(x) for x in nomes} and (not uf or uf == m.group(2))


def tem_a_cidade(da_ficha, cidades):
    """cidades = [[slug, quantas lojas], ...] lidas na busca."""
    return any(cidade_confere(da_ficha, c[0]) for c in cidades or [])


def marca(texto):
    """A mesma conta do leitor-loja.js: sem acento, minusculo, espacos juntos."""
    t = "".join(c for c in unicodedata.normalize("NFD", str(texto)) if not unicodedata.combining(c))
    return hashlib.sha256(" ".join(t.lower().split()).encode("utf-8")).hexdigest()[:16]


def chave_da_busca(termo, itens=False):
    t = "".join(c for c in unicodedata.normalize("NFD", termo.strip()) if not unicodedata.combining(c)).lower()
    return "busca." + re.sub(r"[^a-z0-9_]+", "-", t) + (".itens" if itens else "")


def estado_do_lote(pasta):
    try:
        with open(os.path.join(os.path.dirname(pasta), "lote-da-regiao.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def conferir_passagem(r, o):
    """Com fila aberta, cada pagina gravada precisa ter pedido passagem (lote.py pagina) antes de abrir."""
    pasta = os.path.dirname(os.path.dirname(os.path.abspath(o.historico)))
    e = estado_do_lote(pasta)
    if not any(x.get("pasta") == os.path.basename(pasta) and x.get("situacao") == "em andamento" for x in e.get("fila", [])):
        return
    try:
        with open(os.path.join(os.path.dirname(pasta), "paginas-do-ifood.json"), encoding="utf-8") as f:
            lista = json.load(f)["aberturas"]
    except (OSError, ValueError, KeyError):
        lista = []
    desde = datetime.fromisoformat(r["coletado_em"]).timestamp() - 900
    pedidas = sum(1 for t, p in lista if p == os.path.basename(pasta) and t >= desde)
    lidas = len(r.get("buscas_lidas", [])) + len(r.get("lojas", []))
    if lidas > pedidas:
        parar("ha %d paginas lidas e so %d passagens pedidas. Antes de abrir cada pagina: lote.py pagina --pasta. "
              "Nada foi gravado." % (lidas, pedidas))


def conferir_endereco(doc, r, bloco, o):
    """O endereco do topo precisa ter o numero da ficha e ser o mesmo ja confirmado neste estudo.
    O historico guarda so uma marca do texto, nunca o endereco."""
    pasta = os.path.dirname(os.path.dirname(os.path.abspath(o.historico)))
    ficha = abrir_json(os.path.join(pasta, "loja.json"), "a ficha da loja")
    e = bloco.get("endereco") or {}
    if not e.get("marca"):
        parar("o leitor nao achou o endereco no topo da pagina. Conferir a tela; nada foi gravado.")
    if e.get("numero") != marca(re.sub(r"\W", "", str(ficha.get("numero", "")))):
        parar("o numero do endereco no topo do iFood difere do da ficha. Nada foi gravado. Pedir ao dono que selecione "
              "o endereco da loja, abrir a pagina de novo e ler outra vez.")
    sem_loja = bool(ficha.get("sem_loja"))
    if sem_loja and o.acao == "gravar" and o.minha:
        parar("este estudo e sem loja propria: nao usar --minha. Nada foi gravado.")
    guardada = doc["negocio"].get("marca_do_endereco")
    if o.acao == "gravar" and o.minha:
        if marca_de_texto(" ".join(str(bloco.get("loja", "")).split())) != marca_de_texto(" ".join(str(ficha.get("nome_no_app", "")).split())):
            parar('a loja lida ("%s") nao tem o nome da loja do dono na ficha ("%s"). Nada foi gravado.'
                  % (bloco.get("loja"), ficha.get("nome_no_app")))
        dono = next((x.get("link_dono") for x in estado_do_lote(pasta).get("fila", []) if x.get("pasta") == os.path.basename(pasta)), None)
        if dono and chave(dono) != chave(o.link):
            parar("esta pagina nao e a da loja do dono achada na busca (LINK_DO_DONO). Nada foi gravado.")
    # o mesmo texto de rua e numero existe em outra cidade: a busca precisa mostrar loja da cidade da ficha
    if e.get("cidades") is not None and ficha.get("cidade") and not tem_a_cidade(ficha["cidade"], e["cidades"]):
        if not o.endereco_confirmado:
            print("PARE: a busca nao mostra nenhuma loja da cidade da ficha entre as cidades com mais lojas. Nada foi gravado.")
            print('PERGUNTAR AO DONO, uma vez: "O endereco que esta no topo do iFood agora fica em %s?"' % ficha["cidade"])
            print("SE o dono disser que sim: repetir o mesmo comando com --endereco-confirmado")
            print("SE disser que nao: pedir que selecione o endereco certo, abrir a pagina de novo e ler outra vez")
            sys.exit(3)
        nota = "a busca nao mostrou loja de %s e o dono confirmou o endereco" % ficha["cidade"]
        if nota not in r["falhas"]:
            r["falhas"].append(nota)
    if guardada == e["marca"]:
        return
    # o lote.py topo ja conferiu este endereco (numero e distancia da loja, ou o sim do dono)
    conferida = next((x.get("marca_conferida") for x in estado_do_lote(pasta).get("fila", [])
                      if x.get("pasta") == os.path.basename(pasta)), None)
    if conferida == e["marca"]:
        if guardada:
            r["falhas"].append("o texto do endereco do topo mudou e foi conferido nesta rodada")
        doc["negocio"]["marca_do_endereco"] = e["marca"]
        return
    if not o.endereco_confirmado:
        inicio = "O endereco no topo do iFood mudou desde a ultima leitura. O" if guardada else "O"
        print("PARE: o endereco do topo ainda nao foi confirmado neste estudo. Nada foi gravado.")
        cep = "CEP %s, " % ficha["cep"] if ficha.get("cep") else ""
        print('PERGUNTAR AO DONO, uma vez: "%s endereco que esta no topo do iFood agora e o da loja (%snumero %s)?"'
              % (inicio, cep, ficha.get("numero")))
        print("SE o dono disser que sim: repetir o mesmo comando com --endereco-confirmado")
        print("SE disser que nao: pedir que selecione o endereco da loja, abrir a pagina de novo e ler outra vez")
        sys.exit(3)
    if guardada:
        r["falhas"].append("o endereco do topo mudou e o dono confirmou que e o da loja")
    doc["negocio"]["marca_do_endereco"] = e["marca"]


def cmd_leitor(o):
    """O leitor entra na pagina como arquivo; a soma prova que chegou inteiro."""
    arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "leitor-loja.js")
    with open(arq, "rb") as f:
        soma = hashlib.sha256(f.read()).hexdigest()
    print("ARQUIVO: " + arq)
    print("A) executar no navegador:")
    print("(() => { const i = document.createElement('input'); i.type = 'file'; i.id = 'rfb-arquivo'; "
          "i.setAttribute('aria-label', 'rfb-arquivo'); document.body.prepend(i); return 'campo criado'; })()")
    print('B) achar o campo "rfb-arquivo" e enviar ARQUIVO para ele (Claude in Chrome: find e file_upload; nao clicar no campo)')
    print("C) executar no navegador, trocando CHAMADA pela chamada do passo (ex.: window.RFBR.loja('ID')):")
    print("await (async () => { const c = document.getElementById('rfb-arquivo'), t = await c.files[0].text(); "
          "const s = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))]"
          ".map(b => b.toString(16).padStart(2, '0')).join(''); c.remove(); "
          "if (s !== '%s') return 'LEITOR DIFERENTE: repetir a carga'; (0, eval)(t); return await CHAMADA; })()" % soma)


def cmd_abrir(o):
    ficha = abrir_json(o.ficha, "a ficha da loja")
    sem_loja = bool(ficha.get("sem_loja"))
    for k in ["cidade", "segmento"] + (["nome_do_negocio"] if sem_loja else ["cep", "nome_no_app"]):
        if not ficha.get(k):
            parar("a ficha esta sem %s. Completar pelo loja.py antes." % k)
    if os.path.dirname(os.path.dirname(os.path.abspath(o.historico))) != os.path.dirname(os.path.abspath(o.ficha)):
        parar("o historico e a ficha sao de pastas de loja diferentes. Nada foi gravado.")
    if os.path.exists(o.historico):
        doc = abrir_json(o.historico, "o historico")
    else:
        doc = {"versao": 1, "negocio": {"nome": ficha.get("nome_do_negocio") or ficha["nome_no_app"],
               "cidade": ficha["cidade"], "segmento": ficha["segmento"]}, "rodadas": []}
    if (doc.get("negocio") or {}).get("encerrado"):
        parar("este historico foi encerrado (o endereco mudou). Rodar o loja.py para achar a pasta do estudo.")
    hoje = agora()
    r = next((x for x in doc["rodadas"] if x.get("rodada_id") and x["situacao"] == ABERTA
              and x["coletado_em"][:10] == hoje.date().isoformat()), None)
    if r is None:
        for x in doc["rodadas"]:  # rodada de outro dia que ficou aberta: nao se retoma
            if x.get("rodada_id") and x["situacao"] == ABERTA:
                x["situacao"] = "parcial: interrompida"
        ultimo = next((x["regiao"] for x in reversed(doc["rodadas"]) if x.get("regiao")), {})
        base = rid = "REG-" + hoje.strftime("%Y%m%d-%H%M%S")
        n = 1
        while any(x.get("rodada_id") == rid for x in doc["rodadas"]):
            n += 1
            rid = "%s-%d" % (base, n)
        r = {"regra": 3, "rodada_id": rid, "coletado_em": hoje.isoformat(timespec="minutes"), "situacao": ABERTA,
             "regiao": {"cep": ficha.get("cep") or "", "bairro": limpar(o.bairro) or ultimo.get("bairro", ""), "cidade": ficha["cidade"]},
             "segmento": ficha["segmento"], "buscas": [x.strip() for x in o.buscas.split(",") if x.strip()],
             "valor_da_regiao": None, "falhas": [], "candidatas": [], "indisponiveis": [], "lojas": []}
        if sem_loja:
            r["sem_loja_propria"] = True
        doc["rodadas"].append(r)
        print("RODADA NOVA: " + rid)
    else:
        print("RODADA EM ANDAMENTO, continuar nela: " + r["rodada_id"])
    salvar(o.historico, doc)
    mostrar_falta(doc, r)


def cmd_busca(o):
    doc = abrir_json(o.historico, "o historico")
    r = achar(doc, o.rodada)
    bons, erros = ler_blocos(o.rodada, o.arquivos)
    blocos = {k: v for k, v in bons.items() if k.startswith("busca.")}
    if not blocos:
        parar("nao achei bloco de busca desta rodada (%s). Ler o texto da pagina da busca e repetir o comando."
              % ("; ".join(erros.values()) or "nenhum"))
    for k in sorted(blocos):
        conferir_endereco(doc, r, blocos[k], o)
    r["buscas_lidas"] = sorted(set(r.get("buscas_lidas", [])) | set(blocos))
    ids = {chave(x[1]) for x in r["candidatas"]}
    for k in sorted(blocos):
        for nome, link in blocos[k]["lojas"]:
            link = link_limpo(link)
            if chave(link) not in ids:
                ids.add(chave(link))
                r["candidatas"].append([limpar(nome), link])
    conferir_passagem(r, o)
    salvar(o.historico, doc)
    print("BUSCAS LIDAS: %s | candidatas na rodada: %d" % (", ".join(sorted(k[6:] for k in blocos)), len(r["candidatas"])))
    mostrar_falta(doc, r)


def cmd_gravar(o):
    doc = abrir_json(o.historico, "o historico")
    r = achar(doc, o.rodada)
    link = link_limpo(o.link)
    nicho = "a decidir" if o.nicho == "a-decidir" else o.nicho
    bons, erros = ler_blocos(o.rodada, o.arquivos)
    k = chave(link)
    pega = lambda p: next((v for c, v in bons.items() if c.lower() == p + "." + k), None)
    dado, resumo = pega("loja"), pega("resumo")
    precisa = nicho == "sim" or o.minha
    if precisa and dado is None:
        parar("falta o cardapio desta loja (%s). Com a pagina aberta: ler o texto da pagina (e as outras partes, com RFBR.parte) "
              "e repetir o comando." % (next((v for c, v in erros.items() if c.lower().endswith(k)), "bloco nao encontrado")))
    if dado is None and resumo is None:
        parar("nao achei a leitura desta loja na rodada %s. Rodar RFBR.loja('%s') na pagina dela." % (o.rodada, o.rodada))
    fonte = dado if precisa else (resumo or dado)
    if chave(link_limpo(fonte.get("link"))) != k:
        parar("o bloco lido e de outra loja. Nada foi gravado.")
    conferir_endereco(doc, r, fonte, o)
    loja = montar_loja(dado if precisa else dict(fonte, faltas=[]), precisa)
    loja = dict({"nome": loja.pop("nome"), "link": link, "loja_do_aluno": bool(o.minha), "nicho": nicho,
                 "motivo_nicho": limpar(o.motivo)}, **loja)
    if o.minha and any(x["loja_do_aluno"] and chave(x["link"]) != k for x in r["lojas"]):
        parar("outra loja ja foi marcada como a do dono nesta rodada.")
    r["lojas"] = [x for x in r["lojas"] if chave(x["link"]) != k] + [loja]
    r["indisponiveis"] = [x for x in r["indisponiveis"] if chave(x[0]) != k]
    conferir_passagem(r, o)
    salvar(o.historico, doc)
    print("GRAVADA: %s | nicho %s | avaliacoes %s | nota %s | %d itens, %d destaques, %d faltas"
          % (loja["nome"], nicho, loja["quantidade_avaliacoes"], loja["nota"], len(loja["cardapio"]), len(loja["destaques"]),
             len(loja["faltas"])))
    for x in loja["faltas"]:
        print("  falta: " + x)
    if acompanhamento.incompleta(loja):
        print("REPETIR, uma vez: cardapio incompleto. Abrir a pagina de novo, rodar o leitor e gravar outra vez. "
              "Se continuar assim, a rodada fecha como parcial.")
    mostrar_falta(doc, r)


def cmd_indisponivel(o):
    doc = abrir_json(o.historico, "o historico")
    r = achar(doc, o.rodada)
    link = link_limpo(o.link)
    if any(chave(x["link"]) == chave(link) for x in r["lojas"]):
        parar("esta loja ja foi gravada nesta rodada.")
    r["indisponiveis"] = [x for x in r["indisponiveis"] if chave(x[0]) != chave(link)] + [[link, limpar(o.motivo)]]
    salvar(o.historico, doc)
    print("ANOTADA COMO INDISPONIVEL: " + link)
    mostrar_falta(doc, r)


def cmd_falha(o):
    doc = abrir_json(o.historico, "o historico")
    r = achar(doc, o.rodada)
    r["falhas"].append(limpar(o.texto))
    salvar(o.historico, doc)
    print("FALHA ANOTADA.")


def cmd_fechar(o):
    doc = abrir_json(o.historico, "o historico")
    r = achar(doc, o.rodada)
    if not r["lojas"]:
        parar("nenhuma loja gravada. A rodada continua aberta.")
    velhas, novas, todas_novas = a_abrir(doc, r)
    motivos = [limpar(o.motivo)] if o.motivo else []
    if o.busca_refeita != "sim":
        motivos.append("busca nao refeita")
    else:
        sem = [t for t in r["buscas"] if chave_da_busca(t) not in r.get("buscas_lidas", [])]
        if sem or not r["buscas"]:
            motivos.append("busca sem leitura gravada: " + (", ".join(sem) or "nenhuma busca"))
    cortadas = [l["nome"] for l in r["lojas"] if acompanhamento.incompleta(l)]
    if cortadas:
        motivos.append("cardapio incompleto: " + ", ".join(cortadas))
    if not r.get("sem_loja_propria") and not any(l["loja_do_aluno"] for l in r["lojas"]):
        motivos.append("a loja do dono nao foi gravada")
    antes = next((x for x in reversed(doc["rodadas"][:doc["rodadas"].index(r)]) if str(x.get("situacao", "")).startswith("completa")
                  and x.get("buscas")), None)
    if antes:  # menos termos que na ultima rodada completa nao compara
        faltaram = [t for t in antes["buscas"] if chave_da_busca(t) not in {chave_da_busca(x) for x in r["buscas"]}]
        if faltaram:
            motivos.append("termo de busca usado antes ficou de fora: " + ", ".join(faltaram))
    if velhas:
        motivos.append("%d lojas ja estudadas sem abrir" % len(velhas))
    limite = ""
    if novas and novas_abertas(r, todas_novas, novas) >= vagas_para_novas(doc, r):
        limite = "limite de %d candidatas" % LIMITE
    if limite:
        r["falhas"].append("%d candidatas novas ficaram sem abrir (%s); o topo vale entre as lojas abertas" % (len(novas), limite))
        r["novas_sem_abrir"] = len(novas)
    elif novas:
        motivos.append("%d candidatas novas sem abrir" % len(novas))
    sem_itens = [t for t in r["buscas"] if chave_da_busca(t, True) not in r.get("buscas_lidas", [])]
    if o.busca_refeita == "sim" and sem_itens:
        motivos.append('aba "Itens" sem leitura gravada: ' + ", ".join(sem_itens))
    r["nao_reabertas"] = [v[1] for v in separar(doc["rodadas"][:doc["rodadas"].index(r)])[1]]
    r["falhas"] += ["%s: %s" % (l["nome"], x) for l in r["lojas"] for x in l["faltas"]]
    r["falhas"] += ["loja indisponivel (%s): %s" % tuple(x) for x in r["indisponiveis"]]
    if motivos:
        r["situacao"] = "parcial: " + "; ".join(motivos)
    else:
        r["situacao"] = "completa (%s)" % limite if limite else "completa"
    salvar(o.historico, doc)
    print("SITUACAO: " + r["situacao"])
    if r.get("sem_loja_propria"):
        print("SEM LOJA DO DONO: nao ha comparacao com loja do dono nesta rodada.")
    acompanhamento.main(o.historico)
    sim = sum(1 for l in r["lojas"] if l["nicho"] == "sim" and not l["loja_do_aluno"])
    duvida = [l["nome"] for l in r["lojas"] if l["nicho"] == "a decidir" and not l["loja_do_aluno"]]
    print("CONCORRENTES DO NICHO: %d%s | A DECIDIR: %s | FALHAS: %d"
          % (sim, " (amostra pequena)" if sim < 3 else "", ", ".join(duvida) or "nenhuma", len(r["falhas"])))


def main(argv):
    a = argparse.ArgumentParser(prog="rodada.py")
    sub = a.add_subparsers(dest="acao", required=True)
    sub.add_parser("leitor")
    for nome, campos in (("abrir", ["ficha", "buscas"]), ("busca", ["rodada"]), ("gravar", ["rodada", "link", "nicho", "motivo"]),
                         ("indisponivel", ["rodada", "link", "motivo"]), ("falha", ["rodada", "texto"]), ("fechar", ["rodada"])):
        p = sub.add_parser(nome)
        p.add_argument("--historico", required=True)
        for c in campos:
            p.add_argument("--" + c, required=True, **({"choices": ["sim", "nao", "a-decidir"]} if c == "nicho" else {}))
        if nome == "abrir":
            p.add_argument("--bairro", default="")
        if nome in ("busca", "gravar"):
            p.add_argument("arquivos", nargs="*")
        if nome == "gravar":
            p.add_argument("--minha", action="store_true", help="e a loja do dono")
        if nome in ("busca", "gravar"):
            p.add_argument("--endereco-confirmado", action="store_true", help="o dono confirmou o endereco do topo")
        if nome == "fechar":
            p.add_argument("--busca-refeita", required=True, choices=["sim", "nao"])
            p.add_argument("--motivo", default="", help="por que a rodada parou antes do fim")
    o = a.parse_args(argv)
    globals()["cmd_" + o.acao](o)


if __name__ == "__main__":
    main(sys.argv[1:])
