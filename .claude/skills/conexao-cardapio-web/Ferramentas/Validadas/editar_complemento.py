"""
Ferramenta: Edita opção. Cobre: trocar nome, preço, pausar.

Status: 🔒 ESQUELETO — aguardando X-PARTNER-KEY (cadastro de integradora pendente).
Vai funcionar automaticamente quando a chave for adicionada no .env como
PARTNER_KEY_SANDBOX e/ou PARTNER_KEY_PRODUCAO.

Endpoint usado: PATCH /api/partner/v1/catalog/options/{id_opcao}

Uso pela linha de comando:

    python "Ferramentas/Testes/editar_complemento.py" 99999 --preco 6.00 producao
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


def executar(id_opcao=None, nome=None, preco=None, status=None, ambiente=None):
    """Executa PATCH. Body só inclui campos passados via flag."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    body = {}
    if nome is not None: body["name"] = nome
    if preco is not None: body["price"] = preco
    if status is not None: body["status"] = status
    if not body:
        raise ValueError("Nenhum campo pra editar foi passado. Use --nome, --preco, etc.")
    caminho = f"/api/partner/v1/catalog/options/{id_opcao}"
    return cliente.patch(caminho, body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Edita opção')
    parser.add_argument("id_opcao", help="ID da opção")
    parser.add_argument("--nome", help="Novo nome", default=None)
    parser.add_argument("--preco", help="Novo preço", default=None)
    parser.add_argument("--status", help="Novo status (ACTIVE/INACTIVE — confirmar)", default=None)
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(id_opcao=args.id_opcao, nome=args.nome, preco=args.preco, status=args.status, ambiente=args.ambiente)
        print(f"✅ Operação concluída.")
        if resultado:
            print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
