"""
Ferramenta: Consultar detalhes de UM pedido específico.

Retorna os dados completos de um pedido: itens, valores, cliente,
endereço de entrega, forma de pagamento, motivo de cancelamento (se houver),
tempo estimado, taxas, etc.

Endpoint usado: GET /api/partner/v1/orders/{id}

Uso pela linha de comando:

    python "Ferramentas/consultar_pedido.py" 49467
    python "Ferramentas/consultar_pedido.py" 49467 sandbox
    python "Ferramentas/consultar_pedido.py" 49467 producao
"""

import json
import sys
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


def consultar_pedido(id_pedido: int, ambiente: str | None = None) -> dict:
    """Busca detalhes de um pedido específico."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    return cliente.get(f"/api/partner/v1/orders/{id_pedido}")


def imprimir_resumo(pedido: dict) -> None:
    """Imprime um resumo legível do pedido."""
    print()
    print("=" * 70)
    print(f"  PEDIDO #{pedido.get('display_id')} (id interno: {pedido.get('id')})")
    print("=" * 70)
    print(f"  Status:           {pedido.get('status')}")
    print(f"  Tipo:             {pedido.get('order_type')}")
    print(f"  Timing:           {pedido.get('order_timing')}")
    print(f"  Canal:            {pedido.get('sales_channel')}")
    print(f"  Criado em:        {pedido.get('created_at')}")
    print(f"  Atualizado em:    {pedido.get('updated_at')}")
    print(f"  Tempo estimado:   {pedido.get('estimated_time')} min")

    if pedido.get("cancellation_reason"):
        print(f"  ❌ Cancelado:     {pedido['cancellation_reason']}")

    print()
    print("  CLIENTE")
    cliente = pedido.get("customer") or {}
    print(f"    Nome:           {cliente.get('name', '—')}")
    print(f"    Telefone:       +{cliente.get('ddi', '')}{cliente.get('phone', '—')}")

    endereco = pedido.get("delivery_address")
    if endereco:
        print()
        print("  ENDEREÇO DE ENTREGA")
        print(f"    {endereco.get('street', '')}, {endereco.get('number', '')}")
        print(f"    {endereco.get('neighborhood', '')} — {endereco.get('city', '')}/{endereco.get('state', '')}")
        if endereco.get("complement"):
            print(f"    Complemento: {endereco['complement']}")
        if endereco.get("reference"):
            print(f"    Referência: {endereco['reference']}")

    print()
    print("  ITENS")
    for item in pedido.get("items", []):
        qtd = item.get("quantity", 0)
        nome = item.get("name", "")
        unit = item.get("unit_price", 0)
        total = item.get("total_price", 0)
        print(f"    {qtd:g}x  {nome:<40} R$ {unit:>7.2f}  =  R$ {total:>8.2f}")
        for opc in item.get("options", []):
            print(f"         └─ {opc.get('name')} (R$ {opc.get('unit_price', 0):.2f})")

    print()
    print("  VALORES")
    print(f"    Taxa de entrega:  R$ {pedido.get('delivery_fee', 0):.2f}")
    print(f"    Taxa de serviço:  R$ {pedido.get('service_fee', 0):.2f}")
    print(f"    Taxa adicional:   R$ {pedido.get('additional_fee', 0):.2f}")
    print(f"    TOTAL:            R$ {pedido.get('total', 0):.2f}")

    print()
    print("  PAGAMENTO")
    for pag in pedido.get("payments", []):
        metodo = pag.get("payment_method", "—")
        valor = pag.get("total", 0)
        status = pag.get("status", "—")
        print(f"    {metodo:<20} R$ {valor:.2f}   ({status})")

    print("=" * 70)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python consultar_pedido.py <id_pedido> [ambiente]")
        print("Exemplo: python consultar_pedido.py 49467 sandbox")
        sys.exit(1)

    try:
        id_pedido = int(sys.argv[1])
    except ValueError:
        print(f"❌ ID inválido: {sys.argv[1]} (precisa ser número)")
        sys.exit(1)

    ambiente = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"\nConsultando pedido {id_pedido} (ambiente: {ambiente or 'padrão do .env'})...")

    try:
        pedido = consultar_pedido(id_pedido, ambiente=ambiente)
    except Exception as erro:
        print(f"\n❌ Falhou: {erro}")
        sys.exit(1)

    imprimir_resumo(pedido)

    print("\nJSON completo:")
    print(json.dumps(pedido, indent=2, ensure_ascii=False))
