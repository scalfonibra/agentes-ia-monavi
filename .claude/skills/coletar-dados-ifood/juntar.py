#!/usr/bin/env python3
"""Cuida do historico da coleta do iFood, sem digitar numero.

Comandos:
  juntar.py loja --caminho MODELO --loja "Nome" [--cidade C] [--coleta ID] [arquivos...]
      acha (ou cria) a pasta da loja pela ficha loja.json e diz onde fica o historico
      depois de uma pergunta ao dono: --outra-loja, --mesma-loja "PASTA"
  juntar.py lojas --caminho MODELO [--so "Nome"]
      lista as lojas cadastradas e monta a chamada que escolhe a loja na tela do portal
  juntar.py plano ID HISTORICO --loja "Nome" [--cidade C] [--extras 3,14,ontem]
      escreve os passos exatos desta rodada (primeira ou semanal)
  juntar.py ID HISTORICO --loja "Nome" [arquivos...]
      grava no historico os blocos lidos pelo leitor-ifood.js
  juntar.py conferir ID HISTORICO --loja "Nome" [--final]
      confere o que o plano pediu, escreve o motivo de cada falta, cruza 7 com 30 dias
  juntar.py falta ID HISTORICO --loja "Nome" --passo N --porque tempo|navegador|leitura|nao_executado
      desiste de um passo do plano; o programa escreve o motivo
  juntar.py leitor
      mostra a soma de conferencia (sha256) do leitor-ifood.js
  juntar.py ocorrencias PASTA_OU_ARQUIVOS...
      soma as ocorrencias de todas as coletas e lojas

Sem arquivos, procura os blocos nos registros de sessao do Claude Code
(~/.claude/projects). Com arquivos, le cada um (texto salvo da pagina ou .jsonl).
So acrescenta ou completa a coleta ID. As coletas anteriores nao mudam.
"""
import argparse, glob, hashlib, json, os, re, shlex, sys, time, unicodedata
from datetime import date, datetime, timedelta, timezone

BRT = timezone(timedelta(hours=-3))

CURTO = "vendas cardapio operacao negociacoes marketing clientes".split()  # abas do periodo extra
POR_PERIODO = CURTO + ["logistica", "anuncios", "marketing_graficos"]
CHAMADA_DO_BLOCO = {"marketing_graficos": "graficosMarketing"}  # bloco cujo nome difere da funcao do leitor
# telas de janela fixa, na ordem da coleta: chamada do leitor, bloco, segundos (estimativa)
TELAS = [
    ("vendasDoDia", "vendas_do_dia", 35), ("inicio", "inicio", 35), ("super", "super", 35),
    ("avaliacoes", "avaliacoes", 40), ("baseDeClientes", "base_de_clientes", 45), ("promocoes", "promocoes", 85),
    ("campanha", "campanha_inteligente", 95), ("detalhesDosItens", "campanha_inteligente.detalhes_dos_itens", 150),
    ("anunciosFixos", "anuncios", 80), ("acoesPreventivas", "acoes_preventivas", 50), ("relatorios", "relatorios", 40),
    ("entrega", "entrega", 25), ("pedidoMinimo", "pedido_minimo", 25), ("paineisDePromocao", "paineis_de_promocao", 280),
    ("superSemanal", "super_semanal", 70), ("concorrencia", "concorrencia", 30),
]
SEGUNDOS = {"vendas": 45, "cardapio": 40, "operacao": 35, "negociacoes": 35, "marketing": 40,
            "clientes": 35, "logistica": 100, "anuncios": 165, "marketing_graficos": 65}
FIXAS = ("inicio super avaliacoes base_de_clientes promocoes campanha_inteligente anuncios "
         "acoes_preventivas vendas_do_dia relatorios").split()
MESES_OFERECIDOS = 3  # meses fechados que o portal oferece no filtro


# ---------------------------------------------------------------- basico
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


def carregar(caminho):
    if os.path.exists(caminho):
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    return {"versao": 1, "coletas": []}


def salvar(caminho, dado):
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    novo = caminho + ".novo"
    with open(novo, "w", encoding="utf-8") as f:
        json.dump(dado, f, ensure_ascii=False, indent=1)
    with open(novo, encoding="utf-8") as f:
        json.load(f)
    os.replace(novo, caminho)


def numero(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


def dia_iso(v):
    try:
        return date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


def intervalo(i, f):
    i, f = dia_iso(i), dia_iso(f)
    if not i or not f or f < i:
        return []
    return [i + timedelta(days=k) for k in range((f - i).days + 1)]


# ---------------------------------------------------------------- dado de pessoa nunca entra
PESSOAL = [re.compile(x, re.I) for x in (
    r"[\w.+-]+@[\w-]+(?:\.\w+)+",
    r"(?<![\d.])\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)",
    r"(?<!\d)\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}(?!\d)",
    r"(?<![\d-])(?:\+?55[\s.-]?)?(?:\(\d{2}\)\s?|\d{2}[\s.-])9?\d{4}[\s.-]?\d{4}(?![\d-])",
    r"(?<![\d-])\d{2}9\d{8}(?![\d-])",
    r"(?<![\d-])9\d{4}-\d{4}(?![\d-])",
    r"\b(?:rua|avenida|av\.|travessa|alameda|rodovia|estrada|praça)\s+[^,;|]{2,60},\s*(?:n[º°o.]?\s*)?\d+")]
ACORDOS = ("solicitacoes", "aceitos", "recusados", "sem_resposta")


CODIGO = re.compile(r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})")


def limpar(v):
    if isinstance(v, str):
        pedacos = CODIGO.split(v)  # codigo de loja (posicoes impares) passa inteiro: os numeros dele parecem telefone
        for i in range(0, len(pedacos), 2):
            for r in PESSOAL:
                pedacos[i] = r.sub("[removido]", pedacos[i])
        return "".join(pedacos)
    if isinstance(v, list):
        return [limpar(x) for x in v]
    if isinstance(v, dict):
        return {limpar(k): limpar(x) for k, x in v.items()}
    return v


def so_o_esperado(chave, valor):
    """O quadro de acordos do Inicio guarda so quatro numeros. Qualquer outra coisa nao entra."""
    if chave == "janela_fixa.inicio" and isinstance(valor, dict) and "acordos_de_atraso" in valor:
        q = valor["acordos_de_atraso"]
        certo = isinstance(q, dict) and set(q) == set(ACORDOS) and all(type(q[k]) is int and 0 <= q[k] < 100000 for k in q)
        valor = dict(valor, acordos_de_atraso=q if certo else None)
    if chave == "janela_fixa.entrega" and isinstance(valor, dict):
        faixas = [{k: f.get(k) for k in ("raio_km", "tempo_min", "tempo_max", "taxa") if k != "tempo_max" or type(f.get(k)) is int}
                  for f in valor.get("faixas") or [] if isinstance(f, dict)
                  and re.fullmatch(r"\d+([.,]\d+)?( a \d+([.,]\d+)?)?", str(f.get("raio_km"))) and type(f.get("tempo_min")) is int
                  and type(f.get("taxa")) in (int, float)]
        extra = {k: limpar(valor[k]) for k in ("lido_de", "definida_pelo_ifood", "metodos_na_tela", "so_o_metodo_aberto", "linhas_incompletas") if k in valor}
        if len(valor.get("faixas") or []) > len(faixas):
            extra["faixas_descartadas"] = len(valor["faixas"]) - len(faixas)
        return dict({"faixas": faixas}, **extra)
    if chave == "janela_fixa.pedido_minimo" and isinstance(valor, dict):
        v = valor.get("pedido_minimo")
        return {"pedido_minimo": v if type(v) in (int, float) and 0 <= v < 100000 else None, "lido_de": limpar(valor.get("lido_de"))}
    if chave == "janela_fixa.paineis_de_promocao" and isinstance(valor, dict):
        def historico(h):  # so o evento conhecido, a data e se foi o iFood: nome de quem fez nunca entra
            return [{"evento": e["evento"], "quando": e["quando"], "pelo_ifood": bool(e.get("pelo_ifood"))} for e in h or []
                    if isinstance(e, dict) and e.get("evento") in ("entrou", "saiu", "atualizou")
                    and re.fullmatch(r"\d\d/\d\d/\d{4} \d\d:\d\d", str(e.get("quando")))]
        def sem_nome(lista):
            return [dict(p, historico=historico(p.get("historico"))) if "historico" in p else p for p in lista or []]
        valor = dict(valor, historico_da_pagina=historico(valor.get("historico_da_pagina")), paineis=sem_nome(valor.get("paineis")),
                     cupons=sem_nome(valor.get("cupons")))
    if chave == "identidade_da_loja" and isinstance(valor, dict):  # do cartao da loja entram so o codigo e a cidade
        codigo, cidade = str(valor.get("id_no_portal") or ""), str(valor.get("cidade") or "")
        valor = {"id_no_portal": codigo if re.fullmatch(r"\d{5,10}", codigo) or CODIGO.fullmatch(codigo) else None,
                 "cidade": cidade if re.fullmatch(r"[^\d,;|]{2,60}", cidade) else None,
                 "como": valor.get("como"), "janela_fechada": valor.get("janela_fechada"),
                 "cartoes_com_esse_nome": valor.get("cartoes_com_esse_nome") if type(valor.get("cartoes_com_esse_nome")) is int else None,
                 "cidades_com_esse_nome": [c for c in valor.get("cidades_com_esse_nome") or [] if re.fullmatch(r"[^\d,;|]{2,60}", str(c))]}
    return limpar(valor)


# ---------------------------------------------------------------- periodos
def meses_fechados(hoje, n=MESES_OFERECIDOS):
    a, m, saida = hoje.year, hoje.month, []
    for _ in range(n):
        m -= 1
        if m == 0:
            a, m = a - 1, 12
        saida.append("%04d-%02d" % (a, m))
    return saida


def rotulo(p):
    if p == "ontem":
        return "ontem"
    if str(p).startswith("mes:"):
        return "mes_" + str(p)[4:]
    return "%sd" % p


def periodo_de(rot):
    if rot == "ontem":
        return "ontem"
    if rot.startswith("mes_"):
        return "mes:" + rot[4:]
    return int(rot[:-1])


def janela(p, hoje):
    if p == "ontem":
        return [str(hoje - timedelta(1))] * 2
    if str(p).startswith("mes:"):
        a, m = map(int, str(p)[4:].split("-"))
        fim = date(a + (m == 12), m % 12 + 1, 1) - timedelta(1)
        return [str(date(a, m, 1)), str(fim)]
    return [str(hoje - timedelta(int(p))), str(hoje - timedelta(1))]


def js(v):
    if isinstance(v, str):
        return "'" + v + "'"
    if isinstance(v, list):
        return "[" + ", ".join(js(x) for x in v) + "]"
    return str(v)


def chamada(nome, *args):
    return "await RFB.fazer(" + ", ".join(js(a) for a in (nome,) + args) + ")"


# ---------------------------------------------------------------- blocos lidos na pagina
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


def em_ordem(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from em_ordem(x)
    elif isinstance(v, list):
        for x in v:
            yield from em_ordem(x)


def ler_blocos(coleta_id, arquivos):
    """Devolve (blocos lidos, recusas escritas pelo leitor, problemas de leitura). A leitura mais nova vence."""
    if not arquivos:
        base = os.path.expanduser("~/.claude/projects")
        todos = glob.glob(base + "/**/*.jsonl", recursive=True) + glob.glob(base + "/**/tool-results/*", recursive=True)
        arquivos = [p for p in todos if os.path.isfile(p) and time.time() - os.path.getmtime(p) < 6 * 3600]
    marca = re.compile(r"RFB-INI\|" + re.escape(coleta_id) + r"\|([\w.-]+)\|(\d+)/(\d+)\|(.*?)\|RFB-FIM", re.S)
    abertos, bons, recusas, erros = {}, {}, {}, {}
    for caminho in sorted(arquivos, key=os.path.getmtime):
        for t in textos(caminho):
            if coleta_id not in t:
                continue
            for m in marca.finditer(t):
                chave, i, n, corpo = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
                if i == 1 or chave not in abertos:
                    abertos[chave] = {"partes": {}, "n": n}
                b = abertos[chave]
                b["partes"][i] = corpo
                if len(b["partes"]) != b["n"]:
                    continue
                try:
                    valor = json.loads("".join(b["partes"][k] for k in range(1, b["n"] + 1)))
                except (ValueError, KeyError) as e:
                    erros[chave] = "bloco cortado ou alterado (%s)" % e
                    continue
                erros.pop(chave, None)
                if isinstance(valor, dict) and "__falha__" in valor:
                    recusas[chave] = valor["__falha__"]
                else:
                    bons[chave] = valor
                    recusas.pop(chave, None)
    for chave, b in abertos.items():
        if len(b["partes"]) != b["n"]:
            erros[chave] = "faltam partes (%d de %d)" % (len(b["partes"]), b["n"])
    return bons, recusas, ["%s: %s" % x for x in erros.items()]


# ---------------------------------------------------------------- coletas
def achar_coleta(hist, coleta_id):
    return next((c for c in hist["coletas"] if c.get("coleta_id") == coleta_id), None)


def abrir_coleta(hist, coleta_id, loja):
    c = achar_coleta(hist, coleta_id)
    if c is None:
        c = {"coletado_em": agora().isoformat(timespec="minutes"), "coleta_id": coleta_id,
             "loja": loja, "periodos": {}, "janela_fixa": {}, "indisponiveis": []}
        hist["coletas"].append(c)
    elif norm(c.get("loja")) != norm(loja):
        sys.exit('PARE: a coleta %s e da loja "%s" e o comando veio com "%s". Nada foi gravado. '
                 'Voltar para a loja certa no portal.' % (coleta_id, c.get("loja"), loja))
    return c


def da_loja(hist, loja, menos=None):
    return [c for c in hist["coletas"] if norm(c.get("loja")) == norm(loja) and (menos is None or c is not menos)]


def presente(coleta, chave):
    v = pegar(coleta, chave)
    if v is not None and chave == "janela_fixa.campanha_inteligente" and set(v) <= {"detalhes_dos_itens"}:
        return None
    return v


# campos que todo bloco precisa trazer (so a presenca; lista vazia e tratada logo abaixo)
OBRIGATORIOS = {
    "vendas": "vendas valor_total ticket_medio serie_de_vendas formas_de_pagamento",
    "cardapio": "funil.sua_loja funil.concorrencia",
    "operacao": "cancelamentos_pct chamados_pct motivos_cancelamento motivos_chamado tempo_aberto acordos_de_atraso",
    "negociacoes": "pedidos_com_problema motivos por_resposta",
    "marketing": "resumo",
    "clientes": "por_raio perfil",
    "logistica": "servico avgDeliveryTime avgPreparationTime totalDelayedCancelledOrders",
    "anuncios": "resumo.pedidos resumo.investido funil clientes visibilidade consumo_de_orcamento_hoje",
    "jf.vendas_do_dia": "vendas valor",
    "jf.inicio": "painel inicio",
    "jf.super": "",
    "jf.avaliacoes": "loja.quantidade loja.nota loja.perguntas",
    "jf.base_de_clientes": "clientes_90d preferencias",
    "jf.promocoes": "resumo catalogo minhas_promocoes.total minhas_promocoes.linhas itens_com_promocao.total itens_com_promocao.linhas",
    "jf.campanha_inteligente": "status itens.linhas promocoes.total promocoes.linhas historico",
    "jf.campanha_inteligente.detalhes_dos_itens": "total lidos linhas",
    "jf.anuncios": "historico.total historico.planos",
    "jf.acoes_preventivas": "total_alertas alertas intervencoes_90d.total",
    "jf.relatorios": "cartoes_na_tela",
    "jf.entrega": "faixas", "jf.pedido_minimo": "pedido_minimo", "jf.paineis_de_promocao": "teto ativas_vistas lidas paineis",
    "jf.super_semanal": "avaliacoes cancelamentos", "jf.concorrencia": "existe", "marketing_graficos": "graficos",
    "conferencia_tela": "vendas_reais_na_tela marketing_reais_na_tela",
    "filtro_devolvido": "desempenho",
}


def faltando_no_bloco(chave, v):
    p = chave.split(".")
    if p[0] == "periodos" and len(p) == 3:
        nome, cheio = p[2], p[1] in ("30d", "7d")
    else:
        nome, cheio = ("jf." + ".".join(p[1:]) if p[0] == "janela_fixa" else chave), False
    campos = OBRIGATORIOS.get(nome, "").split()
    if cheio and nome == "cardapio":
        campos += ["itens"]
    if cheio and nome == "marketing":
        campos += ["por_promocao", "clientes_por_pedido", "clientes_unicos", "clientes_recuperados"]
    if isinstance(v, dict) and v.get("sem_anuncio_ativo"):
        campos = ["prova"]
    if nome == "jf.campanha_inteligente" and isinstance(v, dict) and v.get("participando") is False and v.get("prova"):
        campos = ["status", "prova"]  # loja fora da campanha: a tela e so a oferta
    return [c for c in campos if pegar(v, c) is None]


def vinha_antes(anteriores, chave, campo):
    """O ultimo bloco igual desta loja trazia este campo preenchido? Loja que nunca teve nao gera alerta toda semana."""
    for c in reversed(list(anteriores)):
        v = presente(c, chave)
        if isinstance(v, dict) and v:
            return bool(pegar(v, campo))
    return False


def suspeitas(coleta, chave, anteriores=()):
    """Dado suspeito: bloco vazio, campo que sumiu, lista vazia onde deveria haver linha, secao que nao confere.
    Devolve [(campo, o que foi visto)]."""
    v = presente(coleta, chave)
    if v is None:
        return []
    if not isinstance(v, dict) or not v:
        return [("(bloco)", "o bloco veio vazio ou em formato errado")]
    s = [(c, "campo que o bloco precisa trazer nao veio") for c in faltando_no_bloco(chave, v)]

    def vazio(campo, tem, motivo):
        if tem and not pegar(v, campo) and campo not in [x[0] for x in s]:
            s.append((campo, motivo))

    p = chave.split(".")
    if p[0] == "periodos" and len(p) == 3:
        rot, bloco = p[1], p[2]
        no = coleta["periodos"][rot]
        cheio = rot in ("30d", "7d")
        if bloco == "vendas":
            n, dias = numero(v.get("vendas")), intervalo(v.get("inicio"), v.get("fim"))
            semana = {d.weekday() for d in dias}
            for campo in ("formas_de_pagamento", "serie_de_vendas"):
                vazio(campo, n > 0, "%s vendas e lista vazia" % n)
            for campo, nomes, quais in (("horarios_seg_a_qui", "segunda a quinta", {0, 1, 2, 3}), ("horarios_sex_a_dom", "sexta a domingo", {4, 5, 6})):
                if not v.get(campo + "_so_com_venda"):  # nome usado por uma coleta anterior a este formato
                    vazio(campo, n > 0 and semana & quais, "o periodo tem %s e a lista veio vazia" % nomes)
            vazio("dias", n > 0 and len(dias) > 1, "periodo de %d dias sem vendas por dia da semana" % len(dias))
        elif bloco == "cardapio" and cheio:
            n = numero(pegar(v, "funil.sua_loja.concluidos.qtd"))
            vazio("itens", n > 0, "%s pedidos concluidos e lista de itens vazia" % n)
            primeira = not any(presente(c, chave) for c in anteriores)
            vazio("complementos", primeira and n > 0 or vinha_antes(anteriores, chave, "complementos"),
                  "primeira coleta e lista de complementos vazia" if primeira else "a coleta anterior tinha complementos e agora a lista veio vazia")
        elif bloco == "operacao":
            for serie, motivos, taxa in (("serie_cancelamentos", "motivos_cancelamento", "cancelamentos_pct"), ("serie_chamados", "motivos_chamado", "chamados_pct")):
                vazio(serie, numero(v.get(taxa)) > 0 or vinha_antes(anteriores, chave, serie), "serie do periodo vazia, com taxa acima de zero ou presente na coleta anterior")
                n = sum(numero(r[1]) for r in v.get(serie) or [])
                vazio(motivos, n > 0, "%s ocorrencias na serie e lista de motivos vazia" % n)
        elif bloco == "negociacoes":
            n = numero(v.get("pedidos_com_problema"))
            for campo in ("motivos", "por_resposta"):
                vazio(campo, n > 0 or campo in (v.get("listas_nao_lidas") or []), "%s pedidos com problema e lista vazia" % n)
        elif bloco == "marketing":
            vazio("resumo", True, "resumo vazio")
            n = next((numero(r.get("valor")) for r in v.get("resumo") or [] if norm(r.get("dado")).startswith("pedidos com promo")), 0)
            if cheio:
                for campo in ("por_promocao", "clientes_por_pedido", "clientes_unicos", "clientes_recuperados"):
                    vazio(campo, n > 0, "%s pedidos com promocao e lista vazia" % n)
                if "paginas_lidas" in v and numero(v.get("paginas_lidas")) < numero(v.get("paginas_de_promocao")):
                    s.append(("por_promocao", "li %s de %s paginas do resultado por promocao" % (v.get("paginas_lidas"), v.get("paginas_de_promocao"))))
        elif bloco == "clientes":
            n = numero(pegar(no, "vendas.vendas"))
            vazio("por_raio", n > 0, "%s vendas e clientes por raio vazio" % n)
            for k in ("comparando", "novos", "frequentes", "em_alerta", "sumidos", "recuperados"):
                vazio("perfil." + k, True, "perfil de clientes vazio")
        elif bloco == "marketing_graficos":
            vazio("graficos", True, "nenhum grafico lido")
            if v.get("nao_lidos"):
                s.append(("nao_lidos", "graficos nao lidos: " + "; ".join(v["nao_lidos"])))
        elif bloco == "logistica" and v.get("servicos_nao_lidos"):
            s.append(("servicos_nao_lidos", "; ".join(v["servicos_nao_lidos"])[:300]))
        elif bloco == "anuncios" and not v.get("sem_anuncio_ativo"):
            n = numero(pegar(v, "resumo.pedidos"))
            vazio("resumo.por_dia", n > 0, "%s pedidos por anuncio e serie diaria vazia" % n)
            for k in ("all", "new", "active", "churn"):
                vazio("clientes.por_data." + k, n > 0, "%s pedidos por anuncio e clientes por dia vazio" % n)
            for k in ("funil.pedidos_por_area.vals", "visibilidade.visitas_sem_e_com_anuncio_pct", "visibilidade.texto_impressoes_por_area",
                      "consumo_de_orcamento_hoje.texto"):
                vazio(k, n > 0, "%s pedidos por anuncio e a sub-aba veio sem este dado" % n)
            for secao in ("funil", "clientes"):
                if pegar(v, secao + ".nao_confere_com_o_relatorio"):
                    s.append((secao, "a tela da sub-aba nao confere com o relatorio do periodo, ou o relatorio nao veio"))
    elif p[0] == "janela_fixa":
        regras = {
            "promocoes": [("minhas_promocoes.linhas", "minhas_promocoes.total"), ("itens_com_promocao.linhas", "itens_com_promocao.total")],
            "campanha_inteligente": [("itens.linhas", "itens.contagem.all"), ("promocoes.linhas", "promocoes.total"),
                                     ("promocoes.nomes", "promocoes.total"), ("perguntas_e_respostas", "perguntas_frequentes")],
            "detalhes_dos_itens": [("linhas", "total")],
            "anuncios": [("historico.planos", "historico.total")],
            "acoes_preventivas": [("alertas", "total_alertas"), ("intervencoes_90d.texto_da_tela", "intervencoes_90d.total")],
            "avaliacoes": [("loja.perguntas", "loja.quantidade"), ("entrega.perguntas", "entrega.quantidade")],
            "base_de_clientes": [("preferencias." + k, "clientes_90d") for k in ("itens", "por_dia", "por_hora")],
        }
        mp = pegar(v, "minhas_promocoes") or {}
        if p[-1] == "promocoes" and mp.get("linhas"):
            escritos = [mp.get("total"), mp.get("total_declarado_pelo_portal")] + list(mp.get("totais_por_pagina") or [])
            escritos = sorted({numero(x) for x in escritos if x is not None})
            if any(x != len(mp["linhas"]) for x in escritos):
                s.append(("minhas_promocoes.total", "o total escrito pelo portal (%s) difere das %d linhas lidas; pode faltar ou repetir linha"
                          % (" e ".join("%g" % x for x in escritos), len(mp["linhas"]))))
        for campo, contagem in regras.get(p[-1], []):
            n = pegar(v, contagem)
            n = sum(map(numero, n.values())) if isinstance(n, dict) else numero(n)  # alertas vem contados por gravidade
            vazio(campo, n > 0, "contagem %s e lista vazia" % n)
        if p[-1] == "detalhes_dos_itens" and numero(v.get("lidos")) < numero(v.get("total")):
            s.append(("lidos", "leu %s de %s itens" % (v.get("lidos"), v.get("total"))))
        if p[-1] == "inicio":
            vazio("painel", True, "painel do Inicio vazio")
            n = numero(pegar(coleta, "periodos.7d.operacao.acordos_de_atraso"))
            q = v.get("acordos_de_atraso")
            if n > 0 and not q:
                s.append(("acordos_de_atraso", "a operacao de 7 dias registra %s acordos de atraso e o quadro do Inicio nao foi lido" % n))
            elif q and pegar(coleta, "periodos.7d.operacao") and q.get("solicitacoes") != n:
                s.append(("acordos_de_atraso", "o quadro do Inicio diz %s solicitacoes e a operacao de 7 dias diz %s" % (q.get("solicitacoes"), n)))
        if p[-1] == "avaliacoes":
            for lado in ("loja", "entrega"):
                if any(q.get("tipo") == "CHOICE_MULTIPLE" and not q.get("pergunta") for q in pegar(v, lado + ".perguntas") or []):
                    s.append((lado + ".perguntas.pergunta", "pergunta de marcacao sem titulo: nao da para saber se e elogio ou critica"))
                if len(pegar(v, lado + ".grupos_na_tela") or []) > 1 and any(q.get("tipo") == "CHOICE_MULTIPLE" and not q.get("grupo") for q in pegar(v, lado + ".perguntas") or []):
                    s.append((lado + ".perguntas.grupo", "a tela separa as perguntas em grupos e nao deu para saber o grupo de uma delas"))
        if p[-1] == "entrega":
            vazio("faixas", True, "nenhuma faixa de entrega lida")
            perdidas = numero(v.get("faixas_descartadas")) + numero(v.get("linhas_incompletas"))
            if perdidas:
                s.append(("faixas", "%d faixa(s) de entrega na tela ficaram de fora por falta de tempo, taxa ou formato" % perdidas))
        if p[-1] == "super_semanal":
            for campo in ("avaliacoes", "cancelamentos"):
                vazio(campo, True, "a serie semanal deste assunto nao veio")
        if p[-1] == "concorrencia" and not v.get("consultas"):
            s.append(("consultas", "a aba abriu e so o texto da tela foi lido, sem os dados"))
        if p[-1] == "paineis_de_promocao":
            esperado = min(numero(v.get("ativas_vistas")), numero(v.get("teto")))
            tem = lambda x: bool(x.get("geral") or x.get("desempenho_30d") or x.get("historico") or pegar(x, "itens.itens")
                                 or pegar(x, "itens.selecionados") is not None)
            for chave_lista, nome in (("paineis", "painel do Hits"), ("cupons", "cupom")):
                lista = v.get(chave_lista) or []
                ruins = [x for x in lista if x.get("falta") or not tem(x)]
                if ruins:
                    s.append((chave_lista, "%d de %d %s sem dado: %s" % (len(ruins), len(lista), nome,
                              "; ".join(sorted({str(x.get("falta") or "abriu e nada foi lido") for x in ruins}))[:300])))
            sem = [x for chave_lista in ("paineis", "cupons") for x in v.get(chave_lista) or [] if not x.get("falta") and tem(x) and "desempenho_30d" in x and not x.get("desempenho_30d")]
            if sem:
                s.append(("desempenho_30d", "o desempenho em 30 dias de %d painel(eis) nao foi lido com certeza; nenhum numero gravado" % len(sem)))
            curtos = [x for x in v.get("paineis") or [] if numero(pegar(x, "itens.selecionados")) > len(pegar(x, "itens.itens") or [])]
            if curtos:
                s.append(("itens", "%d painel(eis) do Hits com menos itens lidos que selecionados: %s" % (len(curtos),
                          "; ".join("%s (%d de %d)" % (x.get("nome"), len(pegar(x, "itens.itens") or []), numero(pegar(x, "itens.selecionados"))) for x in curtos)[:300])))
            if v.get("tem_hits") and not numero(v.get("ativas_vistas")):
                s.append(("ativas_vistas", "a pagina do Hits abriu e nenhuma linha de promocao foi vista"))
            if numero(v.get("lidas")) < esperado and not any(x[0] == "paineis" for x in s):
                s.append(("paineis", "abriu %s de %s promocoes ativas que cabiam no teto%s" % (v.get("lidas"), esperado,
                          ": " + v["interrompido"] if v.get("interrompido") else "")))
        if p[-1] == "super":
            primeira = not any(presente(c, chave) for c in anteriores)
            for campo in ("nivel_atual", "indicadores_na_tela"):
                vazio(campo, primeira or vinha_antes(anteriores, chave, campo),
                      "primeira coleta e este dado do Super nao veio" if primeira else "a coleta anterior trazia este dado do Super")
        if p[-1] == "promocoes":
            vazio("catalogo", True, "catalogo de promocoes vazio")
            vazio("resumo.dados", True, "resumo de promocoes vazio")
        if p[-1] == "campanha_inteligente":
            linhas = v.get("perguntas_e_respostas") or []
            duvidas = [i for i, l in enumerate(linhas) if str(l).endswith("?")]
            sem = [i for i in duvidas if i + 1 >= len(linhas) or str(linhas[i + 1]).endswith("?")]
            fechadas = numero(v.get("perguntas_recusadas"))  # a trava nao abre: sem resposta por regra, nao por defeito
            if len(sem) > fechadas or (numero(v.get("perguntas_frequentes")) > len(duvidas)):
                s.append(("perguntas_e_respostas", "duvidas sem resposta: %d de %d na tela; botoes recusados: %d"
                          % (len(sem), len(duvidas), numero(v.get("perguntas_recusadas")))))
            vazio("perguntas_e_respostas", bool(v.get("participando")), "loja participa da campanha e nenhuma duvida foi lida")
            vazio("historico", bool(v.get("participando")), "loja participa da campanha e o historico veio vazio")
            vazio("resumo.dados", bool(v.get("participando")), "loja participa da campanha e o resumo veio vazio")
        if p[-1] == "anuncios" and not v.get("sem_anuncio_ativo"):
            vazio("atividades.linhas", True, "anuncio ativo e lista de atividades vazia")
        if p[-1] == "relatorios":
            vazio("cartoes_na_tela", True, "nenhum cartao de relatorio lido")
    return s


# ---------------------------------------------------------------- ficha da loja (loja.json)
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


def cmd_loja(argv):
    a = argparse.ArgumentParser(prog="juntar.py loja")
    a.add_argument("arquivos", nargs="*")
    a.add_argument("--caminho", required=True, help="modelo do caminho, com <Nome da loja> - <Cidade>")
    a.add_argument("--loja", required=True)
    a.add_argument("--cidade", default="")
    a.add_argument("--coleta", help="numero da coleta, para ler o codigo da loja que o leitor escreveu na pagina")
    a.add_argument("--outra-loja", action="store_true", help="o dono respondeu que e outra loja, diferente da de outra cidade")
    a.add_argument("--mesma-loja", metavar="PASTA", help="o dono respondeu que e a loja desta pasta")
    a.add_argument("--codigo", help="numero ID da loja aberta, respondido pelo dono")
    a.add_argument("--dita", help="nome da loja que o dono disse ao iniciar")
    a.add_argument("--unica", metavar="PASTA", help="o dono respondeu que a conta tem uma loja so com esse nome, a desta pasta")
    o = a.parse_intermixed_args(argv)
    marca = "<Nome da loja> - <Cidade>"
    if marca not in o.caminho:
        sys.exit('O --caminho precisa ter o trecho "%s".' % marca)
    raiz, sufixo = o.caminho.split(marca, 1)
    raiz, sufixo = raiz.rstrip("/\\") or ".", sufixo.lstrip("/\\")
    id_portal, cidade_digitada, repetidos, cidades_repetidas = "", o.cidade, 0, []
    if o.codigo is not None and not re.fullmatch(r"\d{5,10}", o.codigo.strip()):
        parar("o codigo da loja tem de 5 a 10 numeros. Nada foi gravado.")
    if o.coleta:
        bons = ler_blocos(o.coleta, o.arquivos)[0]
        lida = so_o_esperado("identidade_da_loja", bons.get("identidade_da_loja") or {})
        id_portal = lida.get("id_no_portal") or ""
        o.cidade = o.cidade or str(lida.get("cidade") or "").title()  # a janela escreve a cidade em maiusculas
        repetidos, cidades_repetidas = lida.get("cartoes_com_esse_nome") or 0, lida.get("cidades_com_esse_nome") or []
    id_portal = (o.codigo or "").strip() or id_portal
    base = (["loja", "--caminho", o.caminho, "--loja", o.loja] + (["--coleta", o.coleta] if o.coleta else [])
            + (["--outra-loja"] if o.outra_loja else []) + (["--mesma-loja", o.mesma_loja] if o.mesma_loja else [])
            + (["--unica", o.unica] if o.unica else []))
    pastas = sorted(p for p in glob.glob(os.path.join(glob.escape(raiz), "*")) if os.path.isdir(p))
    fichas = [ficha_da_pasta(p, sufixo) for p in pastas]
    mesmas = [f for f in fichas if norm(o.loja) in [norm(n) for n in f.get("_nomes_portal") or [] if n]]
    so_uma = os.path.basename(mesmas[0]["_pasta"]) if len(mesmas) == 1 and repetidos <= 1 else None
    if o.unica and o.unica != so_uma:
        parar('a pasta "%s" nao e a unica loja com esse nome. Nada foi gravado.' % o.unica)
    ditas = (["--cidade", cidade_digitada] if cidade_digitada else []) + (["--codigo", o.codigo] if o.codigo else [])
    if o.dita and not (norm(o.dita) in norm(o.loja) or norm(o.loja) in norm(o.dita)):
        print('PARE: o dono pediu a loja "%s" e a loja aberta e "%s". Nada foi gravado.' % (o.dita, o.loja))
        print('PERGUNTAR AO DONO, uma vez: "Voce pediu a loja %s, mas a aberta e %s. Coleto a %s?"' % (o.dita, o.loja, o.loja))
        print("SE o dono disser que sim: " + comando(*(base + ditas + o.arquivos)))
        print("SE o dono quiser a outra: pedir que troque a loja na tela, recarregar a pagina e voltar ao Passo 3.")
        sys.exit(3)
    if not id_portal and not o.mesma_loja:
        com = lambda extra: comando(*(base + extra + (["--dita", o.dita] if o.dita else []) + o.arquivos))
        iguais = [c for c in cidades_repetidas if mesma_cidade(c, o.cidade)] if o.cidade else cidades_repetidas
        if repetidos > 1 and (not o.cidade or len(cidades_repetidas) < repetidos or len(iguais) != 1):
            print('PARE: a conta tem %d lojas com o nome "%s" e o codigo da loja aberta nao foi lido. Nada foi gravado.' % (repetidos, o.loja))
            print('PERGUNTAR AO DONO, uma vez: "Abra \'Trocar loja\' e me diga o numero ID que aparece na loja aberta. Qual e?"')
            print("COM A RESPOSTA, trocar CODIGO pelo numero: " + com((["--cidade", o.cidade] if o.cidade else []) + ["--codigo", "CODIGO"]))
            sys.exit(3)
        confirmada = so_uma and (o.unica or mesmas[0].get("unica_com_esse_nome"))  # o dono ja respondeu uma vez
        if not o.cidade and so_uma and not confirmada:
            print('PARE: nem o codigo nem a cidade da loja "%s" foram lidos. Nada foi gravado.' % o.loja)
            print('PERGUNTAR AO DONO, uma vez: "A sua conta tem uma loja so com o nome %s, a que esta na pasta %s?"' % (o.loja, so_uma))
            print("SE o dono disser que sim: " + com(["--unica", so_uma]))
            print("SE o dono disser que nao, perguntar a cidade da loja aberta e trocar CIDADE pelo nome dela: " + com(["--cidade", "CIDADE"]))
            sys.exit(3)
        if not o.cidade and not confirmada:
            print('PARE: nem o codigo nem a cidade da loja "%s" foram lidos. Nada foi gravado.' % o.loja)
            print('PERGUNTAR AO DONO, uma vez: "Em qual cidade fica a loja aberta agora?"')
            print("COM A RESPOSTA, trocar CIDADE pelo nome da cidade: " + com(["--cidade", "CIDADE"]))
            sys.exit(3)
    if o.mesma_loja:
        ficha = next((f for f in fichas if os.path.basename(f["_pasta"]) == o.mesma_loja), None)
        if ficha is None:
            parar('nao existe a pasta "%s".' % o.mesma_loja)
        campo = "resposta do dono"
        completar_ficha(ficha["_pasta"], ficha, nome_no_portal=o.loja)
        if o.cidade:  # o dono confirmou: vale a cidade como a tela escreve, para nao perguntar de novo
            c = os.path.join(ficha["_pasta"], "loja.json")
            salvar(c, dict(json_ou_nada(c), cidade=o.cidade, atualizado_em=str(agora().date())))
    else:
        ficha, campo = procurar_ficha(fichas, id_portal, o.loja, o.cidade, o.outra_loja)
        if ficha is None and campo:
            repetir = lambda extras: comando(*(["loja", "--caminho", o.caminho, "--loja", o.loja]
                                               + (["--codigo", o.codigo] if o.codigo else [])
                                               + ([] if "--cidade" in extras or not cidade_digitada else ["--cidade", cidade_digitada])
                                               + (["--coleta", o.coleta] if o.coleta else []) + extras + o.arquivos))
            duvida_da_loja(campo, o.cidade, repetir)
        # nomes repetidos e pasta antiga sem o numero: so o dono sabe se e a mesma loja
        if ficha and campo != "id_no_portal" and not ficha.get("id_no_portal") and ((id_portal and (repetidos > 1 or o.codigo)) or (repetidos > 1 and not ficha.get("cidade"))):
            if o.outra_loja:
                ficha, campo = None, None
            else:
                pasta_antiga = os.path.basename(ficha["_pasta"])
                print('PARE: a pasta "%s" guarda uma loja com esse nome e sem o numero ID. Nada foi gravado.' % pasta_antiga)
                aberta = "de ID %s" % id_portal if id_portal else "em %s" % o.cidade
                print('PERGUNTAR AO DONO, uma vez: "A loja aberta agora, %s, e a mesma que esta guardada na pasta %s?"' % (aberta, pasta_antiga))
                print("SE o dono disser que sim: " + comando(*(base + ditas + ["--mesma-loja", pasta_antiga] + o.arquivos)))
                print("SE o dono disser que e outra loja: " + comando(*(base + ditas + ["--outra-loja"] + o.arquivos)))
                sys.exit(3)
    if ficha:
        pasta = ficha["_pasta"]
        como = "pasta que ja existe, achada por %s%s" % (campo, " (pasta sem loja.json: reconhecida pelos dados dentro dela)" if ficha["_sem_ficha"] else "")
    else:
        nome = o.loja + (" - " + o.cidade if o.cidade else "")
        nome = " ".join(re.sub(r'[\\/:*?"<>|\x00-\x1f]+', " ", nome).split()).strip(". ") or "Loja"
        pasta, n = os.path.join(raiz, nome), 1
        while os.path.exists(os.path.join(pasta, "loja.json")) or os.path.exists(os.path.join(pasta, sufixo)):
            n += 1  # pasta de outra loja com o mesmo nome
            pasta = os.path.join(raiz, "%s (%d)" % (nome, n))
        ficha, como = {}, "pasta nova"
    historico = os.path.join(pasta, sufixo)
    os.makedirs(os.path.dirname(historico), exist_ok=True)
    gravada = completar_ficha(pasta, ficha, id_no_portal=id_portal, nome_no_portal=o.loja,
                              cidade=o.cidade)
    if o.unica:
        salvar(os.path.join(pasta, "loja.json"), dict(gravada, unica_com_esse_nome=True))
    print("COMO ACHEI: " + como)
    if id_portal and gravada["id_no_portal"] != id_portal:
        print("AVISO: o codigo lido no portal difere do que esta na ficha. A ficha nao foi trocada.")
    print("CODIGO DA LOJA NO PORTAL: " + ("lido" if id_portal else "nao lido (ficha achada ou criada pelo nome)"))
    print("CIDADE: " + (gravada["cidade"] or "nao lida na tela; a pasta usa so o nome da loja"))
    print("PASTA: " + os.path.abspath(pasta))
    print("HISTORICO: " + os.path.abspath(historico))
    if o.coleta:
        print("PROXIMO: " + comando("plano", o.coleta, os.path.abspath(historico), "--loja", o.loja,
                                    *(["--cidade", o.cidade] if o.cidade else [])))


def cmd_lojas(argv):
    a = argparse.ArgumentParser(prog="juntar.py lojas")
    a.add_argument("--caminho", required=True)
    a.add_argument("--so", help="nome da loja que o dono disse ao iniciar")
    a.add_argument("--topo", help="nome que o topo do portal mostra, quando a tela nao pede a escolha")
    o = a.parse_args(argv)
    marca = "<Nome da loja> - <Cidade>"
    if marca not in o.caminho:
        sys.exit('O --caminho precisa ter o trecho "%s".' % marca)
    raiz, sufixo = o.caminho.split(marca, 1)
    raiz, sufixo = raiz.rstrip("/\\") or ".", sufixo.lstrip("/\\")
    lojas = []
    for pasta in sorted(p for p in glob.glob(os.path.join(glob.escape(raiz), "*")) if os.path.isdir(p)):
        f = ficha_da_pasta(pasta, sufixo)
        nomes = [n for n in f.get("_nomes_portal") or [] if n]
        if o.so and norm(o.so) not in [norm(n) for n in nomes + [f.get("nome_no_app"), f.get("nome_do_negocio")] if n]:
            continue
        for n in nomes:
            lojas.append({"nome": n, "cidade": sorted(partes_da_cidade(f.get("cidade"))[0]), "pasta": os.path.basename(pasta),
                          "id": f.get("id_no_portal") or ""})
    cadastradas = len(lojas)
    print("LOJAS CADASTRADAS: %d" % cadastradas)
    for l in lojas:
        print("- %s | %s | pasta %s" % (l["nome"], " / ".join(l["cidade"]) or "sem cidade", l["pasta"]))
    if o.so and not lojas:  # loja dita e sem ficha: vale o nome dito; o leitor so escolhe com um unico cartao
        lojas = [{"nome": o.so.strip(), "cidade": [], "id": "", "dita": True}]
    if o.topo:
        alvo = [norm(o.so)] if o.so else []
        alvo += [norm(l["nome"]) for l in lojas]
        if norm(o.topo) in alvo or not (o.so or len(lojas) == 1):
            print("CHAMADA: nao precisa (seguir com a loja do topo)")
            return
    if lojas:
        chamar = [dict({"nome": l["nome"], "cidade": l["cidade"]}, **({"id": l["id"]} if re.fullmatch(r"\d{5,10}", str(l["id"])) else {}),
                       **({"dita": True} if l.get("dita") else {})) for l in lojas]
        topo = ", %s" % json.dumps({"topo": o.topo}, ensure_ascii=False) if o.topo else ""
        print("CHAMADA: await RFB.escolherLoja(%s%s)" % (json.dumps(chamar, ensure_ascii=False), topo))
    else:
        print("CHAMADA: nenhuma (o dono escolhe a loja)")


# ---------------------------------------------------------------- plano da rodada
def tem_dado(c):
    return any(any(b in no for b in POR_PERIODO) for no in (c.get("periodos") or {}).values()) or bool(c.get("janela_fixa"))


def bloco_bom(coletas, chave):
    return any(presente(c, chave) is not None and not suspeitas(c, chave, coletas[:i]) for i, c in enumerate(coletas))


def nao_oferecido(coletas, rot):
    """Mes que o portal ja nao ofereceu, em leitura feita pelo menos 7 dias depois de o mes fechar."""
    fim = dia_iso(janela(periodo_de(rot), agora().date())[1])
    for c in coletas:
        quando = dia_iso(c.get("coletado_em"))
        for chave, f in (c.get("falhas") or {}).items():
            if chave.startswith("periodos.%s." % rot) and f.get("codigo") == "nao_oferecido" and quando and (quando - fim).days >= 7:
                return True
    return False


def montar_plano(anteriores, hoje, extras):
    primeira = not anteriores
    passos, janelas = [], {}

    def passo(texto, blocos, seg, motivo):
        passos.append({"chamada": texto, "blocos": blocos, "segundos": seg, "motivo": motivo})

    for n in (30, 7):
        janelas["%dd" % n] = janela(n, hoje)
        for b in POR_PERIODO:
            passo(chamada(CHAMADA_DO_BLOCO.get(b, b), n), ["periodos.%dd.%s" % (n, b)], SEGUNDOS[b], "toda rodada")
    for nome, bloco, seg in TELAS:
        passo(chamada(nome), ["janela_fixa." + bloco], seg, "toda rodada")

    pedidos = []  # (periodo, abas, motivo)
    if primeira:
        pedidos.append((90, CURTO, "primeira coleta"))
    elif not all(bloco_bom(anteriores, "periodos.90d." + b) for b in CURTO):
        pedidos.append((90, CURTO, "90 dias ainda nao saiu inteiro em nenhuma coleta"))
    for mes in meses_fechados(hoje):
        rot = "mes_" + mes
        faltando = [b for b in CURTO if not bloco_bom(anteriores, "periodos.%s.%s" % (rot, b))]
        if faltando and not nao_oferecido(anteriores, rot):
            pedidos.append(("mes:" + mes, faltando, "primeira coleta" if primeira else "mes fechado que falta no historico"))
    for p in extras:
        if rotulo(p) not in [rotulo(x[0]) for x in pedidos] and rotulo(p) not in janelas:
            pedidos.append((p, CURTO, "pedido do dono"))
    for p, abas, motivo in pedidos:
        rot = rotulo(p)
        janelas[rot] = janela(p, hoje)
        texto = chamada("periodoExtra", p) if abas == CURTO else chamada("periodoExtra", p, list(abas))
        passo(texto, ["periodos.%s.%s" % (rot, b) for b in abas], min(160, 30 + 22 * len(abas)), motivo)

    passo(chamada("conferirTela"), ["conferencia_tela"], 35, "toda rodada")
    passo(chamada("filtroNormal"), ["filtro_devolvido"], 35, "toda rodada")
    return {"rodada": "primeira" if primeira else "semanal", "hoje": str(hoje), "janelas": janelas, "passos": passos}


def ler_extras(texto, hoje):
    saida = []
    for t in filter(None, (x.strip() for x in (texto or "").split(","))):
        if t == "ontem":
            saida.append(t)
        elif re.fullmatch(r"mes:\d{4}-(0[1-9]|1[0-2])", t):
            if t[4:] >= str(hoje)[:7]:
                sys.exit("Periodo extra invalido: %s ainda nao e mes fechado" % t)
            saida.append(t)
        elif re.fullmatch(r"\d{1,2}", t) and 1 < int(t) <= 90 and int(t) not in (7, 30):
            saida.append(int(t))
        elif t not in ("7", "30"):
            sys.exit("Periodo extra invalido: %s (use 3, 14, 90, ontem ou mes:AAAA-MM)" % t)
    return saida


def comando(*args):
    """Comando pronto para o terminal. Cada pedaco vai protegido: nome de loja com aspas ou $( ) nao executa nada."""
    return " ".join(shlex.quote(str(a)) for a in ("python3", os.path.abspath(__file__)) + args)


def em_palavras(rot):
    if rot.startswith("mes_"):
        return "mes %s/%s" % (rot[9:11], rot[4:8])
    return rot if rot == "ontem" else "ultimos %s dias" % rot[:-1]


def cmd_plano(argv):
    a = argparse.ArgumentParser(prog="juntar.py plano")
    a.add_argument("coleta_id")
    a.add_argument("historico")
    a.add_argument("--loja", required=True)
    a.add_argument("--cidade", default="")
    a.add_argument("--extras", default="", help="so quando o dono pede ao iniciar: 3,14,ontem,mes:AAAA-MM")
    a.add_argument("--hoje", help="AAAA-MM-DD, so para teste")
    o = a.parse_args(argv)
    hist = carregar(o.historico)
    coleta = abrir_coleta(hist, o.coleta_id, o.loja)
    anteriores = [c for c in da_loja(hist, o.loja, menos=coleta) if tem_dado(c)]
    hoje = date.fromisoformat(o.hoje) if o.hoje else agora().date()
    if o.cidade:
        coleta["cidade"] = o.cidade
    retomada = "plano" in coleta
    if not retomada:
        coleta["plano"] = montar_plano(anteriores, hoje, ler_extras(o.extras, hoje))
    salvar(o.historico, hist)
    plano = coleta["plano"]
    feito = lambda p: all(presente(coleta, b) is not None or b in (coleta.get("falhas") or {}) for b in p["blocos"])
    resta = [p for p in plano["passos"] if not feito(p)]
    de_filtro = lambda p: p["blocos"] == ["filtro_devolvido"]
    if retomada and any(not de_filtro(p) for p in resta):  # outro passo vai mexer em filtro: devolver de novo no fim
        invalidar_filtro(coleta)
        salvar(o.historico, hist)
        resta += [p for p in plano["passos"] if de_filtro(p) and p not in resta]
    minutos = max(5, int(5 * round((sum(p["segundos"] for p in resta) + 90) / 300.0)))
    historico = os.path.abspath(o.historico)
    extras = [r for r in plano["janelas"] if r not in ("30d", "7d")]
    print("PLANO DA COLETA %s - loja %s" % (o.coleta_id, o.loja))
    if plano["rodada"] == "primeira":
        print("RODADA: PRIMEIRA (sem coleta anterior desta loja no historico)")
    else:
        ultima = anteriores[-1].get("coletado_em", "?")[:10] if anteriores else "?"
        print("RODADA: SEMANAL (ultima coleta anterior: %s)" % ultima)
    print('DIZER AO DONO: "Vou ler, so olhando, os numeros da loja %s no Portal do Parceiro: 30 e 7 dias, '
          'as telas de inicio, Super, avaliacoes, clientes, promocoes, anuncios, acoes preventivas e relatorios%s. '
          'Gravo em %s. Leva cerca de %d minutos (estimativa). Nao mudo nada na conta."'
          % (o.loja, ", e tambem " + ", ".join(map(em_palavras, extras)) if extras else "", historico, minutos))
    if retomada:
        print("RETOMADA: o plano ja existia. Executar so as linhas marcadas com [falta].")
    print("PARA CADA LINHA, NA ORDEM:")
    print("  1. executar a chamada no navegador; enquanto a resposta comecar com RODANDO, executar: await RFB.esperar()")
    print("  2. resposta PRONTO ou FALHOU: ler o texto da pagina")
    print("  3. gravar: " + comando(o.coleta_id, historico, "--loja", o.loja))
    for n, p in enumerate(plano["passos"], 1):
        print("  [%s] %2d. %s   # %s" % ("falta" if p in resta else "feito", n, p["chamada"], p["motivo"]))
    print("PARA DESISTIR DE UMA LINHA (trocar N pelo numero dela e MOTIVO por tempo, navegador, leitura ou nao_executado):")
    print("  " + comando("falta", o.coleta_id, historico, "--loja", o.loja, "--passo", "N", "--porque", "MOTIVO"))
    print("DEPOIS DA ULTIMA LINHA: " + comando("conferir", o.coleta_id, historico, "--loja", o.loja))


def invalidar_filtro(coleta):
    """O que foi devolvido antes deste momento nao vale mais: algum passo vai mexer em filtro de novo."""
    quando = pegar(coleta, "filtro_devolvido.quando") or 0
    coleta["filtro_vale_depois_de"] = max(quando, coleta.get("filtro_vale_depois_de", 0))


PORQUE = {"tempo": "o passo passou do tempo limite do Passo 6 mesmo depois de recarregar a pagina",
          "navegador": "o navegador deu erro nas 3 tentativas",
          "leitura": "o texto da pagina veio cortado ou incompleto duas vezes",
          "nao_executado": "a linha nao foi executada nesta rodada"}


def cmd_falta(argv):
    a = argparse.ArgumentParser(prog="juntar.py falta")
    a.add_argument("coleta_id")
    a.add_argument("historico")
    a.add_argument("--loja", required=True)
    a.add_argument("--passo", type=int, required=True)
    a.add_argument("--porque", choices=sorted(PORQUE), required=True)
    o = a.parse_args(argv)
    hist = carregar(o.historico)
    coleta = abrir_coleta(hist, o.coleta_id, o.loja)
    passos = pegar(coleta, "plano.passos") or []
    if not 1 <= o.passo <= len(passos):
        sys.exit("Nao existe a linha %s no plano." % o.passo)
    for b in passos[o.passo - 1]["blocos"]:
        if presente(coleta, b) is None:
            coleta.setdefault("falhas", {})[b] = {"codigo": "nao_executado" if o.porque == "nao_executado" else "desistiu", "texto": PORQUE[o.porque]}
    salvar(o.historico, hist)
    print("motivo gravado para a linha %d: %s. Seguir para a proxima linha." % (o.passo, passos[o.passo - 1]["chamada"]))


def cmd_leitor(argv):
    argparse.ArgumentParser(prog="juntar.py leitor").parse_args(argv)
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "leitor-ifood.js")
    with open(caminho, "rb") as f:
        print("ARQUIVO: " + caminho)
        print("SOMA: " + hashlib.sha256(f.read()).hexdigest())


# ---------------------------------------------------------------- gravar
def cmd_gravar(argv):
    a = argparse.ArgumentParser(prog="juntar.py")
    a.add_argument("coleta_id")
    a.add_argument("historico")
    a.add_argument("arquivos", nargs="*")
    a.add_argument("--loja", required=True)
    a.add_argument("--indisponivel", action="append", default=[], metavar="DADO|PERIODO|CAUSA")
    o = a.parse_intermixed_args(argv)

    bons, recusas, erros = ler_blocos(o.coleta_id, o.arquivos)
    if not bons and not recusas and not erros and not o.indisponivel:
        sys.exit("Nenhum bloco da coleta " + o.coleta_id + " foi encontrado.")

    hist = carregar(o.historico)
    coleta = abrir_coleta(hist, o.coleta_id, o.loja)
    for chave, valor in bons.items():
        valor = so_o_esperado(chave, valor)
        no = coleta
        *caminho, ultimo = chave.split(".")
        for k in caminho:
            no = no.setdefault(k, {})
        if ultimo == "campanha_inteligente" and isinstance(no.get(ultimo), dict) and isinstance(valor, dict):  # o detalhe dos itens vem em bloco proprio
            antes = no[ultimo].get("detalhes_dos_itens")
            if antes is not None:
                valor.setdefault("detalhes_dos_itens", antes)
        no[ultimo] = valor
        if ultimo == "vendas" and isinstance(valor, dict) and valor.get("inicio"):
            no["inicio"], no["fim"] = valor["inicio"], valor.get("fim")
        elif caminho[:1] == ["periodos"] and "inicio" not in no:
            datas = pegar(coleta, "plano.janelas") or {}
            if caminho[1] in datas:
                no["inicio"], no["fim"] = datas[caminho[1]]
        coleta.get("falhas", {}).pop(chave, None)
    for chave, falha in recusas.items():
        if presente(coleta, chave) is None:  # recusa nunca apaga dado ja gravado
            coleta.setdefault("falhas", {})[chave] = limpar(falha)

    for texto in o.indisponivel:
        dado, periodo, motivo = (texto.split("|", 2) + ["", ""])[:3]
        if not motivo:
            sys.exit("Falta a causa em: " + texto)
        item = {"dado": dado, "periodo": periodo, "motivo": motivo}
        if item not in coleta["indisponiveis"]:
            coleta["indisponiveis"].append(item)

    salvar(o.historico, hist)
    print("gravado: %d blocos, %d coletas no arquivo" % (len(bons), len(hist["coletas"])))
    print("blocos: " + ", ".join(sorted(bons)))
    if recusas:
        print("recusados pelo leitor (motivo escrito no historico): " + ", ".join(sorted(recusas)))
    if "plano" in coleta:
        esperados = [b for p in coleta["plano"]["passos"] for b in p["blocos"]]
    else:
        esperados = ["periodos.%s.%s" % (p, b) for p in ("30d", "7d") for b in POR_PERIODO]
        esperados += ["janela_fixa." + b for b in FIXAS]
    faltam = [b for b in esperados if presente(coleta, b) is None]
    print("faltam: " + (", ".join(faltam) or "nenhum bloco"))
    for x in erros:
        print("FALHA " + x)
    sys.exit(1 if erros else 0)


# ---------------------------------------------------------------- cruzamento 7 x 30
SERIES = [  # nome, caminho dentro do periodo, colunas comparadas
    ("vendas", "vendas.serie_de_vendas", [(1, "vendas")]),
    ("cancelamentos", "operacao.serie_cancelamentos", [(1, "cancelamentos")]),
    ("chamados", "operacao.serie_chamados", [(1, "chamados")]),
    ("pedidos_por_dia", "marketing.clientes_por_pedido", [(1, "total"), (2, "com_promocao"), (3, "sem_promocao")]),
] + [(n, "marketing." + n, [(2, "com_promocao")]) for n in ("clientes_unicos", "clientes_recuperados")
] + [("anuncios_por_dia", "anuncios.resumo.por_dia", [(1, "gasto"), (2, "cliques"), (3, "impressoes"), (4, "vendas"), (5, "pedidos")])
] + [("anuncios_clientes_" + k, "anuncios.clientes.por_data." + k, [(1, "clientes")]) for k in ("all", "new", "active", "churn")]
SOMAVEIS = ("vendas", "cancelamentos", "chamados")  # contagens. Porcentagem e cliente unico nunca se somam


def em_semanas(serie):
    d = [dia_iso(r[0]) for r in serie]
    return len(d) > 1 and all(d) and all((b - a).days == 7 for a, b in zip(d, d[1:]))


def difere(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) > 0.011
    return a != b


def cruzar(hist, coleta):
    longo, curto = pegar(coleta, "periodos.30d") or {}, pegar(coleta, "periodos.7d") or {}
    mesma = []
    for nome, caminho, colunas in SERIES:
        x, y = pegar(longo, caminho), pegar(curto, caminho)
        if not x and not y:
            continue
        r = {"serie": nome, "comparados": 0, "divergencias": []}
        mesma.append(r)
        if not x or not y:
            r["nao_comparado"] = "a serie so veio em um dos dois periodos"
            continue
        if caminho.startswith("anuncios."):  # o dia de hoje ainda esta andando: nao compara
            hoje = {str(pegar(longo, "anuncios.fim")), str(pegar(curto, "anuncios.fim"))}
            x, y = [l for l in x if l[0] not in hoje], [l for l in y if l[0] not in hoje]
        if em_semanas(x) and not em_semanas(y):
            r["modo"] = "semana dos 30 dias contra a soma dos dias dos 7"
            por_dia = {dia_iso(l[0]): l for l in y}
            inicios = [dia_iso(l[0]) for l in x]
            for k, linha in enumerate(x):
                fim = inicios[k + 1] - timedelta(1) if k + 1 < len(x) else dia_iso(longo.get("fim"))
                dias = intervalo(inicios[k], fim)
                if not dias or any(d not in por_dia for d in dias):
                    continue
                for i, col in colunas:
                    soma = sum(numero(por_dia[d][i]) for d in dias)
                    r["comparados"] += 1
                    if difere(linha[i], soma):
                        r["divergencias"].append({"dia": "%s a %s" % (inicios[k], fim), "coluna": col, "no_30d": linha[i], "no_7d": soma})
        else:
            r["modo"] = "dia a dia"
            por_dia = {l[0]: l for l in x}
            if all(dia_iso(l[0]) for l in x + y):  # dia dos 7 dias que so um dos dois periodos trouxe
                janela_curta = set(map(str, intervalo(curto.get("inicio"), curto.get("fim"))))
                a30, a7 = set(por_dia) & janela_curta, {l[0] for l in y} & janela_curta
                if a30 ^ a7:
                    r["dia_so_em_um"] = {"falta_no_de_7": sorted(a30 - a7), "falta_no_de_30": sorted(a7 - a30)}
            for linha in y:
                if linha[0] not in por_dia:
                    continue
                for i, col in colunas:
                    r["comparados"] += 1
                    if difere(por_dia[linha[0]][i], linha[i]):
                        r["divergencias"].append({"dia": linha[0], "coluna": col, "no_30d": por_dia[linha[0]][i], "no_7d": linha[i]})
        if not r["comparados"]:
            r["nao_comparado"] = "nenhum dia em comum"
    a, b = pegar(longo, "clientes.perfil"), pegar(curto, "clientes.perfil")
    if a and b:
        mesma.append({"serie": "perfil_de_clientes", "modo": "nao muda com o periodo", "comparados": len(b),
                      "divergencias": [{"coluna": k, "no_30d": a.get(k), "no_7d": b[k]} for k in b if a.get(k) != b[k]]})

    # soma das semanas guardadas contra um periodo maior
    ate_aqui = hist["coletas"][: next(i for i, c in enumerate(hist["coletas"]) if c is coleta) + 1]
    somas = []
    for nome, caminho, _ in (s for s in SERIES if s[0] in SOMAVEIS):
        mapa = {}
        for c in ate_aqui:
            semana = pegar(c, "periodos.7d") or {}
            serie = pegar(semana, caminho)
            if norm(c.get("loja")) != norm(coleta.get("loja")) or not serie or em_semanas(serie):
                continue
            validos = set(intervalo(semana.get("inicio"), semana.get("fim")))
            for linha in serie:
                if dia_iso(linha[0]) in validos:
                    mapa[dia_iso(linha[0])] = numero(linha[1])  # a leitura mais nova vence
        for rot, no in (coleta.get("periodos") or {}).items():
            dias, serie = intervalo(no.get("inicio"), no.get("fim")), pegar(no, caminho)
            total = pegar(no, "vendas.vendas") if nome == "vendas" else (sum(numero(l[1]) for l in serie) if serie else None)
            if rot == "7d" or len(dias) <= 7 or total is None or not mapa:
                continue
            cobertos = sum(d in mapa for d in dias)
            r = {"numero": nome, "periodo": rot, "dias": len(dias), "dias_cobertos": cobertos, "no_periodo": total}
            if cobertos < len(dias):
                r["situacao"] = "semanas insuficientes"
            else:
                r["soma_das_semanas"] = sum(mapa[d] for d in dias)
                r["situacao"] = "diverge" if difere(r["soma_das_semanas"], total) else "bate"
            somas.append(r)
    return {"mesma_coleta": mesma, "semanas_somadas": somas,
            "comparados": sum(r["comparados"] for r in mesma) + sum(r["situacao"] != "semanas insuficientes" for r in somas),
            "divergencias": sum(len(r["divergencias"]) for r in mesma) + sum(r["situacao"] == "diverge" for r in somas)}


# ---------------------------------------------------------------- conferencia com a tela
def reais(v):
    return "R$" + "{:,.2f}".format(v).replace(",", "_").replace(".", ",").replace("_", ".")


def contra_a_tela(coleta):
    t = coleta.get("conferencia_tela")
    if not t:
        return []
    retorno = next((r.get("valor") for r in pegar(coleta, "periodos.30d.marketing.resumo") or [] if "retorno" in norm(r.get("dado"))), None)
    saida = []
    for nome, v, lista in (("valor das vendas em 30 dias", pegar(coleta, "periodos.30d.vendas.valor_total"), "vendas_reais_na_tela"),
                           ("retorno das promocoes em 30 dias", retorno, "marketing_reais_na_tela")):
        if isinstance(v, (int, float)):
            saida.append({"numero": nome, "no_arquivo": reais(v), "na_tela": reais(v) in (t.get(lista) or [])})
    return saida


# ---------------------------------------------------------------- motivos das faltas, escritos pelo programa
def motivo_da_recusa(f):
    texto = f.get("texto", "")
    if f.get("codigo") == "nao_existe":
        return "a tela ou o quadro nao existe nesta loja. Prova: " + texto
    if f.get("codigo") == "nao_oferecido":
        return "o portal nao ofereceu este mes no filtro. Prova: " + texto
    if f.get("codigo") == "nao_executado":
        return "passo nao executado: " + texto
    if f.get("codigo") == "desistiu":
        return "o agente desistiu do passo depois do limite: " + texto
    return "o leitor tentou %s vezes e recusou. Prova: %s" % (f.get("tentativas", 2), texto)


def faltas_do_programa(coleta, esperados, final, antes=()):
    saida = []

    def falta(dado, periodo, motivo):
        saida.append({"dado": dado, "periodo": periodo, "motivo": motivo, "origem": "programa"})

    for chave in esperados:
        if presente(coleta, chave) is not None:
            continue
        p = chave.split(".")
        dado, periodo = (p[2], p[1]) if p[0] == "periodos" else (".".join(p[1:]) or p[0], "janela fixa")
        f = (coleta.get("falhas") or {}).get(chave)
        if f:
            falta(dado, periodo, motivo_da_recusa(f))
        elif final:
            falta(dado, periodo, "o passo nao gravou bloco nem recusa: a leitura foi interrompida ou o texto da pagina nao chegou ao programa. Causa nao apurada.")
    for chave in esperados:
        for campo, visto in suspeitas(coleta, chave, antes):
            if final:
                p = chave.split(".")
                falta("%s.%s" % (".".join(p[2:] if p[0] == "periodos" else p[1:]), campo),
                      p[1] if p[0] == "periodos" else "janela fixa",
                      "dado suspeito: %s. Nao usar este campo." % visto)

    for r in ("30d", "7d"):
        sem = pegar(coleta, "periodos.%s.marketing_graficos.nao_lidos" % r)
        if sem:
            falta("graficos do marketing: " + "; ".join(sem), r, "a opcao nao foi achada na secao, ou o toque nao trouxe consulta nova")
    for r in ("30d", "7d"):
        sem = pegar(coleta, "periodos.%s.logistica.servicos_nao_lidos" % r)
        if sem:
            falta("logistica por servico: " + "; ".join(sem), r, "o filtro de servico nao trouxe a consulta deste servico")
    if pegar(coleta, "janela_fixa.entrega.so_o_metodo_aberto"):
        falta("frete e tempo do outro metodo de entrega", "janela fixa", "o leitor le o metodo que a tela abre e nao toca no seletor propria ou parceira")
    fechadas = numero(pegar(coleta, "janela_fixa.campanha_inteligente.perguntas_recusadas"))
    if fechadas:
        falta("respostas de %d duvidas frequentes da Campanha Inteligente" % fechadas, "janela fixa",
              "falta esperada: por seguranca o leitor so abre pergunta informativa, sem verbo de acao; as outras ficam fechadas")
    desenho = pegar(coleta, "janela_fixa.super_semanal.formato_nao_reconhecido")
    if desenho:
        falta("cancelamentos por semana do Super", "janela fixa", "a lista veio sem data em formato reconhecido. Desenho dos campos (sem valores): %s" % json.dumps(desenho, ensure_ascii=False)[:600])
    sem = pegar(coleta, "janela_fixa.super_semanal.nao_lidas")
    if sem:
        falta("Super por semana: " + "; ".join(sem), "janela fixa", "a janela de detalhes nao trouxe a serie")
    p = pegar(coleta, "janela_fixa.paineis_de_promocao")
    if p:
        falta("configuracao, clientes novos e historico de promocoes fora do Hits e dos cupons da loja (campanha, frete, combos, sazonais)", "janela fixa",
              "o leitor abre os paineis do Hits e ate 3 cupons da loja")
        falta("promocoes inativas do Hits", "janela fixa", "so as ativas sao abertas, no maximo %s por rodada, com pausa, para nao disparar verificacao contra robo" % p.get("teto"))
        if numero(p.get("ativas_vistas")) >= numero(p.get("teto")) > 0:
            falta("promocoes ativas alem do teto", "janela fixa", "o teto de %s paineis foi atingido; as demais ativas nao foram abertas" % p.get("teto"))
    if presente(coleta, "janela_fixa.inicio") is not None and not pegar(coleta, "janela_fixa.inicio.acordos_de_atraso"):
        falta("quadro Acordos de atraso do Inicio", "janela fixa",
              "os quatro numeros do quadro nao foram lidos na tela. A operacao de 7 dias registra %s acordos."
              % pegar(coleta, "periodos.7d.operacao.acordos_de_atraso"))
    for r in ("30d", "7d"):
        a = pegar(coleta, "periodos.%s.anuncios" % r) or {}
        linhas = pegar(a, "resumo.por_dia")
        if linhas and a.get("fim") and a["fim"] not in [l[0] for l in linhas]:
            falta("anuncios.por_dia (linha de %s, o dia da coleta)" % a["fim"], r,
                  "a resposta do portal nao trouxe o dia ainda em andamento. Prova: a serie termina em %s. Usar os totais do resumo." % max(l[0] for l in linhas))
    falta("lista de avaliacoes e comentarios", "todos", "nunca coletar: e texto de cliente (regra da skill)")
    if pegar(coleta, "janela_fixa.relatorios"):
        falta("conteudo dos relatorios", "todos", "so sai exportando arquivo, e a coleta e so leitura. Prova: janela_fixa.relatorios guarda so o que aparece nos cartoes")

    periodos = coleta.get("periodos") or {}
    ativos = [r for r in ("30d", "7d") if pegar(periodos, r + ".anuncios.consumo_de_orcamento_hoje")]
    if ativos:
        falta("orcamento do anuncio por intervalo", ", ".join(ativos), "a secao Consumo de orcamento mostra so o dia e a semana. Prova: texto lido em anuncios.consumo_de_orcamento_hoje")
    for r in ("30d", "7d"):
        a = pegar(periodos, r + ".anuncios") or {}
        if a.get("sem_anuncio_ativo"):
            falta("resultado dos anuncios", r, "loja sem anuncio ativo. Prova: " + a.get("prova", ""))
        ruim = pegar(a, "resumo.por_dia_falha")
        if ruim:
            t = pegar(a, "resumo.nova_tentativa") or {}
            dias = ", ".join(ruim.get("dias_sem_linha") or [])
            outra = pegar(periodos, "30d.anuncios.resumo.por_dia") or []
            achadas = [l[0] for l in outra if r == "7d" and l[0] in (ruim.get("dias_sem_linha") or [])]
            dica = " A linha de %s existe na serie de 30 dias desta coleta." % ", ".join(achadas) if achadas else ""
            falta("anuncios.por_dia" + (" (linha de %s)" % dias if dias else ""), r,
                  "a resposta do portal trouxe dia repetido (%s) ou sem linha (%s). Nova tentativa: %s. Usar os totais do resumo."
                  % (", ".join(ruim.get("dias_repetidos") or []) or "nenhum", dias or "nenhum",
                     ("repetiu (a pagina pediu de novo: %s)" % ("sim" if t.get("a_pagina_pediu_de_novo") else "nao")) if t else "nao registrada") + dica)

    zerados = []
    for r in ("30d", "7d"):
        lg = pegar(periodos, r + ".logistica")
        com_dado = [o for o in pegar(lg or {}, "outros_servicos") or [] if pegar(o, "dados.totalDelayedCancelledOrders.totalOrders") or pegar(o, "dados.avgDeliveryTime.actualMin")]
        if lg and not com_dado and not pegar(lg, "totalDelayedCancelledOrders.totalOrders") and not pegar(lg, "avgDeliveryTime.actualMin"):
            zerados.append(r)
    if zerados:
        quem = next((pegar(periodos, r + ".clientes.area_de_entrega.entregue_por") for r in zerados
                     if pegar(periodos, r + ".clientes.area_de_entrega.entregue_por")), None)
        servico = pegar(periodos, zerados[0] + ".logistica.servico")
        prova = "a aba Logistica veio zerada (0 pedidos, 0 minutos) no servico %s" % servico
        if quem == "MERCHANT":
            falta("tempo de entrega e de preparo", ", ".join(zerados), "loja com entrega propria. Prova: clientes.area_de_entrega.entregue_por = MERCHANT e %s" % prova)
        else:
            falta("tempo de entrega e de preparo", ", ".join(zerados), "%s; entregue_por = %s. Causa nao provada." % (prova, quem or "nao lido"))

    extras = [r for r in periodos if r not in ("30d", "7d")]
    com = lambda b: [r for r in extras if b in periodos[r]]
    if com("cardapio"):
        falta("lista de itens e de complementos", ", ".join(com("cardapio")), "periodo extra e lido na forma curta: o leitor le so o funil")
    if com("marketing"):
        falta("resultado por promocao e clientes com promocao", ", ".join(com("marketing")), "periodo extra e lido na forma curta: o leitor le so o resumo de marketing")
    sem_tela = [r for r in extras if r == "90d" or r.startswith("mes_")]
    resto = [r for r in extras if r not in sem_tela]
    if sem_tela:
        falta("logistica", ", ".join(sem_tela), "a aba Logistica nao tem 90 dias nem mes fechado (portal lido em 26-11-2026)")
    if resto:
        falta("logistica", ", ".join(resto), "o leitor nao le a aba Logistica em periodo extra")
    if extras:
        falta("anuncios", ", ".join(extras), "o leitor le os anuncios so em 7 e 30 dias")
    for r, no in periodos.items():
        v = no.get("vendas")
        if not v:
            continue
        dias = intervalo(v.get("inicio"), v.get("fim"))
        semana = {d.weekday() for d in dias}
        for campo, nomes, quais in (("horarios_sex_a_dom", "sexta a domingo", {4, 5, 6}), ("horarios_seg_a_qui", "segunda a quinta", {0, 1, 2, 3})):
            if dias and not v.get(campo) and not semana & quais:
                falta("horarios de " + nomes, r, "o intervalo de %s a %s nao tem %s" % (dias[0], dias[-1], nomes))
        if len(dias) == 1 and not v.get("dias"):
            falta("vendas por dia da semana e melhor dia", r, "o periodo tem um dia so (%s) e o leitor devolveu nulo; nao conferido na tela" % dias[0])
    return saida


# ---------------------------------------------------------------- filtros do portal
def situacao_dos_filtros(coleta):
    """[(filtro, conferido, texto)]. So diz "devolvido" quando o leitor conferiu depois do ultimo passo que mexeu."""
    f = coleta.get("filtro_devolvido")
    f = f if isinstance(f, dict) else {}
    velho = "filtro_vale_depois_de" in coleta and not (f.get("quando") or 0) > coleta["filtro_vale_depois_de"]
    leu = lambda b: any(isinstance(x, dict) and not x.get("sem_anuncio_ativo") for x in
                        [pegar(coleta, "periodos.%s.%s" % (r, b)) for r in ("30d", "7d")])
    saida = []
    for chave, nome, usado in (("desempenho", "Desempenho", True), ("logistica", "Logistica", True), ("anuncios", "Anuncios", leu("anuncios")),
                               ("acoes_preventivas", "Acoes preventivas", presente(coleta, "janela_fixa.acoes_preventivas") is not None)):
        x = f.get(chave)
        x = x if isinstance(x, dict) else {}
        if velho:
            saida.append((nome, False, "NAO conferido: nao ha devolucao registrada depois do ultimo passo que mexeu no filtro"))
        elif x.get("conferido") is True:
            saida.append((nome, True, "devolvido e conferido (%s)" % x.get("estado", "")))
        elif not usado and not x.get("mexido"):
            saida.append((nome, True, "a coleta nao mexeu"))
        else:
            saida.append((nome, False, "NAO conferido: %s" % (x.get("estado") or "sem registro de devolucao")))
    return saida


# ---------------------------------------------------------------- ocorrencias (dado que nao bate com a tela)
TIPOS = "fora_da_tela tela_em_outra_medida tela_vazia resposta_do_portal mudanca_real defeito_nosso a_investigar".split()


def ocorrencias_da_coleta(hist, coleta, esperados, cruzamento, tela):
    saida, vistos = [], set()
    data = str(coleta.get("coletado_em", ""))[:10]

    def anotar(tipo, bloco, campo, periodo, visto, **mais):
        if (tipo, bloco, campo, periodo) not in vistos:
            vistos.add((tipo, bloco, campo, periodo))
            saida.append(dict({"tipo": tipo, "bloco": bloco, "campo": campo, "periodo": periodo, "data": data, "visto": visto}, **mais))

    def fora(bloco, campo, periodo, visto):
        anotar("fora_da_tela", bloco, campo, periodo, visto, marca="sem prova na tela")

    # lista final das linhas "nao aparece na tela" conhecidas
    for r, no in (coleta.get("periodos") or {}).items():
        for g in ("clientes_unicos", "clientes_recuperados"):
            if pegar(no, "marketing." + g):
                for col in ("total", "sem_promocao"):
                    fora("marketing", g + "." + col, r, "o grafico Clientes com promocao so mostra com promocao; o zero nao e fato")
        if pegar(no, "logistica.totalDelayedCancelledOrders.cancellationRate") is not None:
            fora("logistica", "totalDelayedCancelledOrders.cancellationRate", r, "a tela mostra so pedidos e valor")
        if pegar(no, "anuncios.resumo.por_dia"):
            fora("anuncios", "resumo.por_dia.impressoes", r, "o grafico por dia nao mostra impressoes")
        if pegar(no, "anuncios.resumo.posicao") is not None:
            fora("anuncios", "resumo.posicao", r, "os valores de posicao nao foram vistos em tela nenhuma")
        origem = pegar(no, "anuncios.resumo.origem_das_visitas")
        if origem:
            anotar("fora_da_tela", "anuncios", "resumo.origem_das_visitas", r,
                   "nao aparece na tela e os percentuais nao fecham com as quantidades: %s" % [(o.get("source"), o.get("percentage"), o.get("value")) for o in origem],
                   marca="NAO USAR na analise")
        if pegar(no, "cardapio.funil.concorrencia"):
            fora("cardapio", "funil.concorrencia.*.qtd", r, "a tela nao mostra a quantidade da concorrencia")
        if pegar(no, "negociacoes.reembolsos.accepted.value") is not None:
            anotar("tela_em_outra_medida", "negociacoes", "reembolsos.accepted.value", r,
                   "a tela mostra reais; este campo guarda a quantidade (os reais ficam em reembolsos.accepted.gmv)",
                   marca="sem prova na tela", medida_no_arquivo="quantidade")
        if pegar(no, "operacao.acordos_de_atraso") == 0:
            anotar("tela_vazia", "operacao", "acordos_de_atraso", r, "sem acordo no periodo a tela esconde a linha; gravado zero", marca="sem prova na tela")
        if pegar(no, "operacao.serie_chamados") and len(intervalo(no.get("inicio"), no.get("fim"))) == 1:
            anotar("tela_vazia", "operacao", "serie_chamados", r, "em periodo de um dia a tela nao mostra o grafico", marca="sem prova na tela")
        ruim, t = pegar(no, "anuncios.resumo.por_dia_falha"), pegar(no, "anuncios.resumo.nova_tentativa") or {}
        primeira = ruim or t.get("primeira_resposta")
        if primeira:
            anotar("resposta_do_portal", "anuncios", "resumo.por_dia", r,
                   "dia repetido %s, sem linha %s; nova tentativa: %s" % (primeira.get("dias_repetidos"), primeira.get("dias_sem_linha"),
                                                                        t.get("resultado", "nao registrada")),
                   a_pagina_pediu_de_novo=t.get("a_pagina_pediu_de_novo"))
        linhas, fim = pegar(no, "anuncios.resumo.por_dia"), pegar(no, "anuncios.fim")
        if linhas and fim and fim not in [l[0] for l in linhas]:
            anotar("resposta_do_portal", "anuncios", "resumo.por_dia (dia da coleta)", r, "sem a linha de %s, o dia ainda em andamento" % fim)
        if pegar(no, "anuncios.visibilidade.periodo_reaplicado") is False:
            anotar("a_investigar", "anuncios", "visibilidade", r, "nao deu para reaplicar o periodo na sub-aba; pode ser dado de outro periodo")
    curta, longa = (pegar(coleta, "periodos.%s.anuncios.visibilidade" % r) or {} for r in ("7d", "30d"))
    mesmos = ("visitas_sem_e_com_anuncio_pct", "texto_impressoes_por_area")
    if all(curta.get(k) and curta.get(k) == longa.get(k) for k in mesmos):
        anotar("a_investigar", "anuncios", "visibilidade", "7d x 30d", "os mesmos numeros nos dois periodos: a sub-aba pode ter ficado no periodo errado")
    planos = pegar(coleta, "janela_fixa.anuncios.historico.planos") or []
    if any(p.get("status") != "ACTIVE" and "roas" in p for p in planos):
        fora("anuncios", "historico.planos.roas (plano encerrado)", "janela fixa", "a tela de historico nao tem coluna ROAS")
    fixos = (("super", "pedidos_concluidos_no_ciclo", "o total de pedidos do ciclo nao aparece"),
             ("super", "avaliacoes_no_ciclo", "o total nao aparece; so por nota"),
             ("base_de_clientes", "preferencias.por_hora", "a tela mostra so o horario preferido, sem quantidade"),
             ("base_de_clientes", "preferencias.por_hora_por_canal", "a contagem por hora e canal nao aparece"),
             ("campanha_inteligente", "orcamento.valor", "nao esta na Visao geral; so nao foi visto (Editar nao se abre)"))
    for bloco, campo, visto in fixos:
        if pegar(coleta, "janela_fixa.%s.%s" % (bloco, campo)) is not None:
            fora(bloco, campo, "janela fixa", visto)
    if any(o.get("status") != "ACTIVE" for o in pegar(coleta, "janela_fixa.promocoes.orcamento_semanal") or []):
        fora("promocoes", "orcamento_semanal.valor (promocao inativa)", "janela fixa", "nao aparece nas telas abertas pela coleta")
    if pegar(coleta, "janela_fixa.campanha_inteligente.promocoes.linhas"):
        anotar("fora_da_tela", "campanha_inteligente", "promocoes.linhas (indices i_*)", "janela fixa",
               "codigo interno do arquivo; o texto das listas confere com a tela", marca="indice interno: usar o texto, nunca o numero")
    if pegar(coleta, "janela_fixa.acoes_preventivas.total_alertas.critical") == 0:
        anotar("tela_vazia", "acoes_preventivas", "total_alertas.critical", "janela fixa", "com zero a tela nao mostra o contador de critico", marca="sem prova na tela")

    # mudancas do portal contra a coleta anterior da mesma loja
    posicao = next(i for i, c in enumerate(hist["coletas"]) if c is coleta)
    antes = [c for c in hist["coletas"][:posicao] if norm(c.get("loja")) == norm(coleta.get("loja"))]
    for bloco, campo, medir in (
            ("campanha_inteligente", "promocoes.nomes", lambda v: set(v) if v is not None else None),
            ("campanha_inteligente", "itens.contagem", lambda v: v),
            ("promocoes", "minhas_promocoes.total", lambda v: v),
            ("promocoes", "catalogo", lambda v: set(map(str, v)) if v is not None else None)):
        caminho = "janela_fixa.%s.%s" % (bloco, campo)
        novo = medir(pegar(coleta, caminho))
        velho = next((medir(pegar(c, caminho)) for c in reversed(antes) if pegar(c, caminho) is not None), None)
        if novo is None or velho is None or novo == velho:
            continue
        if isinstance(novo, set):
            visto = "%d a mais e %d a menos que na coleta anterior" % (len(novo - velho), len(velho - novo))
        else:
            visto = "antes %s, agora %s" % (velho, novo)
        anotar("mudanca_real", bloco, campo, "janela fixa", visto + " (nao conferido na tela)")

    def onde(chave):
        p = chave.split(".")
        return (p[2], p[1]) if p[0] == "periodos" else (".".join(p[1:]) or p[0], "janela fixa")

    for chave in esperados:
        bloco, periodo = onde(chave)
        for campo, visto in suspeitas(coleta, chave, antes):
            anotar("defeito_nosso", bloco, campo, periodo, "dado suspeito: " + visto)
        f = (coleta.get("falhas") or {}).get(chave)
        if f and f.get("codigo") not in ("nao_oferecido", "nao_existe", "nao_executado") and presente(coleta, chave) is None:
            anotar("a_investigar", bloco, "(bloco inteiro)", periodo, "o leitor recusou: " + f.get("texto", ""))
    for r in cruzamento["mesma_coleta"]:
        if r.get("dia_so_em_um") and not r["serie"].startswith("anuncios_por_dia"):  # o dia dos anuncios ja entra em resposta_do_portal
            anotar("a_investigar", "cruzamento", r["serie"] + " (dia sem linha)", "7d x 30d", str(r["dia_so_em_um"]))
        if r["divergencias"]:
            anotar("a_investigar", "cruzamento", r["serie"], "7d x 30d", "%d valores diferentes; primeiro: %s" % (len(r["divergencias"]), r["divergencias"][0]))
    for r in cruzamento["semanas_somadas"]:
        if r["situacao"] == "diverge":
            anotar("a_investigar", "cruzamento", "soma das semanas de " + r["numero"], r["periodo"], "semanas %s, periodo %s" % (r["soma_das_semanas"], r["no_periodo"]))
    for r in tela:
        if not r["na_tela"]:
            anotar("a_investigar", "conferencia_tela", r["numero"], "30d", "%s do arquivo nao apareceu no texto da tela" % r["no_arquivo"])
    for nome, certo, texto in situacao_dos_filtros(coleta):
        if not certo:
            anotar("a_investigar", "filtro_devolvido", nome, "janela fixa", texto)
    return saida


# ---------------------------------------------------------------- conferir
def refazer(chaves):
    """Chamadas exatas para ler de novo os blocos pedidos, uma vez."""
    telas = {"janela_fixa." + b: n for n, b, _ in TELAS}
    saida, extras = [], {}
    for c in chaves:
        p = c.split(".")
        if c in telas:
            saida.append(chamada(telas[c]))
        elif p[0] == "periodos" and p[1] in ("30d", "7d"):
            saida.append(chamada(CHAMADA_DO_BLOCO.get(p[2], p[2]), periodo_de(p[1])))
        elif p[0] == "periodos":
            extras.setdefault(p[1], []).append(p[2])
    saida += [chamada("periodoExtra", periodo_de(r)) if abas == CURTO else chamada("periodoExtra", periodo_de(r), abas) for r, abas in extras.items()]
    if "conferencia_tela" in chaves:
        saida.append(chamada("conferirTela"))
    if chaves:  # qualquer leitura mexe em filtro: a ultima linha sempre devolve
        saida.append(chamada("filtroNormal"))
    return saida


def cmd_conferir(argv):
    a = argparse.ArgumentParser(prog="juntar.py conferir")
    a.add_argument("coleta_id")
    a.add_argument("historico")
    a.add_argument("--loja", required=True)
    a.add_argument("--final", action="store_true", help="segunda conferencia: nao pede mais nada")
    o = a.parse_args(argv)
    hist = carregar(o.historico)
    if achar_coleta(hist, o.coleta_id) is None:
        sys.exit("A coleta %s nao esta no historico." % o.coleta_id)
    coleta = abrir_coleta(hist, o.coleta_id, o.loja)
    if "plano" not in coleta:
        sys.exit("A coleta %s nao tem plano. Rodar antes: juntar.py plano" % o.coleta_id)
    esperados = list(dict.fromkeys(b for p in coleta["plano"]["passos"] for b in p["blocos"]))
    recusados = coleta.get("falhas") or {}
    sem_causa = [b for b in esperados if presente(coleta, b) is None and b not in recusados]
    antes = da_loja({"coletas": hist["coletas"][:next(i for i, c in enumerate(hist["coletas"]) if c is coleta)]}, o.loja)
    alertas = [(b, campo, visto) for b in esperados for campo, visto in suspeitas(coleta, b, antes)]
    filtro_ruim = "filtro_devolvido" in esperados and not all(x[1] for x in situacao_dos_filtros(coleta))
    pedir = [] if o.final else refazer([b for b in esperados if b in sem_causa or any(x[0] == b for x in alertas)
                                        or (b == "filtro_devolvido" and filtro_ruim)])
    if pedir:
        invalidar_filtro(coleta)

    cruzamento = cruzar(hist, coleta)
    tela = contra_a_tela(coleta)
    manuais = [i for i in coleta.get("indisponiveis", []) if i.get("origem") != "programa"]
    coleta["indisponiveis"] = manuais + faltas_do_programa(coleta, esperados, not pedir, antes)
    coleta["cruzamento"] = cruzamento
    coleta["ocorrencias"] = ocorrencias_da_coleta(hist, coleta, esperados, cruzamento, tela)
    gravados = [b for b in esperados if presente(coleta, b) is not None and (b, "(bloco)") not in [x[:2] for x in alertas]]
    faltam = [b for b in esperados if b not in gravados]
    filtros = situacao_dos_filtros(coleta)
    if pedir:
        resultado = "REFAZER"
    elif faltam or any(b == "janela_fixa.paineis_de_promocao" and c == "itens" for b, c, _ in alertas):
        resultado = "COM FALTAS (cada uma com o motivo)"
    elif (alertas or cruzamento["divergencias"] or not cruzamento["comparados"] or len(tela) < 2
          or any(not t["na_tela"] for t in tela) or not all(x[1] for x in filtros)):
        resultado = "COMPLETA COM AVISOS"
    else:
        resultado = "COMPLETA"
    coleta["conferencia"] = {"feita_em": agora().isoformat(timespec="minutes"), "resultado": resultado,
                             "blocos_esperados": len(esperados), "blocos_gravados": len(gravados), "faltam": faltam,
                             "alertas": [{"bloco": b, "campo": c, "visto": v} for b, c, v in alertas], "tela": tela}
    salvar(o.historico, hist)
    historico = os.path.abspath(o.historico)
    pasta = os.path.dirname(os.path.dirname(historico))
    if os.path.exists(os.path.join(pasta, "loja.json")):
        completar_ficha(pasta, {}, id_no_portal=pegar(coleta, "identidade_da_loja.id_no_portal"),
                        nome_no_portal=coleta.get("loja"), cidade=coleta.get("cidade"))

    print("CONFERENCIA da coleta %s (%s)" % (o.coleta_id, "primeira passada" if not o.final else "final"))
    print("blocos esperados pelo plano: %d | gravados: %d | faltam: %d | alertas: %d"
          % (len(esperados), len(gravados), len(faltam), len(alertas)))
    for b in sem_causa:
        print("FALTA SEM CAUSA: " + b)
    for b, campo, visto in alertas:
        print("ALERTA: %s.%s (%s)" % (b, campo, visto))
    if pedir:
        print("REFAZER: executar cada linha UMA vez, gravando depois de cada uma:")
        for linha in pedir:
            print("  " + linha)
        print("DEPOIS: " + comando("conferir", o.coleta_id, historico, "--loja", o.loja, "--final"))
        sys.exit(1)

    print("\nRESUMO PARA O DONO")
    print("Loja: %s%s" % (coleta.get("loja"), " - " + coleta["cidade"] if coleta.get("cidade") else
                          " (a cidade nao foi lida na tela)"))
    print("Rodada: %s | periodos: %s" % (coleta["plano"]["rodada"], ", ".join(coleta.get("periodos") or {})))
    print("Blocos: %d de %d" % (len(gravados), len(esperados)))
    print("Nao saiu, e por que:")
    for i in coleta["indisponiveis"]:
        print("  - %s (%s): %s" % (i["dado"], i["periodo"], i["motivo"]))
    if cruzamento["comparados"]:
        print("Cruzamento 7 x 30 dias: %d comparacoes, %d diferencas" % (cruzamento["comparados"], cruzamento["divergencias"]))
    else:
        print("Cruzamento 7 x 30 dias: NAO conferido (nenhum numero pode ser comparado)")
    for r in cruzamento["mesma_coleta"]:
        for d in r["divergencias"][:3]:
            print("  - %s %s %s: no de 30 dias %s, no de 7 dias %s" % (r["serie"], d.get("dia", ""), d["coluna"], d["no_30d"], d["no_7d"]))
        if r.get("dia_so_em_um"):
            print("  - %s: dia sem linha em um dos periodos %s" % (r["serie"], r["dia_so_em_um"]))
        if len(r["divergencias"]) > 3:
            print("  - %s: mais %d diferencas no historico" % (r["serie"], len(r["divergencias"]) - 3))
    poucas = {}
    for r in cruzamento["semanas_somadas"]:
        if r["situacao"] == "semanas insuficientes":
            poucas[r["periodo"]] = "%s (%d de %d dias guardados)" % (r["periodo"], r["dias_cobertos"], r["dias"])
        else:
            print("  - soma das semanas, %s em %s: %s (semanas %s, periodo %s)" % (r["numero"], r["periodo"], r["situacao"].upper(), r["soma_das_semanas"], r["no_periodo"]))
    if poucas:
        print("  - soma das semanas ainda nao da para: " + ", ".join(poucas.values()))
    for t in tela:
        print("Tela: %s %s -> %s" % (t["numero"], t["no_arquivo"],
                                     "o valor aparece no texto da tela (em qualquer ponto)" if t["na_tela"] else "NAO apareceu na tela"))
    if len(tela) < 2:
        print("Tela: %d de 2 numeros conferidos; o resto NAO foi conferido" % len(tela))
    for nome, certo, texto in filtros:
        print("Filtro %s: %s" % (nome, texto))
    contagem = {t: sum(x["tipo"] == t for x in coleta["ocorrencias"]) for t in TIPOS}
    print("Ocorrencias por tipo: " + ", ".join("%s %d" % (t, n) for t, n in contagem.items() if n or t in ("defeito_nosso", "a_investigar")))
    print("Arquivo: " + historico)
    print("RESULTADO: " + resultado)


# ---------------------------------------------------------------- soma das ocorrencias
def cmd_ocorrencias(argv):
    a = argparse.ArgumentParser(prog="juntar.py ocorrencias")
    a.add_argument("caminhos", nargs="+", help="pasta das rotinas ou arquivos de historico")
    o = a.parse_args(argv)
    arquivos = []
    for c in o.caminhos:
        arquivos += sorted(glob.glob(os.path.join(glob.escape(c), "**", "historico-ifood.json"), recursive=True)) if os.path.isdir(c) else [c]
    por_tipo, por_campo, por_loja = {}, {}, {}
    com, sem = 0, 0
    for caminho in dict.fromkeys(map(os.path.abspath, arquivos)):
        h = json_ou_nada(caminho)
        if not isinstance(h, dict):
            print("AVISO: nao abri " + caminho)
            continue
        for n, c in enumerate(h.get("coletas") or []):
            # a loja e a pasta dela (duas lojas podem ter o mesmo nome)
            loja = "%s [%s]" % (c.get("loja", "?"), os.path.basename(os.path.dirname(os.path.dirname(caminho))))
            loja = (os.path.dirname(os.path.dirname(caminho)), loja)
            if "ocorrencias" not in c:
                sem += 1
                continue
            com += 1
            por_loja.setdefault(loja, {})
            for x in c["ocorrencias"]:
                t = por_tipo.setdefault(x["tipo"], {"total": 0, "coletas": set(), "lojas": set()})
                t["total"] += 1
                t["coletas"].add((caminho, n))
                t["lojas"].add(loja)
                k = (x["tipo"], x["bloco"], x["campo"])
                por_campo.setdefault(k, set()).add((caminho, n))
                por_loja[loja][x["tipo"]] = por_loja[loja].get(x["tipo"], 0) + 1
    print("coletas com registro de ocorrencias: %d | coletas anteriores ao registro: %d | lojas: %d" % (com, sem, len(por_loja)))
    print("\nPOR TIPO (ocorrencias | coletas em que apareceu | lojas)")
    for tipo in TIPOS + sorted(set(por_tipo) - set(TIPOS)):
        t = por_tipo.get(tipo)
        if t:
            print("  %s: %d | %d de %d | %d" % (tipo, t["total"], len(t["coletas"]), com, len(t["lojas"])))
    print("\nPOR CAMPO (em quantas coletas apareceu)")
    for k, v in sorted(por_campo.items(), key=lambda x: (-len(x[1]), x[0])):
        print("  %d  %s | %s | %s" % ((len(v),) + k))
    print("\nPOR LOJA")
    for loja, tipos in sorted(por_loja.items()):
        print("  %s: %s" % (loja[1], ", ".join("%s %d" % x for x in sorted(tipos.items())) or "nenhuma"))


COMANDOS = {"lojas": cmd_lojas, "loja": cmd_loja, "plano": cmd_plano, "conferir": cmd_conferir, "ocorrencias": cmd_ocorrencias,
            "falta": cmd_falta, "leitor": cmd_leitor}


def main():
    argv = sys.argv[1:]
    if argv and argv[0] in COMANDOS:
        COMANDOS[argv[0]](argv[1:])
    else:
        cmd_gravar(argv)


if __name__ == "__main__":
    main()
