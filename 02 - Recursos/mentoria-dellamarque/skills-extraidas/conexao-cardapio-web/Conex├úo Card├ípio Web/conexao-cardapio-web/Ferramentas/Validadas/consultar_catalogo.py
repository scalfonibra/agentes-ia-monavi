"""
Ferramenta: Consultar catálogo completo da loja.

Retorna todas as categorias, itens (produtos), preços, opcionais e
complementos cadastrados no Cardápio Web.

Endpoint usado: GET /api/partner/v1/catalog

⚠️ Pode exigir token de integradora (header X-PARTNER-KEY).
A documentação diz que sim, mas em sandbox funcionou sem.
Se em produção der erro 401, é preciso solicitar o token pelo email:
integracao@cardapioweb.com

⚠️ Rate limit: 5 requisições por minuto.

Uso pela linha de comando:

    python "Ferramentas/consultar_catalogo.py"
    python "Ferramentas/consultar_catalogo.py" sandbox
    python "Ferramentas/consultar_catalogo.py" producao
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


def consultar_catalogo(ambiente: str | None = None) -> dict:
    """Busca o catálogo completo da loja."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    return cliente.get("/api/partner/v1/catalog")


def imprimir_resumo(catalogo: dict) -> None:
    """Imprime o catálogo organizado por categoria."""
    categorias = catalogo.get("categories", [])

    print()
    print("=" * 70)
    print(f"  CATÁLOGO — {len(categorias)} categoria(s)")
    print("=" * 70)

    for cat in categorias:
        nome_cat = cat.get("name", "(sem nome)")
        status_cat = cat.get("status", "")
        itens = cat.get("items", [])

        print()
        print(f"  📂 {nome_cat}  [{status_cat}]  ({len(itens)} itens)")
        if cat.get("description"):
            print(f"     {cat['description']}")

        for item in itens:
            nome_item = item.get("name", "")
            preco = item.get("price", 0)
            status_item = item.get("status", "")
            tipo = item.get("kind", "")

            print(f"     - {nome_item:<35} R$ {preco:>7.2f}   [{status_item}]  ({tipo})")

            # Opcionais (tamanhos, sabores etc)
            for grupo in item.get("option_groups", []):
                nome_grupo = grupo.get("name", "")
                opcoes = grupo.get("options", [])
                print(f"          • {nome_grupo}:")
                for opc in opcoes:
                    print(f"             - {opc.get('name', ''):<30} R$ {opc.get('price', 0):.2f}")

    print()
    print("=" * 70)


if __name__ == "__main__":
    ambiente_solicitado = sys.argv[1] if len(sys.argv) > 1 else None

    print(f"\nConsultando catálogo (ambiente: {ambiente_solicitado or 'padrão do .env'})...")

    try:
        catalogo = consultar_catalogo(ambiente=ambiente_solicitado)
    except Exception as erro:
        print(f"\n❌ Falhou: {erro}")
        if "401" in str(erro):
            print()
            print("💡 Em produção pode ser necessário o token de integradora (X-PARTNER-KEY).")
            print("   Solicitar via email: integracao@cardapioweb.com")
        sys.exit(1)

    imprimir_resumo(catalogo)

    print("\nJSON completo:")
    print(json.dumps(catalogo, indent=2, ensure_ascii=False))
