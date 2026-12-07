"""
Ferramenta: Criar item novo no catálogo.

Status: 🔒 ESQUELETO — aguardando X-PARTNER-KEY (cadastro de integradora pendente).
Vai funcionar automaticamente quando a chave for adicionada no .env como
PARTNER_KEY_SANDBOX e/ou PARTNER_KEY_PRODUCAO.

Endpoint usado: POST /api/partner/v1/catalog/items

Uso pela linha de comando:

    python "Ferramentas/Testes/criar_item.py" "Brigadeiro" 5.50 --categoria-id 370957 producao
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


def executar(nome=None, preco=None, categoria_id=None, descricao=None, ambiente=None):
    """Executa POST no endpoint. Body montado a partir dos args."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    body = {}
    if nome is not None: body["name"] = nome
    if preco is not None: body["price"] = preco
    if categoria_id is not None: body["category_id"] = categoria_id
    if descricao is not None: body["description"] = descricao
    caminho = f"/api/partner/v1/catalog/items"
    return cliente.post(caminho, body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Criar item novo no catálogo')
    parser.add_argument("nome", help="Nome do item")
    parser.add_argument("preco", help="Preço (ex: 25.90)")
    parser.add_argument("--categoria-id", help="ID da categoria pai", default=None)
    parser.add_argument("--descricao", help="Descrição opcional", default=None)
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(nome=args.nome, preco=args.preco, categoria_id=args.categoria_id, descricao=args.descricao, ambiente=args.ambiente)
        print(f"✅ Operação concluída.")
        if resultado:
            print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
