"""
Ferramenta: Consultar lista de pedidos de um período.

Recebe um número de dias e retorna a lista RESUMIDA dos pedidos
(ID, status, tipo, canal, data). Para detalhes completos (itens,
cliente, valor), use a ferramenta `consultar_pedido.py` passando o ID.

Endpoint usado: GET /api/partner/v1/orders/history

⚠️ Rate limit: 5 requisições por minuto.
⚠️ A API tem paginação (100 pedidos por página) — esta ferramenta itera
   automaticamente até buscar todos do período.

Uso pela linha de comando:

    python "Ferramentas/consultar_historico_pedidos.py" 7
    python "Ferramentas/consultar_historico_pedidos.py" 30 producao
"""

import argparse
import json
import sys
import time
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


def consultar_historico_pedidos(dias: int, ambiente: str | None = None) -> list[dict]:
    """Busca o histórico de pedidos dos últimos N dias (com paginação)."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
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
        time.sleep(13)

    return pedidos


def imprimir_resumo(pedidos: list[dict], dias: int) -> None:
    """Imprime uma tabela legível dos pedidos."""
    hoje = datetime.now(TZ_BRT).date()
    inicio = hoje - timedelta(days=dias)

    print()
    print("=" * 96)
    print(f"  PEDIDOS — últimos {dias} dia(s) ({inicio} a {hoje}) — {len(pedidos)} pedido(s)")
    print("=" * 96)
    print(f"  {'ID':>10}  {'STATUS':<10}  {'TIPO':<10}  {'TIMING':<10}  {'CANAL':<22}  {'CRIADO EM':<25}")
    print("  " + "-" * 92)

    for p in pedidos:
        print(
            f"  {p.get('id', ''):>10}  "
            f"{p.get('status', '—'):<10}  "
            f"{p.get('order_type', '—'):<10}  "
            f"{p.get('order_timing', '—'):<10}  "
            f"{(p.get('sales_channel') or '—'):<22}  "
            f"{p.get('created_at', '—'):<25}"
        )

    print("=" * 96)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Lista pedidos de um período (resumo).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Exemplos:
  python "Ferramentas/consultar_historico_pedidos.py" 7
  python "Ferramentas/consultar_historico_pedidos.py" 30 producao
""",
    )
    parser.add_argument("dias", type=int, help="Número de dias pra trás (ex: 7, 14, 30)")
    parser.add_argument(
        "ambiente", nargs="?", default=None, choices=["sandbox", "producao"],
        help="Ambiente (opcional; padrão é o do .env)",
    )

    args = parser.parse_args()

    if args.dias <= 0:
        print(f"❌ Dias inválido: {args.dias} (precisa ser inteiro > 0)")
        sys.exit(1)

    print(f"\nConsultando pedidos dos últimos {args.dias} dia(s) "
          f"(ambiente: {args.ambiente or 'padrão do .env'})...")

    try:
        pedidos = consultar_historico_pedidos(args.dias, ambiente=args.ambiente)
    except Exception as erro:
        print(f"\n❌ Falhou: {erro}")
        sys.exit(1)

    if not pedidos:
        print("\nNenhum pedido encontrado nesse período.")
        sys.exit(0)

    imprimir_resumo(pedidos, dias=args.dias)

    print("\nJSON completo:")
    print(json.dumps(pedidos, indent=2, ensure_ascii=False))
