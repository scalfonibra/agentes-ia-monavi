"""A regra de manter, ampliar ou trocar. E ESCOLHA DA SKILL: a base do iFood nao traz esta regra.
So vale depois que o dono aprova. Mudou qualquer corte aqui: subir VERSAO (a aprovacao antiga cai).
Texto para o dono: referencias/regra-da-skill.md
"""
VERSAO = 3
SEMANAS = 2            # semanas inteiras depois da acao
AMPLIAR_PCT = 20.0     # melhora minima, nas duas semanas, para sugerir ampliar
PEDIDOS_PCT = 20.0     # mudanca dos pedidos da loja que cancela a sugestao
INTERVALO_DIAS = 7     # buraco maximo entre o antes, a acao e as semanas depois
MINIMO_CONTAGEM = 10   # contagem abaixo disto no antes: numero pequeno, sem sugestao
SEM_CONTAGEM = ("%", "R$")
# so acao de mexer na oferta; acao de conferir ou decidir fica com o dono
PREFIXOS = ("subir-item:",)
# combo fica fora: a analise manda revisar o que existe, ou mede o lanche avulso, que o combo novo pode derrubar
CHAVES = ("oferta-sobremesa",)

TEXTO = (
    "REGRA DA SKILL (versão 3). É uma escolha da skill. Não vem do iFood nem da base de conhecimento.\n"
    "Vale só para duas ações: dar mais visibilidade a um prato (posição, foto e descrição juntas) e testar "
    "sobremesa.\n"
    "Sobremesa que não vendia nada antes fica sem sugestão.\n"
    "Ela compara a semana de antes com as 2 últimas semanas inteiras depois da ação.\n"
    "- As duas melhores que antes, por 20% ou mais: sugere AMPLIAR.\n"
    "- As duas melhores que antes, sem chegar a 20% nas duas: sugere MANTER.\n"
    "- As duas iguais ou piores que antes: sugere TROCAR.\n"
    "- Uma melhor e outra não: sem sugestão.\n"
    "Não há sugestão quando:\n"
    "- você fez outra ação ou mudança no mesmo período;\n"
    "- os pedidos da loja na semana mudaram 20% ou mais, ou esse número falta;\n"
    "- há dia repetido entre as semanas comparadas;\n"
    "- há mais de 7 dias sem medida entre o antes, a ação e as semanas depois;\n"
    "- são menos de 10 vendas na semana de antes.\n"
    "Os cortes de 20%, 7 dias, 2 semanas e 10 vendas não têm fonte.\n"
    "Valor em reais, como o valor médio do pedido, não tem mínimo.\n"
    "A regra usa uma semana de antes só, e semana oscila. Sugestão não prova que a ação causou a mudança.\n"
    "Quem decide é você."
)


def permitida(chave, nivel):
    """Nivel 3 e teste ou conserto: fica sem sugestao."""
    return nivel <= 2 and (chave in CHAVES or chave.startswith(PREFIXOS))


def sugerir(medida, acao, sentido, outras, pedidos):
    """pedidos: {origem da medida: pedidos da loja em 7 dias}. Devolve (sugestao ou None, motivo)."""
    if not permitida(acao["chave"], acao["nivel"]):
        return None, "a regra não vale para este tipo de ação; os números são para você decidir"
    if outras:
        return None, "houve outra ação ou mudança no mesmo período; não dá para separar a causa"
    if medida["situacao"] != "medido":
        return None, "ainda não há antes e depois"
    if medida["tipo"] != "semana":
        return None, "o número não é de uma semana"
    todas = medida["semanas_depois"]
    if len(todas) < SEMANAS:
        return None, f"a regra pede {SEMANAS} semanas inteiras depois; há {len(todas)}"
    antes, usadas = medida["antes"], todas[-SEMANAS:]
    cadeia = [antes] + todas
    if any(b["inicio"] <= a["fim"] for a, b in zip([antes] + usadas, usadas)):
        return None, "há dia repetido entre as semanas comparadas"
    sem_medida = [(medida["dia_da_acao"] - antes["fim"]).days - 1] \
        + [(b["inicio"] - a["fim"]).days - 1 for a, b in zip(cadeia, todas)]
    if max(sem_medida) > INTERVALO_DIAS:
        return None, f"há mais de {INTERVALO_DIAS} dias sem medida entre as datas comparadas"
    base_pedidos = pedidos.get(antes["origem"])
    depois_pedidos = [pedidos.get(s["origem"]) for s in usadas]
    if not base_pedidos or any(x is None for x in depois_pedidos):
        return None, "falta o número de pedidos da loja para comparar"
    if any(abs(x - base_pedidos) / base_pedidos * 100 >= PEDIDOS_PCT - 1e-9 for x in depois_pedidos):
        return None, "os pedidos da loja mudaram 20% ou mais; a mudança pode não ser da ação"
    base = antes["valor"]
    if base == 0:
        return None, "o número de antes é zero"
    if acao["unidade"] not in SEM_CONTAGEM and abs(base) < MINIMO_CONTAGEM:
        return None, f"número pequeno: menos de {MINIMO_CONTAGEM} na semana de antes"
    ganhos = [(s["valor"] - base) * sentido / abs(base) * 100 for s in usadas]
    if all(g >= AMPLIAR_PCT - 1e-9 for g in ganhos):
        return "ampliar", "as duas semanas melhoraram 20% ou mais"
    if all(g > 0 for g in ganhos):
        return "manter", "as duas semanas ficaram melhores que antes"
    if all(g <= 0 for g in ganhos):
        return "trocar", "as duas semanas ficaram iguais ou piores que antes"
    return None, "uma semana melhorou e a outra não; espere mais uma"
