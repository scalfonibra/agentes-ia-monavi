"""
Ferramenta: Cria opção (complemento individual). Opcionalmente já vincula a um grupo.

Descoberta empírica (2026-05-25): a vinculação opção↔grupo é separada do POST da opção.
Pra vincular, usa-se PATCH no grupo com {"options": [{"option_id": X, "price": Y}]}.
Esta ferramenta faz os 2 passos automaticamente quando --grupo-id é passado.

Endpoints usados:
  POST /api/partner/v1/catalog/options
  PATCH /api/partner/v1/catalog/option_groups/{id} (se --grupo-id passado)

Uso pela linha de comando:

    # Criar opção isolada (sem vincular a grupo)
    python "Ferramentas/Testes/criar_complemento.py" "Bacon" producao

    # Criar opção e já vincular a um grupo com preço
    python "Ferramentas/Testes/criar_complemento.py" "Bacon" --grupo-id 1133253 --preco 5.00 producao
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


def executar(nome, grupo_id=None, preco=None, descricao=None, ambiente=None):
    """Cria opção e opcionalmente vincula a um grupo com preço."""
    cliente = ConexaoCardapioWeb(ambiente=ambiente)

    # Passo 1: criar a opção isolada
    body = {"name": nome}
    if descricao is not None:
        body["description"] = descricao
    opcao = cliente.post("/api/partner/v1/catalog/options", body=body)
    opcao_id = opcao["id"]

    # Passo 2 (opcional): vincular ao grupo, fazendo MERGE com opções já existentes
    # (PATCH no grupo com options:[] sobrescreve a lista inteira — por isso precisa ler antes)
    if grupo_id is not None:
        preco_final = float(preco) if preco is not None else 0.0
        grupo_atual = cliente.get(f"/api/partner/v1/catalog/option_groups/{grupo_id}")
        nova_lista = [
            {"option_id": o["id"], "price": o.get("price", 0.0)}
            for o in grupo_atual.get("options", [])
        ]
        nova_lista.append({"option_id": opcao_id, "price": preco_final})
        cliente.patch(
            f"/api/partner/v1/catalog/option_groups/{grupo_id}",
            body={"options": nova_lista},
        )
        opcao["_vinculada_ao_grupo"] = grupo_id
        opcao["_preco_no_grupo"] = preco_final

    return opcao


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cria complemento individual")
    parser.add_argument("nome", help="Nome do complemento (ex: 'Bacon')")
    parser.add_argument("--grupo-id", help="Se passado, já vincula a esse grupo", default=None)
    parser.add_argument("--preco", help="Preço da opção dentro do grupo (default 0.00)", default=None)
    parser.add_argument("--descricao", help="Descrição opcional", default=None)
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(
            nome=args.nome,
            grupo_id=args.grupo_id,
            preco=args.preco,
            descricao=args.descricao,
            ambiente=args.ambiente,
        )
        print("✅ Complemento criado." + (
            f" Vinculado ao grupo {args.grupo_id} com preço R$ {resultado['_preco_no_grupo']:.2f}."
            if args.grupo_id else " (sem vínculo de grupo)"
        ))
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
