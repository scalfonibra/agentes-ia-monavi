"""
Ferramenta: Detalhes de 1 grupo de complementos específico.

Status: 🔒 ESQUELETO — aguardando X-PARTNER-KEY (cadastro de integradora pendente).
Vai funcionar automaticamente quando a chave for adicionada no .env como
PARTNER_KEY_SANDBOX e/ou PARTNER_KEY_PRODUCAO.

Endpoint usado: GET /api/partner/v1/catalog/option_groups/{id_grupo}

Uso pela linha de comando:

    python "Ferramentas/Testes/consultar_grupo_complementos.py" 12345 producao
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


def executar(id_grupo=None, ambiente=None):
    """Executa GET no endpoint do recurso."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    caminho = f"/api/partner/v1/catalog/option_groups/{id_grupo}"
    return cliente.get(caminho)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Detalhes de 1 grupo de complementos específico')
    parser.add_argument("id_grupo", help="ID do grupo")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(id_grupo=args.id_grupo, ambiente=args.ambiente)
        print(f"✅ Operação concluída.")
        if resultado:
            print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
