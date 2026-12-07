"""
Ferramenta: Consultar métodos de pagamento ativos do estabelecimento.

Pré-requisito da Fase 2 (criar pedido): é daqui que saem os `payment_method_id` e
`brand_id` válidos que o POST /orders exige dentro do array `payments`. Também
serve de "ping" seguro (read-only) pra confirmar que a X-PARTNER-KEY responde no
ambiente — sem criar nada.

Endpoint: GET /api/partner/v1/merchant/payment_methods
Exige dupla autenticação (X-API-KEY + X-PARTNER-KEY).

Uso:
    python "Ferramentas/Testes/consultar_metodos_pagamento.py" sandbox
    python "Ferramentas/Testes/consultar_metodos_pagamento.py" producao
    python "Ferramentas/Testes/consultar_metodos_pagamento.py" sandbox --json
"""

import argparse
import json
import sys
from pathlib import Path

# Sobe a árvore até encontrar a pasta Configurações
_PASTA = Path(__file__).resolve().parent
while not (_PASTA / "Configurações").exists():
    if _PASTA == _PASTA.parent:
        raise RuntimeError("Pasta Configurações não encontrada")
    _PASTA = _PASTA.parent
PASTA_CONFIGURACOES = _PASTA / "Configurações"
sys.path.insert(0, str(PASTA_CONFIGURACOES))

from conexao import ConexaoCardapioWeb  # noqa: E402


def consultar_metodos_pagamento(ambiente=None, cliente=None):
    """Retorna a lista de métodos de pagamento ativos (array de dicts)."""
    conexao = ConexaoCardapioWeb(ambiente=ambiente, cliente=cliente)
    return conexao.get("/api/partner/v1/merchant/payment_methods")


def _imprimir(metodos):
    if not metodos:
        print("Nenhum método de pagamento ativo retornado.")
        return
    print(f"\n💳 {len(metodos)} método(s) de pagamento ativo(s):\n")
    for m in metodos:
        linha = f"  [{m.get('id')}] {m.get('name')}  ·  kind={m.get('kind')}"
        print(linha)
        for b in m.get("brands") or []:
            print(f"        └─ bandeira [{b.get('id')}] {b.get('name')}")
    print("\nUse o id do método em payments[].payment_method_id "
          "e o id da bandeira em payments[].brand_id.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Consultar métodos de pagamento ativos")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    parser.add_argument("--cliente", default=None,
                        help="Nome do cliente em clientes.json (default: _default)")
    parser.add_argument("--json", action="store_true",
                        help="Imprime o JSON cru da resposta")
    args = parser.parse_args()

    try:
        metodos = consultar_metodos_pagamento(ambiente=args.ambiente, cliente=args.cliente)
        if args.json:
            print(json.dumps(metodos, indent=2, ensure_ascii=False))
        else:
            _imprimir(metodos)
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
