#!/usr/bin/env python3
"""Fila de lojas de uma rodada (uma ou varias) e o endereco do iFood: conferir, trocar por um salvo e devolver.

  lote.py plano --caminho M (--todas | --pasta P [--pasta Q]) [--teto N]
  lote.py proxima --caminho M                      (cada chamada da um codigo novo para ler o topo)
  lote.py pagina --caminho M --pasta P [--devolver] ANTES de abrir qualquer pagina: conta, espaca e barra no teto
  lote.py topo --caminho M --pasta P --historico H [--dono-confirmou] [arquivos]
  lote.py salvos --caminho M --topo-salvo sim|nao --candidatos "PASTA=N" [--candidatos ...]
         uma vez por fila, depois do primeiro topo e antes de outra pagina: avisa todas as faltas de uma vez
  lote.py salvos --caminho M --sem-lista          a conta nao lista endereco salvo: o dono poe o endereco no topo; nao troca
  lote.py endereco --caminho M --pasta P --candidatos N --anterior-salvo sim|nao
  lote.py devolver --caminho M [arquivos]
  lote.py loja --caminho M --pasta P (--historico H | --problema "...")
  lote.py parar --caminho M --motivo "..."
  lote.py liberar --caminho M                      SO depois que o DONO disser que quer continuar apos verificacao contra robo
  lote.py resumo --caminho M

M = o mesmo --caminho do loja.py. As paginas abertas ficam em <pasta da rotina>/paginas-do-ifood.json, valem por
uma hora e nao zeram com um plano novo. O estado fica em <pasta da rotina>/lote-da-regiao.json e nao guarda
endereco: so a marca do texto do topo, o numero e a cidade do endereco anterior, apagados quando ele volta.
Este programa nao toca no iFood: quem clica e o agente.
"""
import argparse, glob, json, math, os, re, sys, time, urllib.parse

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loja as ficha_da  # noqa: E402
import rodada  # noqa: E402

TETO = 80        # paginas por hora (estimativa)
TETO_MAXIMO = 150
JANELA = 3600    # segundos em que uma abertura conta para o teto
RITMO = 8        # segundos entre uma pagina e outra
PAUSA = 60       # segundos, no minimo, entre uma loja e outra; 3 por pagina da loja anterior quando for mais (estimativa)
PERTO_KM = 1.0   # ate aqui, a loja do dono confirma que o topo e o endereco dela (estimativa; visto: 0,3 e 0,5 km)
NA_FILA, ANDANDO = "na fila", "em andamento"


def agora_s():
    return time.time()


def raiz_de(caminho):
    marca = "<Nome da loja> - <Cidade>"
    if marca not in caminho:
        sys.exit('O --caminho precisa ter o trecho "%s".' % marca)
    return caminho.split(marca, 1)[0].rstrip("/\\") or "."


def arquivo(raiz):
    return os.path.join(raiz, "lote-da-regiao.json")


def abrir(raiz):
    e = ficha_da.json_ou_nada(arquivo(raiz))
    if not e:
        rodada.parar("nao ha fila aberta. Rodar lote.py plano.")
    return e


def item(e, pasta):
    i = next((x for x in e["fila"] if x["pasta"] == pasta), None)
    if i is None:
        rodada.parar('a loja "%s" nao esta na fila desta rodada.' % pasta)
    return i


def ficha(raiz, pasta):
    return ficha_da.ficha_da_pasta(os.path.join(raiz, pasta), os.path.join("Coleta", "historico-ifood.json"))


def o_que_salvar(f):
    cep = "" if f.get("sem_loja") and not f.get("cep") else "CEP %s, " % (f.get("cep") or "?")
    return "%snumero %s, %s" % (cep, f.get("numero") or "?", f.get("cidade") or "cidade da loja")


def problema(e, i, texto):
    i.update(situacao="com problema", motivo=rodada.limpar(texto), fim=agora_s())
    print("LOJA COM PROBLEMA: %s | %s" % (i["pasta"], texto))
    print("Seguir para a proxima: lote.py proxima")


def ler_topo(codigo, arquivos):
    """So vale a leitura feita com o codigo desta loja e desta tentativa."""
    bons, erros = rodada.ler_blocos(codigo, arquivos)
    if "topo" not in bons:
        rodada.parar("nao achei a leitura do topo com o codigo %s. Rodar RFBR.topo('%s', 'nome da loja') na tela e repetir."
                     % (codigo, codigo))
    t = bons["topo"]
    if not (t.get("endereco") or {}).get("marca"):
        rodada.parar("o leitor nao achou o endereco no topo da pagina. Conferir a tela.")
    return t


def faltas_da_ficha(f):
    return [k for k in ficha_da.precisa(f) if not f.get(k)]


def cidade_do_link(da_ficha, no_link):
    """O link escreve "embu-guacu"; a ficha, "Embu-Guacu - SP". Compara sem acento, hifen, apostrofo e espaco."""
    junto = lambda t: re.sub(r"[^a-z0-9]", "", ficha_da.norm(urllib.parse.unquote(t)))
    return junto(no_link) in {junto(x) for x in ficha_da.partes_da_cidade(da_ficha)[0]}


def codigo_novo(e, parte):
    e["leituras"] = e.get("leituras", 0) + 1
    return "%s-%s-%d" % (e["codigo"], parte, e["leituras"])


def da_pasta(raiz, pasta, historico):
    """O historico tem de estar dentro da pasta desta loja."""
    if os.path.dirname(os.path.dirname(os.path.abspath(historico))) != os.path.abspath(os.path.join(raiz, pasta)):
        rodada.parar('este historico nao e da pasta "%s". Usar o HISTORICO_DO_ESTUDO que o loja.py mostrou para ela.' % pasta)


def aberturas(raiz):
    d = ficha_da.json_ou_nada(os.path.join(raiz, "paginas-do-ifood.json")) or {}
    return [a for a in d.get("aberturas", []) if agora_s() - a[0] < 86400]


def robo_em(raiz):
    """Quando foi a ultima verificacao contra robo. Vale uma hora, com qualquer fila."""
    return (ficha_da.json_ou_nada(os.path.join(raiz, "paginas-do-ifood.json")) or {}).get("robo_em", 0)


def perguntar_ao_dono(raiz):
    """Depois de verificacao contra robo, quem decide se espera uma hora ou continua e o dono."""
    r = robo_em(raiz)
    volta = time.strftime("%H:%M", time.localtime((r or agora_s()) + JANELA))
    minutos = int((agora_s() - r) / 60) if r else 0
    rodada.parar("houve verificacao contra robo ha %d minuto(s). Nao abrir nem clicar em nada AGORA. PERGUNTAR AO DONO: "
                 "'O iFood pediu verificacao contra robo. Quer continuar agora ou esperar ate %s?' "
                 "Se ele disser CONTINUAR: rodar lote.py liberar --caminho M e seguir com lote.py proxima. "
                 "Se ele disser ESPERAR: parar aqui e so voltar depois de %s. Nao decidir sozinho." % (minutos, volta, volta))


def gravar_paginas(raiz, lista, robo):
    ficha_da.salvar(os.path.join(raiz, "paginas-do-ifood.json"), {"aberturas": lista, "robo_em": robo})


def na_janela(lista):
    return sum(1 for a in lista if agora_s() - a[0] < JANELA)


def devolucao_pendente(e):
    o = e.get("original")
    return o if o and e.get("trocado_em") else None


def cmd_plano(raiz, o):
    todas = sorted(os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(raiz), "*"))
                   if os.path.isfile(os.path.join(p, "loja.json")))  # pasta sem loja.json nao e loja
    pastas = todas if o.todas else list(dict.fromkeys(o.pasta or []))
    fora = [p for p in pastas if p not in todas]
    if fora or not pastas:
        rodada.parar("pasta de loja nao encontrada: %s. Rodar loja.py listar." % (", ".join(fora) or "nenhuma"))
    velho = ficha_da.json_ou_nada(arquivo(raiz)) or {}
    pendente = devolucao_pendente(velho)
    base = codigo = "LOTE-" + time.strftime("%Y%m%d-%H%M%S")
    n = 1
    while codigo == velho.get("codigo"):
        n += 1
        codigo = "%s-%d" % (base, n)
    custos = {p: custo(raiz, p) for p in pastas}
    teto = min(TETO_MAXIMO, o.teto or max(TETO, math.ceil(max(custos.values()) * 1.25)))
    e = {"codigo": codigo, "teto": teto, "parado": "", "original": velho.get("original") if pendente else None,
         "trocado_em": velho.get("trocado_em") if pendente else None,
         "fila": [{"pasta": p, "situacao": NA_FILA, "motivo": ""} for p in pastas]}
    ficha_da.salvar(arquivo(raiz), e)
    print("RODADA DE LOJAS: %s | %d loja(s) | teto de %d paginas por hora | %d ja abertas na ultima hora"
          % (codigo, len(pastas), teto, na_janela(aberturas(raiz))))
    if pendente:
        print("ATENCAO: ficou um endereco sem devolver (numero %s). Ele continua sendo o endereco a devolver no fim."
              % pendente.get("numero_texto"))
    for p in pastas:
        f = ficha(raiz, p)
        print("- %s | no app: %s | falta na ficha: %s | paginas de uma rodada completa: %d%s"
              % (p, f.get("nome_no_app") or ("(sem loja propria)" if f.get("sem_loja") else "-"),
                 ", ".join(faltas_da_ficha(f)) or "nada", custos[p],
                 " (MAIS que o teto: vai fechar parcial)" if custos[p] > teto else ""))


def custo(raiz, pasta):
    """Paginas de uma rodada completa desta loja: topo (e a releitura da troca), buscas nas duas abas,
    as lojas que o rodada.py exige reabrir e as candidatas novas."""
    f = ficha(raiz, pasta)
    segmento = ficha_da.norm(f.get("segmento"))
    h = {}
    for arq in sorted(glob.glob(os.path.join(glob.escape(os.path.join(raiz, pasta)), "Regiao*", "*.json")), key=os.path.getmtime):
        x = ficha_da.json_ou_nada(arq)
        if isinstance(x, dict) and x.get("rodadas") is not None and not (x.get("negocio") or {}).get("encerrado") \
                and ficha_da.norm((x.get("negocio") or {}).get("segmento")) == segmento:
            h = x
    rodadas = h.get("rodadas") or []
    exigidas = len(rodada.separar(rodadas)[0])
    buscas = len(next((r["buscas"] for r in reversed(rodadas) if r.get("buscas")), [])) or 3
    # a rodada abre no maximo LIMITE lojas alem da do dono (as que voltam e as novas)
    return 3 + 2 * buscas + max(exigidas, rodada.LIMITE)


def cmd_pagina(raiz, o):
    e = abrir(raiz)
    item(e, o.pasta)
    if e.get("salvos_pendente") and not e["parado"] and not o.devolver:
        rodada.parar("conferir os enderecos salvos antes de abrir outra pagina: lote.py salvos.")
    lista = aberturas(raiz)
    usadas = na_janela(lista)
    if e["parado"] and re.match(r"verificacao contra robo", ficha_da.norm(e["parado"])):
        perguntar_ao_dono(raiz)
    if agora_s() - robo_em(raiz) < JANELA:
        perguntar_ao_dono(raiz)
    if usadas >= e["teto"] and not o.devolver:
        print("TETO: %d paginas na ultima hora (teto %d). NAO abrir. Com rodada aberta, fechar com --motivo 'teto de paginas'; "
              "depois lote.py loja, lote.py parar --motivo 'teto de paginas' e devolver o endereco." % (usadas, e["teto"]))
        sys.exit(3)
    espera = RITMO - (agora_s() - lista[-1][0]) if lista else 0
    if espera > 0:
        time.sleep(min(espera, RITMO))
    lista.append([agora_s(), o.pasta])
    gravar_paginas(raiz, lista, robo_em(raiz))
    print("PODE ABRIR: pagina %d de %d nesta hora." % (usadas + 1, e["teto"]))


def cmd_proxima(raiz, o):
    e = abrir(raiz)
    if e["parado"]:
        return print("FILA PARADA: %s. Mostrar o resumo." % e["parado"])
    i = next((x for x in e["fila"] if x["situacao"] == ANDANDO), None)
    if i is None:
        i = next((x for x in e["fila"] if x["situacao"] == NA_FILA), None)
        if i is None:
            return print("FIM DA FILA: devolver o endereco (lote.py devolver) e mostrar o resumo.")
        lista = aberturas(raiz)
        if lista:  # a pausa vale tambem entre um plano e outro
            anterior = lista[-1][1]
            pausa = max(PAUSA, 3 * na_janela([a for a in lista if a[1] == anterior]))
            espera = int(pausa - (agora_s() - lista[-1][0]) + 0.999)
            if anterior != i["pasta"] and espera > 0:
                return print("ESPERAR %d segundos sem abrir pagina e repetir lote.py proxima." % espera)
        usadas, previsto = na_janela(lista), custo(raiz, i["pasta"])
        if usadas and usadas + previsto > e["teto"]:
            for x in e["fila"]:
                if x["situacao"] == NA_FILA:
                    x.update(situacao="nao rodada", motivo="teto de paginas desta hora; rodar em outro horario")
            ficha_da.salvar(arquivo(raiz), e)
            return print("TETO: %d paginas na ultima hora, a proxima loja pede cerca de %d, o teto e %d. Devolver o endereco "
                         "(lote.py devolver) e mostrar o resumo." % (usadas, previsto, e["teto"]))
        i["situacao"] = ANDANDO
    i["leitura"] = codigo_novo(e, "L%d" % (e["fila"].index(i) + 1))
    i.pop("marca_conferida", None)
    ficha_da.salvar(arquivo(raiz), e)
    f = ficha(raiz, i["pasta"])
    print("LOJA DA VEZ: %s" % i["pasta"])
    for k in ("nome_no_app", "cidade", "segmento", "cep", "numero"):
        print("FICHA %s: %s" % (k, f.get(k) or "(vazio)"))
    if f.get("sem_loja"):
        print("MODO: sem loja propria. Abrir a busca pelo primeiro termo do segmento e ler o topo com o nome vazio ('').")
    print("CODIGO PARA O TOPO: %s" % i["leitura"])


def cmd_topo(raiz, o):
    e = abrir(raiz)
    i = item(e, o.pasta)
    if i["situacao"] != ANDANDO:
        rodada.parar('a loja "%s" nao e a da vez. Rodar lote.py proxima.' % o.pasta)
    da_pasta(raiz, o.pasta, o.historico)
    t = ler_topo(i["leitura"], o.arquivos)
    f = ficha(raiz, o.pasta)
    nome = ficha_da.norm(f.get("nome_no_app"))
    if ficha_da.norm(t.get("nome_pedido")) != nome:
        rodada.parar('a leitura foi feita para "%s" e a loja da vez e "%s". Ler o topo com o nome da ficha.'
                     % (t.get("nome_pedido") or "(sem nome)", f.get("nome_no_app")))
    end = t["endereco"]
    cidades = end.get("cidades") or []
    if e.get("original") is None:  # o primeiro topo lido e o endereco do dono, a devolver no fim
        e["original"] = {"marca": end["marca"], "numero_texto": end.get("numero_texto", ""),
                         "cidade": cidades[0][0] if cidades else "", "busca": t.get("termo", "")}
    if not e.get("salvos_ok"):
        e["salvos_pendente"] = True
        e["topo_lido"] = {"numero": end.get("numero"), "cidades": cidades}
    sem_loja = bool(f.get("sem_loja"))
    i.pop("marca_conferida", None)
    i.pop("pede_troca", None)
    i.pop("link_dono", None)
    if not sem_loja and t.get("iguais", 0) > 1:
        problema(e, i, "a busca mostra %d lojas com o nome %s; nao da para saber qual e a do dono" % (t["iguais"], f.get("nome_no_app")))
        pedir_salvos(raiz, e)
        return ficha_da.salvar(arquivo(raiz), e)
    achada = t.get("loja") or {}
    if achada and ficha_da.norm(achada.get("nome")) != nome:
        achada = {}
    cidade = re.search(r"/delivery/([^/]+)-[a-z]{2}/", achada.get("link") or "")
    outra_cidade = bool(cidade and f.get("cidade") and not cidade_do_link(f["cidade"], cidade.group(1)))
    # a cidade dos resultados da busca (quando a pagina a trouxe) tambem precisa ser a da ficha
    if cidades and f.get("cidade") and not rodada.tem_a_cidade(f["cidade"], cidades):
        outra_cidade = True
    numero_ok = end.get("numero") == numero_da(f)
    h = ficha_da.json_ou_nada(o.historico) or {}
    guardada = (h.get("negocio") or {}).get("marca_do_endereco")
    km = achada.get("km")
    como = ""
    if sem_loja:  # sem loja nao ha distancia: numero, cidade e o estudo anterior ou o sim do dono
        com_cidade = bool(f.get("cidade") and rodada.tem_a_cidade(f["cidade"], cidades))
        if numero_ok and com_cidade:
            if guardada == end["marca"]:
                como = "o mesmo endereco do estudo anterior, em cidade da ficha"
            elif o.dono_confirmou:
                como = "numero e cidade da ficha, e o dono confirmou"
    elif numero_ok and achada and not outra_cidade:
        if guardada == end["marca"]:
            como = "o mesmo endereco do estudo anterior"
        elif not guardada and km is not None and km <= PERTO_KM:
            como = "numero da ficha e loja a %s km" % km
        elif o.dono_confirmou:
            como = "o dono confirmou"
    if como:
        i.update(marca_conferida=end["marca"])
        print("ENDERECO CONFERIDO: " + como + ".")
        if sem_loja:
            i.pop("link_dono", None)
            print("SEM LOJA DO DONO: nao ha LINK_DO_DONO nem comparacao com loja do dono.")
        else:
            i["link_dono"] = achada["link"]
            print("LINK_DO_DONO: " + achada["link"])
    elif sem_loja and numero_ok and com_cidade:
        print("PARE: numero e cidade batem, mas sem loja propria este endereco ainda nao foi confirmado.")
        print('PERGUNTAR AO DONO, uma vez: "O endereco que esta no topo do iFood agora e o do estudo (%s)?"' % o_que_salvar(f))
        print("SE disser que sim: repetir com --dono-confirmou. SE nao: trocar por um salvo (depois de lote.py salvos) "
              "ou, sem lista de salvos, pedir que ele coloque o certo no topo; sem resposta: lote.py loja --problema 'endereco nao confirmado'")
    elif sem_loja:
        motivo = ("o numero do topo difere do da ficha" if not numero_ok else
                  "a busca nao mostrou loja e a cidade nao pode ser conferida" if not cidades else
                  "a busca nao mostra loja da cidade da ficha")
        if not i.get("troca_tentada"):
            if e.get("sem_lista"):
                pedir_no_topo(e, i, f, motivo)
            else:
                i["pede_troca"] = True
                pedir_troca(f, motivo)
        else:
            problema(e, i, "depois da troca %s; conferir no iFood o endereco salvo (%s)" % (motivo, o_que_salvar(f)))
    else:
        motivo = ("o numero do topo difere do da ficha" if not numero_ok else
                  "a loja %s nao apareceu na busca" % f.get("nome_no_app") if not achada else
                  "a loja achada fica em outra cidade" if outra_cidade else
                  "o texto do endereco difere do estudo anterior" if guardada else
                  "a distancia da loja nao apareceu" if km is None else
                  "a loja do dono fica a %s km do endereco do topo" % km)
        if e.get("sem_lista") and not (numero_ok and achada and not outra_cidade):
            pedir_no_topo(e, i, f, motivo)
        elif e.get("sem_lista"):
            print("PARE: %s." % motivo)
            print('PERGUNTAR AO DONO, uma vez: "O endereco que esta no topo do iFood agora e o da loja (%s)?"' % o_que_salvar(f))
            print("SE disser que sim: repetir com --dono-confirmou. SE nao, ou sem resposta: lote.py loja --problema 'endereco nao confirmado'")
        elif not i.get("troca_tentada"):
            i["pede_troca"] = True
            pedir_troca(f, motivo)
        elif numero_ok and achada and not outra_cidade:
            print("PARE: %s, mesmo depois da troca." % motivo)
            print('PERGUNTAR AO DONO, uma vez: "O endereco que esta no topo do iFood agora e o da loja (%s)?"' % o_que_salvar(f))
            print("SE disser que sim: repetir com --dono-confirmou. SE nao, ou sem resposta: lote.py loja --problema 'endereco nao confirmado'")
        else:
            problema(e, i, "depois da troca %s; conferir no iFood o endereco salvo (%s)" % (motivo, o_que_salvar(f)))
    pedir_salvos(raiz, e)
    ficha_da.salvar(arquivo(raiz), e)


def numero_da(f):
    return rodada.marca(re.sub(r"\W", "", str(f.get("numero", ""))))


def pedir_no_topo(e, i, f, motivo):
    """Conta sem lista de enderecos salvos: nao ha como trocar e voltar. O dono poe o endereco no topo, uma vez."""
    if i.get("pedido_no_topo"):
        return problema(e, i, "%s; a conta nao lista enderecos salvos e o topo nao ficou no da loja" % motivo)
    i["pedido_no_topo"] = True
    print("PEDIR AO DONO, uma vez (%s): \"Coloque no topo do iFood o endereco %s. A conta nao lista enderecos salvos; "
          "o agente nao troca nem salva.\"" % (motivo, o_que_salvar(f)))
    print("Quando ele disser que colocou: lote.py proxima (codigo novo), abrir a busca de novo e ler o topo.")
    print("SE ele nao responder: lote.py loja --problema 'endereco da loja nao foi colocado no topo'")


def pedir_troca(f, motivo):
    print("TROCAR O ENDERECO: %s." % motivo)
    print("Abrir a lista de enderecos pelo topo e CONTAR os salvos que batem: %s." % o_que_salvar(f))
    print("Depois: lote.py endereco --pasta ... --candidatos N --anterior-salvo sim|nao")


def por_rodar(e):
    return [x for x in e["fila"] if x["situacao"] in (NA_FILA, ANDANDO)]


def pedir_salvos(raiz, e):
    if not e.get("salvos_pendente"):
        return
    print("CONFERIR OS SALVOS, antes de abrir outra pagina ou trocar: abrir a lista de enderecos pelo topo, so para olhar,")
    print("fechar sem clicar em endereco, e responder: o do topo esta salvo? quantos salvos batem com cada loja?")
    for x in por_rodar(e):
        print("- CONTAR para '%s': %s" % (x["pasta"], o_que_salvar(ficha(raiz, x["pasta"]))))
    print('Depois: lote.py salvos --topo-salvo sim|nao --candidatos "PASTA=N" (um --candidatos por loja da lista)')
    print("SE a lista nao mostrar NENHUM endereco salvo: lote.py salvos --sem-lista")


def cmd_salvos(raiz, o):
    """Todas as faltas da conta de uma vez: o endereco do topo e o de cada loja que ainda vai rodar."""
    e = abrir(raiz)
    if not e.get("salvos_pendente"):
        return print("NADA A CONFERIR: os salvos desta fila ja foram conferidos, ou o topo ainda nao foi lido.")
    if o.sem_lista:
        e.update(salvos_pendente=False, salvos_ok=True, sem_lista=True)
        print("AVISAR O DONO AGORA, tudo de uma vez: a conta nao lista enderecos salvos, nem o do topo nem o de loja nenhuma.")
        print("O agente nao troca, nao cria e nao salva endereco. Cada loja so roda com o endereco dela colocado no topo pelo dono.")
        topo = e.get("topo_lido") or {}
        for x in por_rodar(e):
            f = ficha(raiz, x["pasta"])
            errado = bool(x.get("pede_troca") or topo.get("numero") != numero_da(f)
                          or (topo.get("cidades") and f.get("cidade") and not rodada.tem_a_cidade(f["cidade"], topo["cidades"])))
            print("- %s: %s%s" % (x["pasta"], o_que_salvar(f), " (NAO esta no topo agora)" if errado else ""))
            if x["situacao"] == ANDANDO and errado:
                x.pop("pede_troca", None)
                pedir_no_topo(e, x, f, "o topo nao e o endereco da loja")
        return ficha_da.salvar(arquivo(raiz), e)
    if o.topo_salvo is None or not o.candidatos:
        rodada.parar("informar --topo-salvo e --candidatos, ou --sem-lista.")
    contados = {}
    for x in o.candidatos:
        pasta, _, n = x.rpartition("=")
        if not pasta or not n.strip().isdigit():
            rodada.parar('--candidatos precisa ser "PASTA=numero": %s' % x)
        contados[pasta] = int(n)
    lojas = por_rodar(e)
    sem = [x["pasta"] for x in lojas if x["pasta"] not in contados]
    sobra = [p for p in contados if p not in [x["pasta"] for x in e["fila"]]]
    if sem or sobra:
        rodada.parar("contar os salvos de cada loja que vai rodar. Sem contagem: %s | fora da fila: %s"
                     % (", ".join(sem) or "nenhuma", ", ".join(sobra) or "nenhuma"))
    topo = e.get("topo_lido") or {}
    topo_falta = o.topo_salvo != "sim" and not e.get("trocado_em")
    faltas, barradas = [], []
    if topo_falta:
        faltas.append("o endereco que esta no topo agora nao esta salvo na conta: salvar esse endereco")
    for x in lojas:
        f, n = ficha(raiz, x["pasta"]), contados[x["pasta"]]
        precisa_trocar = bool(x.get("pede_troca") or topo.get("numero") != numero_da(f)
                              or (topo.get("cidades") and f.get("cidade") and not rodada.tem_a_cidade(f["cidade"], topo["cidades"])))
        motivos = []
        if n == 0:
            motivos.append("o endereco da loja nao esta salvo na conta: salvar %s" % o_que_salvar(f))
        elif n > 1:
            motivos.append("ha %d enderecos salvos que batem (%s): deixar um so" % (n, o_que_salvar(f)))
        faltas += ["%s: %s%s" % (x["pasta"], m, "" if precisa_trocar else " (nao impede hoje se o topo for confirmado)")
                   for m in motivos]
        if precisa_trocar and (motivos or topo_falta):
            if topo_falta:
                motivos.insert(0, "o endereco do topo nao esta salvo, e nao daria para devolver")
            barradas.append((x, "; ".join(motivos)))
    e.update(salvos_pendente=False, salvos_ok=True)
    if faltas:
        print("AVISAR O DONO AGORA, tudo de uma vez:")
        for x in faltas:
            print("- " + x)
        print("O agente nao cria, nao salva e nao edita endereco.")
    else:
        print("ENDERECOS SALVOS CONFERIDOS: nada falta.")
    for x, motivo in barradas:
        problema(e, x, motivo)
    ficha_da.salvar(arquivo(raiz), e)
    if any(x["situacao"] == ANDANDO for x in e["fila"]):
        print("SEGUIR com a loja da vez.")
    elif por_rodar(e):
        print("SEGUIR: lote.py proxima")
    else:
        print("NENHUMA LOJA PODE RODAR: nao abrir outra pagina; lote.py devolver e lote.py resumo.")


def cmd_endereco(raiz, o):
    e = abrir(raiz)
    i = item(e, o.pasta)
    f = ficha(raiz, o.pasta)
    if e.get("sem_lista"):
        rodada.parar("a conta nao lista enderecos salvos: nao trocar. O dono coloca o endereco no topo.")
    if i["situacao"] != ANDANDO or not e.get("original"):
        rodada.parar("ler o topo da loja da vez antes (lote.py topo): sem isso nao ha como devolver o endereco.")
    if o.candidatos == 0:
        problema(e, i, "o endereco da loja nao esta salvo no iFood. Salvar: %s" % o_que_salvar(f))
    elif o.candidatos > 1:
        problema(e, i, "ha %d enderecos salvos que batem (%s). Deixar um so; o agente nao apaga nem edita"
                 % (o.candidatos, o_que_salvar(f)))
    elif o.anterior_salvo != "sim" and not e.get("trocado_em"):
        problema(e, i, "o endereco que esta no topo nao esta salvo no iFood, e nao daria para devolver. "
                       "Salvar esse endereco ou selecionar o da loja")
    else:
        i["troca_tentada"] = True
        i["leitura"] = codigo_novo(e, "L%d" % (e["fila"].index(i) + 1))
        e["trocado_em"] = int(agora_s() * 1000)
        e.pop("leitura_volta", None)
        print("PODE TROCAR: clicar somente nesse endereco salvo. Nunca em adicionar, editar, excluir ou usar localizacao.")
        print("SE abrir tela pedindo para confirmar mapa ou preencher campo: fechar sem salvar e marcar a loja com problema.")
        print("CODIGO NOVO PARA O TOPO: %s" % i["leitura"])
        print("Depois: abrir a busca pelo nome da loja de novo, rodar RFBR.topo com o codigo novo e lote.py topo.")
    ficha_da.salvar(arquivo(raiz), e)


def cmd_devolver(raiz, o):
    e = abrir(raiz)
    if not devolucao_pendente(e):
        return print("NADA A DEVOLVER: o endereco nao foi trocado.")
    n = e["original"].get("numero_texto") or "(sem numero)"

    cidade, busca = e["original"].get("cidade"), e["original"].get("busca")

    def pedir(texto):
        e["leitura_volta"] = codigo_novo(e, "V")
        ficha_da.salvar(arquivo(raiz), e)
        print("%s: o topo precisa voltar ao endereco salvo de numero %s%s." % (texto, n, " em %s" % cidade if cidade else ""))
        if cidade:
            print("A cidade so e lida na busca: depois de selecionar, abrir https://www.ifood.com.br/busca?q=%s "
                  "(lote.py pagina --devolver antes)." % urllib.parse.quote(busca or "lanche"))
        print("Se preciso, selecionar esse endereco; depois RFBR.topo('%s', '') e lote.py devolver." % e["leitura_volta"])
        print("SE nenhum dos salvos com esse numero fechar: dizer ao dono para voltar o endereco de numero %s." % n)

    if not e.get("leitura_volta"):
        return pedir("LER O TOPO")
    bons, _ = rodada.ler_blocos(e["leitura_volta"], o.arquivos)
    lido = (bons.get("topo") or {}).get("endereco") or {}
    marca, cidades = lido.get("marca"), lido.get("cidades") or []
    if not marca:
        return pedir("SEM LEITURA NOVA")
    if marca == e["original"]["marca"]:
        if cidade and not cidades:
            return pedir("SEM LEITURA NOVA da cidade (o texto do topo confere)")
        if cidade and cidades[0][0] != cidade:
            return pedir("AINDA NAO DEVOLVIDO (mesmo texto de topo, outra cidade)")
        e.update(original=None, trocado_em=None, cidade_nao_conferida=not cidade)
        e.pop("leitura_volta")
        ficha_da.salvar(arquivo(raiz), e)
        if cidade:
            return print("ENDERECO DEVOLVIDO: o topo voltou a ser o de antes, na mesma cidade.")
        return print("ENDERECO DEVOLVIDO so pelo texto do topo: a cidade nao pode ser conferida. Pedir ao dono que olhe.")
    pedir("AINDA NAO DEVOLVIDO")


def cmd_loja(raiz, o):
    e = abrir(raiz)
    i = item(e, o.pasta)
    if o.problema:
        problema(e, i, o.problema)
    else:
        da_pasta(raiz, o.pasta, o.historico)
        h = rodada.abrir_json(o.historico, "o historico")
        if not h.get("rodadas"):
            rodada.parar("o historico nao tem rodada. Usar --problema.")
        r = h["rodadas"][-1]
        if r.get("situacao") == rodada.ABERTA:
            rodada.parar("a rodada desta loja ainda esta aberta. Fechar com rodada.py fechar.")
        sim = sum(1 for l in r["lojas"] if l["nicho"] == "sim" and not l["loja_do_aluno"])
        i.update(situacao="feita: " + r["situacao"], motivo="", fim=agora_s(), concorrentes=sim, falhas=len(r["falhas"]),
                 valor_da_regiao=r.get("valor_da_regiao"), historico=os.path.abspath(o.historico))
        print("LOJA FECHADA: %s | %s" % (o.pasta, i["situacao"]))
        print("Seguir para a proxima: lote.py proxima")
    ficha_da.salvar(arquivo(raiz), e)


def cmd_parar(raiz, o):
    e = abrir(raiz)
    e["parado"] = rodada.limpar(o.motivo)
    for x in e["fila"]:
        if x["situacao"] in (NA_FILA, ANDANDO):
            x.update(situacao="nao rodada" if x["situacao"] == NA_FILA else "interrompida", motivo=e["parado"])
    ficha_da.salvar(arquivo(raiz), e)
    print("FILA PARADA: " + e["parado"])
    p = devolucao_pendente(e)
    if ficha_da.norm(e["parado"]).startswith("verificacao contra robo"):  # so este motivo proibe tocar no site
        gravar_paginas(raiz, aberturas(raiz), agora_s())
        print("NAO TOCAR NO SITE AGORA." + (" Dizer ao dono: volte no iFood o endereco de numero %s." % p.get("numero_texto") if p else ""))
        print("PERGUNTAR AO DONO: continuar agora (lote.py liberar --caminho M) ou esperar ate %s." %
              time.strftime("%H:%M", time.localtime(agora_s() + JANELA)))

    elif p:
        print("DEVOLVER O ENDERECO antes de fechar a aba (lote.py devolver).")


def cmd_liberar(raiz, o):
    """O dono mandou continuar depois da verificacao contra robo: zera a espera de uma hora e reabre a fila."""
    gravar_paginas(raiz, aberturas(raiz), 0)
    e = ficha_da.json_ou_nada(arquivo(raiz))
    if e and ficha_da.norm(e.get("parado")).startswith("verificacao contra robo"):
        motivo = e["parado"]
        e["parado"] = ""
        for x in e["fila"]:
            if x["situacao"] in ("nao rodada", "interrompida") and x.get("motivo") == motivo:
                x.update(situacao=NA_FILA, motivo="")
        e.setdefault("liberacoes", []).append(time.strftime("%Y-%m-%d %H:%M:%S"))
        ficha_da.salvar(arquivo(raiz), e)
    print("LIBERADO PELO DONO: a espera de uma hora foi cancelada. Se aparecer outra verificacao contra robo, "
          "parar de novo (lote.py parar --motivo 'verificacao contra robo') e perguntar ao dono outra vez. "
          "Seguir com lote.py proxima.")

def cmd_resumo(raiz, o):
    e = abrir(raiz)
    print("RESUMO DA RODADA %s" % e["codigo"])
    for x in e["fila"]:
        extra = ""
        if "concorrentes" in x:
            extra = " | %d concorrentes | valor da regiao %s | %d falhas | %s" % (
                x["concorrentes"], x["valor_da_regiao"], x["falhas"], os.path.dirname(x["historico"]))
        print("- %s | %s%s%s" % (x["pasta"], x["situacao"], " | " + x["motivo"] if x["motivo"] else "", extra))
    p = devolucao_pendente(e)
    print("ENDERECO DO IFOOD: " + ("NAO DEVOLVIDO. O dono precisa voltar o de numero %s." % p.get("numero_texto") if p
                                   else "como estava antes (conferido so o texto; cidade nao conferida)."
                                   if e.get("cidade_nao_conferida") else "como estava antes."))


def main(argv):
    a = argparse.ArgumentParser(prog="lote.py")
    a.add_argument("--caminho", dest="caminho_antes")  # aceito antes ou depois da acao
    sub = a.add_subparsers(dest="acao", required=True)
    for nome in ("plano", "proxima", "pagina", "topo", "salvos", "endereco", "devolver", "loja", "parar", "liberar", "resumo"):
        p = sub.add_parser(nome)
        p.add_argument("--caminho")
        if nome == "plano":
            g = p.add_mutually_exclusive_group(required=True)
            g.add_argument("--todas", action="store_true")
            g.add_argument("--pasta", action="append")
            p.add_argument("--teto", type=int, default=0)
        if nome == "pagina":
            p.add_argument("--devolver", action="store_true", help="abertura para voltar o endereco: o teto nao barra")
        if nome in ("pagina", "topo", "endereco", "loja"):
            p.add_argument("--pasta", required=True)
        if nome == "topo":
            p.add_argument("--historico", required=True)
            p.add_argument("--dono-confirmou", action="store_true")
        if nome == "salvos":
            p.add_argument("--sem-lista", action="store_true", help="a conta nao lista nenhum endereco salvo")
            p.add_argument("--topo-salvo", choices=["sim", "nao"])
            p.add_argument("--candidatos", action="append", metavar="PASTA=N")
        if nome == "endereco":
            p.add_argument("--candidatos", type=int, required=True)
            p.add_argument("--anterior-salvo", required=True, choices=["sim", "nao"])
        if nome in ("topo", "devolver"):
            p.add_argument("arquivos", nargs="*")
        if nome == "loja":
            g = p.add_mutually_exclusive_group(required=True)
            g.add_argument("--historico")
            g.add_argument("--problema")
        if nome == "parar":
            p.add_argument("--motivo", required=True)
    o = a.parse_args(argv)
    o.caminho = o.caminho or o.caminho_antes
    if not o.caminho:
        a.error('falta --caminho "CAMINHO"')
    globals()["cmd_" + o.acao](raiz_de(o.caminho), o)


if __name__ == "__main__":
    main(sys.argv[1:])
