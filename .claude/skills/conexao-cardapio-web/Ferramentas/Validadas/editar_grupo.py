"""
Ferramenta: Edita grupo de complementos. Cobre: trocar nome, min/max escolhas,
tipo (SINGLE/MULTIPLE), status (pausar via INACTIVE).

Endpoint usado: PATCH /api/partner/v1/catalog/option_groups/{id_grupo}

Uso pela linha de comando:

    python "Ferramentas/Testes/editar_grupo.py" 12345 --max 5 producao
    python "Ferramentas/Testes/editar_grupo.py" 12345 --status INACTIVE producao
    python "Ferramentas/Testes/editar_grupo.py" 12345 --tipo SINGLE producao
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


def executar(id_grupo, nome=None, minimum_quantity=None, maximum_quantity=None,
             choice_type=None, status=None, ambiente=None):
    """Edita campos do grupo. Só inclui no PATCH o que foi passado."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    body = {}
    if nome is not None: body["name"] = nome
    if minimum_quantity is not None: body["minimum_quantity"] = int(minimum_quantity)
    if maximum_quantity is not None: body["maximum_quantity"] = int(maximum_quantity)
    if choice_type is not None: body["choice_type"] = choice_type
    if status is not None: body["status"] = status
    if not body:
        raise ValueError("Nenhum campo pra editar. Use --nome, --min, --max, --tipo ou --status.")
    return cliente.patch(f"/api/partner/v1/catalog/option_groups/{id_grupo}", body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Edita grupo de complementos")
    parser.add_argument("id_grupo", help="ID do grupo")
    parser.add_argument("--nome", help="Novo nome", default=None)
    parser.add_argument("--min", type=int, help="Novo mínimo de escolhas", default=None)
    parser.add_argument("--max", type=int, help="Novo máximo de escolhas", default=None)
    parser.add_argument("--tipo", choices=["SINGLE", "MULTIPLE"], default=None,
                        help="SINGLE (escolha única) ou MULTIPLE (várias)")
    parser.add_argument("--status", choices=["ACTIVE", "INACTIVE"], default=None,
                        help="ACTIVE pra ativar, INACTIVE pra pausar")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(
            id_grupo=args.id_grupo,
            nome=args.nome,
            minimum_quantity=args.min,
            maximum_quantity=args.max,
            choice_type=args.tipo,
            status=args.status,
            ambiente=args.ambiente,
        )
        print("✅ Grupo editado.")
        if resultado:
            print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
