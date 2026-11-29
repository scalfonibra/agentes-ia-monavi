"""Dois textos para o dono, montados so do arquivo de acoes:
o resumo curto (frutas primeiro) e o detalhe completo, em arquivo separado.
"""
import json
import math
import re
import unicodedata
from pathlib import Path

from comum import data_br, n

CONVITE = ("Quer guardar preço e custo dos seus pratos para ver junto com a análise? "
           "Peça para “ativar a rotina”.")

GRUPOS = (
    (lambda a: a["fruta_baixa"] and a["nivel"] == 1, "Frutas mais fáceis: já dá resultado, falta aparecer"),
    (lambda a: a["fruta_baixa"] and a["nivel"] == 2, "Outras frutas fáceis: está disponível e a loja não usa"),
    (lambda a: not a["fruta_baixa"], "Testes e consertos (ajudam, mas não são fruta fácil)"),
)
# valores internos do arquivo de acoes, escritos como o dono le
FRENTE = {"promocao": "promoção", "comparacao com benchmark": "comparação com a concorrência", "outra": "outra"}
AREA = {"cardapio": "cardápio", "horarios": "horários", "ranking e Super": "posição na busca e selo Super",
        "promocoes": "promoções", "iFood Ads": "anúncio do iFood", "funil": "caminho até o pedido"}
SITUACAO = {"respondida": "respondida", "com ressalva": "respondida em parte", "sem dado": "sem dado"}
DECISAO = {"fiz": "fiz", "nao fiz": "não fiz", "vou fazer": "vou fazer"}


def nome(doc):
    dia = doc["coletado_em"][:10]
    return f"Relatorio - {dia[8:]}-{dia[5:7]}-{dia[:4]} - {doc['coleta_id']}.md"


def nome_detalhe(doc):
    return "Detalhe" + nome(doc)[len("Relatorio"):]


def fonte(classe):
    if classe == "caderno (base fraca)":
        return "anotações de pesquisa (fonte fraca)"
    if classe.startswith("sem fonte"):
        return "nenhuma fonte manda fazer isso; é ideia desta análise"
    return classe


# os arquivos das pecas nao tem acento; o titulo que o dono le tem
TITULOS = {"Cardapio": "Cardápio", "Ancora": "Âncora", "Promocoes": "Promoções", "Discordancias": "Discordâncias",
           "Diagnosticar": "Diagnosticar", "Ranking": "Posição na busca", "Referencia": "Referência", "Comparacao": "Comparação",
           "Regiao": "Região", "Horarios": "Horários", "Metrica": "", "Benchmarks": "Números de referência",
           "Numeros": "Números"}


def peca(arquivo):
    titulo = arquivo.split(" - ", 1)[-1].replace("Metrica - ", "")
    return " ".join(TITULOS.get(p, p) for p in titulo.split())


def duas_origens(a):
    """Acoes que juntam duas origens: o resumo diz qual parte vem de onde."""
    guia = f"“{peca(a['peca'])}”"
    if a["chave"].startswith("subir-item:") and "foto" in a["acao"]:
        return (f"mudar a posição vem de pesquisa (fonte fraca), {guia}; foto e descrição vêm do iFood e de "
                "especialistas, ponto a ponto na lista de conferência.")
    if a["chave"].startswith("revisar-item:"):
        return ("ler a descrição de prato muito visto é opinião de João Barcelos, “Diagnosticar o Funil”; revisar "
                "foto e descrição dos mais vendidos o iFood diz, “Cardápio Topo, Isca e Âncora”.")
    if a["chave"] == "atrasos-e-chamados":
        return (f"os limites do selo são oficial do iFood, {guia}; olhar isso antes de gastar é sugestão "
                "desta análise.")
    if a["chave"] == "recuperar-clientes-perdidos":
        return (f"quem é cliente perdido e a oferta para ele são oficial do iFood, {guia}; corrigir a operação "
                "primeiro é opinião de Raphael Silva.")
    if a["chave"] == "combo-do-lanche-campeao" and not a["fruta_baixa"]:
        return (f"revisar foto e descrição antes de tirar um item que vende pouco é oficial do iFood, {guia}; "
                "mexer no nome vem de pesquisa (fonte fraca).")
    return None


def de_onde_vem(a):
    """Uma linha com a origem: classe e guia, em palavras simples."""
    if duas_origens(a):
        return duas_origens(a)
    if a["chave"] == "anuncio-verba-acaba-cedo":
        return "dos seus próprios números; nenhum guia trata disso."
    if a["classe_da_fonte"].startswith("sem fonte"):
        return "falta fonte. Nenhum guia manda fazer isso; é ideia desta análise sobre os seus números."
    classe = "pesquisa (fonte fraca)" if a["classe_da_fonte"].startswith("caderno") else a["classe_da_fonte"]
    return f"{classe}, “{peca(a['peca'])}”."


def valor(v, unidade):
    if v is None:
        return "sem dado"
    if unidade == "R$":
        return "R$ " + n(v, 2)
    if unidade == "%":
        return n(v) + "%"
    if v == 1 and unidade.endswith("s"):
        unidade = unidade[:-1]
    return f"{n(v)} {unidade}"


def decisao(a):
    if not a["decisao_do_dono"]:
        return "fiz / não fiz / vou fazer"
    quando = f", {data_br(a['data_da_acao'])}" if a["data_da_acao"] else ""
    return DECISAO[a["decisao_do_dono"]] + quando


def texto_simples(a):
    return a.get("texto_para_o_dono") or {"fazer": a["acao"], "porque": a["motivo"],
                                          "cuidado": (a["contrapontos"] or [""])[0], "medir": a["indicador"]}


def medida(a):
    t = texto_simples(a)
    quando = ("olhar de novo a partir de " if not a["data_de_medir_e_prevista"] else
              "se fizer hoje da coleta, olhar a partir de ")
    if a["data_de_medir_e_prevista"]:
        quando = "primeira olhada prevista: "
    return f"{t['medir']}. Hoje: {valor(a['valor_de_partida'], a['unidade'])}; {quando}{data_br(a['data_de_medir'])}."


def medida_curta(a):
    return (f"{texto_simples(a)['medir']}: hoje {valor(a['valor_de_partida'], a['unidade'])}; "
            f"olhar em {data_br(a['data_de_medir'])[:5]}.")


def limpo(texto):
    return " ".join(str(texto or "").split())


VALEM = ("claro", "confirmado")


def chave_prato(texto):
    t = "".join(c for c in unicodedata.normalize("NFD", str(texto or "")) if not unicodedata.combining(c))
    return " ".join(t.casefold().split())


def ler_mapa(arquivo, lojas):
    """Cruzamentos desta loja. Devolve (lista, com_defeito). So le; quem grava e o pratos.py."""
    if not arquivo.exists():
        return [], False
    try:
        pares = json.loads(arquivo.read_text(encoding="utf-8-sig"))["pratos"]
        return [p for p in pares if isinstance(p, dict) and isinstance(p.get("nome_nos_dados"), str)
                and chave_prato(p.get("loja")) in lojas], False
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return [], True


def ler_negocio(pasta_analise):
    """Dados que o dono guardou ao ativar a rotina. None se o arquivo nao existe. So le."""
    loja = Path(pasta_analise).resolve().parent
    arquivo = loja.parent / "Meus Dados do Negocio" / "dados-do-negocio.json"
    if not arquivo.exists():
        return None
    try:
        d = json.loads(arquivo.read_text(encoding="utf-8-sig"))
        itens, fontes, faltando = (d.get(k) or [] for k in ("itens", "fontes", "faltando"))
        if not all(isinstance(x, list) for x in (itens, fontes, faltando)):
            raise ValueError
        d = {"loja": limpo(d.get("loja")), "atualizado_em": limpo(d.get("atualizado_em")),
             "itens": [i for i in itens if isinstance(i, dict) and isinstance(i.get("nome"), str)],
             "fontes": [f for f in fontes if isinstance(f, dict)], "faltando": [limpo(x) for x in faltando]}
    except (OSError, ValueError, AttributeError, TypeError):
        return {"defeito": True}
    try:
        ficha = json.loads((loja / "loja.json").read_text(encoding="utf-8"))
        nomes = {limpo(ficha.get(k)).casefold() for k in ("nome_no_portal", "nome_no_app", "nome_do_negocio")} - {""}
    except (OSError, ValueError, AttributeError):
        nomes = set()
    d["outra_loja"] = bool(d["loja"] and nomes and d["loja"].casefold() not in nomes)
    lojas = {chave_prato(x) for x in nomes | {d["loja"]} if x}
    d["mapa"], d["mapa_com_defeito"] = ler_mapa(arquivo.parent / "mapa-de-pratos.json", lojas)
    return d


def tem_custo(item):
    c = item.get("custo")
    return isinstance(c, (int, float)) and not isinstance(c, bool) and math.isfinite(c) and c >= 0


def itens_da_acao(a):
    """Nomes de item que a acao cita por inteiro: nos indicadores, entre aspas ou em 'vendas de X'."""
    nomes = [x.get("calculo", {}).get("parametros", {}).get("nome")
             for x in [a] + a.get("indicadores_de_apoio", [])]
    rotulos = [d["rotulo"] for d in a.get("dado_e_valor", [])]
    do_cardapio = any("cardapio.itens" in str(d.get("campo")) for d in a.get("dado_e_valor", []))
    if not do_cardapio:  # aspas em outro assunto (promocao, publico) nao sao nome de item
        return list(dict.fromkeys(x for x in nomes if isinstance(x, str)))
    for texto in [a["acao"]] + rotulos:
        nomes += re.findall(r"\('([^()]+?)'\)", texto) + re.findall(r"(?<!\w)'([^']+)'(?!\w)", texto)
    nomes += [r[len("vendas de "):] for r in rotulos if r.startswith("vendas de ")]
    return list(dict.fromkeys(x for x in nomes if isinstance(x, str)))


def custos_guardados(a, negocio):
    """Uma frase por prato da acao com custo guardado. O cruzamento vem so do mapa de pratos."""
    if not negocio or negocio.get("defeito") or negocio.get("outra_loja"):
        return []
    if not any(f.startswith(("custo d", "margem d")) for f in a.get("falta", [])):
        return []
    dados = {chave_prato(i["nome"]): i for i in negocio["itens"]}
    frases = []
    for nome in itens_da_acao(a):
        for par in negocio.get("mapa", []):
            if par.get("situacao") not in VALEM or chave_prato(par.get("nome_no_ifood")) != chave_prato(nome):
                continue
            i = dados.get(chave_prato(par["nome_nos_dados"]))
            if i and tem_custo(i):
                frases.append(
                    f"há custo guardado: “{limpo(i['nome'])}” nos seus dados é “{limpo(nome)}” no iFood. "
                    f"Custo: R$ {n(i['custo'], 2)} (fonte: {limpo(i.get('fonte')) or 'não informada'}). "
                    "Lucro e margem não são calculados.")
    return frases


def cruzamento(negocio):
    """Quantos pratos dos dados ja foram ligados a um prato do iFood."""
    if negocio.get("mapa_com_defeito"):
        return ["- O arquivo que cruza os nomes dos pratos está com defeito. Nenhum custo foi cruzado."]
    mapa = {chave_prato(p["nome_nos_dados"]): p.get("situacao") for p in negocio.get("mapa", [])}
    dados = {chave_prato(i["nome"]): i for i in negocio["itens"]}
    pares = []
    for p in negocio.get("mapa", []):
        i = dados.get(chave_prato(p["nome_nos_dados"]))
        if i and p.get("situacao") in VALEM:
            custo = f"custo R$ {n(i['custo'], 2)}" if tem_custo(i) else "sem custo guardado"
            pares.append(f"  - “{limpo(i['nome'])}” nos seus dados é “{limpo(p.get('nome_no_ifood'))}” no iFood: {custo}.")
    situacoes = [mapa.get(chave_prato(i["nome"])) for i in negocio["itens"]]
    if not situacoes:
        return []
    return [f"- Pratos cruzados com o iFood: {sum(x in VALEM for x in situacoes)} de {len(situacoes)}; "
            f"em dúvida: {situacoes.count('duvida')}; sem par: {situacoes.count('sem_par')}; "
            f"ainda sem leitura: {situacoes.count(None)}."] + pares


def sobre_o_negocio(negocio):
    s = ["## Seus dados guardados", ""]
    if negocio.get("defeito"):
        return s + ["- O arquivo dos seus dados está com defeito. Ele não foi usado.", ""]
    if negocio["outra_loja"]:
        return s + [f"- Os dados guardados são da loja “{negocio['loja']}”, nome diferente desta. "
                    "Não foram usados.", ""]
    com = sum(tem_custo(i) for i in negocio["itens"])
    fontes = []
    for f in negocio["fontes"]:
        if f.get("como_chegou") == "nao tem":
            continue
        tipo = {"precificacao": "precificação", "ficha_tecnica": "ficha técnica"}.get(f.get("tipo"), limpo(f.get("tipo")))
        origem = limpo(f.get("arquivo")).split("/")[-1] or limpo(f.get("como_chegou"))
        dia = limpo(f.get("data"))
        if re.match(r"\d{4}-\d\d-\d\d", dia):
            origem += ", " + data_br(dia)
        fontes.append(f"{tipo} ({origem})")
    dia = negocio["atualizado_em"]
    quando = f"atualizado em {data_br(dia)}" if re.match(r"\d{4}-\d\d-\d\d", dia) else "sem data"
    falta = negocio["faltando"]
    resto = f"; e mais {len(falta) - 4}" if len(falta) > 4 else ""
    return s + [f"- Itens com custo: {com} de {len(negocio['itens'])} ({quando}).",
                *cruzamento(negocio),
                f"- Fontes: {'; '.join(fontes) or 'nenhuma'}.",
                f"- Falta: {'; '.join(falta[:4]) + resto if falta else 'nada anotado'}.", ""]


def celula(v):
    return limpo(v).replace("|", "/")


def quadro(t, titulo=True):
    s = [f"**{t['titulo']}**", ""] if titulo else []
    s += ["| " + " | ".join(celula(x) for x in t["colunas"]) + " |", "|" + "---|" * len(t["colunas"])]
    s += ["| " + " | ".join(celula(x) for x in linha) + " |" for linha in t["linhas"]]
    s.append("")
    return s + ([t["nota"], ""] if t.get("nota") else [])


def bloco_curto(a, negocio=None):
    """Uma acao no resumo: o que fazer, por que, o cuidado, a origem, a medida e a conta."""
    t = texto_simples(a)
    s = [f"### {a['numero']}. {t['fazer']}", "",
         f"- Por quê: {t['porque']}",
         f"- Cuidado: {t['cuidado']}",
         f"- De onde vem: {de_onde_vem(a)}",
         f"- Como medir: {medida_curta(a)}"]
    s += [f"- Custo: {x}" for x in custos_guardados(a, negocio)]
    s += [f"- Sua resposta: {decisao(a)}"] if a["decisao_do_dono"] else []
    s.append("")
    for tab in a.get("tabelas", []):
        s += quadro(tab)
    if a["chave"].startswith(("subir-item:", "revisar-item:")) and "foto" in a["acao"]:
        s += ["Mande a foto deste prato, ou abra junto comigo, que eu comento (será a minha opinião). Sem a foto, "
              "use a lista de conferência. Posso rascunhar uma descrição nova só com o que está no cardápio ou "
              "com o que você confirmar.", ""]
    return s


def mudancas(m):
    if not m:
        return []
    s = ["## O que mudou desde a última análise", "",
         f"A anterior usou os números coletados em {data_br(m['coletado_em_anterior'])}.", ""]
    for chave, rotulo in (("mudou_de_grupo", "Mudou de grupo"), ("entrou", "Entrou"), ("saiu", "Saiu")):
        s += [f"- **{rotulo}:** " + (f"ação {x['numero']}. " if x.get("numero") else "")
              + f"{x['acao']} Motivo: {x['motivo']}" for x in m.get(chave, [])]
    if not any(m.get(k) for k in ("mudou_de_grupo", "entrou", "saiu")):
        s.append("- As mesmas ações, nos mesmos grupos.")
    return s + [""]


def resumo(doc, negocio=None):
    acoes = doc["acoes"]
    frutas = [a for a in acoes if a["fruta_baixa"]]
    outras = [a for a in acoes if not a["fruta_baixa"]]
    s = [f"# O que fazer nesta semana - {doc['loja']}", "",
         f"Números do iFood coletados em {data_br(doc['coletado_em'])}."
         + (f" Cardápio e concorrentes lidos em {data_br(doc['regiao_coletada_em'])}." if doc["regiao_coletada_em"]
            else " Sem leitura do cardápio e dos concorrentes."), ""]
    for aviso in doc.get("avisos", []):
        faltam = f" Falta nela: {', '.join(aviso['faltam'])}." if aviso.get("faltam") else ""
        if aviso["tipo"] == "coleta usada incompleta":
            s += [f"Atenção: a coleta usada está incompleta.{faltam}", ""]
        elif "incompleta" in aviso["tipo"]:
            aberta = " (ainda sem a conferência final)" if not aviso.get("fechada", True) else ""
            s += [f"Atenção: há uma coleta mais nova ({data_br(aviso['coletado_em'])}) incompleta{aberta}. "
                  f"Ela não foi usada.{faltam}", ""]
        else:
            s += [f"Atenção: há uma coleta mais nova ({data_br(aviso['coletado_em'])}) que não foi usada.", ""]
    if doc.get("faltas_da_coleta"):
        s += ["**O que faltou nesta coleta**", ""] + [f"- {x}" for x in doc["faltas_da_coleta"]] + [""]
    if negocio is not None:
        s += sobre_o_negocio(negocio)
    s += ["Responda cada item com **fiz**, **não fiz** ou **vou fazer**. Nada muda no iFood sem você.", "",
          f"## Frutas fáceis ({len(frutas)})", ""]
    if not frutas:
        s += ["Nesta semana não saiu nenhuma.", ""]
    for a in frutas:
        s += bloco_curto(a, negocio)
    if outras:
        s += [f"## Testes e consertos ({len(outras)})", "",
              "Não são fruta fácil. Veja depois das frutas.", ""]
        for a in outras:
            s += bloco_curto(a, negocio)
    if doc.get("o_que_esta_saudavel"):
        saude = doc["o_que_esta_saudavel"]
        s += [f"## {saude['titulo']}", ""] + quadro(saude, titulo=False)
    s += mudancas(doc.get("o_que_mudou"))
    sem = [q for q in doc["perguntas"] if q["situacao"] == "sem dado"]
    s += ["## O que ainda não dá para saber", "",
          "- Lucro: a análise não conhece o custo dos seus pratos." if negocio is None
          else "- Lucro e margem: a análise não calcula, mesmo com custo guardado."]
    s += [f"- {q['texto']} Falta dado." for q in sem]
    if doc["perguntas_ao_dono"]:
        s += ["", "## Perguntas para você", ""] + [f"- {x}" for x in doc["perguntas_ao_dono"]]
    s += ["", "As fontes e as contas estão no arquivo que começa com “Detalhe”, na mesma pasta.", ""]
    if negocio is None:
        s += [CONVITE, ""]
    return "\n".join(s)


def bloco_acao(a, negocio=None):
    s = [f"### {a['numero']}. {a['acao']}", "",
         f"- **Por quê:** {a['motivo']}",
         f"- **Tipo:** {FRENTE.get(a['frente'], a['frente'])}; assunto: {AREA.get(a['area'], a['area'])}. "
         f"Pergunta {a['pergunta']}."]
    for d in a["dado_e_valor"]:
        v = d["valor"]
        if isinstance(v, list):
            v = " para ".join(n(x) for x in v)
        elif isinstance(v, bool):
            v = "sim" if v else "não"
        elif isinstance(v, (int, float)):
            v = n(v)
        elif v is None:
            v = "sem dado"
        rotulo = d["rotulo"].replace("[anterior, atual]", "(antes e agora)")
        s.append(f"- **Número:** {rotulo}: {v} ({d['periodo']}).")
    for f in [a] + a["outras_fontes"]:
        s.append(f"- **Fonte:** {fonte(f['classe_da_fonte'])}, no guia “{peca(f['peca'])}”: {f['o_que_a_fonte_diz']}.")
    s += [f"- **Cuidado:** {c}" for c in a["contrapontos"]]
    if a["custo_ou_limite"]:
        s.append(f"- **Custo:** {a['custo_ou_limite']}")
    if a["falta"]:
        s.append(f"- **Falta saber:** {'; '.join(a['falta'])}.")
    s += [f"- **Custo guardado:** {x}" for x in custos_guardados(a, negocio)]
    s.append(f"- **Como medir:** {medida(a)}")
    regra = a["regra_de_leitura"]["texto"].rstrip(".")
    if regra == "sem regra na base":
        regra = "nossa pesquisa não tem regra para isso; compare os números e decida"
    s.append(f"- **Manter, aumentar ou trocar:** {regra}.")
    for h in a.get("decisoes_em_analises_anteriores", []):
        s.append(f"- **Antes:** você respondeu “{DECISAO[h['decisao_do_dono']]}” em outra análise.")
    s += [f"- **Sua resposta:** {decisao(a)}", ""]
    return s


def detalhe(doc, nome_json, negocio=None):
    quando = doc["coletado_em"][:10]
    s = ["---", "tags: fruta-baixa, analise, detalhe",
         f"Data de Criacao: {quando}", f"Ultima Atualizacao: {quando}", "connects_to:",
         f"  - {{doc: '{nome_json}', why: 'mesmas acoes em formato lido pelo acompanhamento'}}", "---", "",
         f"> Escopo: detalhe da análise da coleta de {data_br(quando)} | NÃO muda nada no iFood e NÃO calcula lucro", "",
         f"# Detalhe - {doc['loja']} - coleta de {data_br(quando)}", "",
         "Dentro do mesmo grupo a pesquisa não diz qual vem antes. A ordem é a das perguntas."]
    for filtro, titulo in GRUPOS:
        grupo = [a for a in doc["acoes"] if filtro(a)]
        if grupo:
            s += ["", f"## {titulo}", ""]
            for a in grupo:
                s += bloco_acao(a, negocio)
    s += ["## As 12 perguntas", ""]
    for q in doc["perguntas"]:
        s += [f"### {q['pergunta']}. {q['texto']}", "", f"Situação: **{SITUACAO[q['situacao']]}**.", ""]
        s += [f"- {x}" for x in q["achados"]]
        s += [f"- Falta: {x}." for x in q["falta"]]
        acoes = [str(a["numero"]) for a in doc["acoes"] if a["pergunta"] == q["pergunta"]]
        if acoes:
            s.append(f"- Ações desta pergunta: {', '.join(acoes)}.")
        s.append("")
    s += ["## O que esta análise não vê", "",
          "- Custo do prato, margem e lucro. Retorno aqui é sempre em venda." if negocio is None
          else "- Margem e lucro. O custo guardado só é mostrado; retorno aqui é sempre em venda.",
          "- O efeito de qualquer ação. Isso só aparece nas próximas coletas.",
          "- Contato com o cliente final: a rotina não sugere.", ""]
    return "\n".join(s)
