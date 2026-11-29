"""Um bloco por pergunta, na ordem das 12. Cada bloco devolve a resposta e as acoes.

Regra de escrita: afirmar so o que o numero mostra; escrever o periodo que contradiz;
corte escolhido por esta análise sai marcado como "sem referencia na base".
"""
import re
from statistics import median

import indicadores as ind
from comum import data_br, n, nome_simples, pct, reais
from quadros import menores_promocoes, nome_periodo, por_cem

P_FUNIL = "Processo - Diagnosticar o Funil e Escolher a Alavanca"
P_PROMO = "Processo - Promocoes e Cupons Entrar Medir e Sair"
P_CARD = "Processo - Cardapio Topo, Isca e Ancora"
P_CLIENTE = "Processo - Cliente Novo Recorrente e Recuperado"
P_CI = "Processo - Campanha Inteligente"
P_ADS = "Processo - iFood Ads"
P_HITS = "Processo - Hits e Turbo"
P_HORA = "Processo - Horarios Fracos"
P_RANK = "Processo - Ranking e Selo Super"
P_REF = "Processo - Referencia de Comparacao"
P_ROTINA = "Processo - Rotina Semanal e Assistentes do iFood"
P_SEG = "Processo - Ajustes por Segmento"
P_REGIAO = "Processo - Estudo da Regiao"
P_TELA = "Processo - Ler a Tela de Desempenho do Portal"
JUNTAS = ("Posição, foto e descrição são uma ação só e são medidas juntas: não dá para saber qual delas fez "
          "efeito.")
M_DISC = "Motor Neural - Discordancias entre Especialistas"
M_NUM = "Motor Neural - Leitura de Numeros"
T_SUPER = "Template - Metrica - Benchmarks - Cancelamento e Super"
T_CAT = "Template - Metrica - Benchmarks - Pedidos por Categoria"
T_SAZ = "Template - Metrica - Benchmarks - Sazonalidade e Horarios"
T_FUNIL = "Template - Metrica - Portal e Alavancas - Funil e Diagnostico por Etapa"

SEM_REGRA = "sem regra na base"
OFICIAL = "oficial do iFood"
CADERNO = "caderno (base fraca)"
SEM_FONTE = "sem fonte para a ação"
ORDEM_PERIODOS = ["ontem", "3d", "7d", "14d", "30d", "90d"]
NOME_PERIODO = {"ontem": "ontem", "3d": "3 dias", "7d": "7 dias", "14d": "14 dias", "30d": "30 dias", "90d": "90 dias"}
SITUACAO_PORTAL = {"NON_ELIGIBLE": "a loja não pode participar", "PARTICIPATING": "a loja participa",
                   "ELIGIBLE": "a loja pode participar"}
DIA_PT = {"monday": "segunda", "tuesday": "terça", "wednesday": "quarta", "thursday": "quinta",
              "friday": "sexta", "saturday": "sábado", "sunday": "domingo"}
ETAPA_PT = {"visualizacoes": "visualização de item", "sacola": "sacola", "revisao": "revisao",
            "concluidos": "pedido concluído"}

# O que o Template de Pedidos por Categoria traz por segmento (2025 contra 2024, nacional).
MERCADO = {
    "pizza": "pizza: 92 milhões de pedidos no iFood em 2025; sem percentual de crescimento publicado",
    "hamburg": "hambúrguer: 206,6 milhões de pedidos em 2025; no 1o trimestre de 2025, +12% sobre 2024",
    "japones": "japonesa: mais de 50 milhões de pedidos em 2025; crescimento só de 'asiatica' (+23%)",
    "acai": "açaí: 3o produto mais pedido em 2025; +32% no Centro-Oeste (só essa região)",
    "doce": "doces e bolos: +22% (2025 contra 2024)",
    "confeitaria": "doces e bolos: +22% (2025 contra 2024)",
    "sorvete": "sorvete: +25% (2025 contra 2024)",
    "sobremesa": "doces e bolos: +22%; sorvete: +25% (2025 contra 2024)",
    "marmita": "marmita: 52 milhões de pedidos em 2025; +24%",
}


def nome_grupo(nome):
    """Grupo do resultado de promocoes: o portal poe a contagem de combinacoes entre parenteses."""
    limpo = re.sub(r"\s*\(\d+\)$", "", nome)
    return "Hits e entrega grátis" if "hits" in limpo.lower() else limpo


def mudanca_de_limite(mudancas):
    """Frase curta da ultima mudanca do limite diario do anuncio (a lista vem da mais nova para a mais velha)."""
    if not mudancas:
        return ""
    m = re.match(r"(\d\d/\d\d)/\d{4}.*?de R\$ ?([\d.,]+) para R\$ ?([\d.,]+)", mudancas[0])
    if not m:
        return " O limite diário do anúncio já foi mudado antes."
    dia, de, para = m.groups()
    verbo = "cortado" if float(para.replace(".", "").replace(",", ".")) < float(de.replace(".", "").replace(",", ".")) else "aumentado"
    return f" Em {dia} o limite diário do anúncio foi {verbo} de R$ {de} para R$ {para}."


def periodos(c):
    extras = sorted(k for k in c["periodos"] if k.startswith("mes_"))
    return [p for p in ORDEM_PERIODOS if p in c["periodos"]] + extras


def np_(p):
    return NOME_PERIODO.get(p, p.replace("mes_", "mês "))


def intervalo(c, periodo, bloco=None):
    b = c["periodos"].get(periodo, {})
    b = b.get(bloco, b) if bloco else b
    if not b.get("inicio"):
        b = c["periodos"].get(periodo, {})
    return f"{np_(periodo)} ({data_br(b.get('inicio'))} a {data_br(b.get('fim'))})"


class Analise:
    def __init__(self, coleta, rodada=None, rodada_anterior=None, anterior=None, ficha=None, historico=None):
        self.historico = historico or {"coletas": [coleta]}
        self.c, self.r, self.r_ant, self.ant = coleta, rodada, rodada_anterior, anterior
        self.ficha = ficha or {}
        self.j = coleta.get("janela_fixa", {})
        self.acoes, self.respostas, self.perguntas_ao_dono = [], [], []
        self.motivos_de_saida = {}
        self.coletado = coleta["coletado_em"][:10]
        self._atual = None

    # --- ferramentas ---------------------------------------------------------
    def g(self, caminho):
        return ind.pegar(self.c, caminho)

    def loja_regiao(self):
        return ind.loja_do_aluno(self.r)

    def achado(self, texto):
        self._atual["achados"].append(texto)

    def falta(self, texto):
        self._atual["falta"].append(texto)

    def peca(self, *nomes):
        for nome in nomes:
            if nome not in self._atual["pecas"]:
                self._atual["pecas"].append(nome)

    def dado(self, rotulo, valor, periodo, campo):
        return {"rotulo": rotulo, "valor": valor, "periodo": periodo, "campo": campo}

    def indicador(self, nome, como, funcao, parametros, dias, unidade):
        spec = {"funcao": funcao, "parametros": parametros}
        return {"nome": nome, "como_calcular": como, "calculo": spec, "unidade": unidade,
                "dias_para_medir": dias, "valor_de_partida": ind.calcular(spec, self.c, self.r),
                "fonte": "estudo_da_regiao" if funcao in ind.DA_REGIAO else "coleta"}

    def acao(self, chave, frente, area, nivel, forma, titulo, motivo, dados, periodo, fontes,
             indicador, apoio=(), regra=SEM_REGRA, regra_tipo=SEM_REGRA, contrapontos=(),
             custo="", falta=(), dono=None):
        principal = fontes[0]
        self.peca(*[f[0] for f in fontes])
        self.acoes.append({
            "chave": chave, "pergunta": self._atual["pergunta"], "frente": frente, "area": area,
            "nivel": nivel, "forma_de_fruta_baixa": forma,
            "fruta_baixa": bool(forma) and nivel <= 2,
            "acao": titulo, "motivo": motivo, "dado_e_valor": dados, "periodo": periodo,
            "peca": principal[0], "classe_da_fonte": principal[1], "o_que_a_fonte_diz": principal[2],
            "outras_fontes": [{"peca": p, "classe_da_fonte": k, "o_que_a_fonte_diz": t}
                              for p, k, t in fontes[1:]],
            "indicador": indicador["nome"], "como_calcular": indicador["como_calcular"],
            "calculo": indicador["calculo"], "unidade": indicador["unidade"],
            "fonte_do_indicador": indicador["fonte"],
            "valor_de_partida": indicador["valor_de_partida"],
            "indicadores_de_apoio": list(apoio),
            "dias_para_medir": indicador["dias_para_medir"],
            "regra_de_leitura": {
                "tipo": regra_tipo, "texto": regra,
                "como_comparar": "A mesma loja contra ela mesma, em período do mesmo tamanho "
                                 "(Processo - Referência de Comparação)."},
            "contrapontos": list(contrapontos), "custo_ou_limite": custo, "falta": list(falta),
            "texto_para_o_dono": dict(zip(("fazer", "porque", "cuidado", "medir"), dono)),
        })

    def rodar(self):
        blocos = [
            (1, "O que está acontecendo no iFood que poderia estar melhor?", self.p1),
            (2, "Existe ação ou promoção rodando no iFood em que eu não participo?", self.p2),
            (3, "Alguma ação em que eu parei de participar piorou o meu resultado?", self.p3),
            (4, "O que fazer para conseguir cliente novo?", self.p4),
            (5, "O que fazer para recuperar cliente perdido?", self.p5),
            (6, "Onde está a melhor oportunidade: onde tem mais gente nova para me conhecer?", self.p6),
            (7, "Preciso ajustar o cardápio, o funil ou a estrutura do cardápio?", self.p7),
            (8, "Qual produto converte bem e está mal posicionado?", self.p8),
            (9, "Qual oferta ou combo eu não estou vendo e poderia existir?", self.p9),
            (10, "Como está o crescimento ou a queda do mercado do meu nicho?", self.p10),
            (11, "Quais campanhas, inclusive a inteligente e o iFood Ads, existem e eu poderia usar?", self.p11),
            (12, "Como está cada etapa do funil comparada ao padrao do iFood?", self.p12),
        ]
        for numero, texto, funcao in blocos:
            self._atual = {"pergunta": numero, "texto": texto, "situacao": "sem dado",
                           "achados": [], "falta": [], "pecas": []}
            try:
                self._atual["situacao"] = funcao()
            except (KeyError, TypeError, IndexError, ValueError, ZeroDivisionError) as e:
                self._atual["situacao"] = "sem dado"
                self._atual["erro"] = f"{type(e).__name__}: {e}"
                self.falta("o programa não conseguiu ler um campo desta pergunta: " + self._atual["erro"])
            self.respostas.append(self._atual)
        return self

    # --- 1 -------------------------------------------------------------------
    def p1(self):
        self.peca(P_ROTINA, P_RANK, T_SUPER, P_REF, M_NUM)
        vendas = [(p, self.g(f"periodos.{p}.vendas.vendas"), self.g(f"periodos.{p}.vendas.vendas_var_pct"))
                  for p in periodos(self.c) if p != "ontem"]
        vendas = [v for v in vendas if v[1] is not None]
        if not vendas:
            return "sem dado"
        self.achado("Vendas contra o período anterior: " + "; ".join(
            f"{np_(p)} {n(q)} ({pct(v)})" for p, q, v in vendas) + ".")
        sinais = {v > 0 for _, _, v in vendas if v is not None and abs(v) >= 1}
        if len(sinais) > 1:
            self.achado("Os períodos discordam: um sobe e outro cai. Não dá para afirmar tendência de vendas.")

        nota, canc, cham = (self.j.get("super", {}).get("indicadores_na_tela", {}).get(k)
                            for k in ("REVIEWS", "CANCELLATION", "ORDERS_WITH_ERROR"))
        if nota is not None and canc is not None and cham is not None:
            dentro = nota >= 4.7 and canc <= 1 and cham <= 2.5
            self.achado(f"Selo Super na tela: nota {n(nota, 1)}, cancelamento {pct(canc)}, chamados {pct(cham)}. "
                        f"Limites oficiais: 4,7 ou mais, até 1% e até 2,5%. "
                        f"{'Os três estão dentro.' if dentro else 'Ha indicador fora do limite.'}")
        op = self.g("periodos.30d.operacao") or {}
        c30, h30 = op.get("cancelamentos_pct"), op.get("chamados_pct")
        if c30 is not None and h30 is not None:
            self.achado(f"30 dias: cancelamento {pct(c30)} ({pct(op.get('cancelamentos_var_pct'))} contra o anterior); "
                        f"chamados {pct(h30)} ({pct(op.get('chamados_var_pct'))}).")
        outros = []
        for p in ("14d", "90d", "7d"):
            v = self.g(f"periodos.{p}.operacao.chamados_pct")
            if v is not None:
                outros.append(f"{np_(p)}: {pct(v)} ({pct(self.g(f'periodos.{p}.operacao.chamados_var_pct'))})")
        fora = (c30 is not None and c30 > 1) or (h30 is not None and h30 > 2.5)
        piorou = (op.get("chamados_var_pct") or 0) > 0 or (op.get("cancelamentos_var_pct") or 0) > 0
        if h30 is not None and (fora or piorou):
            motivos = op.get("motivos_chamado") or []
            atraso = sum(m["qtd"] for m in motivos if m.get("grupo") == "DELAY")
            total = sum(m["qtd"] for m in motivos)
            self.acao(
                "atrasos-e-chamados", "outra", "ranking e Super", 2 if fora else 3, None,
                "Olhar os pedidos com atraso e chamado antes de gastar para trazer mais gente."
                + (f" Atraso foi {atraso} de {total} chamados em 30 dias." if total else ""),
                "Chamado e cancelamento pesam no selo Super e no ranking. "
                + ("Há indicador acima do limite oficial." if fora else
                   "Hoje estão dentro do limite oficial, mas subiram contra os 30 dias anteriores."),
                [self.dado("chamados", h30, intervalo(self.c, "30d"), "periodos.30d.operacao.chamados_pct"),
                 self.dado("cancelamento", c30, intervalo(self.c, "30d"), "periodos.30d.operacao.cancelamentos_pct")],
                intervalo(self.c, "30d"),
                [(P_RANK, OFICIAL, "chamados e cancelamento entram nos critérios do selo Super"),
                 (T_SUPER, OFICIAL, "cancelamento até 1%; chamados até 2,5%")],
                self.indicador("% de pedidos com chamado, 30 dias",
                               "campo periodos.30d.operacao.chamados_pct (a tela calcula)",
                               "campo", {"caminho": "periodos.30d.operacao.chamados_pct"}, 31, "%"),
                regra="Limite oficial do selo: chamados até 2,5% e cancelamento até 1%, em 3 meses. "
                      "Quanto de queda conta como melhora: sem regra na base.",
                regra_tipo="limite oficial",
                contrapontos=(["Chamados em outros períodos (variação contra o anterior): " + "; ".join(outros) + "."]
                              if outros else [])
                + ["Corrigir a operação antes de gastar em anúncio é a ordem que esta análise sugere, não regra do iFood."],
                custo="Não pede gasto no iFood. Mexer em prazo, raio ou equipe é decisão do dono.",
                dono=("Olhar os pedidos que atrasaram ou geraram reclamação antes de gastar para trazer mais gente.",
                      f"Em 30 dias, {pct(h30)} dos pedidos tiveram chamado ({atraso} de {total} por atraso).",
                      ("Há número acima do limite do iFood." if fora else
                       "Hoje está dentro do limite do iFood; o alerta é que subiu contra os 30 dias anteriores.")
                      + self.chamados_curtos(),
                      "pedidos com chamado, em 30 dias"))
        alertas = self.g("janela_fixa.acoes_preventivas.alertas") or []
        for a in alertas:
            self.achado(f"Alerta do iFood aberto na tela: '{a.get('titulo')}', criado em "
                        f"{data_br(a.get('criado_em'))}. Conferir a data antes de agir.")
        self.falta("aceite do pedido em menos de 1 minuto e avaliações sem resposta não são coletados")
        return "respondida"

    def chamados_curtos(self):
        """Os dois periodos curtos juntos: citar so o que favorece a leitura engana."""
        partes = []
        for p, rotulo in (("14d", "14"), ("7d", "7")):
            v = self.g(f"periodos.{p}.operacao.chamados_var_pct")
            if v is not None:
                verbo = "ficou igual" if v == 0 else ("subiu " if v > 0 else "caiu ") + pct(abs(v))
                partes.append(f"nos últimos {rotulo} dias {verbo}")
        return (" Contra o período anterior, " + " e ".join(partes) + ".") if partes else ""

    # --- 2 -------------------------------------------------------------------
    def p2(self):
        self.peca(P_PROMO, P_CI, P_HITS, P_TELA)
        promo = self.j.get("promocoes")
        if not promo:
            return "sem dado"
        linhas = [dict(zip(promo["minhas_promocoes"]["colunas"], l)) for l in promo["minhas_promocoes"]["linhas"]]
        com = [l for l in linhas if l.get("pedidos")]
        self.achado(f"Minhas promoções: {len(linhas)} linhas; {len(com)} com pedido"
                    + (": " + ", ".join(f"{nome_simples(l['nome'])} ({n(l['pedidos'])})" for l in com) if com else "") + ".")
        for s in promo.get("sazonais") or []:
            situacao = SITUACAO_PORTAL.get(s["status"], "situação que o portal não explica")
            self.achado(f"Campanha sazonal “{s['nome']}”: {situacao} (o motivo não foi gravado).")
        entrega = self.g("periodos.30d.clientes.area_de_entrega.entregue_por")
        if entrega == "MERCHANT":
            self.achado("iFood Turbo: a loja entrega por conta própria. A regra oficial pede logística do iFood.")
        if promo.get("participa_hits") is False:
            self.hits_fora()
        ci = self.j.get("campanha_inteligente", {})
        if ci.get("participando") is False:
            self.ci_fora_de_tudo()
        elif ci.get("promocoes"):
            self.ci_entradas(ci["promocoes"])
        self.falta("o portal não mostra qual promoção do iFood a loja está perdendo; o catálogo traz só tipos")
        return "com ressalva"

    def ci_fora_de_tudo(self):
        self.acao(
            "entrar-campanha-inteligente", "promocao", "Campanha Inteligente", 2,
            "promocao disponivel e nao usada",
            "Decidir se entra na Campanha Inteligente, com teto de gasto por dia.",
            "A coleta mostra que a loja não participa.",
            [self.dado("participando", False, "dia da coleta", "janela_fixa.campanha_inteligente.participando")],
            "retrato do dia da coleta",
            [(P_CI, OFICIAL, "paga por pedido; mínimo de R$ 100 por dia (página de 2024, atualizada 2025)"),
             (M_DISC, "opinião de Eduardo Nanni e de João Pedro Gonçalves, em sentidos diferentes",
              "ligar no inicio ou só com clientes já formados: sem desempate")],
            self.indicador("vendas em 7 dias", "campo periodos.7d.vendas.vendas", "campo",
                           {"caminho": "periodos.7d.vendas.vendas"}, 8, "pedidos"),
            custo="A loja paga parte do desconto. O custo do prato fica fora desta análise.",
            dono=("Decidir se entra na Campanha Inteligente, com um limite de gasto por dia.", "Hoje a loja não participa.",
                  "A loja paga parte do desconto, e especialistas discordam sobre quando ligar.", "pedidos em 7 dias"))

    def ci_entradas(self, p):
        por_nome = {}
        for linha in p["linhas"]:
            x = dict(zip(p["colunas"], linha))
            soma = por_nome.setdefault(p["nomes"][x["i_nome"]], [0, 0])
            soma[0] += x["participando"]
            soma[1] += x["nao_participando"]
        fora = sum(b for _, b in por_nome.values())
        if not fora:
            self.achado("Campanha Inteligente: a loja participa de todas as entradas da lista.")
            return
        nunca = [nome for nome, (a, b) in por_nome.items() if b and not a]
        parciais = [f"{nome_simples(nome)} ({b} fora de {a + b})" for nome, (a, b) in por_nome.items() if b and a]
        total = p.get("total")
        self.achado(f"Campanha Inteligente: {n(total)} entradas na lista, {fora} como 'Não participando'. "
                    f"Nomes sem nenhuma participação: {'; '.join(nome_simples(x) for x in nunca) or 'nenhum'}. "
                    f"Nomes com participação parcial: {'; '.join(parciais) or 'nenhum'}.")
        citados = nunca or [nome for nome, (a, b) in por_nome.items() if b]
        entradas = sum(por_nome[x][1] for x in citados)
        dia = data_br(self.c["coletado_em"])
        do_portal = "; ".join(f"“{x}”" for x in nunca)
        sem_sigla = "; ".join(f"“{nome_simples(x)}”" for x in nunca)
        iguais = sorted({m for x in nunca for m in re.findall(r"\d+%", x)
                         if any(m in outro and a for outro, (a, _) in por_nome.items() if outro not in nunca)})
        if nunca:
            titulo = (f"Conferir na Campanha Inteligente a oferta que no portal se chama {do_portal}, em que a loja "
                      f"estava fora em {dia}, e decidir se entra.")
        else:
            titulo = f"Conferir as {fora} entradas soltas da Campanha Inteligente em que a loja estava fora em {dia}."
        self.acao(
            "campanhas-ci-sem-participar", "promocao", "Campanha Inteligente", 3, None, titulo,
            f"A oferta citada soma {entradas} de {n(total)} entradas da lista; no total a loja está fora de {fora}. "
            "O peso é pequeno. O portal não diz se a loja perde venda por isso, e ficar fora pode ter sido escolha.",
            [self.dado("entradas sem participar na oferta citada", entradas, "retrato do dia da coleta",
                       "janela_fixa.campanha_inteligente.promocoes.linhas"),
             self.dado("entradas na lista", total, "retrato do dia da coleta",
                       "janela_fixa.campanha_inteligente.promocoes.total")],
            "retrato do dia da coleta",
            [(P_PROMO, CADERNO, "conferir toda semana em quais promoções a loja está inscrita"),
             (P_CI, OFICIAL, "o iFood escolhe o cliente; a loja paga só quando a campanha gera pedido"),
             (M_DISC, "opinião de Raphael Silva e de Eduardo Nanni, em sentidos diferentes",
              "ligar o Clube junto com a Campanha: sem desempate")],
            self.indicador("entradas sem participar na oferta citada",
                           "soma da coluna nao_participando só dos nomes citados",
                           "inscricoes_ci_fora", {"nomes": citados}, 8, "entradas"),
            apoio=[self.indicador("pedidos da Campanha Inteligente em 7 dias",
                                  "soma de pedidos do grupo 'Campanha inteligente' em periodos.7d.marketing.por_promocao",
                                  "pedidos_de_grupo", {"periodo": "7d", "prefixo": "campanha inteligente"}, 9, "pedidos")],
            contrapontos=["A coleta não diz o que separa uma entrada de outra com o mesmo nome (item ou período).",
                          "O número de pedidos da campanha inteira não mede o efeito desta oferta sozinha."],
            custo="Cada pedido da campanha custa dinheiro a loja (até R$ 5 por pedido na tela). "
                  "Conferir se o preço cobre antes de entrar.",
            falta=["motivo de a loja estar fora", "custo do prato"],
            dono=((f"Olhar no portal a oferta {sem_sigla} e decidir se entra." if nunca else
                   "Olhar no portal as ofertas da Campanha Inteligente em que a loja está de fora e decidir."),
                  f"Em {dia}, a loja estava fora: {entradas} de {n(total)} entradas da lista.",
                  "É o retrato de um dia e o peso é pequeno. Ficar de fora pode ter sido escolha sua."
                  + (f" Há outras ofertas de {' e '.join(iguais)} em que a loja participa; esta é outra." if iguais else ""),
                  "quantas entradas dessa oferta continuam de fora"))

    def hits_fora(self):
        v30, nota, canc = (self.g("periodos.30d.vendas.vendas"), self.g("janela_fixa.avaliacoes.loja.nota"),
                           self.g("periodos.30d.operacao.cancelamentos_pct"))
        if None in (v30, nota, canc):
            return
        if v30 >= 100 and nota >= 3 and canc < 10:
            self.acao(
                "avaliar-entrada-hits", "promocao", "Hits e Turbo", 2, "promocao disponivel e nao usada",
                "Conferir os pratos no portal e decidir se entra no iFood Hits.",
                "A loja cumpre os três critérios oficiais que a coleta mede e não participa.",
                [self.dado("pedidos em 30 dias", v30, intervalo(self.c, "30d"), "periodos.30d.vendas.vendas"),
                 self.dado("nota", nota, "90 dias", "janela_fixa.avaliacoes.loja.nota"),
                 self.dado("cancelamento %", canc, intervalo(self.c, "30d"), "periodos.30d.operacao.cancelamentos_pct")],
                intervalo(self.c, "30d"),
                [(P_HITS, OFICIAL,
                  "100 pedidos em 30 dias, nota 3 ou mais, cancelamento abaixo de 10%, prato de R$ 15 a R$ 60")],
                self.indicador("vendas em 7 dias", "campo periodos.7d.vendas.vendas", "campo",
                               {"caminho": "periodos.7d.vendas.vendas"}, 8, "pedidos"),
                custo="Hits é desconto no prato e na entrega. Fazer a conta por pedido.",
                dono=("Conferir os pratos no portal e decidir se entra no Hits.",
                      "A loja cumpre os três critérios do iFood que a coleta mede e não participa.",
                      "É desconto no prato e na entrega: fazer a conta por pedido.", "pedidos em 7 dias"))

    # --- 3 -------------------------------------------------------------------
    def p3(self):
        self.peca(P_PROMO, P_REF, P_TELA, P_ROTINA)
        limite = None
        for quando, texto in (l[:2] for l in self.g("janela_fixa.anuncios.atividades.linhas") or []):
            if "limite" in ind.norm(texto):
                limite = limite or f"{quando}: {texto}"
        if limite:
            self.achado(f"Última mudança de limite do anúncio registrada no portal: {limite}. "
                        "A coleta não traz o anúncio antes e depois; não dá para dizer se piorou.")
        if not self.ant:
            self.falta("e preciso uma coleta feita 6 dias ou mais antes desta; este histórico ainda não tem")
            self.falta("o portal não tem relatório que aponte perda por ter saido de uma ação")
            return "sem dado"

        def ativas(c):
            m = ind.pegar(c, "janela_fixa.promocoes.minhas_promocoes") or {}
            linhas = [dict(zip(m.get("colunas", []), l)) for l in m.get("linhas", [])]
            return {l["nome"]: l for l in linhas if l.get("status") == "PARTICIPATING"}

        antes, agora = ativas(self.ant), ativas(self.c)
        sairam = sorted(set(antes) - set(agora))
        v0 = ind.pegar(self.ant, "periodos.7d.vendas.vendas")
        v1 = self.g("periodos.7d.vendas.vendas")
        quando = data_br(self.ant["coletado_em"])
        self.achado(f"Comparado com a coleta de {quando}: vendas de 7 dias de {n(v0)} para {n(v1)}.")
        if not sairam:
            self.achado("Nenhuma promoção em que a loja participava sumiu da lista.")
            return "com ressalva"
        self.achado("Promoções que saíram da lista de participação: " + "; ".join(nome_simples(x) for x in sairam) + ".")
        for nome in sairam[:3]:
            pedidos = antes[nome].get("pedidos")
            if not pedidos or v0 is None or v1 is None or v1 >= v0:
                continue
            self.acao(
                "avaliar-volta:" + ind.norm(nome), "promocao", "promocoes", 1, "acao abandonada que piorou",
                f"Decidir se volta para a promoção '{nome}'.",
                "Ela trazia pedido, saiu da lista, e as vendas de 7 dias caíram. Isso é coincidência no tempo, "
                "não prova de causa.",
                [self.dado("pedidos da promoção antes", pedidos, "coleta de " + quando,
                           "janela_fixa.promocoes.minhas_promocoes.linhas"),
                 self.dado("vendas 7 dias antes", v0, "coleta de " + quando, "periodos.7d.vendas.vendas"),
                 self.dado("vendas 7 dias agora", v1, intervalo(self.c, "7d"), "periodos.7d.vendas.vendas")],
                intervalo(self.c, "7d"),
                [(P_PROMO, OFICIAL, "o botão 'Reativar' repete campanha antiga")],
                self.indicador("vendas em 7 dias", "campo periodos.7d.vendas.vendas", "campo",
                               {"caminho": "periodos.7d.vendas.vendas"}, 8, "pedidos"),
                contrapontos=["Comparar antes e depois é proposta desta base, não método do iFood."],
                custo="O botão 'Reativar' repete campanha antiga. Voltar pode custar desconto.",
                dono=(f"Decidir se volta para a promoção “{nome_simples(nome)}”.",
                      f"Ela saiu da sua lista e as vendas de 7 dias foram de {n(v0)} para {n(v1)}.",
                      "As duas coisas aconteceram juntas; isso não prova a causa.", "vendas em 7 dias"))
        return "com ressalva"

    # --- 4 -------------------------------------------------------------------
    def p4(self):
        self.peca(P_CLIENTE, P_PROMO, P_ADS, M_DISC, M_NUM)
        lista = [(p, self.g(f"periodos.{p}.vendas.clientes_novos"), self.g(f"periodos.{p}.vendas.clientes_novos_var_pct"))
                 for p in periodos(self.c) if p != "ontem"]
        lista = [x for x in lista if x[1] is not None]
        if lista:
            self.achado("Clientes novos (aba Vendas): " + "; ".join(
                f"{np_(p)} {n(q)} ({pct(v)})" for p, q, v in lista) + ".")
            if len({v > 0 for _, _, v in lista if v is not None and abs(v) >= 1}) > 1:
                self.achado("Os períodos discordam. Não dá para afirmar que cliente novo está caindo ou subindo.")
        par = self.g("periodos.30d.clientes.perfil.novos")
        datas = self.g("periodos.30d.clientes.perfil.comparando")
        if par and datas:
            self.achado(f"Perfil de clientes: novos de {n(par[0])} ({data_br(datas[0])}) para {n(par[1])} "
                        f"({data_br(datas[1])}). As duas abas contam de jeitos diferentes.")
        self.anuncio_verba()
        self.primeira_compra()
        self.perguntas_ao_dono.append("A loja é nova? Nossa pesquisa não diz o que conta como loja nova, e o caminho muda.")
        self.falta("clientes novos por promoção só aparecem no destaque da melhor promoção")
        return "com ressalva" if lista or par else "sem dado"

    def primeira_compra(self):
        cupons = self.g("janela_fixa.paineis_de_promocao.cupons")
        p = self.g("janela_fixa.campanha_inteligente.promocoes")
        contra = []
        if p:
            dentro = fora = 0
            for linha in p["linhas"]:
                x = dict(zip(p["colunas"], linha))
                if "novos" in ind.norm(p["nomes"][x["i_nome"]]):
                    dentro += x["participando"]
                    fora += x["nao_participando"]
            texto = (f"Campanha Inteligente, ofertas com 'Novos' no nome: {n(dentro)} entradas participando e "
                     f"{n(fora)} fora (agrupado pelo nome, escolha desta análise).")
            self.achado(texto)
            contra.append(texto + " A loja já tem oferta para novos por esse caminho.")
        if cupons:
            self.achado(f"Cupons da própria loja lidos no painel: {len(cupons)}. Conferir o público de cada um.")
            return
        self.falta("a coleta não mostra se a loja tem cupom próprio para cliente novo")
        q = self.g("periodos.30d.vendas.clientes_novos")
        if q is None:
            return
        linhas_cupom = [c for c in ind.combinacoes(self.c, "30d") or [] if "cupom" in ind.norm(c["nome"])]
        cupom_visto = [
            f"Há uma linha '{nome_simples(c['nome'])}' no resultado de promoções: {n(c['pedidos'])} pedidos e {reais(c['investimento'])} "
            "pagos pela loja em 30 dias. A coleta não informa o público dela; pode ser a que já atende cliente novo."
            for c in linhas_cupom]
        for texto in cupom_visto:
            self.achado(texto)
        self.acao(
            "primeira-compra-cupom-novos", "primeira compra", "promocoes", 3, None,
            "Conferir no portal se existe cupom da loja para 'Novos clientes'. Se não existir, decidir se cria um "
            "cupom ou frete de primeira compra, com pedido mínimo e janela curta.",
            "A base indica cupom por público, e a coleta não informa o público de nenhum cupom da loja.",
            [self.dado("clientes novos", q, intervalo(self.c, "30d"), "periodos.30d.vendas.clientes_novos"),
             self.dado("variação contra os 30 dias anteriores (%)",
                       self.g("periodos.30d.vendas.clientes_novos_var_pct"), intervalo(self.c, "30d"),
                       "periodos.30d.vendas.clientes_novos_var_pct"),
             self.dado("variação em 7 dias (%)", self.g("periodos.7d.vendas.clientes_novos_var_pct"),
                       intervalo(self.c, "7d"), "periodos.7d.vendas.clientes_novos_var_pct")],
            "30 e 7 dias",
            [(P_CLIENTE, OFICIAL, "o Cupom Flexível e a Taxa de Entrega Flexível têm o público 'Novos clientes'"),
             (P_CLIENTE, "opinião de Raphael Silva", "frete grátis só na primeira compra"),
             (P_PROMO, OFICIAL, "janela de 3 a 7 dias e pedido mínimo"),
             (M_DISC, "opinião de Eduardo Nanni e de João Pedro Gonçalves, em sentidos diferentes",
              "cupom de R$ 12 em loja sem muito volume: sem desempate")],
            self.indicador("clientes novos em 7 dias", "campo periodos.7d.vendas.clientes_novos", "campo",
                           {"caminho": "periodos.7d.vendas.clientes_novos"}, 8, "clientes"),
            contrapontos=cupom_visto + contra
            + ["Cliente novo de 7 dias oscila e depende de outras ações ligadas ao mesmo tempo."],
            custo="Cupom e frete custam dinheiro a loja.", falta=["público dos cupons atuais", "custo do prato"],
            dono=("Conferir no portal para quem vale cada cupom da loja. Se nenhum for para cliente novo, decidir se cria um.",
                  f"Foram {n(q)} clientes novos em 30 dias.",
                  (f"Já aparece um cupom com {n(linhas_cupom[0]['pedidos'])} pedidos em 30 dias; não sabemos para quem ele vale."
                   if linhas_cupom else "Não sabemos se já existe um cupom assim.")
                  + (f" Nos últimos 7 dias os clientes novos subiram {pct(self.g('periodos.7d.vendas.clientes_novos_var_pct'))}."
                     if (self.g('periodos.7d.vendas.clientes_novos_var_pct') or 0) > 0 else ""),
                  "clientes novos em 7 dias"))

    def anuncio_verba(self):
        ads = self.g("periodos.30d.anuncios")
        if not ads or ads.get("sem_anuncio_ativo"):
            if ads:
                self.anuncio_ausente()
            else:
                self.falta("a coleta não traz o anúncio")
            return
        r = ads["resumo"]
        self.achado(f"Anúncio, {intervalo(self.c, '30d', 'anuncios')}: {n(r.get('pedidos'))} pedidos, "
                    f"{n(r.get('novos_clientes'))} clientes novos, {reais(r.get('investido'))} investidos, "
                    f"{reais(r.get('vendas'))} em vendas (venda, não lucro).")
        dias = ind.fins_de_verba(self.c, "30d")
        faixa = self.g("periodos.30d.vendas.melhor_horario_sex_a_dom.faixa")
        if not dias or not faixa:
            self.falta("sem registro do horário em que a verba do anúncio acaba")
            return
        inicio, fim = faixa.split(" - ")
        corte = int(inicio[:2])
        antes = sum(1 for m in dias.values() if m < corte * 60)
        total = (self._dias_janela("30d") or len(dias))
        if antes * 2 < total:
            return
        hm = lambda m: f"{m // 60}h{m % 60:02d}"
        ordem = self.g("periodos.30d.anuncios.funil.pedidos_por_dia") or {}
        por_dia = dict(zip(ordem.get("nomes", []), ordem.get("vals", [])))
        fds = sum(por_dia.get(d, 0) for d in ("Sex", "Sáb", "Dom"))
        soma = sum(por_dia.values())
        contra = ["O horário das vendas junta pedidos de qualquer origem. Isso não prova ganho com mais verba.",
                  "Nada prova que o fim da verba cause a diferença de visitas.",
                  "A leitura 'anúncio parado depois do fim da verba' é nossa, a partir do registro."]
        if soma:
            contra.append(f"Pelo anúncio, sexta a domingo fez {fds} de {soma} pedidos "
                          f"({', '.join(f'{d} {v}' for d, v in por_dia.items())}). Não aponta mais verba no fim de semana.")
        o7 = self.g("periodos.7d.anuncios.funil.pedidos_por_dia") or {}
        d7 = dict(zip(o7.get("nomes", []), o7.get("vals", [])))
        if d7:
            contra.append(f"Em 7 dias: sexta a domingo {sum(d7.get(d, 0) for d in ('Sex', 'Sáb', 'Dom'))} "
                          f"de {sum(d7.values())} (sexta {d7.get('Sex', 0)}).")
        for chave, rotulo in (("horarios_seg_a_qui", "segunda a quinta"), ("horarios_sex_a_dom", "sexta a domingo")):
            hs = self.g(f"periodos.30d.vendas.{chave}") or []
            parte = next((h["vendas"] for h in hs if h["faixa"] == faixa), None)
            if parte is not None:
                contra.append(f"Vendas de {faixa}, {rotulo}: {n(parte)} de {n(sum(h['vendas'] for h in hs))}.")
        mudancas = [f"{l[0]}: {l[1]}" for l in self.g("janela_fixa.anuncios.atividades.linhas") or []
                    if "limite" in ind.norm(l[1])]
        if mudancas:
            contra.insert(0, f"O limite diário do anúncio já foi mudado: {mudancas[0]}. A coleta não mostra o "
                             "resultado antes e depois dessa mudança.")
        contra.append("O período de anúncio inclui o dia da coleta, que ainda não terminou.")
        r7 = self.g("periodos.7d.anuncios.resumo") or {}
        # resultado ja provado (retorno positivo) que falta exposicao: a verba acaba antes do fim do jantar
        fim_jantar = int(fim[:2]) or 24
        antes_do_fim = sum(1 for m in dias.values() if m < fim_jantar * 60)
        provado = bool(antes_do_fim * 2 > total and (r.get("retorno_por_real") or 0) > 0
                       and r.get("investido") and r.get("vendas")
                       and (r7.get("retorno_por_real") is None or r7["retorno_por_real"] > 0))
        resultado = (f"em 30 dias, {reais(r.get('investido'))} investidos trouxeram {reais(r.get('vendas'))} "
                     "em vendas") if provado else ""
        self.acao(
            "anuncio-verba-acaba-cedo", "cliente novo", "iFood Ads", 1 if provado else 3,
            "resultado provado que falta exposicao" if provado else None,
            f"Testar por 2 semanas a verba do anúncio durando até o fim da faixa {faixa}: ver no portal se dá para "
            "ajustar o turno com a mesma verba; aumentar a verba só se o dono aceitar o gasto.",
            (f"O anúncio dá retorno ({resultado}) e a verba" if provado else "A verba")
            + f" acabou antes das {corte}h em {antes} de {total} dias.",
            [self.dado("dias com fim da verba registrado", len(dias), intervalo(self.c, "30d", "anuncios"),
                       "janela_fixa.anuncios.atividades.linhas"),
             self.dado(f"dias com fim antes das {corte}h", antes, intervalo(self.c, "30d", "anuncios"),
                       "janela_fixa.anuncios.atividades.linhas"),
             self.dado("primeiro e último horário de fim", f"{hm(min(dias.values()))} a {hm(max(dias.values()))}",
                       intervalo(self.c, "30d", "anuncios"), "janela_fixa.anuncios.atividades.linhas"),
             self.dado("pedidos pelo anúncio", r.get("pedidos"), intervalo(self.c, "30d", "anuncios"),
                       "periodos.30d.anuncios.resumo.pedidos")],
            intervalo(self.c, "30d", "anuncios"),
            [(P_ADS, SEM_FONTE, "a base não tem regra sobre a verba que acaba antes do fim do jantar; "
                                "a ideia de testar é desta análise, assim como o prazo de medida"),
             (P_FUNIL, OFICIAL, "poucas visitas é assunto de visibilidade; não fala de verba")],
            self.indicador("pedidos pelo anúncio em 7 dias", "campo periodos.7d.anuncios.resumo.pedidos", "campo",
                           {"caminho": "periodos.7d.anuncios.resumo.pedidos"}, 15, "pedidos"),
            apoio=[self.indicador(f"dias com a verba acabando antes das {corte}h, em 7 dias",
                                  "registro 'fim do orcamento' dentro da janela do anúncio de 7 dias",
                                  "dias_verba_acabou_antes", {"periodo": "7d", "hora": corte}, 15, "dias"),
                   self.indicador("custo por cliente novo do anúncio, 7 dias",
                                  "campo periodos.7d.anuncios.resumo.custo_aquisicao", "campo",
                                  {"caminho": "periodos.7d.anuncios.resumo.custo_aquisicao"}, 15, "R$")],
            contrapontos=contra,
            custo="Mais verba é dinheiro novo. R$ 8,50 por R$ 1 é promessa do iFood, não meta.",
            falta=["custo do prato", "se o portal deixa mudar o turno sem aumentar a verba"],
            dono=(("Fazer o anúncio durar o jantar inteiro por 2 semanas. Ver no portal como fazer isso sem gastar "
                   "mais; gasto novo só com o seu sim." if provado else
                   "Ver no portal se dá para o anúncio durar até o fim do jantar sem gastar mais. Só aumentar a verba "
                   "se você aceitar o gasto."),
                  (f"O anúncio já mostrou resultado: {resultado}. Mas a" if provado else "A")
                  + f" verba do dia acabou antes das {corte}h em {antes} de {total} dias.",
                  "Retorno é venda, não lucro. Nada prova que mais tempo no ar venda mais."
                  + (f" Pelo anúncio, sexta a domingo trouxe {fds} de {soma} pedidos." if soma else "")
                  + mudanca_de_limite(mudancas),
                  "pedidos pelo anúncio em 7 dias"))

    def _dias_janela(self, periodo):
        from comum import dia_de
        a = self.g(f"periodos.{periodo}.anuncios.inicio")
        b = self.g(f"periodos.{periodo}.vendas.fim")
        return (dia_de(b) - dia_de(a)).days + 1 if a and b else None

    def anuncio_ausente(self):
        nivel = self.g("janela_fixa.inicio.nivel_super")
        canc = self.g("periodos.30d.operacao.cancelamentos_pct")
        if nivel is None or nivel < 2:
            self.achado("Sem anúncio ativo. O nível Super necessário (2 ou mais) não foi confirmado.")
            return
        self.acao(
            "avaliar-anuncio", "cliente novo", "iFood Ads", 2, "promocao disponivel e nao usada",
            "Passar o checklist de prontidão e decidir se liga o anúncio com a menor verba por 2 a 3 semanas.",
            f"Não há anúncio ativo e a loja esta no nível {n(nivel)} do programa Super.",
            [self.dado("nível Super", nivel, "dia da coleta", "janela_fixa.inicio.nivel_super"),
             self.dado("cancelamento %", canc, intervalo(self.c, "30d"), "periodos.30d.operacao.cancelamentos_pct")],
            "retrato do dia da coleta",
            [(P_ADS, OFICIAL, "nível 2 ou mais; operação estável; cardápio pronto; começar pequeno")],
            self.indicador("clientes novos em 7 dias", "campo periodos.7d.vendas.clientes_novos", "campo",
                           {"caminho": "periodos.7d.vendas.clientes_novos"}, 15, "clientes"),
            custo="Anúncio gasta dinheiro todo dia.", falta=["margem do prato", "fotos"],
            dono=("Conferir se a loja está pronta e decidir se liga o anúncio do iFood com a menor verba.",
                  "Não há anúncio ligado e a loja tem o nível que o iFood pede.", "Gasta dinheiro todo dia.",
                  "clientes novos em 7 dias"))

    # --- 5 -------------------------------------------------------------------
    def p5(self):
        self.peca(P_CLIENTE, P_PROMO, P_REF, M_DISC)
        perfil = self.g("periodos.30d.clientes.perfil")
        if not perfil:
            return "sem dado"
        datas = perfil.get("comparando", [None, None])
        partes = []
        for chave, rotulo in (("em_alerta", "em alerta (30 dias ou mais sem pedir)"),
                              ("sumidos", "sumidos (90 dias ou mais)"), ("recuperados", "recuperados")):
            a, b = perfil[chave]
            partes.append(f"{rotulo}: {n(a)} para {n(b)}")
        self.achado(f"De {data_br(datas[0])} para {data_br(datas[1])} (a tela compara um mês antes) - " + "; ".join(partes) + ".")
        dias = self.g("periodos.30d.marketing.clientes_recuperados")
        if dias:
            soma = sum(d[2] for d in dias)
            self.achado(f"Recuperados com promoção, soma dos dias do período: {n(soma)}. A mesma pessoa pode contar mais de uma vez.")
        self.falta("a base não tem taxa publica de recompra; a loja se compara com ela mesma")
        self.falta("nomes de clientes não saem, e contato com cliente final está fora do escopo")
        alerta = perfil["em_alerta"]
        if alerta[1] <= alerta[0] and perfil["recuperados"][1] >= perfil["recuperados"][0]:
            return "com ressalva"
        h = self.g("periodos.30d.operacao.chamados_pct")
        cupons = self.g("janela_fixa.paineis_de_promocao.cupons")
        extra = []
        p = self.g("janela_fixa.campanha_inteligente.promocoes")
        if p:
            col = p["colunas"]
            rec = [dict(zip(col, l)) for l in p["linhas"]]
            rec = [x for x in rec if ind.norm(p["objetivos"][x["i_objetivo"]]).startswith("recuperar")]
            extra.append(f"A Campanha Inteligente já tem {n(sum(x['participando'] for x in rec))} inscrições com objetivo "
                         f"'recuperar' e {n(sum(x['nao_participando'] for x in rec))} fora.")
        self.acao(
            "recuperar-clientes-perdidos", "promocao", "recuperar cliente", 3, None,
            "Primeiro corrigir o que gera atraso e chamado. Depois conferir se já existe cupom da loja para 'Clientes "
            "perdidos' e decidir entre cupom flexível ou taxa de entrega 'Recuperar clientes', em janela curta.",
            f"Clientes em alerta foram de {n(alerta[0])} para {n(alerta[1])} e recuperados de "
            f"{n(perfil['recuperados'][0])} para {n(perfil['recuperados'][1])}.",
            [self.dado("em alerta [anterior, atual]", alerta, f"{data_br(datas[0])} contra {data_br(datas[1])}",
                       "periodos.30d.clientes.perfil.em_alerta"),
             self.dado("recuperados [anterior, atual]", perfil["recuperados"],
                       f"{data_br(datas[0])} contra {data_br(datas[1])}", "periodos.30d.clientes.perfil.recuperados"),
             self.dado("chamados %", h, intervalo(self.c, "30d"), "periodos.30d.operacao.chamados_pct")],
            f"{data_br(datas[0])} contra {data_br(datas[1])}",
            [(P_CLIENTE, OFICIAL, "perdido é quem não pede há mais de 30 dias; há o público 'Clientes perdidos'"),
             (P_CLIENTE, "opinião de Raphael Silva", "só investir em recuperar depois de corrigir os erros da operação"),
             (M_DISC, "opinião de João Pedro Gonçalves, Fernando Mello e Raphael Silva",
              "cupom contínuo contra reter por serviço: sem desempate")],
            self.indicador("clientes recuperados no perfil", "segundo número de periodos.30d.clientes.perfil.recuperados",
                           "perfil_atual", {"periodo": "30d", "grupo": "recuperados"}, 31, "clientes"),
            apoio=[self.indicador("clientes em alerta no perfil", "segundo número de periodos.30d.clientes.perfil.em_alerta",
                                  "perfil_atual", {"periodo": "30d", "grupo": "em_alerta"}, 31, "clientes")],
            contrapontos=extra, custo="Cupom e frete custam dinheiro a loja.",
            falta=[] if cupons else ["se já existe cupom próprio para clientes perdidos"],
            dono=("Corrigir primeiro o que atrasa os pedidos. Depois decidir uma oferta curta para quem parou de pedir.",
                  f"Clientes há 30 dias ou mais sem pedir: de {n(alerta[0])} para {n(alerta[1])}. "
                  f"Clientes que voltaram: de {n(perfil['recuperados'][0])} para {n(perfil['recuperados'][1])}.",
                  "A tela compara com um mês antes."
                  + (" A Campanha Inteligente já tem ofertas para trazer cliente de volta." if extra else ""),
                  "clientes recuperados no mês"))
        return "com ressalva"

    # --- 6 -------------------------------------------------------------------
    def p6(self):
        self.peca(P_FUNIL, P_HORA, T_SAZ, P_ROTINA, P_REGIAO)
        usados, abaixo = [], {}
        for p in periodos(self.c):
            loja = self.g(f"periodos.{p}.cardapio.funil.sua_loja.visitas.qtd")
            conc = self.g(f"periodos.{p}.cardapio.funil.concorrencia.visitas.qtd")
            if loja is None or not conc:
                continue
            usados.append(f"{np_(p)}: {n(loja)} contra {n(conc)}")
            abaixo[p] = (loja, conc)
        if usados:
            self.achado("Visitas da loja contra a concorrência do painel - " + "; ".join(usados) + ".")
        raio = self.g("periodos.30d.clientes.por_raio")
        if raio:
            top = sorted(raio, key=lambda x: -x["clientes"])[:3]
            self.achado("Faixas de distância com mais clientes em 30 dias: " + "; ".join(
                f"{n(x['km'], None)} km ({n(x['clientes'])}, {pct(x['variacao_pct'])})" for x in top)
                + ". São todos os clientes, não só os novos.")
        menor = {p: a < b for p, (a, b) in abaixo.items()}
        if menor.get("7d") and menor.get("30d"):
            contradiz = "; ".join(f"em {nome_periodo(p)} a loja teve {n(a)} e as parecidas {n(b)}"
                                  for p, (a, b) in abaixo.items() if a >= b)
            contradiz = f"Contradiz: {contradiz}." if contradiz else ""
            self.acao(
                "visitas-abaixo-da-concorrencia", "comparacao com benchmark", "funil", 3, None,
                "Revisar nome da loja, categorias e foto de capa no aplicativo. Cupom ou frete grátis só depois, "
                "se o dono aceitar o custo.",
                "A loja tem menos visitas que a concorrência do painel em 7 e em 30 dias. " + contradiz,
                [self.dado("visitas da loja", self.g(f"periodos.{p}.cardapio.funil.sua_loja.visitas.qtd"),
                           intervalo(self.c, p, "cardapio"), f"periodos.{p}.cardapio.funil.sua_loja.visitas.qtd")
                 for p in ("7d", "30d")] +
                [self.dado("visitas da concorrência", self.g(f"periodos.{p}.cardapio.funil.concorrencia.visitas.qtd"),
                           intervalo(self.c, p, "cardapio"), f"periodos.{p}.cardapio.funil.concorrencia.visitas.qtd")
                 for p in ("7d", "30d")],
                "7 e 30 dias",
                [(P_FUNIL, CADERNO, "poucas visitas: revisar nome da loja, categorias e foto de capa"),
                 (P_FUNIL, OFICIAL, "cupom e frete grátis ajudam a trazer visita; sem número"),
                 (P_REF, OFICIAL, "a concorrência do painel são lojas da mesma região, segmento e média de pedidos parecida")],
                self.indicador("diferença de visitas contra a concorrência, 7 dias",
                               "campo periodos.7d.cardapio.funil.concorrencia.visitas.diferenca_da_loja_pct",
                               "campo", {"caminho": "periodos.7d.cardapio.funil.concorrencia.visitas.diferenca_da_loja_pct"},
                               8, "%"),
                apoio=[self.indicador("visitas da loja em 7 dias", "campo periodos.7d.cardapio.funil.sua_loja.visitas.qtd",
                                      "campo", {"caminho": "periodos.7d.cardapio.funil.sua_loja.visitas.qtd"}, 8, "visitas")],
                contrapontos=([contradiz] if contradiz else []) + ["Os períodos se sobrepõem: não são provas separadas.",
                              "Visitas contra o período anterior em 30 dias: loja "
                              f"{pct(self.g('periodos.30d.cardapio.funil.sua_loja.visitas.var_pct'))}, concorrência "
                              f"{pct(self.g('periodos.30d.cardapio.funil.concorrencia.visitas.var_pct'))}.",
                              "A concorrência do painel também muda de semana para semana."],
                custo="Nome, categoria e capa não pedem gasto no iFood.",
                falta=["foto de capa e categorias da loja não são coletadas"],
                dono=("Revisar o nome da loja, as categorias e a foto de capa no aplicativo.",
                      f"Em 30 dias a loja teve {n(self.g('periodos.30d.cardapio.funil.sua_loja.visitas.qtd'))} visitas; "
                      f"as parecidas, {n(abaixo['30d'][1])}. Em 7 dias, foram {n(abaixo['7d'][0])} contra {n(abaixo['7d'][1])}.",
                      (contradiz + " " if contradiz else "") + ("A concorrência também caiu. " if (self.g("periodos.30d.cardapio.funil.concorrencia.visitas.var_pct") or 0) < 0 else "")
                      + "Não há prova de que nome ou foto sejam a causa.",
                      "diferença de visitas para a concorrência em 7 dias"))
        self.dia_fraco()
        horas = {h["faixa"] for k in ("horarios_seg_a_qui", "horarios_sex_a_dom")
                 for h in self.g(f"periodos.30d.vendas.{k}") or [] if h["vendas"]}
        if horas:
            self.achado("Faixas de horário com venda em 30 dias: " + ", ".join(sorted(horas)) + ".")
            self.perguntas_ao_dono.append(
                "Em que horários a loja abre e a cozinha fica parada? A coleta não traz a grade; "
                "faixa sem venda pode ser loja fechada.")
        self.falta("o portal não tem mapa de demanda por área")
        return "com ressalva" if usados or raio else "sem dado"

    def dia_fraco(self):
        def fraco(p, coleta=None):
            d = ind.pegar(coleta or self.c, f"periodos.{p}.vendas.dias")
            return min(d, key=lambda x: x["vendas"]) if d else None
        longa = self.coleta_com_90d()
        a, c7 = fraco("30d"), fraco("7d")
        b = fraco("90d", longa) if longa else None
        if not a:
            self.falta("sem vendas por dia da semana em 30 dias")
            return
        dias30 = self.g("periodos.30d.vendas.dias")
        self.achado("Vendas por dia da semana, 30 dias: " + ", ".join(
            f"{DIA_PT[d['dia']]} {n(d['vendas'])}" for d in dias30) + ".")
        if not b:
            self.achado(f"Dia mais fraco em 30 dias: {DIA_PT[a['dia']]}. Não há 90 dias nesta coleta nem em coleta "
                        "anterior; sem esse segundo período, sem sugestão de dia.")
            self.falta("vendas por dia em 90 dias para confirmar o dia mais fraco")
            return
        velho = longa is not self.c
        de_quando = f" (da coleta de {data_br(longa['coletado_em'])})" if velho else ""
        if velho:
            self.achado(f"Esta coleta não tem 90 dias. Usados os 90 dias da coleta de {data_br(longa['coletado_em'])}.")
        if a["dia"] != b["dia"]:
            em30 = {d["dia"]: d["vendas"] for d in dias30}
            self.motivos_de_saida["dia-fraco-"] = (
                f"Em 30 dias o dia que menos vendeu foi {DIA_PT[a['dia']]} ({n(a['vendas'])} pedidos); "
                f"{DIA_PT[b['dia']]} teve {n(em30.get(b['dia']))}. Em 90 dias{de_quando} o mais fraco foi "
                f"{DIA_PT[b['dia']]} ({n(b['vendas'])}). Os dois períodos discordam.")
            self.achado(f"30 e 90 dias apontam dias diferentes ({DIA_PT[a['dia']]} e {DIA_PT[b['dia']]}{de_quando}); "
                        "sem sugestão de dia.")
            return
        dia = a["dia"]
        nome = DIA_PT[dia]
        fontes_dia = (("30d", self.c), ("90d", longa))
        valores = {p: ind.vendas_no_dia_da_semana(col, None, p, dia) for p, col in fontes_dia}
        vizinhos = [f"{np_(p)}: {n(valores[p])}" for p, _ in fontes_dia]
        contra = ["30 dias podem ter 4 ou 5 repetições de cada dia da semana; a diferença pequena pode ser só isso."]
        if c7 and c7["dia"] != dia:
            contra.append(f"Em 7 dias o dia mais fraco foi {DIA_PT[c7['dia']]}, não {nome}.")
        if dia not in ("monday", "tuesday", "wednesday"):
            self.achado(f"Dia mais fraco em 30 e 90 dias: {nome}. A opinião da base fala de segunda a quarta.")
            return
        self.acao(
            f"dia-fraco-{dia}", "promocao", "horarios", 3, None,
            f"Testar uma oferta só de {nome}, em janela curta, e comparar com as outras {nome}s.",
            f"{nome.capitalize()} é o dia com menos vendas em 30 e em 90 dias.",
            [self.dado(f"vendas de {nome}", valores[p], intervalo(col, p), f"periodos.{p}.vendas.dias")
             for p, col in fontes_dia],
            "; ".join(vizinhos),
            [(P_HORA, "opinião de João Barcelos", "promoção no vale, de segunda a quarta; não no pico de sexta a domingo"),
             (T_SAZ, OFICIAL, "número nacional de 2025, via imprensa: sexta a domingo cerca de 37% mais pedidos"),
             (P_PROMO, OFICIAL, "cupom em janela de 3 a 7 dias, com pedido mínimo, em hora fraca")],
            self.indicador(f"vendas de {nome} em 7 dias", f"periodos.7d.vendas.dias, dia {dia}",
                           "vendas_no_dia_da_semana", {"periodo": "7d", "dia": dia}, 8, "pedidos"),
            contrapontos=contra + ["Um único dia por semana oscila muito. Olhar pelo menos algumas semanas."],
            custo="Desconto custa dinheiro a loja.", falta=["custo do prato"],
            dono=(f"Testar uma oferta só na {DIA_PT[dia]}, por poucos dias, e comparar com as semanas anteriores.",
                  f"É o dia que menos vende: {n(valores['30d'])} pedidos em 30 dias e {n(valores['90d'])} em 90 dias{de_quando}.",
                  "A diferença para os outros dias pode ser pequena e um dia só oscila muito.",
                  f"pedidos na {DIA_PT[dia]} em 7 dias"))

    def coleta_com_90d(self):
        """Esta coleta, se tiver 90 dias; senao a mais recente do historico anterior a ela que tenha."""
        if ind.pegar(self.c, "periodos.90d.vendas.dias"):
            return self.c
        antes = [c for c in self.historico.get("coletas", [])
                 if c.get("coletado_em", "") < self.c["coletado_em"] and ind.pegar(c, "periodos.90d.vendas.dias")
                 and c.get("loja") == self.c.get("loja")]
        return max(antes, key=lambda c: c["coletado_em"]) if antes else None

    # --- 7 -------------------------------------------------------------------
    def p7(self):
        self.peca(P_CARD, P_FUNIL, P_SEG)
        tem = False
        loja = self.loja_regiao()
        comp = self.g("periodos.30d.cardapio.complementos")
        if comp:
            tem = True
            col = self.g("periodos.30d.cardapio.complementos_colunas")
            linhas = [dict(zip(col, l)) for l in comp]
            zeros = sum(1 for x in linhas if not x["total_reais"])
            self.achado(f"Complementos em 30 dias: {len(linhas)} na lista, {zeros} com total R$ 0. Total zero pode ser "
                        "escolha já incluída no preço; não prova venda baixa.")
        notas = self.g("janela_fixa.avaliacoes.loja.perguntas") or []
        if len(notas) > 2:
            ruim = {k: v for k, v in notas[2].get("contagem", {}).items() if v}
            if ruim:
                self.achado("Marcações de melhoria nas avaliações do pedido (90 dias): " + ", ".join(
                    f"{k} {v}" for k, v in sorted(ruim.items(), key=lambda x: -x[1])) + ". Números pequenos.")
        if not loja or not loja.get("cardapio"):
            self.falta("sem o cardápio do app: rodar o estudo da região para ler fotos, descrições, ordem e pedido mínimo")
            return "com ressalva" if tem else "sem dado"
        itens = loja["cardapio"]
        comida = [i for i in itens if not ind.eh_bebida(i)]
        quando = "cardápio do app em " + data_br(self.r["coletado_em"])
        sem_foto = [i["item"] for i in itens if i.get("tem_foto") is False]
        sem_desc = [i["item"] for i in comida if not (i.get("descricao") or "").strip()]
        self.achado(f"Cardápio ({quando}): {len(itens)} linhas, {len(comida)} de comida; {len(sem_foto)} sem foto; "
                    f"{len(sem_desc)} pratos sem descrição. A qualidade da foto não foi avaliada.")
        minimo = self.g("janela_fixa.pedido_minimo.pedido_minimo") or loja.get("pedido_minimo")
        precos = [i["preco"] for i in comida if i.get("preco")]
        if minimo and precos:
            if minimo <= min(precos):
                self.achado(f"Pedido mínimo {reais(minimo)}, abaixo do prato mais barato ({reais(min(precos))}). "
                            "Pela regra da base, o mínimo não trava o prato de entrada.")
            else:
                self.acao(
                    "pedido-minimo-acima-da-entrada", "outra", "cardapio", 2, None,
                    "Decidir se baixa o pedido mínimo ou cria um complemento barato.",
                    f"O pedido mínimo ({reais(minimo)}) passa o prato de entrada ({reais(min(precos))}).",
                    [self.dado("pedido mínimo", minimo, quando, "regiao.lojas[loja].pedido_minimo")], quando,
                    [(P_CARD, "opinião de Bia Fraga", "mínimo acima do prato de entrada sem complemento barato gera abandono")],
                    self.indicador("% da revisão ao pedido concluído, 7 dias", "concluídos / revisão",
                                   "funil_razao", {"periodo": "7d", "de": "revisao", "para": "concluidos"}, 8, "%"),
                    dono=("Decidir se baixa o pedido mínimo ou cria um complemento barato.",
                          f"O mínimo ({reais(minimo)}) é maior que o prato mais barato ({reais(min(precos))}).",
                          "É opinião de especialista, não regra do iFood.",
                          "de cada 100 que chegam à última tela, quantos fecham"))
        nomes_app = {ind.norm(i["item"]) for i in itens}
        fora_app = [l[0] for l in self.g("janela_fixa.campanha_inteligente.itens.linhas") or []
                    if ind.norm(l[0]) not in nomes_app]
        if fora_app:
            self.achado(f"Itens da Campanha Inteligente que não apareceram no cardápio do app: {', '.join(fora_app)}. "
                        "Pode ser horário, loja fechada na leitura ou item desligado. Conferir no aplicativo.")
        faixas = self.g("janela_fixa.entrega.faixas")
        if faixas:
            self.achado(f"Entrega no portal: {len(faixas)} faixas de distância lidas.")
        else:
            self.falta("taxa e tempo de entrega da loja não foram lidos")
        precos_nome = {}
        for i in comida:
            precos_nome.setdefault(ind.norm(i["item"]), (i["item"], set()))[1].add(i["preco"])
        dup = [f"{nome} ({' e '.join(reais(p) for p in sorted(ps))})" for nome, ps in precos_nome.values() if len(ps) > 1]
        if dup:
            self.achado("Mesmo nome com dois preços no cardápio: " + "; ".join(dup) + ". A base não tem regra "
                        "sobre isso; conferir se é promoção desejada.")
        sem = ind.itens_comida_sem_pessoas(self.c, self.r)
        if sem:
            contra = ["O funil muda por muitos motivos; a mudança de texto sozinha pode não aparecer."]
            lados = [(p, self.g(f"periodos.{p}.cardapio.funil.sua_loja.sacola.pct_das_visitas"),
                      self.g(f"periodos.{p}.cardapio.funil.concorrencia.sacola.pct_das_visitas"))
                     for p in periodos(self.c)]
            lados = [x for x in lados if None not in x]
            acima = sum(1 for _, a, b in lados if a > b)
            if lados:
                exemplos = "; ".join(f"{np_(p)}: {pct(a)} contra {pct(b)}" for p, a, b in lados if p in ("7d", "30d"))
                contra.insert(0, f"Na sacola a loja está acima da concorrência em {acima} de {len(lados)} períodos lidos "
                                 f"({exemplos}). Esse dado enfraquece a ideia de que a descrição atrapalha a sacola.")
            fontes = [(P_CARD, "opinião de Raphael Silva", "descrição com gramatura e número de pessoas")]
            if "confeit" in ind.norm(self.ficha.get("segmento")):
                fontes.append((P_SEG, "opinião de Felipe Russo", "em confeitaria: peso é quantas pessoas serve"))
            self.acao(
                "descricao-numero-de-pessoas", "outra", "cardapio", 3, None,
                "Escrever em cada prato quantas pessoas ele serve (e o peso, onde faltar). Começar pelos mais vendidos.",
                f"{sem} de {len(comida)} linhas de comida não dizem em lugar nenhum quantas pessoas servem "
                "(busca por 'pessoa', 'serve', 'individual', 'casal' ou 'família' no nome, na descrição e no selo).",
                [self.dado("linhas de comida sem número de pessoas", sem, quando, "regiao.lojas[loja].cardapio[].descricao"),
                 self.dado("linhas de comida", len(comida), quando, "regiao.lojas[loja].cardapio[]")],
                quando, fontes,
                self.indicador("% das visitas que chegam a sacola, 7 dias",
                               "campo periodos.7d.cardapio.funil.sua_loja.sacola.pct_das_visitas", "campo",
                               {"caminho": "periodos.7d.cardapio.funil.sua_loja.sacola.pct_das_visitas"}, 8, "%"),
                apoio=[self.indicador("linhas de comida sem número de pessoas (precisa de estudo da região novo)",
                                      "conta no cardápio do app", "itens_comida_sem_pessoas", {}, 8, "linhas")],
                contrapontos=contra, custo="Só tempo de escrever.",
                dono=("Escrever quantas pessoas serve nos pratos que não dizem isso, começando pelos que mais vendem.",
                      f"{sem} de {len(comida)} pratos do cardápio não dizem isso em lugar nenhum: nem no nome, nem na descrição, "
                      "nem em selo do aplicativo.",
                      (f"A loja já leva mais gente à sacola que a concorrência em {acima} de {len(lados)} períodos; "
                       "o ganho pode ser pequeno." if lados else "Não há número que prove o ganho."),
                      "de cada 100 visitas, quantas põem item na sacola"))
        return "com ressalva"

    # --- 8 -------------------------------------------------------------------
    def p8(self):
        self.peca(P_CARD, P_ROTINA)
        i7, i30 = ind.linhas_itens(self.c, "7d"), ind.linhas_itens(self.c, "30d")
        if not i7 or not i30:
            return "sem dado"
        comida = lambda lista: [i for i in lista if not ind.eh_bebida(i)]
        i7, i30 = comida(i7), comida(i30)
        if not i7 or not i30:
            return "sem dado"
        topo7, topo30 = max(i7, key=lambda i: i["visitas"]), max(i30, key=lambda i: i["visitas"])
        med = median(i["visitas"] for i in i30)
        loja = self.loja_regiao()
        cardapio = (loja or {}).get("cardapio") or []
        primeira = cardapio[0]["categoria"] if cardapio else None
        destaque = {ind.norm(d["item"]) for d in (loja or {}).get("destaques") or []}
        candidatos = []
        for item in sorted(i30, key=lambda i: -i["vendas"]):
            nome = item["nome"]
            if ind.norm(nome) == ind.norm(topo30["nome"]) or item["visitas"] < med or item["visitas"] >= topo30["visitas"]:
                continue
            v7 = ind.item(self.c, None, "7d", nome, "visitas")
            p7 = ind.item(self.c, None, "7d", nome, "pct_pediram")
            p30 = ind.item(self.c, None, "30d", nome, "pct_pediram")
            ref7 = ind.item(self.c, None, "7d", topo7["nome"], "pct_pediram")
            ref30 = ind.item(self.c, None, "30d", topo30["nome"], "pct_pediram")
            if None in (p7, p30, ref7, ref30) or not (p30 > ref30 and p7 > ref7 and v7 < topo7["visitas"]):
                continue
            posicoes = [i for i in cardapio if ind.norm(i["item"]) == ind.norm(nome)]
            if cardapio and posicoes and (ind.norm(nome) in destaque or any(i["categoria"] == primeira for i in posicoes)):
                continue
            candidatos.append((item, v7, p7, p30, ref7, ref30, posicoes))
        self.achado(f"Item mais visto em 30 dias: {topo30['nome']} ({n(topo30['visitas'])} visitas, "
                    f"{pct(ind.item(self.c, None, '30d', topo30['nome'], 'pct_pediram'))} pediram).")
        if not candidatos:
            self.achado("Nenhum prato converte mais que o mais visto nos dois períodos e esta fora do topo.")
        escolhidos = candidatos[:3]
        nomes_ok = [ind.norm(x[0]["nome"]) for x in candidatos]
        for item in i30:
            if ind.norm(item["nome"]) in nomes_ok[:3]:
                continue
            v7, s7 = (ind.item(self.c, None, "7d", item["nome"], m) for m in ("visitas", "vendas"))
            base = (f"Agora: {n(item['visitas'])} visitas e {n(item['vendas'])} vendas em 30 dias; "
                    f"{n(v7)} visitas e {n(s7)} vendas em 7 dias.")
            if ind.norm(item["nome"]) in nomes_ok:
                ultimo = escolhidos[-1][0]
                motivo = (f"{base} A lista mostra 3 pratos, por número de vendas; o 3º é “{ultimo['nome']}”, "
                          f"com {n(ultimo['vendas'])} vendas em 30 dias.")
            else:
                motivo = f"{base} Não passou na regra de converter mais que o prato mais visto e aparecer menos."
            self.motivos_de_saida["subir-item:" + ind.norm(item["nome"])] = motivo
        for ordem, (item, v7, p7, p30, ref7, ref30, posicoes) in enumerate(escolhidos, 1):
            nome = item["nome"]
            if posicoes:
                pos = (f"No app em {data_br(self.r['coletado_em'])}: linha {posicoes[0]['posicao']} de {len(cardapio)}, "
                       f"categoria '{posicoes[0]['categoria']}', fora dos destaques.")
            else:
                pos = "A posição no app não foi confirmada: abrir o aplicativo como cliente."
            contra = [f"Em 7 dias foram só {n(v7)} visitas neste item; base pequena oscila.",
                      "O '% que pediu' é conta de vendas sobre visitas, feita por nós.",
                      f"O item mais visto ({topo30['nome']}) pode converter menos porque recebe mais curiosos.",
                      "Venda nem sempre vem de quem abriu o item, por isso o '% que pediu' pode até passar de 100%."]
            if len(escolhidos) > 1:
                contra.append(f"Ordem sugerida: este é o {ordem}º de {len(escolhidos)} (pelo número de vendas em 30 dias, "
                              "escolha desta análise). Mudar um de cada vez e medir antes do próximo; a base não "
                              "separa o efeito de várias mudanças.")
            if posicoes:
                contra.append("A posição foi lida em dia diferente do período das vendas.")
            if ind.norm(topo30["nome"]) in destaque:
                contra.append(f"'{topo30['nome']}' está nos destaques; parte da diferença pode vir disso.")
            self.acao(
                "subir-item:" + ind.norm(nome), "outra", "cardapio", 1, "produto bom mal posicionado",
                f"Dar mais visibilidade ao prato '{nome}': posição, foto e descrição, medidas juntas.",
                f"Converte mais que o item mais visto em 7 e em 30 dias e aparece menos. {pos}",
                [self.dado("visitas / % que pediu / vendas", f"{n(item['visitas'])} / {pct(p30)} / {n(item['vendas'])}",
                           intervalo(self.c, "30d", "cardapio"), "periodos.30d.cardapio.itens"),
                 self.dado("visitas / % que pediu / vendas",
                           f"{n(v7)} / {pct(p7)} / {n(ind.item(self.c, None, '7d', nome, 'vendas'))}",
                           intervalo(self.c, "7d", "cardapio"), "periodos.7d.cardapio.itens"),
                 self.dado("% que pediu do item mais visto (30 e 7 dias)", f"{pct(ref30)} e {pct(ref7)}",
                           "30 e 7 dias", "periodos.{30d,7d}.cardapio.itens")],
                "7 e 30 dias",
                [(P_CARD, CADERNO, "mover o item para o topo ou logo abaixo do prato mais caro de referência"),
                 (P_CARD, "opinião de Felipe Russo", "mudar a estrutura só após 20 a 30 dias de números"),
                 (P_CARD, OFICIAL, "revisar nome e descrição dos 5 mais vendidos e fotografar os 3 mais pedidos; "
                                   "foto real, luz natural de lado, fundo limpo"),
                 (P_FUNIL, OFICIAL, "poucas visualizações de item ou poucos itens na sacola: foto e descrição"),
                 (P_CARD, "opinião de Raphael Silva", "descrição com gramatura e número de pessoas")],
                self.indicador(f"vendas de '{nome}' em 7 dias", "periodos.7d.cardapio.itens, soma de vendas do item",
                               "item", {"periodo": "7d", "nome": nome, "medida": "vendas"}, 8, "vendas"),
                apoio=[self.indicador(f"visitas de '{nome}' em 7 dias", "periodos.7d.cardapio.itens, visitas do item",
                                      "item", {"periodo": "7d", "nome": nome, "medida": "visitas"}, 8, "visitas"),
                       self.indicador(f"% que pediu '{nome}' em 7 dias", "vendas / visitas do item",
                                      "item", {"periodo": "7d", "nome": nome, "medida": "pct_pediram"}, 8, "%")],
                contrapontos=[JUNTAS] + contra,
                custo="Mudar posição, foto e texto não pede gasto no iFood. Pagar fotógrafo é gasto novo.",
                falta=["qualidade da foto: a coleta só diz se há foto", f"regra de quantas visitas bastam: só entraram pratos com pelo menos {n(med)} visitas em 30 dias "
                       "(o valor do meio dos pratos), escolha desta análise, sem referência na base"],
                dono=((f"{ordem}º: " if len(escolhidos) > 1 else "") + f"Dar mais visibilidade ao prato “{nome}”: posição, foto e descrição."
                      + (" Fazer só depois de medir o anterior." if ordem > 1 else ""),
                      f"Em 30 dias, foram {n(por_cem(self.c, '30d', nome), 0)} vendas para cada 100 visitas; "
                      f"no prato mais visto, {n(por_cem(self.c, '30d', topo30['nome']), 0)}. "
                      f"Foram {n(item['visitas'])} visitas e {n(item['vendas'])} vendas.",
                      f"{JUNTAS} Em 7 dias foram só {n(v7)} visitas: pouco para ter certeza.",
                      "vendas desse prato em 7 dias"))
        if escolhidos:
            self.revisar_mais_visto(topo30["nome"], [x[0]["nome"] for x in escolhidos])
        self.falta("o portal não mostra a posição do item; ela só vem do estudo da região")
        return "com ressalva"

    def revisar_mais_visto(self, nome, melhores):
        """O prato mais visto converte menos que os escolhidos: conferir foto e descricao, sem mexer na posicao."""
        visitas, vendas = (ind.item(self.c, None, "30d", nome, m) for m in ("visitas", "vendas"))
        s7 = ind.item(self.c, None, "7d", nome, "vendas")
        taxas = [por_cem(self.c, "30d", x) for x in melhores]
        faixa = f"{n(min(taxas), 0)} a {n(max(taxas), 0)}" if len(taxas) > 1 else n(taxas[0], 0)
        minha = n(por_cem(self.c, "30d", nome), 0)
        self.acao(
            "revisar-item:" + ind.norm(nome), "outra", "cardapio", 3, None,
            f"Revisar a foto e a descrição do prato mais visto, '{nome}', medidas juntas.",
            f"É o prato mais visto e converte menos que os pratos acima: {minha} contra {faixa} vendas por 100 visitas.",
            [self.dado("visitas / vendas", f"{n(visitas)} / {n(vendas)}", intervalo(self.c, "30d", "cardapio"),
                       "periodos.30d.cardapio.itens"),
             self.dado("vendas em 7 dias", s7, intervalo(self.c, "7d", "cardapio"), "periodos.7d.cardapio.itens")],
            "30 e 7 dias",
            [(P_FUNIL, "opinião de João Barcelos", "item com muito clique e pouca compra: ler a descrição antes de mexer"),
             (P_CARD, OFICIAL, "revisar nome e descrição dos 5 mais vendidos e fotografar os 3 mais pedidos")],
            self.indicador(f"vendas de '{nome}' em 7 dias", "periodos.7d.cardapio.itens, soma de vendas do item",
                           "item", {"periodo": "7d", "nome": nome, "medida": "vendas"}, 8, "vendas"),
            apoio=[self.indicador(f"% que pediu '{nome}' em 7 dias", "vendas / visitas do item",
                                  "item", {"periodo": "7d", "nome": nome, "medida": "pct_pediram"}, 8, "%")],
            contrapontos=["Quem recebe mais visitas recebe mais curiosos: converter menos pode ser normal.",
                          "O corte de 'converte pouco' é a comparação com os pratos escolhidos, desta análise."],
            custo="Mudar foto e texto não pede gasto no iFood. Pagar fotógrafo é gasto novo.",
            falta=["qualidade da foto: a coleta só diz se há foto", "custo do prato"],
            dono=(f"Revisar a foto e a descrição do prato mais visto, “{nome}”.",
                  f"Ele é o mais visto e converte menos: {minha} vendas por 100 visitas em 30 dias, contra {faixa} "
                  "nos pratos acima.",
                  "Prato muito visto recebe mais curiosos; converter menos pode ser normal. Foto e descrição são "
                  "medidas juntas, e mexa em um prato por vez.",
                  "vendas desse prato em 7 dias"))

    # --- 9 -------------------------------------------------------------------
    def p9(self):
        self.peca(P_CARD, P_SEG, P_REGIAO)
        i30 = ind.linhas_itens(self.c, "30d")
        if not i30:
            return "sem dado"
        mais = sorted(i30, key=lambda i: -i["vendas"])[:5]
        self.achado("Mais vendidos em 30 dias: " + ", ".join(f"{i['nome']} ({n(i['vendas'])})" for i in mais) + ".")
        loja = self.loja_regiao()
        if not loja or not loja.get("cardapio"):
            self.falta("sem o cardápio do app não dá para dizer o que não existe")
            return "com ressalva"
        card = loja["cardapio"]
        quando = "cardápio do app em " + data_br(self.r["coletado_em"])
        ticket = self.indicador("ticket médio em 7 dias", "campo periodos.7d.vendas.ticket_medio", "campo",
                                {"caminho": "periodos.7d.vendas.ticket_medio"}, 8, "R$")
        regex_sobremesa = r"sobremesa|doce|brownie|pudim|sorvete|acai|churros|bolo|mousse|torta"
        da_campanha = self.g("janela_fixa.campanha_inteligente.itens.linhas") or []
        doce_na_campanha = any(re.search(regex_sobremesa, ind.norm(f"{l[1]} {l[0]}")) for l in da_campanha)
        fechada = ["O cardápio foi lido com a loja fechada; item escondido naquela hora não aparece."] \
            if loja.get("fechada") else []
        if ind.itens_com_palavra(self.c, self.r, regex_sobremesa) == 0 and not doce_na_campanha:
            self.acao(
                "oferta-sobremesa", "outra", "adicionais", 2, "oferta ou combo ausente",
                "Testar uma sobremesa que viaje bem, sozinha ou em combo com o prato.",
                f"Nenhuma das {len(card)} linhas do cardápio tem nome ou categoria de sobremesa "
                "(busca por palavras escolhidas por esta análise)."
                + (f" A lista de {len(da_campanha)} itens da Campanha Inteligente também não." if da_campanha else ""),
                [self.dado("linhas de sobremesa", 0, quando, "regiao.lojas[loja].cardapio[]")], quando,
                [(P_CARD, "opinião de Bia Fraga", "oferecer bebida, sobremesa e porção de entrada na montagem"),
                 (P_SEG, OFICIAL, "texto do iFood de 2024, atualizado em 2025, sem número: sobremesa vende como combo com o prato")],
                self.indicador("vendas de sobremesa em 7 dias",
                               "soma de vendas dos itens de periodos.7d.cardapio.itens com nome de sobremesa",
                               "vendas_por_palavra", {"periodo": "7d", "regex": regex_sobremesa}, 8, "vendas"),
                apoio=[ticket,
                       self.indicador("linhas de sobremesa no cardápio (precisa de estudo da região novo)",
                                      "conta no cardápio do app", "itens_com_palavra", {"regex": regex_sobremesa}, 8, "linhas")],
                contrapontos=["O ganho não tem número na base. O ticket muda por outros motivos."] + fechada,
                custo="Pede produto, estoque e embalagem.", falta=["custo da sobremesa", "se a cozinha consegue fazer"],
                dono=("Testar uma sobremesa que chegue bem na entrega, sozinha ou junto com o prato.",
                      "Não há sobremesa no cardápio lido" + (" nem na lista da Campanha Inteligente." if da_campanha else "."),
                      "Não há número de ganho." + (" O cardápio foi lido com a loja fechada." if fechada else ""),
                      "vendas de sobremesa em 7 dias"))
        combos = [i for i in card if "combo" in ind.norm(i["categoria"])]
        burgers = [i for i in mais if re.search(r"crispy|burg|cheese|lanche|x-", ind.norm(i["nome"]))]
        if combos and burgers and not any(re.search(r"burg|crispy|cheese", ind.norm(i["item"])) for i in combos):
            self.combo_de_lanche(card, burgers, quando, fechada, ticket)
        outros = [l for l in self.r.get("lojas", []) if not l.get("loja_do_aluno") and l.get("nicho") == "sim"]
        for l in outros:
            nomes = [i["item"] for i in l.get("cardapio") or [] if re.search(r"balde|casal|familia", ind.norm(i["item"]))]
            if nomes:
                self.achado(f"Ideia da região, sem número: {l['nome']} vende {', '.join(nomes[:4])}.")
        mr, ml = self.r.get("valor_da_regiao"), loja.get("mediana")
        mrc, mlc = self.r.get("valor_da_regiao_cardapio"), loja.get("mediana_cardapio")
        if mr and ml:
            txt = (f"Preço por item contra a região ({len(outros)} concorrentes do nicho, {quando}): "
                   f"8 do topo, loja {reais(ml)} e região {reais(mr)}")
            if mrc and mlc:
                txt += f"; cardápio inteiro, loja {reais(mlc)} e região {reais(mrc)}"
                if (ml < mr) != (mlc < mrc):
                    txt += ". As duas contas discordam"
            self.achado(txt + ". Produtos diferentes e amostra pequena: não mudar preço com base nisso.")
        self.falta("ideia de oferta que ninguém vende não sai de dado nenhum")
        return "com ressalva"

    def combo_de_lanche(self, card, burgers, quando, fechada, ticket):
        soltos = [i for i in card if re.search(r"(burg|lanche).*(batata|refri)", ind.norm(i["item"]))]
        principal = burgers[0]["nome"]
        dados = [self.dado(f"vendas de {b['nome']}", b["vendas"], intervalo(self.c, "30d", "cardapio"),
                           "periodos.30d.cardapio.itens") for b in burgers[:3]]
        fontes = [(P_CARD, "opinião de Israel Sousa", "criar variações e combos a partir dos pratos que mais vendem"),
                  (P_CARD, "opinião de Diego Schisler", "combo de 1 clique"),
                  (P_CARD, OFICIAL, "combo sobe o valor do pedido; o iFood não diz quanto")]
        aviso = ["O grupo 'lanche' foi separado pelo nome do item, escolha desta análise."] + fechada
        if soltos:
            existe = soltos[0]
            nome = existe["item"]
            v30 = ind.item(self.c, None, "30d", nome, "vendas")
            v7 = ind.item(self.c, None, "7d", nome, "vendas")
            visitas = ind.item(self.c, None, "30d", nome, "visitas")
            dados = [self.dado(f"vendas do combo que já existe ('{nome}')", v30, intervalo(self.c, "30d", "cardapio"),
                               "periodos.30d.cardapio.itens"),
                     self.dado("vendas do mesmo combo em 7 dias", v7, intervalo(self.c, "7d", "cardapio"),
                               "periodos.7d.cardapio.itens"),
                     self.dado("visitas do mesmo combo", visitas, intervalo(self.c, "30d", "cardapio"),
                               "periodos.30d.cardapio.itens")] + dados
            self.acao(
                "combo-do-lanche-campeao", "outra", "cardapio", 3, None,
                f"Antes de criar combo novo, revisar o que já existe ('{nome}'): foto, descrição e nome.",
                f"Já existe combo de lanche, na linha {existe['posicao']} do cardápio, categoria '{existe['categoria']}'. "
                f"Os lanches estão entre os mais vendidos e a categoria Combos não tem lanche.",
                dados, "30 e 7 dias e " + quando, [(P_CARD, OFICIAL, "antes de tirar um item que vende pouco, revisar a foto e a descrição"),
                 (P_CARD, CADERNO, "o nome do item deve ter a palavra que o cliente busca")],
                self.indicador(f"vendas do combo '{nome}' em 7 dias", "periodos.7d.cardapio.itens, vendas do item",
                               "item", {"periodo": "7d", "nome": nome, "medida": "vendas"}, 8, "vendas"),
                apoio=[self.indicador(f"vendas de '{principal}' em 7 dias", "periodos.7d.cardapio.itens", "item",
                                      {"periodo": "7d", "nome": principal, "medida": "vendas"}, 8, "vendas"), ticket],
                contrapontos=[f"O combo que já existe vendeu {n(v30)} em 30 dias ({n(v7)} nos últimos 7). "
                              "Venda baixa enfraquece a ideia de que falta um combo de lanche; com poucas visitas "
                              f"({n(visitas)}), também não dá para dizer que o cliente recusa."] + aviso,
                custo="Revisar foto, descrição e nome não pede gasto no iFood.", falta=["custo do prato"],
                dono=(f"Antes de criar combo novo, revisar o que já existe (“{nome}”): foto, descrição e nome.",
                      "Os lanches vendem bem e não há lanche na categoria Combos.",
                      f"O combo atual vendeu só {n(v30)} em 30 dias. Um combo novo pode vender pouco também.",
                      "vendas desse combo em 7 dias"))
            return
        self.acao(
            "combo-do-lanche-campeao", "outra", "cardapio", 2, "oferta ou combo ausente",
            f"Criar um combo pronto, com nome próprio, do lanche campeão ('{principal}') com batata e bebida.",
            f"{', '.join(b['nome'] for b in burgers[:3])} estão entre os mais vendidos e o cardápio lido não tem "
            "combo de lanche.",
            dados, "30 dias e " + quando, fontes,
            self.indicador(f"vendas de '{principal}' em 7 dias", "periodos.7d.cardapio.itens", "item",
                           {"periodo": "7d", "nome": principal, "medida": "vendas"}, 8, "vendas"),
            apoio=[ticket],
            contrapontos=["O combo novo pode só trocar venda do lanche avulso por venda do combo; o indicador do "
                          "lanche avulso não conta o combo novo, que ainda não tem nome."] + aviso,
            custo="Combo costuma ter desconto. Conferir se o preço cobre.", falta=["custo do prato"],
            dono=(f"Criar um combo do “{principal}” com batata e bebida.",
                  "Os lanches vendem bem e não há combo de lanche no cardápio lido.",
                  "O combo pode só trocar a venda do lanche avulso.", "vendas desse lanche e do combo novo"))

    # --- 10 ------------------------------------------------------------------
    def p10(self):
        self.peca(T_CAT, P_SEG, T_SAZ, P_REGIAO, M_NUM)
        seg = ind.norm(self.ficha.get("segmento"))
        achou = next((t for k, t in MERCADO.items() if k in seg), None)
        if achou:
            self.achado("Número nacional da base, não é da sua região: " + achou + ".")
        else:
            self.achado(f"A base não tem referência atual de crescimento para o segmento '{self.ficha.get('segmento')}'.")
            self.falta("crescimento ou queda do mercado do nicho: o portal não mostra e a base não tem número")
        if self.r and self.r_ant:
            antes = {l["nome"]: l.get("quantidade_avaliacoes") for l in self.r_ant.get("lojas", [])}
            muda = [f"{l['nome']} {n(antes[l['nome']])} para {n(l['quantidade_avaliacoes'])}"
                    for l in self.r.get("lojas", []) if l.get("nicho") == "sim" and antes.get(l["nome"]) is not None
                    and l.get("quantidade_avaliacoes") is not None]
            if muda:
                dias = (self.r["coletado_em"][:10], self.r_ant["coletado_em"][:10])
                self.achado(f"Avaliações das lojas do nicho entre {data_br(dias[1])} e {data_br(dias[0])}: "
                            + "; ".join(muda) + ". É sinal, não é venda, e a janela é curta.")
        return "com ressalva" if achou else "sem dado"

    # --- 11 ------------------------------------------------------------------
    def p11(self):
        self.peca(P_CI, P_ADS, P_HITS, P_PROMO, M_DISC)  # Discordancias: os dois lados do Hits
        promo = self.j.get("promocoes")
        if not promo:
            return "sem dado"
        ci = self.g("janela_fixa.campanha_inteligente.resumo.dados") or []
        val = {(d["bloco"], d["dado"]): d for d in ci}
        pega = lambda dado: next((d["valor"] for (b, k), d in val.items() if k == dado), None)
        if ci:
            self.achado(f"Campanha Inteligente (período não escrito na tela): {n(pega('Pedidos com promoção'))} pedidos, "
                        f"{reais(pega('Total investido pela loja'))} da loja, retorno de venda "
                        f"{reais(pega('Retorno a cada real investido'))} por real.")
        for g in self.g("periodos.30d.marketing.por_promocao") or []:
            self.achado(f"Grupo '{nome_grupo(g['nome'])}', 30 dias: {n(g['pedidos'])} pedidos, investimento da loja "
                        f"{reais(g['investimento'])}, retorno de venda {reais(g['retorno'])} por real.")
        for d in promo["minhas_promocoes"].get("destaques", []):
            self.achado(f"Destaque do portal: {d[0]}: {d[1]} ({d[2]}).")
        ads = self.g("periodos.30d.anuncios.resumo")
        if ads:
            por_pedido = ads["investido"] / ads["pedidos"] if ads.get("pedidos") else None
            self.achado(f"iFood Ads ativo, 30 dias: retorno de venda {reais(ads.get('retorno_por_real'))} por real; "
                        f"custo por pedido {reais(round(por_pedido, 2) if por_pedido else None)} (conta nossa).")
        self.hits_faixa()
        self.margem()
        self.falta("custo do prato: todo retorno aqui e em venda, não em lucro")
        return "respondida" if ads else "com ressalva"

    def hits_faixa(self):
        combos = ind.combinacoes(self.c, "30d")
        if combos is None:
            return
        cinco = [c for c in combos if ind.eh_faixa_hits_5(c["nome"])]
        pedidos = sum(c["pedidos"] for c in cinco)
        if not pedidos:
            return
        loja = round(sum(c["investimento"] for c in cinco), 2)
        vendas = round(sum(c["vendas"] for c in cinco), 2)
        todos = sum(c["pedidos"] for c in combos if "hits" in ind.norm(c["nome"]))
        self.acao(
            "hits-faixa-de-5", "promocao", "Hits e Turbo", 3, None,
            "Fazer a conta, por pedido, dos pratos do Hits na faixa de R$ 5 e decidir se ficam.",
            f"{pedidos} dos {todos} pedidos com Hits em 30 dias estão em combinações só da faixa de R$ 5.",
            [self.dado("pedidos em combinações só de R$ 5", pedidos, intervalo(self.c, "30d", "marketing"),
                       "periodos.30d.marketing.por_promocao[].combinacoes"),
             self.dado("vendas e investimento da loja (R$)", f"{n(vendas, 2)} e {n(loja, 2)}",
                       intervalo(self.c, "30d", "marketing"), "periodos.30d.marketing.por_promocao[].combinacoes")],
            intervalo(self.c, "30d", "marketing"),
            [(P_HITS, "opinião de Raphael Silva", "evitar a faixa de R$ 5, porque o valor do pedido não paga o motoboy"),
             (P_HITS, "opinião de Eduardo Nanni", "Hits compensa na maioria dos casos; ruim com pedido de valor muito baixo")],
            self.indicador("pedidos na faixa de R$ 5 do Hits, 7 dias",
                           "soma de pedidos das combinações com 'Hits' e 'R$ 5' sem 'R$ 8' nem 'R$ 10'",
                           "pedidos_hits_faixa_5", {"periodo": "7d"}, 9, "pedidos"),
            apoio=[self.indicador("vendas em 7 dias", "campo periodos.7d.vendas.vendas", "campo",
                                  {"caminho": "periodos.7d.vendas.vendas"}, 9, "pedidos")],
            contrapontos=["A faixa foi separada pelo nome da combinação, escolha desta análise.",
                          "Sair da faixa pode derrubar pedidos."]
            + [f"O portal destaca: {d[0]}: {d[1]} ({d[2]})."
               for d in self.g("janela_fixa.promocoes.minhas_promocoes.destaques") or [] if d[1] == "Hits"]
            + ["O período desses destaques não foi conciliado com o dos pedidos acima."],
            custo="Margem do prato não é calculada aqui.", falta=["custo do prato e da entrega"],
            dono=("Fazer a conta, prato por prato, do Hits com R$ 5 de desconto e decidir se continua.",
                  f"{pedidos} dos {todos} pedidos com Hits em 30 dias são só dessa faixa.",
                  "Há especialista contra e a favor. Sair pode derrubar pedidos.",
                  "pedidos nessa faixa em 7 dias"))

    def margem(self):
        combos = ind.combinacoes(self.c, "30d")
        if not combos:
            return
        base = menores_promocoes(self)
        if not base:
            return
        res = {(d["bloco"], d["dado"]): d for d in self.g("periodos.30d.marketing.resumo") or []}
        mais = res.get(("Resumo do investimento", "Pedidos com promoção"), {})
        varias = re.match(r"(\d+) com mais de uma promo\S+ \((\d+)%\)", mais.get("detalhe") or "")
        frase = (f" Entre os {n(mais.get('valor'))} pedidos com promoção em 30 dias, {varias.group(1)} usaram mais "
                 f"de uma ({varias.group(2)}%).") if varias and mais.get("valor") else ""
        nomes = list(dict.fromkeys(c["nome"] for c in base))
        quais = "; ".join(f"{nome_simples(c['nome'])} ({n(c['pedidos'])} pedidos, {reais(c['retorno'])})" for c in base)
        self.acao(
            "conferir-margem-das-promocoes", "promocao", "promocoes", 3, None,
            "Conferir se o preço cobre o custo nas promoções de menor retorno de venda e decidir se ficam: "
            + quais + ".",
            "São as de menor retorno entre as com 5 pedidos ou mais (corte desta análise, sem referência na base)."
            + frase,
            [self.dado(nome_simples(c["nome"]), f"{c['pedidos']} pedidos, retorno {reais(c['retorno'])}",
                       intervalo(self.c, "30d", "marketing"), "periodos.30d.marketing.por_promocao[].combinacoes")
             for c in base],
            intervalo(self.c, "30d", "marketing"),
            [(P_PROMO, CADERNO, "sair se a margem apertar ou a cozinha não aguentar"),
             (P_CI, "opinião de Eduardo Nanni", "o valor da campanha é por pedido, não por produto")],
            self.indicador("pedidos das promoções citadas em 7 dias",
                           "soma de pedidos das combinações citadas em periodos.7d.marketing.por_promocao",
                           "pedidos_das_promocoes", {"periodo": "7d", "nomes": nomes}, 9, "pedidos"),
            apoio=[self.indicador("retorno de venda das promoções citadas em 7 dias",
                                  "vendas dividido pelo investimento da loja, menos 1, somando as citadas",
                                  "retorno_das_promocoes", {"periodo": "7d", "nomes": nomes}, 9, "R$"),
                   self.indicador("vendas da loja em 7 dias", "campo periodos.7d.vendas.vendas", "campo",
                                  {"caminho": "periodos.7d.vendas.vendas"}, 9, "pedidos")],
            contrapontos=["Retorno baixo em venda não quer dizer prejuizo, e retorno alto não quer dizer lucro.",
                          "Linhas com o mesmo nome são promoções separadas no portal; o indicador soma todas.",
                          "A medida de 7 dias tem poucos pedidos por linha e oscila."],
            custo="Tirar promoção pode reduzir pedidos.", falta=["custo de cada prato"],
            dono=(f"Conferir se o preço cobre o custo nas {len(base)} promoções que menos devolvem venda (estão na tabela abaixo).",
                  f"O retorno por real investido vai de {reais(base[0]['retorno'])} a {reais(base[-1]['retorno'])} "
                  "nelas, entre as com 5 pedidos ou mais.",
                  "Retorno é venda, não lucro. Só o seu custo diz se dá prejuízo.",
                  "pedidos e retorno dessas promoções em 7 dias"))

    # --- 12 ------------------------------------------------------------------
    def p12(self):
        self.peca(P_FUNIL, P_REF, T_FUNIL, M_NUM)
        linhas, razoes = [], []
        for p in periodos(self.c):
            loja = self.g(f"periodos.{p}.cardapio.funil.sua_loja")
            conc = self.g(f"periodos.{p}.cardapio.funil.concorrencia")
            if not loja or not conc:
                continue
            linhas.append(f"{np_(p)}: " + ", ".join(
                f"{ETAPA_PT[e]} {pct(loja[e]['pct_das_visitas'])} x {pct(conc[e]['pct_das_visitas'])}"
                for e in ETAPA_PT))
            a = ind.funil_razao(self.c, None, p, "revisao", "concluidos")
            b = ind.funil_razao(self.c, None, p, "revisao", "concluidos", "concorrencia")
            if a is not None and b is not None:
                razoes.append((p, a, b))
        if not linhas:
            return "sem dado"
        self.achado("Percentual sobre as visitas, loja x concorrência. " + " | ".join(linhas) + ".")
        for e in ETAPA_PT:
            lados = [self.g(f"periodos.{p}.cardapio.funil.sua_loja.{e}.pct_das_visitas")
                     >= self.g(f"periodos.{p}.cardapio.funil.concorrencia.{e}.pct_das_visitas")
                     for p in periodos(self.c) if self.g(f"periodos.{p}.cardapio.funil.concorrencia.{e}")]
            if len(set(lados)) > 1:
                self.achado(f"{ETAPA_PT[e].capitalize()}: a loja ganha em uns períodos e perde em outros "
                            f"(abaixo em {lados.count(False)} de {len(lados)}). Não concluir por um só.")
        self.achado("Opiniões de especialista, só informativas: Eduardo Nanni cita visualização 55%, sacola 35% e "
                    "revisão 35%; conclusão de 8% a 12% (Nanni) ou 12% a 15% (Bia Fraga). Não são meta.")
        ganha = [np_(p) for p, _, _ in razoes
                 if self.g(f"periodos.{p}.cardapio.funil.sua_loja.concluidos.pct_das_visitas")
                 > self.g(f"periodos.{p}.cardapio.funil.concorrencia.concluidos.pct_das_visitas")]
        ganhos = [f"Sobre as visitas, a loja conclui MAIS que a concorrência em: {', '.join(ganha)}."] if ganha else []
        razoes_30 = next(((a, b) for p, a, b in razoes if p == "30d"), None)
        if razoes and all(a < b for _, a, b in razoes):
            self.acao(
                "revisao-para-pedido", "comparacao com benchmark", "funil", 3, None,
                "Conferir no portal taxa de entrega, tempo prometido e raio, comparar com o que o cliente ve, "
                "e decidir se reduz um deles.",
                "De quem chega a revisão, a loja conclui menos que a concorrência em todos os períodos lidos.",
                [self.dado("revisão ao pedido: loja x concorrência (%)", f"{n(a, 1)} x {n(b, 1)}",
                           intervalo(self.c, p, "cardapio"), f"periodos.{p}.cardapio.funil.*.(concluidos/revisao)")
                 for p, a, b in razoes],
                ", ".join(np_(p) for p, _, _ in razoes),
                [(P_FUNIL, CADERNO, "revisão e conclusão: frete, pedido mínimo, raio e tempo"),
                 (T_FUNIL, "opinião de Eduardo Nanni e de Bia Fraga", "faixas por etapa, só para informar; não são meta"),
                 (P_REF, OFICIAL, "o painel compara com lojas parecidas; usar essa comparação primeiro")],
                self.indicador("% da revisão ao pedido concluído, 7 dias", "concluídos / revisão x 100",
                               "funil_razao", {"periodo": "7d", "de": "revisao", "para": "concluidos"}, 8, "%"),
                apoio=[self.indicador("o mesmo na concorrência, 7 dias", "concluídos / revisão x 100, concorrência",
                                      "funil_razao", {"periodo": "7d", "de": "revisao", "para": "concluidos",
                                                      "quem": "concorrencia"}, 8, "%")],
                contrapontos=["Esta razao é conta nossa; a tela mostra cada etapa sobre as visitas.",
                              "Os períodos se sobrepõem: não são provas separadas."] + ganhos,
                custo="Baixar frete ou raio mexe em dinheiro e alcance.",
                falta=[] if self.g("janela_fixa.entrega.faixas") else ["taxa, tempo e raio da loja não lidos"],
                dono=("Conferir taxa de entrega, tempo prometido e área de entrega, como o cliente vê, e decidir se reduz algum.",
                      "Dos clientes que chegam à última tela antes de pagar, menos fecham o pedido do que na concorrência"
                      + (f" (30 dias: {n(razoes_30[0], 0)} contra {n(razoes_30[1], 0)} de cada 100)." if razoes_30 else "."),
                      "A conta é desta análise e ainda não lemos a taxa nem o tempo."
                      + (" Contando sobre todas as visitas, a loja vence em alguns períodos." if ganhos else ""),
                      "de cada 100 que chegam à última tela, quantos fecham"))
        return "respondida"
