"""
Ferramenta: Análise consolidada de vendas, cancelamentos e atrasos por período.

Recebe um número de dias e devolve um relatório com:
- Total de pedidos no período
- Concluídos / Cancelados / Em andamento
- Faturamento bruto e ticket médio
- Quebra por tipo de pedido (delivery, retirada, etc)
- Lista de atrasos (pedidos cujo tempo real > tempo estimado)
- Motivos dos cancelamentos

A ferramenta combina dois endpoints da API:
  1. GET /api/partner/v1/orders         → lista resumida (com created_at)
  2. GET /api/partner/v1/orders/{id}    → detalhes de cada pedido (com total, status, etc)

⚠️ O endpoint de lista tem rate limit de 5 req/min, então essa ferramenta
faz UMA chamada de lista + N chamadas de detalhes. Em produção, evite
rodar várias vezes seguidas em < 12 segundos.

Uso pela linha de comando:

    python "Ferramentas/analisar_vendas.py" 7              # últimos 7 dias
    python "Ferramentas/analisar_vendas.py" 1              # ontem + hoje
    python "Ferramentas/analisar_vendas.py" 30 producao    # últimos 30 dias em produção
"""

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


def _classificar(pedido: dict) -> str:
    """Classifica um pedido como concluido / cancelado / em_andamento."""
    if pedido.get("cancellation_reason"):
        return "cancelado"
    status = (pedido.get("status") or "").lower()
    if status in {"closed", "delivered", "finished", "concluded"}:
        return "concluido"
    return "em_andamento"


def _buscar_historico_pedidos(cliente: ConexaoCardapioWeb, dias: int) -> list[dict]:
    """Busca o histórico de pedidos do período (com paginação)."""
    hoje = datetime.now(TZ_BRT).date()
    inicio = hoje - timedelta(days=dias)

    pedidos = []
    pagina = 1
    while True:
        print(f"  Buscando página {pagina}...")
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
        # Endpoint de histórico tem rate limit de 5/min — pausa generosa entre páginas
        time.sleep(13)

    return pedidos


def analisar_vendas(dias: int, ambiente: str | None = None, limite_atraso: int = 90) -> dict:
    """Faz a análise e devolve um dicionário com as métricas.

    `limite_atraso`: atrasos acima desse valor (em minutos) são marcados como
    suspeitos — provavelmente refletem status finalizado tardiamente no
    sistema, não atraso real de entrega.
    """
    cliente = ConexaoCardapioWeb(ambiente=ambiente)

    print(f"  Buscando histórico de pedidos dos últimos {dias} dia(s)...")
    pedidos_no_periodo = _buscar_historico_pedidos(cliente, dias)
    print(f"  {len(pedidos_no_periodo)} pedidos encontrados no período.")

    if not pedidos_no_periodo:
        return {
            "dias": dias,
            "total": 0,
            "concluido": 0,
            "cancelado": 0,
            "em_andamento": 0,
            "faturamento": 0.0,
            "ticket_medio": 0.0,
            "por_tipo": {},
            "atrasos": [],
            "motivos_cancelamento": {},
        }

    # Busca detalhes de cada pedido
    print(f"  Buscando detalhes de {len(pedidos_no_periodo)} pedido(s)...")
    detalhes = []
    for i, p in enumerate(pedidos_no_periodo, start=1):
        try:
            d = cliente.get(f"/api/partner/v1/orders/{p['id']}")
            detalhes.append(d)
        except Exception as erro:
            print(f"    ⚠️ Erro ao buscar pedido {p['id']}: {erro}")
            continue
        # respeita rate limit geral (~400/min = ~7/seg seguro)
        if i % 5 == 0:
            time.sleep(1)

    # Agrega métricas
    classificacoes = [_classificar(d) for d in detalhes]
    contagem = Counter(classificacoes)

    faturamento = sum(
        float(d.get("total") or 0)
        for d, c in zip(detalhes, classificacoes)
        if c == "concluido"
    )
    ticket_medio = faturamento / contagem["concluido"] if contagem["concluido"] > 0 else 0.0

    # Por tipo
    por_tipo: dict[str, dict[str, float]] = {}
    for d in detalhes:
        tipo = d.get("order_type") or "—"
        bloco = por_tipo.setdefault(tipo, {"quantidade": 0, "faturamento": 0.0})
        bloco["quantidade"] += 1
        if _classificar(d) == "concluido":
            bloco["faturamento"] += float(d.get("total") or 0)

    # Atrasos
    atrasos = []
    for d in detalhes:
        if _classificar(d) != "concluido":
            continue
        est = d.get("estimated_time")
        criado = _parse_data(d.get("created_at"))
        atualizado = _parse_data(d.get("updated_at"))
        if not est or not criado or not atualizado:
            continue
        previsto = criado + timedelta(minutes=int(est))
        if atualizado > previsto:
            atraso_min = int((atualizado - previsto).total_seconds() / 60)
            atrasos.append({
                "id": d.get("id"),
                "display_id": d.get("display_id"),
                "estimado_min": int(est),
                "atraso_min": atraso_min,
                "suspeito": atraso_min > limite_atraso,
            })

    # Motivos de cancelamento
    motivos = Counter(
        d.get("cancellation_reason")
        for d in detalhes
        if d.get("cancellation_reason")
    )

    # Produtos vendidos (agregado por item_id, contabilizando só pedidos concluídos)
    produtos: dict[int, dict] = {}
    for d in detalhes:
        if _classificar(d) != "concluido":
            continue
        for it in d.get("items", []):
            iid = it.get("item_id")
            if iid is None:
                continue
            bloco = produtos.setdefault(iid, {
                "item_id": iid,
                "nome": it.get("name") or "—",
                "quantidade": 0.0,
                "receita": 0.0,
                "ocorrencias": 0,
            })
            bloco["quantidade"] += float(it.get("quantity") or 0)
            bloco["receita"] += float(it.get("total_price") or 0)
            bloco["ocorrencias"] += 1

    # Clientes (agregado por phone, contabilizando só pedidos concluídos)
    clientes: dict[str, dict] = {}
    for d in detalhes:
        if _classificar(d) != "concluido":
            continue
        c = d.get("customer") or {}
        phone = c.get("phone")
        if not phone:
            continue
        bloco = clientes.setdefault(phone, {
            "phone": phone,
            "ddi": c.get("ddi") or "",
            "nome": c.get("name") or "—",
            "pedidos": 0,
            "total_gasto": 0.0,
        })
        bloco["pedidos"] += 1
        bloco["total_gasto"] += float(d.get("total") or 0)

    for bloco in clientes.values():
        bloco["ticket_medio"] = bloco["total_gasto"] / bloco["pedidos"] if bloco["pedidos"] > 0 else 0.0

    return {
        "dias": dias,
        "total": len(detalhes),
        "concluido": contagem["concluido"],
        "cancelado": contagem["cancelado"],
        "em_andamento": contagem["em_andamento"],
        "faturamento": faturamento,
        "ticket_medio": ticket_medio,
        "por_tipo": por_tipo,
        "atrasos": atrasos,
        "motivos_cancelamento": dict(motivos),
        "produtos": list(produtos.values()),
        "clientes": list(clientes.values()),
    }


def imprimir_relatorio(r: dict, top_clientes: int = 5, top_produtos: int = 10) -> None:
    hoje = datetime.now(TZ_BRT).date()
    inicio = hoje - timedelta(days=r["dias"])

    print()
    print("═" * 60)
    print(f"  ANÁLISE — últimos {r['dias']} dia(s) ({inicio} a {hoje})")
    print("═" * 60)

    print(f"  Total de pedidos no período: {r['total']}")
    if r["total"] > 0:
        pc = 100 * r["concluido"] / r["total"]
        pca = 100 * r["cancelado"] / r["total"]
        pe = 100 * r["em_andamento"] / r["total"]
        print(f"    ✅ Concluídos:    {r['concluido']:>3} ({pc:.0f}%)")
        print(f"    ❌ Cancelados:    {r['cancelado']:>3} ({pca:.0f}%)")
        print(f"    ⏳ Em andamento:  {r['em_andamento']:>3} ({pe:.0f}%)")

    print()
    print(f"  💰 Faturamento bruto: R$ {r['faturamento']:>10.2f}")
    print(f"  📊 Ticket médio:      R$ {r['ticket_medio']:>10.2f}")

    if r["por_tipo"]:
        print()
        print("  POR TIPO DE PEDIDO:")
        for tipo, bloco in sorted(r["por_tipo"].items(), key=lambda x: -x[1]["faturamento"]):
            print(f"    {tipo:<20} {bloco['quantidade']:>3} pedido(s) — R$ {bloco['faturamento']:>10.2f}")

    if r["atrasos"]:
        reais = [a for a in r["atrasos"] if not a.get("suspeito")]
        suspeitos = [a for a in r["atrasos"] if a.get("suspeito")]

        if reais:
            print()
            print(f"  ⏰ ATRASOS REAIS ({len(reais)} pedido(s) acima do tempo estimado):")
            for a in reais[:15]:
                print(f"    Pedido #{a['display_id']} (id {a['id']}): "
                      f"estimado {a['estimado_min']}min, atraso de {a['atraso_min']}min")

        if suspeitos:
            print()
            print(f"  ⚠️  ATRASOS SUSPEITOS ({len(suspeitos)} pedido(s) — "
                  f"provavelmente status finalizado tardiamente no sistema, não atraso real):")
            for a in suspeitos[:5]:
                print(f"    Pedido #{a['display_id']} (id {a['id']}): "
                      f"estimado {a['estimado_min']}min, 'atraso' de {a['atraso_min']}min")

    if r["motivos_cancelamento"]:
        print()
        print("  ❌ MOTIVOS DE CANCELAMENTO:")
        for motivo, qtd in sorted(r["motivos_cancelamento"].items(), key=lambda x: -x[1]):
            print(f"    {qtd:>3}x — {motivo}")

    if r.get("produtos"):
        print()
        print(f"  🏆 TOP {top_produtos} PRODUTOS MAIS VENDIDOS (por quantidade):")
        top = sorted(r["produtos"], key=lambda p: -p["quantidade"])[:top_produtos]
        for i, p in enumerate(top, 1):
            print(f"    {i:>2}.  {p['nome']:<40}  {p['quantidade']:>6.0f} und.  "
                  f"R$ {p['receita']:>8.2f}  ({p['ocorrencias']} pedidos)")

    if r.get("clientes"):
        print()
        print(f"  👑 TOP {top_clientes} CLIENTES (por valor total gasto):")
        top_v = sorted(r["clientes"], key=lambda c: -c["total_gasto"])[:top_clientes]
        for i, c in enumerate(top_v, 1):
            print(f"    {i:>2}.  {c['nome']:<30}  +{c['ddi']}{c['phone']:<12}  "
                  f"R$ {c['total_gasto']:>8.2f}  ({c['pedidos']} pedidos, ticket R$ {c['ticket_medio']:.2f})")

        print()
        print(f"  🔁 TOP {top_clientes} CLIENTES (por número de pedidos):")
        top_p = sorted(r["clientes"], key=lambda c: -c["pedidos"])[:top_clientes]
        for i, c in enumerate(top_p, 1):
            print(f"    {i:>2}.  {c['nome']:<30}  +{c['ddi']}{c['phone']:<12}  "
                  f"{c['pedidos']:>3} pedidos  (R$ {c['total_gasto']:.2f}, ticket R$ {c['ticket_medio']:.2f})")

    print("═" * 60)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Análise de vendas, cancelamentos e atrasos por período.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Exemplos:
  python "Ferramentas/analisar_vendas.py" 7
  python "Ferramentas/analisar_vendas.py" 30 producao
  python "Ferramentas/analisar_vendas.py" 7 producao --clientes 20
  python "Ferramentas/analisar_vendas.py" 30 producao --clientes 15 --produtos 25
""",
    )
    parser.add_argument("dias", type=int, help="Número de dias pra trás (ex: 7, 14, 30)")
    parser.add_argument(
        "ambiente", nargs="?", default=None, choices=["sandbox", "producao"],
        help="Ambiente (opcional; padrão é o do .env)",
    )
    parser.add_argument(
        "--clientes", type=int, default=5,
        help="Quantos clientes mostrar nos rankings (padrão: 5)",
    )
    parser.add_argument(
        "--produtos", type=int, default=10,
        help="Quantos produtos mostrar no ranking (padrão: 10)",
    )
    parser.add_argument(
        "--limite-atraso", type=int, default=90,
        help="Atrasos acima desse valor (min) são tratados como suspeitos (padrão: 90)",
    )

    args = parser.parse_args()

    if args.dias <= 0:
        print(f"❌ Dias inválido: {args.dias} (precisa ser inteiro > 0)")
        sys.exit(1)
    if args.clientes <= 0 or args.produtos <= 0:
        print("❌ --clientes e --produtos precisam ser > 0")
        sys.exit(1)
    if args.limite_atraso <= 0:
        print("❌ --limite-atraso precisa ser > 0")
        sys.exit(1)

    print(f"\nAnalisando últimos {args.dias} dia(s) "
          f"(ambiente: {args.ambiente or 'padrão do .env'}, "
          f"top {args.clientes} clientes, top {args.produtos} produtos, "
          f"limite de atraso: {args.limite_atraso}min)...")

    try:
        resultado = analisar_vendas(
            args.dias, ambiente=args.ambiente, limite_atraso=args.limite_atraso
        )
    except Exception as erro:
        print(f"\n❌ Falhou: {erro}")
        sys.exit(1)

    imprimir_relatorio(resultado, top_clientes=args.clientes, top_produtos=args.produtos)
