"""
Ferramenta: Reordena os itens (dentro de uma categoria ou no geral).

Descoberta empírica (2026-05-25): NÃO existe endpoint dedicado `/items/reorder`.
A reordenação é feita via PATCH individual em cada item, atualizando o campo
`index` (0-based — primeiro item tem index 0).

Esta ferramenta recebe os IDs na ordem desejada e faz N PATCHes, atribuindo
índices sequenciais (0, 1, 2, ...).

Endpoint usado: PATCH /api/partner/v1/catalog/items/{id} (uma vez por item)

Uso pela linha de comando:

    # Reordenar 3 itens na ordem dada
    python "Ferramentas/Testes/reordenar_itens.py" "3156311,3156315,3156314" producao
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


def executar(ids, ambiente=None):
    """Aplica índices sequenciais (0,1,2,...) na ordem dada."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    lista_ids = [int(x.strip()) for x in ids.split(",")]

    resultados = []
    for posicao, id_item in enumerate(lista_ids):
        r = cliente.patch(
            f"/api/partner/v1/catalog/items/{id_item}",
            body={"index": posicao},
        )
        resultados.append({"id": id_item, "index": posicao, "name": r.get("name")})
    return resultados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reordenar itens do cardápio")
    parser.add_argument("ids", help="IDs dos itens separados por vírgula, na ordem desejada")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultados = executar(ids=args.ids, ambiente=args.ambiente)
        print(f"✅ {len(resultados)} itens reordenados:")
        for r in resultados:
            print(f"  index={r['index']:2}  [{r['id']}] {r['name']}")
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
