"""
Ferramenta: Criar categoria nova (ex: 'Sobremesas').

Status: 🔒 ESQUELETO — aguardando X-PARTNER-KEY (cadastro de integradora pendente).
Vai funcionar automaticamente quando a chave for adicionada no .env como
PARTNER_KEY_SANDBOX e/ou PARTNER_KEY_PRODUCAO.

Endpoint usado: POST /api/partner/v1/catalog/categories

Uso pela linha de comando:

    python "Ferramentas/Testes/criar_categoria.py" "Sobremesas" producao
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


def executar(nome=None, ambiente=None):
    """Executa POST no endpoint. Body montado a partir dos args."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    body = {}
    if nome is not None: body["name"] = nome
    caminho = f"/api/partner/v1/catalog/categories"
    return cliente.post(caminho, body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Criar categoria nova (ex: 'Sobremesas')")
    parser.add_argument("nome", help="Nome da categoria")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(nome=args.nome, ambiente=args.ambiente)
        print(f"✅ Operação concluída.")
        if resultado:
            print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
