"""
Ferramenta: Edita item existente. Cobre: trocar nome, descrição, preço, status (pausar), mover de categoria.

Status: 🔒 ESQUELETO — aguardando X-PARTNER-KEY (cadastro de integradora pendente).
Vai funcionar automaticamente quando a chave for adicionada no .env como
PARTNER_KEY_SANDBOX e/ou PARTNER_KEY_PRODUCAO.

Endpoint usado: PATCH /api/partner/v1/catalog/items/{id_item}

Uso pela linha de comando:

    python "Ferramentas/Testes/editar_item.py" 3156311 --preco 22.50 producao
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


def executar(id_item=None, nome=None, descricao=None, preco=None, status=None, categoria_id=None, ambiente=None):
    """Executa PATCH. Body só inclui campos passados via flag."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    body = {}
    if nome is not None: body["name"] = nome
    if descricao is not None: body["description"] = descricao
    if preco is not None: body["price"] = preco
    if status is not None: body["status"] = status
    if categoria_id is not None: body["category_id"] = categoria_id
    if not body:
        raise ValueError("Nenhum campo pra editar foi passado. Use --nome, --preco, etc.")
    caminho = f"/api/partner/v1/catalog/items/{id_item}"
    return cliente.patch(caminho, body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Edita item existente')
    parser.add_argument("id_item", help="ID do item")
    parser.add_argument("--nome", help="Novo nome", default=None)
    parser.add_argument("--descricao", help="Nova descrição", default=None)
    parser.add_argument("--preco", help="Novo preço", default=None)
    parser.add_argument("--status", help="Novo status (ACTIVE / INACTIVE / MISSING — confirmar)", default=None)
    parser.add_argument("--categoria-id", help="Mover pra esta categoria", default=None)
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(id_item=args.id_item, nome=args.nome, descricao=args.descricao, preco=args.preco, status=args.status, categoria_id=args.categoria_id, ambiente=args.ambiente)
        print(f"✅ Operação concluída.")
        if resultado:
            print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
