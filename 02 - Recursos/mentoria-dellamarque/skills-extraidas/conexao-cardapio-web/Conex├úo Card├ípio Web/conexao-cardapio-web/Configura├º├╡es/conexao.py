"""
Conexão base com a API do Cardápio Web — MULTI-CLIENTE.

Autenticação em duas camadas:
  - X-API-KEY     -> token do ESTABELECIMENTO (muda por cliente)
  - X-PARTNER-KEY -> token da INTEGRADORA (é o MESMO pra todos os clientes; fica no .env)

O estabelecimento é escolhido por CLIENTE. Os clientes ficam em
`Configurações/clientes.json` (nome, loja_id, cidade/uf e o token — inline em
"token" ou apontando uma variável do .env em "token_env"). Em sandbox usa o
estabelecimento de teste público do CW (TOKEN_SANDBOX), sem cliente.

Seleção do cliente (precedência):
  1. parâmetro  cliente="..."
  2. variável de ambiente CLIENTE_PADRAO (.env)
  3. chave "_default" no clientes.json

Uso (de dentro de Ferramentas/):

    from conexao import ConexaoCardapioWeb
    cw = ConexaoCardapioWeb(ambiente="producao")                 # cliente padrão
    cw = ConexaoCardapioWeb(ambiente="producao", cliente="outro")  # cliente específico
    dados = cw.get("/api/partner/v1/merchant")

Pra ver os clientes cadastrados:
    from conexao import listar_clientes
"""

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


PASTA_CONFIGURACOES = Path(__file__).parent
# Dados do usuário (segredos + estabelecimentos) ficam no HOME, FORA da skill — pra
# a pasta da skill ser compartilhável sem vazar credencial. Fallback: Configurações/ local.
DIR_USUARIO = Path.home() / ".conexao-cardapio-web"


def _localizar(nome: str) -> Path:
    no_home = DIR_USUARIO / nome
    return no_home if no_home.exists() else PASTA_CONFIGURACOES / nome


load_dotenv(_localizar(".env"))

ARQUIVO_CLIENTES = _localizar("clientes.json")

URLS_POR_AMBIENTE = {
    "sandbox": "https://integracao.sandbox.cardapioweb.com",
    "producao": "https://integracao.cardapioweb.com",
}


def carregar_clientes() -> dict:
    """Lê o registro de clientes (clientes.json). Retorna {} se não existir."""
    if not ARQUIVO_CLIENTES.exists():
        return {}
    return json.loads(ARQUIVO_CLIENTES.read_text(encoding="utf-8"))


def listar_clientes() -> list:
    """Nomes dos clientes cadastrados (ignora chaves de controle como _default/_doc)."""
    return [k for k in carregar_clientes() if not k.startswith("_")]


class ConexaoCardapioWeb:
    """Cliente HTTP autenticado para a API do Cardápio Web (multi-cliente)."""

    def __init__(self, ambiente: str | None = None, cliente: str | None = None):
        self.ambiente = ambiente or os.getenv("AMBIENTE", "sandbox")
        if self.ambiente not in URLS_POR_AMBIENTE:
            raise ValueError(
                f"Ambiente '{self.ambiente}' inválido. Use 'sandbox' ou 'producao'."
            )
        self.url_base = URLS_POR_AMBIENTE[self.ambiente]

        # === seleção do estabelecimento (X-API-KEY) ===
        if self.ambiente == "sandbox":
            # Sandbox é o estabelecimento de teste público do CW — global, sem cliente.
            self.cliente = "sandbox_cw"
            self.loja_id = None
            self.token = os.getenv("TOKEN_SANDBOX")
            if not self.token:
                raise ValueError("TOKEN_SANDBOX não encontrado no .env.")
        else:
            registro = carregar_clientes()
            disponiveis = [k for k in registro if not k.startswith("_")]
            escolhido = cliente or os.getenv("CLIENTE_PADRAO") or registro.get("_default")
            if not escolhido:
                raise ValueError(
                    "Nenhum cliente selecionado e sem '_default' em clientes.json. "
                    f"Clientes disponíveis: {disponiveis}"
                )
            if escolhido not in registro or escolhido.startswith("_"):
                raise ValueError(
                    f"Cliente '{escolhido}' não está em clientes.json. "
                    f"Disponíveis: {disponiveis}"
                )
            info = registro[escolhido]
            self.cliente = escolhido
            self.loja_id = info.get("loja_id")
            self.cliente_info = info
            # token inline em 'token' OU via variável de ambiente em 'token_env'
            self.token = info.get("token") or os.getenv(info.get("token_env", ""))
            if not self.token:
                raise ValueError(
                    f"Token do cliente '{escolhido}' não encontrado "
                    f"(sem 'token' inline e a env '{info.get('token_env')}' está vazia)."
                )

        # === X-PARTNER-KEY (integradora) — a MESMA pra todos os clientes ===
        chave_partner = "PARTNER_KEY_SANDBOX" if self.ambiente == "sandbox" else "PARTNER_KEY_PRODUCAO"
        self.partner_key = os.getenv(chave_partner)  # pode ser None

        self.headers = {
            "X-API-KEY": self.token,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        if self.partner_key:
            self.headers["X-PARTNER-KEY"] = self.partner_key

    # === verbos HTTP ===

    def get(self, caminho: str, parametros: dict | None = None) -> dict:
        return self._chamar("GET", caminho, params=parametros)

    def post(self, caminho: str, body: dict | list | None = None) -> dict:
        return self._chamar("POST", caminho, json_body=body)

    def put(self, caminho: str, body: dict | list | None = None) -> dict:
        return self._chamar("PUT", caminho, json_body=body)

    def patch(self, caminho: str, body: dict | list | None = None) -> dict:
        return self._chamar("PATCH", caminho, json_body=body)

    def delete(self, caminho: str) -> dict:
        return self._chamar("DELETE", caminho)

    # === interno ===

    def _chamar(self, metodo: str, caminho: str, params=None, json_body=None) -> dict:
        url = f"{self.url_base}{caminho}"
        resposta = requests.request(
            metodo, url,
            headers=self.headers,
            params=params,
            json=json_body,
            timeout=30,
        )
        return self._tratar_resposta(resposta)

    def _tratar_resposta(self, resposta: requests.Response) -> dict:
        if resposta.status_code == 401:
            try:
                corpo = resposta.json()
                codigo = corpo.get("code")
            except Exception:
                codigo = None

            if codigo == 4011:
                raise RuntimeError(
                    "Operação exige X-PARTNER-KEY (chave de integradora oficial).\n"
                    "  Confira PARTNER_KEY_PRODUCAO no .env."
                )
            raise RuntimeError(
                "Token inválido ou ausente (HTTP 401). Confira o token do cliente no .env/clientes.json."
            )
        if resposta.status_code == 404:
            raise RuntimeError(f"Endpoint não encontrado (HTTP 404): {resposta.url}")
        if resposta.status_code == 429:
            raise RuntimeError(
                "Limite de requisições atingido (HTTP 429). Aguarde e tente de novo."
            )
        if resposta.status_code >= 500:
            raise RuntimeError(
                f"Erro no servidor do Cardápio Web (HTTP {resposta.status_code}). "
                f"Tente em alguns minutos."
            )
        if not resposta.ok:
            raise RuntimeError(f"Erro HTTP {resposta.status_code}: {resposta.text}")

        if resposta.status_code == 204 or not resposta.content:
            return {}
        return resposta.json()

    def __repr__(self) -> str:
        return f"<ConexaoCardapioWeb ambiente={self.ambiente!r} cliente={self.cliente!r}>"
