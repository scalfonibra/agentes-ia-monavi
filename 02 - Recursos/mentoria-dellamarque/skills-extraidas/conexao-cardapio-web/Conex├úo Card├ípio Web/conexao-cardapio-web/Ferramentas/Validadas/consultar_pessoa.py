"""
Ferramenta: Perfil de um cliente (pessoa).

Recebe um telefone ou parte de um nome, busca todos os pedidos da pessoa
no período definido e devolve um perfil consolidado: total de compras,
ticket médio, primeiro/último pedido, tempo médio entre compras, tipos
de pedido, canais usados, formas de pagamento, produtos favoritos e
endereços usados.

Como funciona por baixo:
  1. Busca a lista de pedidos do período via /api/partner/v1/orders/history
  2. Pra cada pedido, busca os detalhes via /api/partner/v1/orders/{id}
     (porque a lista resumida não traz o cliente).
  3. Filtra pelos pedidos da pessoa procurada.
  4. Agrega métricas.

⚠️ A busca por NOME pode encontrar múltiplas pessoas. Nesse caso, a
ferramenta lista todas e você roda de novo passando o telefone exato.

⚠️ A busca depende do período. Pedidos anteriores ao `--dias` não entram.

⚠️ Períodos longos demoram mais (são muitas chamadas de detalhes).
   90 dias do Delicato Cookies = ~450 pedidos = ~70 segundos.

Uso pela linha de comando:

    # Por telefone (mais preciso)
    python "Ferramentas/consultar_pessoa.py" 5555991775017 producao

    # Por nome (busca aproximada)
    python "Ferramentas/consultar_pessoa.py" "erica" producao

    # Trocando período e quantidade de produtos
    python "Ferramentas/consultar_pessoa.py" "erica" producao --dias 180 --produtos 20
"""

import argparse
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Sobe a árvore até encontrar a pasta Configurações (funciona de qualquer subnível)
_PASTA = Path(__file__).resolve().parent
while not (_PASTA / "Configurações").exists():
    if _PASTA == _PASTA.parent:
        raise RuntimeError("Pasta Configurações não encontrada")
    _PASTA = _PASTA.parent
PASTA_CONFIGURACOES = _PASTA / "Configurações"
sys.path.insert(0, str(PASTA_CONFIGURACOES))

from conexao import ConexaoCardapioWeb  # noqa: E402


TZ_BRT = timezone(timedelta(hours=-3))


def _parse_data(texto_iso: str | None) -> datetime | None:
    if not texto_iso:
        return None
    try:
        return datetime.fromisoformat(texto_iso)
    except ValueError:
        return None


def _normalizar_telefone(telefone: str | None) -> str:
    return "".join(c for c in (telefone or "") if c.isdigit())


def _eh_telefone(busca: str) -> bool:
    """Considera telefone se for só dígitos (após limpeza) e tiver pelo menos 10."""
    so_digitos = _normalizar_telefone(busca)
    return len(so_digitos) >= 10 and so_digitos == busca.replace("+", "").replace(" ", "").replace("-", "")


def _buscar_historico_pedidos(cliente: ConexaoCardapioWeb, dias: int) -> list[dict]:
    hoje = datetime.now(TZ_BRT).date()
    inicio = hoje - timedelta(days=dias)

    pedidos = []
    pagina = 1
    while True:
        print(f"  Buscando lista — página {pagina}...")
        resposta = cliente.get(
            "/api/partner/v1/orders/history",
            parametros={
                "start_date": inicio.isoformat(),
                "end_date": hoje.isoformat(),
                "page": pagina,
            },
        )
        lote = resposta.get("orders", [])
        pedidos.extend(lote)
        pag = resposta.get("pagination") or {}
        total_paginas = pag.get("total_pages", 1)
        if pagina >= total_paginas:
            break
        pagina += 1
        time.sleep(13)

    return pedidos


def consultar_pessoa(busca: str, dias: int = 90, ambiente: str | None = None) -> dict:
    """Busca o histórico, filtra pela pessoa, agrega o perfil."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)

    print(f"  Buscando histórico de pedidos dos últimos {dias} dia(s)...")
    pedidos_resumo = _buscar_historico_pedidos(cliente, dias)
    total = len(pedidos_resumo)
    print(f"  {total} pedidos no período. Buscando detalhes pra filtrar pelo cliente...")

    by_phone = _eh_telefone(busca)
    busca_norm = _normalizar_telefone(busca) if by_phone else None
    busca_nome = busca.lower() if not by_phone else None

    detalhes_pessoa = []
    pessoas_match: dict[str, dict] = {}

    for i, p in enumerate(pedidos_resumo, start=1):
        if i % 25 == 0:
            print(f"    Processando {i}/{total}...")
        try:
            d = cliente.get(f"/api/partner/v1/orders/{p['id']}")
        except Exception as erro:
            print(f"    ⚠️ Falha no pedido {p['id']}: {erro}")
            continue

        c = d.get("customer") or {}
        phone_norm = _normalizar_telefone(c.get("phone"))
        ddi = _normalizar_telefone(c.get("ddi"))
        phone_completo = f"{ddi}{phone_norm}"
        name_lower = (c.get("name") or "").lower()

        if by_phone:
            # Aceita match contra "ddi+phone" OU contra "phone" só
            if busca_norm == phone_completo or busca_norm == phone_norm:
                detalhes_pessoa.append(d)
        elif busca_nome and busca_nome in name_lower:
            detalhes_pessoa.append(d)
            chave = phone_completo or name_lower
            registro = pessoas_match.setdefault(chave, {
                "name": c.get("name"),
                "phone": phone_norm,
                "ddi": ddi,
                "count": 0,
            })
            registro["count"] += 1

        if i % 5 == 0:
            time.sleep(1)

    # Busca por nome encontrou várias pessoas distintas — desambiguar
    if not by_phone and len(pessoas_match) > 1:
        return {"ambiguidade": list(pessoas_match.values()), "dias_buscados": dias}

    if not detalhes_pessoa:
        return {"vazio": True, "dias_buscados": dias}

    return _agregar_perfil(detalhes_pessoa, dias)


def _agregar_perfil(pedidos: list[dict], dias: int) -> dict:
    primeiro_customer = (pedidos[0].get("customer") or {})
    nome = primeiro_customer.get("name") or "—"
    telefone = primeiro_customer.get("phone") or "—"
    ddi = primeiro_customer.get("ddi") or ""

    concluidos = [
        p for p in pedidos
        if not p.get("cancellation_reason")
        and (p.get("status") or "").lower() in {"closed", "delivered", "finished", "concluded"}
    ]
    cancelados = [p for p in pedidos if p.get("cancellation_reason")]

    valor_total = sum(float(p.get("total") or 0) for p in concluidos)
    ticket_medio = valor_total / len(concluidos) if concluidos else 0.0

    datas = sorted([_parse_data(p.get("created_at")) for p in pedidos if p.get("created_at")])
    primeiro_pedido = datas[0] if datas else None
    ultimo_pedido = datas[-1] if datas else None

    intervalos = [(datas[i] - datas[i - 1]).days for i in range(1, len(datas))]
    tempo_medio_dias = sum(intervalos) / len(intervalos) if intervalos else None

    por_tipo = Counter(p.get("order_type") or "—" for p in pedidos)
    por_canal = Counter(p.get("sales_channel") or "—" for p in pedidos)

    pagamentos: Counter = Counter()
    for p in pedidos:
        for pg in (p.get("payments") or []):
            pagamentos[pg.get("payment_method") or "—"] += 1

    produtos: dict = {}
    for p in concluidos:
        for it in (p.get("items") or []):
            iid = it.get("item_id")
            if iid is None:
                continue
            bloco = produtos.setdefault(iid, {
                "nome": it.get("name") or "—",
                "quantidade": 0.0,
                "receita": 0.0,
                "ocorrencias": 0,
            })
            bloco["quantidade"] += float(it.get("quantity") or 0)
            bloco["receita"] += float(it.get("total_price") or 0)
            bloco["ocorrencias"] += 1

    enderecos: Counter = Counter()
    for p in pedidos:
        end = p.get("delivery_address")
        if not end:
            continue
        chave = (
            f"{end.get('street', '')}, {end.get('number', '')}"
            f" — {end.get('neighborhood', '')}, {end.get('city', '')}/{end.get('state', '')}"
        )
        enderecos[chave] += 1

    return {
        "nome": nome,
        "telefone": telefone,
        "ddi": ddi,
        "dias_buscados": dias,
        "total_pedidos": len(pedidos),
        "concluidos": len(concluidos),
        "cancelados": len(cancelados),
        "valor_total": valor_total,
        "ticket_medio": ticket_medio,
        "primeiro_pedido": primeiro_pedido,
        "ultimo_pedido": ultimo_pedido,
        "tempo_medio_dias": tempo_medio_dias,
        "por_tipo": dict(por_tipo),
        "por_canal": dict(por_canal),
        "pagamentos": dict(pagamentos),
        "produtos": list(produtos.values()),
        "enderecos": dict(enderecos),
    }


def imprimir_perfil(perfil: dict, top_produtos: int = 10) -> None:
    if perfil.get("ambiguidade"):
        print()
        print("⚠️ Múltiplas pessoas encontradas com esse nome:")
        print()
        for pessoa in sorted(perfil["ambiguidade"], key=lambda x: -x["count"]):
            print(f"   {pessoa['name']:<40}  +{pessoa['ddi']}{pessoa['phone']:<15}  ({pessoa['count']} pedidos)")
        print()
        print("Pra ver o perfil de uma pessoa específica, rode de novo passando o telefone exato.")
        return

    if perfil.get("vazio"):
        print()
        print("Nenhum pedido encontrado pra essa busca no período. Tente ampliar com --dias.")
        return

    hoje = datetime.now(TZ_BRT).date()
    primeiro = perfil.get("primeiro_pedido")
    ultimo = perfil.get("ultimo_pedido")

    print()
    print("═" * 70)
    print(f"  PERFIL DO CLIENTE — últimos {perfil['dias_buscados']} dia(s)")
    print("═" * 70)
    print(f"  Nome:               {perfil['nome']}")
    print(f"  Telefone:           +{perfil['ddi']}{perfil['telefone']}")
    print()
    print("  📊 RESUMO DE COMPRAS")
    print(f"  Total de pedidos:   {perfil['total_pedidos']}")
    print(f"    Concluídos:       {perfil['concluidos']}")
    if perfil["cancelados"]:
        print(f"    Cancelados:       {perfil['cancelados']}")
    print(f"  Valor total gasto:  R$ {perfil['valor_total']:>10.2f}")
    print(f"  Ticket médio:       R$ {perfil['ticket_medio']:>10.2f}")

    if primeiro:
        dias_atras = (hoje - primeiro.date()).days
        print(f"  Primeiro pedido:    {primeiro.strftime('%Y-%m-%d %H:%M')} (há {dias_atras} dias)")
    if ultimo:
        dias_atras_u = (hoje - ultimo.date()).days
        print(f"  Último pedido:      {ultimo.strftime('%Y-%m-%d %H:%M')} (há {dias_atras_u} dias)")
    if perfil.get("tempo_medio_dias") is not None:
        print(f"  Tempo médio entre compras: {perfil['tempo_medio_dias']:.1f} dias")

    if perfil["por_tipo"]:
        print()
        print("  📦 TIPOS DE PEDIDO")
        for tipo, qtd in sorted(perfil["por_tipo"].items(), key=lambda x: -x[1]):
            pct = 100 * qtd / perfil["total_pedidos"]
            print(f"    {tipo:<15} {qtd:>3} ({pct:.0f}%)")

    if perfil["por_canal"]:
        print()
        print("  📱 CANAIS USADOS")
        for canal, qtd in sorted(perfil["por_canal"].items(), key=lambda x: -x[1]):
            print(f"    {canal:<25} {qtd:>3}")

    if perfil["pagamentos"]:
        print()
        print("  💳 FORMAS DE PAGAMENTO")
        for forma, qtd in sorted(perfil["pagamentos"].items(), key=lambda x: -x[1]):
            print(f"    {forma:<20} {qtd:>3}")

    if perfil["produtos"]:
        print()
        print(f"  🏆 PRODUTOS FAVORITOS (top {top_produtos})")
        top = sorted(perfil["produtos"], key=lambda x: -x["quantidade"])[:top_produtos]
        for i, prod in enumerate(top, 1):
            print(f"    {i:>2}. {prod['nome']:<40}  {prod['quantidade']:>5.0f} und.  "
                  f"R$ {prod['receita']:>8.2f}  ({prod['ocorrencias']} pedidos)")

    if perfil["enderecos"]:
        print()
        print("  📍 ENDEREÇOS DE ENTREGA USADOS")
        for end, qtd in sorted(perfil["enderecos"].items(), key=lambda x: -x[1]):
            sufixo = "vezes" if qtd > 1 else "vez"
            print(f"    {end}  ({qtd} {sufixo})")

    print("═" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Perfil de um cliente: histórico de compras, ticket médio, produtos favoritos.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Exemplos:
  python "Ferramentas/consultar_pessoa.py" 5555991775017 producao
  python "Ferramentas/consultar_pessoa.py" "erica" producao
  python "Ferramentas/consultar_pessoa.py" "erica" producao --dias 180 --produtos 20
""",
    )
    parser.add_argument(
        "busca",
        help="Telefone (só dígitos, com DDI+DDD) OU parte de um nome",
    )
    parser.add_argument(
        "ambiente", nargs="?", default=None, choices=["sandbox", "producao"],
        help="Ambiente (opcional; padrão do .env)",
    )
    parser.add_argument(
        "--dias", type=int, default=90,
        help="Quantos dias pra trás buscar (padrão: 90)",
    )
    parser.add_argument(
        "--produtos", type=int, default=10,
        help="Quantos produtos favoritos mostrar (padrão: 10)",
    )

    args = parser.parse_args()

    if args.dias <= 0:
        print(f"❌ --dias inválido: {args.dias}")
        sys.exit(1)
    if args.produtos <= 0:
        print("❌ --produtos precisa ser > 0")
        sys.exit(1)

    print(f"\nConsultando '{args.busca}' "
          f"(ambiente: {args.ambiente or 'padrão do .env'}, últimos {args.dias} dias)...")

    try:
        perfil = consultar_pessoa(args.busca, dias=args.dias, ambiente=args.ambiente)
    except Exception as erro:
        print(f"\n❌ Falhou: {erro}")
        sys.exit(1)

    imprimir_perfil(perfil, top_produtos=args.produtos)
