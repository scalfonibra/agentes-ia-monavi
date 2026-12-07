"""
Ferramenta: Mostrar árvore do cardápio.

Status: ✅ FUNCIONAL com X-API-KEY (não exige cadastro de integradora).
Usa o mesmo endpoint do consultar_catalogo, mas exibe em formato hierárquico
(árvore) — útil pra obter IDs das outras ferramentas de gestão de catálogo.

Endpoint usado: GET /api/partner/v1/catalog

Uso pela linha de comando:

    python "Ferramentas/Testes/mostrar_arvore_cardapio.py"             # padrão do .env
    python "Ferramentas/Testes/mostrar_arvore_cardapio.py" producao    # produção
    python "Ferramentas/Testes/mostrar_arvore_cardapio.py" producao --resumido
"""

import argparse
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


def mostrar_arvore(ambiente: str | None = None, resumido: bool = False) -> None:
    """Consulta o catálogo e imprime em formato árvore."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    dados = cliente.get("/api/partner/v1/catalog")

    categorias = dados.get("categories") or []
    if not categorias:
        print("Nenhuma categoria encontrada no catálogo.")
        return

    total_categorias = len(categorias)
    total_itens = 0
    total_grupos = 0
    total_opcoes = 0

    for cat in categorias:
        itens = cat.get("items") or []
        total_itens += len(itens)
        nome_cat = cat.get("name", "(sem nome)")
        id_cat = cat.get("id")
        status_cat = cat.get("status", "")
        marcador = "📁"
        print(f"\n{marcador} [{id_cat}] {nome_cat}  ({len(itens)} item(ns))  status={status_cat}")

        for item in itens:
            id_item = item.get("id")
            nome_item = item.get("name", "(sem nome)")
            preco = item.get("price")
            status_item = item.get("status", "")
            preco_str = f"R$ {preco:.2f}" if preco is not None else "-"
            print(f"  └─ [{id_item}] {nome_item}  {preco_str}  status={status_item}")

            if resumido:
                continue

            grupos = item.get("option_groups") or []
            total_grupos += len(grupos)
            for grupo in grupos:
                id_g = grupo.get("id")
                nome_g = grupo.get("name", "(sem nome)")
                min_c = grupo.get("min_choices", 0)
                max_c = grupo.get("max_choices", 0)
                obrigatorio = "obrigatório" if min_c >= 1 else "opcional"
                opcoes = grupo.get("options") or []
                total_opcoes += len(opcoes)
                print(f"      ├─ Grupo [{id_g}] {nome_g}  ({obrigatorio}, {min_c}-{max_c} escolhas, {len(opcoes)} opções)")

                for opt in opcoes:
                    id_o = opt.get("id")
                    nome_o = opt.get("name", "(sem nome)")
                    preco_o = opt.get("price", 0)
                    sufixo_preco = f"+R$ {preco_o:.2f}" if preco_o else "sem custo"
                    print(f"      │  ├─ Opção [{id_o}] {nome_o}  {sufixo_preco}")

    print("\n" + "=" * 60)
    print(f"  Resumo: {total_categorias} categorias · {total_itens} itens"
          + (f" · {total_grupos} grupos de complementos · {total_opcoes} opções" if not resumido else ""))
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mostra o cardápio em formato árvore")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    parser.add_argument("--resumido", action="store_true",
                        help="omite grupos de complementos e opções")
    args = parser.parse_args()

    try:
        mostrar_arvore(ambiente=args.ambiente, resumido=args.resumido)
    except Exception as e:
        print(f"\n❌ Falhou: {e}")
        sys.exit(1)
