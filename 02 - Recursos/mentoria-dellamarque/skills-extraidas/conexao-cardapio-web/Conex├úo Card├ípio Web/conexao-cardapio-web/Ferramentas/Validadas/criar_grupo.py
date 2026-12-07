"""
Ferramenta: Criar grupo de complementos novo (ex: 'Adicionais', 'Escolha o sabor').

Endpoint usado: POST /api/partner/v1/catalog/option_groups

Schema descoberto empiricamente em produção (2026-05-25):
- name (string)
- minimum_quantity (int, obrigatório)
- maximum_quantity (int, obrigatório)
- choice_type (string): "SINGLE" ou "MULTIPLE"
- price_calculation_type (string): "SUM" (padrão observado)
- item_id (int, obrigatório — vincula a um item específico)
- status: ACTIVE / INACTIVE

Regra de obrigatoriedade: se minimum_quantity >= 1, o grupo é obrigatório.

Uso pela linha de comando:

    python "Ferramentas/Testes/criar_grupo.py" "Adicionais" --item-id 4248206 --min 0 --max 3 producao
    python "Ferramentas/Testes/criar_grupo.py" "Escolha o sabor" --item-id 4248206 --min 1 --max 1 --tipo SINGLE producao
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


def executar(nome, item_id, minimum_quantity=0, maximum_quantity=1,
             choice_type="MULTIPLE", price_calculation_type="SUM",
             ambiente=None):
    """Cria grupo de complementos vinculado a um item."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    body = {
        "name": nome,
        "item_id": int(item_id),
        "minimum_quantity": int(minimum_quantity),
        "maximum_quantity": int(maximum_quantity),
        "choice_type": choice_type,
        "price_calculation_type": price_calculation_type,
    }
    return cliente.post("/api/partner/v1/catalog/option_groups", body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Criar grupo de complementos novo")
    parser.add_argument("nome", help="Nome do grupo (ex: 'Adicionais')")
    parser.add_argument("--item-id", required=True, help="ID do item pai (obrigatório)")
    parser.add_argument("--min", type=int, default=0, help="Mínimo de escolhas (0 = opcional, 1+ = obrigatório). Default 0.")
    parser.add_argument("--max", type=int, default=1, help="Máximo de escolhas. Default 1.")
    parser.add_argument("--tipo", choices=["SINGLE", "MULTIPLE"], default="MULTIPLE",
                        help="SINGLE (escolha única) ou MULTIPLE (várias). Default MULTIPLE.")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(
            nome=args.nome,
            item_id=args.item_id,
            minimum_quantity=args.min,
            maximum_quantity=args.max,
            choice_type=args.tipo,
            ambiente=args.ambiente,
        )
        print("✅ Grupo criado.")
        if resultado:
            print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
