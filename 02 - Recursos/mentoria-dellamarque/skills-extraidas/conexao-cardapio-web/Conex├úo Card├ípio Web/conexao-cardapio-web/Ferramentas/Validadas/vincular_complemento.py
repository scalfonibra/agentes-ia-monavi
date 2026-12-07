"""
Ferramenta: Vincula um complemento (opção) a um grupo, com preço próprio nesse grupo.

Também serve pra TROCAR PREÇO de um complemento dentro de um grupo (basta passar
o mesmo grupo/opção com preço novo). O Cardápio Web atualiza in-place.

Descobertas empíricas (2026-05-25):
- O preço de um complemento é uma propriedade da RELAÇÃO opção↔grupo, não da
  opção em si. Por isso essa operação fica num PATCH no grupo.
- ⚠️ O PATCH no grupo com `options: [...]` SUBSTITUI a lista inteira de opções
  do grupo (não faz merge). Por isso esta ferramenta primeiro LÊ o grupo, faz
  o merge da opção alvo na lista atual, e só então PATCH.

Endpoint usado:
  GET   /api/partner/v1/catalog/option_groups/{id}   (ler estado atual)
  PATCH /api/partner/v1/catalog/option_groups/{id}   (escrever lista mergeada)

Uso pela linha de comando:

    # Vincular opção 4349372 ao grupo 1133253 com preço R$ 5,00
    python "Ferramentas/Testes/vincular_complemento.py" 4349372 1133253 5.00 producao

    # Trocar preço de uma opção JÁ vinculada (mesmo comando, preço diferente)
    python "Ferramentas/Testes/vincular_complemento.py" 4349372 1133253 6.50 producao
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


def executar(id_opcao, id_grupo, preco, ambiente=None):
    """Vincula opção ao grupo com preço (ou atualiza preço se já vinculada).

    Faz merge com as opções já existentes no grupo, pra não apagar nada por engano.
    """
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    id_opcao_int = int(id_opcao)
    preco_float = float(preco)

    # 1. Lê estado atual do grupo
    grupo_atual = cliente.get(f"/api/partner/v1/catalog/option_groups/{id_grupo}")

    # 2. Monta nova lista, atualizando preço se já existir, senão adicionando no fim
    nova_lista = []
    encontrado = False
    for o in grupo_atual.get("options", []):
        if o["id"] == id_opcao_int:
            nova_lista.append({"option_id": id_opcao_int, "price": preco_float})
            encontrado = True
        else:
            nova_lista.append({"option_id": o["id"], "price": o.get("price", 0.0)})
    if not encontrado:
        nova_lista.append({"option_id": id_opcao_int, "price": preco_float})

    # 3. PATCH com lista mergeada
    return cliente.patch(
        f"/api/partner/v1/catalog/option_groups/{id_grupo}",
        body={"options": nova_lista},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vincula complemento a grupo (ou atualiza preço)")
    parser.add_argument("id_opcao", help="ID da opção (complemento)")
    parser.add_argument("id_grupo", help="ID do grupo")
    parser.add_argument("preco", help="Preço do complemento dentro desse grupo (ex: 5.00)")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(
            id_opcao=args.id_opcao,
            id_grupo=args.id_grupo,
            preco=args.preco,
            ambiente=args.ambiente,
        )
        print(f"✅ Opção {args.id_opcao} vinculada ao grupo {args.id_grupo} com preço R$ {float(args.preco):.2f}.")
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
