"""
Ferramenta: Consultar dados da Loja.

Retorna as informações completas do estabelecimento configurado no .env:
nome, endereço, horários de funcionamento, formas de pagamento, etc.

Endpoint usado: GET /api/partner/v1/merchant

Uso pela linha de comando:

    python "Ferramentas/consultar_loja.py"             # usa o ambiente padrão do .env
    python "Ferramentas/consultar_loja.py" sandbox     # força sandbox
    python "Ferramentas/consultar_loja.py" producao    # força produção
"""

import json
import sys
from pathlib import Path

# Permite importar o módulo "conexao" que está na pasta irmã "Configurações"
# Sobe a árvore até encontrar a pasta Configurações (funciona de qualquer subnível)
_PASTA = Path(__file__).resolve().parent
while not (_PASTA / "Configurações").exists():
    if _PASTA == _PASTA.parent:
        raise RuntimeError("Pasta Configurações não encontrada")
    _PASTA = _PASTA.parent
PASTA_CONFIGURACOES = _PASTA / "Configurações"
sys.path.insert(0, str(PASTA_CONFIGURACOES))

from conexao import ConexaoCardapioWeb  # noqa: E402


def consultar_loja(ambiente: str | None = None) -> dict:
    """Consulta dados da loja e retorna o JSON completo."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)
    return cliente.get("/api/partner/v1/merchant")


def imprimir_resumo(dados: dict) -> None:
    """Imprime um resumo legível dos dados da loja."""
    print()
    print("=" * 60)
    print(f"  LOJA: {dados.get('name', '(sem nome)')}")
    print("=" * 60)
    print(f"  ID: {dados.get('id')}")
    print(f"  Slug: {dados.get('slug')}")
    print(f"  Status: {dados.get('status')}")
    print(f"  WhatsApp: {dados.get('whatsapp', '—')}")
    print(f"  Instagram: {dados.get('instagram', '—')}")

    endereco = dados.get("address") or {}
    if endereco:
        print(f"  Endereço: {endereco.get('street')}, {endereco.get('number')} "
              f"— {endereco.get('neighborhood')}, {endereco.get('city')}/{endereco.get('state')}")

    modos = dados.get("operation_modes") or {}
    if modos:
        modos_ativos = [nome for nome, ativo in modos.items() if ativo]
        print(f"  Modos de operação: {', '.join(modos_ativos) if modos_ativos else 'nenhum'}")

    pagamentos = dados.get("payment_methods") or []
    pagamentos_ativos = [p["payment_method"] for p in pagamentos if p.get("active")]
    print(f"  Formas de pagamento ativas: {', '.join(pagamentos_ativos) if pagamentos_ativos else 'nenhuma'}")

    print("=" * 60)


if __name__ == "__main__":
    ambiente_solicitado = sys.argv[1] if len(sys.argv) > 1 else None

    print(f"\nConsultando loja (ambiente: {ambiente_solicitado or 'padrão do .env'})...")

    try:
        dados = consultar_loja(ambiente=ambiente_solicitado)
    except Exception as erro:
        print(f"\n❌ Falhou: {erro}")
        sys.exit(1)

    imprimir_resumo(dados)
    print("\nJSON completo:")
    print(json.dumps(dados, indent=2, ensure_ascii=False))
