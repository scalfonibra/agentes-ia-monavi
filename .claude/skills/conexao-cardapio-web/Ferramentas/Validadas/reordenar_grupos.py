"""
Ferramenta: Reordena os grupos de complementos (dentro de um item).

Descoberta empírica (2026-05-25): NÃO existe endpoint dedicado `/option_groups/reorder`.
A reordenação é feita via PATCH individual em cada grupo, atualizando o campo
`index` (0-based — primeiro grupo tem index 0).

Esta ferramenta recebe os IDs na ordem desejada e faz N PATCHes, atribuindo
índices sequenciais (0, 1, 2, ...).

Endpoint usado: PATCH /api/partner/v1/catalog/option_groups/{id} (uma vez por grupo)

Uso pela linha de comando:

    # Reordenar 3 grupos na ordem dada
    python "Ferramentas/Testes/reordenar_grupos.py" "1133255,1133256,1133254" producao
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
    for posicao, id_grupo in enumerate(lista_ids):
        r = cliente.patch(
            f"/api/partner/v1/catalog/option_groups/{id_grupo}",
            body={"index": posicao},
        )
        resultados.append({"id": id_grupo, "index": posicao, "name": r.get("name")})
    return resultados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reordenar grupos de complementos")
    parser.add_argument("ids", help="IDs dos grupos separados por vírgula, na ordem desejada")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultados = executar(ids=args.ids, ambiente=args.ambiente)
        print(f"✅ {len(resultados)} grupos reordenados:")
        for r in resultados:
            print(f"  index={r['index']:2}  [{r['id']}] {r['name']}")
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
