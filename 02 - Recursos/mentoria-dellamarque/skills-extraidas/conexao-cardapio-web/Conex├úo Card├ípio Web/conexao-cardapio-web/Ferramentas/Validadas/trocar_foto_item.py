"""
Ferramenta: Sobe foto pra um item do catálogo (substitui a anterior se houver).

Endpoint usado: POST /api/partner/v1/catalog/items/{id_item}/image

Upload via multipart/form-data com campo `image`. NÃO passa pelo cliente JSON
(`conexao.py`) — usa `requests` direto pra mandar arquivo binário.

Uso pela linha de comando:

    python "Ferramentas/Testes/trocar_foto_item.py" 4248479 ~/Desktop/foto.jpeg producao
"""

import argparse
import json
import os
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

from dotenv import load_dotenv
load_dotenv(PASTA_CONFIGURACOES / ".env")
import requests


URLS = {
    "sandbox": "https://integracao.sandbox.cardapioweb.com",
    "producao": "https://integracao.cardapioweb.com",
}


def executar(id_item, caminho_arquivo, ambiente=None):
    """Faz POST multipart com a imagem."""
    if ambiente is None:
        ambiente = os.getenv("AMBIENTE", "sandbox")
    if ambiente not in URLS:
        raise ValueError(f"Ambiente inválido: {ambiente}")

    caminho = Path(caminho_arquivo).expanduser().resolve()
    if not caminho.exists():
        raise FileNotFoundError(f"Imagem não encontrada: {caminho}")

    token = os.getenv("TOKEN_SANDBOX" if ambiente == "sandbox" else "TOKEN_PRODUCAO")
    partner = os.getenv("PARTNER_KEY_SANDBOX" if ambiente == "sandbox" else "PARTNER_KEY_PRODUCAO")
    if not token:
        raise RuntimeError("Token do estabelecimento não configurado no .env")
    if not partner:
        raise RuntimeError("X-PARTNER-KEY não configurado no .env")

    url = f"{URLS[ambiente]}/api/partner/v1/catalog/items/{id_item}/image"

    # Importante: NÃO passa Content-Type — o requests monta multipart automático.
    headers = {
        "X-API-KEY": token,
        "X-PARTNER-KEY": partner,
        "Accept": "application/json",
    }

    sufixo = caminho.suffix.lower()
    mime = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".webp": "image/webp",
    }.get(sufixo, "application/octet-stream")

    with caminho.open("rb") as f:
        files = {"image": (caminho.name, f, mime)}
        r = requests.post(url, headers=headers, files=files, timeout=60)

    if r.status_code == 401:
        try:
            corpo = r.json()
            if corpo.get("code") == 4011:
                raise RuntimeError(
                    "Operação exige X-PARTNER-KEY válida (sandbox NÃO destrava Catálogo).\n"
                    "Use 'producao' como ambiente."
                )
        except (ValueError, AttributeError):
            pass
        raise RuntimeError(f"401 Não autorizado: {r.text}")
    if not r.ok:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text}")

    try:
        return r.json()
    except ValueError:
        return {"raw": r.text}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sobe foto pra um item do catálogo")
    parser.add_argument("id_item", help="ID do item")
    parser.add_argument("caminho_arquivo", help="Caminho local da imagem (.jpg/.jpeg/.png/.webp)")
    parser.add_argument("ambiente", nargs="?", default=None,
                        help="sandbox ou producao (default: padrão do .env)")
    args = parser.parse_args()

    try:
        resultado = executar(
            id_item=args.id_item,
            caminho_arquivo=args.caminho_arquivo,
            ambiente=args.ambiente,
        )
        print("✅ Foto enviada.")
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ {e}")
        sys.exit(1)
