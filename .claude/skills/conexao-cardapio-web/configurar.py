"""
configurar.py — Setup guiado das credenciais do projeto Conexão Cardápio Web.

Pergunta cada credencial necessária (chave de integradora do Cardápio Web, chave
do Google Maps e os dados do estabelecimento) e salva no lugar certo
(Configurações/.env e Configurações/clientes.json).

É a PRIMEIRA coisa a rodar ao começar a usar o projeto — inclusive pra quem
recebe o projeto compartilhado: cada um roda e põe os tokens da sua própria conta.

Uso:
    python configurar.py            # assistente interativo
    python configurar.py --status   # só mostra o que já está configurado (não altera nada)
"""

import json
import sys
from pathlib import Path

from dotenv import dotenv_values

RAIZ = Path(__file__).resolve().parent
PASTA_CONFIG = RAIZ / "Configurações"
# Dados do usuário ficam no HOME (fora da skill, pra a skill ser compartilhável).
DIR_USUARIO = Path.home() / ".conexao-cardapio-web"
ARQ_ENV = DIR_USUARIO / ".env"
ARQ_CLIENTES = DIR_USUARIO / "clientes.json"
_ENV_FALLBACK = PASTA_CONFIG / ".env"
_CLIENTES_FALLBACK = PASTA_CONFIG / "clientes.json"

# Credenciais globais: (chave_env, rótulo, dica de onde conseguir, obrigatória?)
GLOBAIS = [
    ("PARTNER_KEY_PRODUCAO", "Chave de integradora (X-PARTNER-KEY) de PRODUÇÃO",
     "recebida do Cardápio Web — solicite em integracao@cardapioweb.com", True),
    ("GOOGLE_MAPS_API_KEY", "Chave do Google Maps (Geocoding API)",
     "console.cloud.google.com → ative a 'Geocoding API' → Credenciais → Criar chave", True),
    ("PARTNER_KEY_SANDBOX", "Chave de integradora de SANDBOX (se tiver — pode pular)",
     "opcional", False),
]

CHAVES_GERIDAS = {
    "PARTNER_KEY_PRODUCAO", "PARTNER_KEY_SANDBOX", "GOOGLE_MAPS_API_KEY", "TOKEN_SANDBOX",
    "OPENDELIVERY_BASE_URL", "OPENDELIVERY_CLIENT_ID", "OPENDELIVERY_CLIENT_SECRET",
    "AMBIENTE", "CLIENTE_PADRAO",
}


def mascarar(v):
    if not v:
        return "—"
    return (v[:4] + "…" + v[-2:]) if len(v) > 8 else "••••"


def carregar_env():
    arq = ARQ_ENV if ARQ_ENV.exists() else _ENV_FALLBACK
    return {k: v for k, v in dotenv_values(arq).items()} if arq.exists() else {}


def carregar_clientes():
    arq = ARQ_CLIENTES if ARQ_CLIENTES.exists() else _CLIENTES_FALLBACK
    if arq.exists():
        return json.loads(arq.read_text(encoding="utf-8"))
    return {"_default": None}


def pergunta(rotulo, atual=None, dica=None, obrigatoria=True, segredo=False):
    """Pergunta no terminal. Enter mantém o valor atual. Retorna str ou None."""
    if dica:
        print(f"      💡 {dica}")
    sufixo = f" [{mascarar(atual) if segredo else atual}]" if atual else ""
    while True:
        resp = input(f"   {rotulo}{sufixo}: ").strip()
        if resp:
            return resp
        if atual:
            return atual
        if not obrigatoria:
            return None
        print("      (obrigatório — tente de novo)")


def sim(rotulo):
    return (input(f"   {rotulo} (s/N): ").strip().lower() in ("s", "sim", "y"))


def salvar_env(env):
    out = ["# Credenciais do projeto Conexão Cardápio Web",
           "# Gerado/atualizado por configurar.py — não compartilhar este arquivo.", ""]

    def bloco(titulo, chaves):
        linhas = [f"# {titulo}"]
        achou = False
        for k in chaves:
            if env.get(k) is not None:
                linhas.append(f"{k}={env[k]}")
                achou = True
        return linhas + [""] if achou else []

    out += bloco("Cardápio Web — integradora (X-PARTNER-KEY)",
                 ["PARTNER_KEY_PRODUCAO", "PARTNER_KEY_SANDBOX"])
    out += bloco("Cardápio Web — sandbox (estabelecimento de teste público)", ["TOKEN_SANDBOX"])
    out += bloco("Google Maps (Geocoding)", ["GOOGLE_MAPS_API_KEY"])
    out += bloco("Open Delivery (Fase 3 — eventos)",
                 ["OPENDELIVERY_BASE_URL", "OPENDELIVERY_CLIENT_ID", "OPENDELIVERY_CLIENT_SECRET"])
    out += bloco("Config", ["AMBIENTE", "CLIENTE_PADRAO"])

    extras = [k for k in env if k not in CHAVES_GERIDAS and env.get(k) is not None]
    if extras:
        out.append("# Outras (preservadas)")
        out += [f"{k}={env[k]}" for k in extras]
        out.append("")

    ARQ_ENV.parent.mkdir(parents=True, exist_ok=True)
    ARQ_ENV.write_text("\n".join(out), encoding="utf-8")


def salvar_clientes(clientes):
    ARQ_CLIENTES.parent.mkdir(parents=True, exist_ok=True)
    ARQ_CLIENTES.write_text(json.dumps(clientes, ensure_ascii=False, indent=2), encoding="utf-8")


def testar():
    print("\n🔌 Testando a conexão com o token cadastrado...")
    try:
        sys.path.insert(0, str(PASTA_CONFIG))
        from conexao import ConexaoCardapioWeb
        cw = ConexaoCardapioWeb(ambiente="producao")
        loja = cw.get("/api/partner/v1/merchant")
        print(f"   ✅ Conectou: {loja.get('name')} (loja {cw.loja_id})")
    except Exception as e:
        print(f"   ⚠️  Não conectou: {e}")
        print("      Confira os tokens e rode 'python configurar.py' de novo.")


def status():
    env = carregar_env()
    clientes = carregar_clientes()
    print("\n📋 Configuração atual\n")
    print("  Globais:")
    for chave, rotulo, *_ in GLOBAIS:
        v = env.get(chave)
        print(f"    [{'✓' if v else '✗'}] {chave}: {mascarar(v)}")
    print(f"    [{'✓' if env.get('TOKEN_SANDBOX') else '✗'}] TOKEN_SANDBOX: {mascarar(env.get('TOKEN_SANDBOX'))}")
    print(f"    [{'✓' if env.get('OPENDELIVERY_CLIENT_ID') else '✗'}] Open Delivery (Fase 3)")
    print("\n  Estabelecimentos (clientes.json):")
    nomes = [k for k in clientes if not k.startswith("_")]
    if not nomes:
        print("    (nenhum cadastrado)")
    for k in nomes:
        c = clientes[k]
        tem = bool(c.get("token") or env.get(c.get("token_env", "")))
        padrao = "  ← padrão" if clientes.get("_default") == k else ""
        print(f"    [{'✓' if tem else '✗'}] {k}: {c.get('nome')} · loja {c.get('loja_id')} · "
              f"{c.get('cidade')}/{c.get('uf')}{padrao}")
    print()


def wizard():
    print("\n" + "=" * 60)
    print("  CONFIGURAÇÃO — Conexão Cardápio Web")
    print("  (Enter mantém o valor atual. Ctrl+C cancela sem salvar.)")
    print("=" * 60)

    env = carregar_env()
    clientes = carregar_clientes()

    print("\n--- 1/3 · Credenciais globais (suas, da integradora) ---")
    for chave, rotulo, dica, obrig in GLOBAIS:
        env[chave] = pergunta(rotulo, env.get(chave), dica, obrig, segredo=True)
    if not env.get("TOKEN_SANDBOX"):
        env["TOKEN_SANDBOX"] = pergunta(
            "Token de SANDBOX do Cardápio Web (teste; pode pular)", None, "opcional", False, segredo=True)

    print("\n--- 2/3 · Estabelecimento(s) (cada loja que você opera) ---")
    while True:
        slug = pergunta("Apelido (ex: delicato — curto, sem espaço)", None,
                        "é como você seleciona a loja: --cliente <apelido>", True)
        c = {
            "nome": pergunta("Nome do estabelecimento", None, None, True),
            "loja_id": pergunta("ID da loja (loja_id)", None, "número da loja no Cardápio Web", False),
            "cidade": pergunta("Cidade", None, "usada como âncora do geocoding de endereços", True),
            "uf": pergunta("UF (2 letras)", None, None, True),
            "token": pergunta("X-API-KEY do estabelecimento", None,
                              "Portal do estabelecimento → Configurações → Integrações → API", True, segredo=True),
        }
        if isinstance(c["loja_id"], str) and c["loja_id"].isdigit():
            c["loja_id"] = int(c["loja_id"])
        clientes[slug] = c
        if not clientes.get("_default"):
            clientes["_default"] = slug
        if not sim("Cadastrar outro estabelecimento?"):
            break

    print("\n--- 3/3 · Eventos / Open Delivery (Fase 3 — opcional) ---")
    if sim("Configurar Open Delivery agora?"):
        env["OPENDELIVERY_BASE_URL"] = pergunta(
            "Base URL", env.get("OPENDELIVERY_BASE_URL") or "https://integracao.cardapioweb.com/api/open_delivery",
            None, False)
        env["OPENDELIVERY_CLIENT_ID"] = pergunta(
            "client_id", env.get("OPENDELIVERY_CLIENT_ID"),
            "Painel → Integrações → API Open Delivery", False, segredo=True)
        env["OPENDELIVERY_CLIENT_SECRET"] = pergunta(
            "client_secret", env.get("OPENDELIVERY_CLIENT_SECRET"), None, False, segredo=True)

    env.setdefault("AMBIENTE", "producao")
    salvar_env(env)
    salvar_clientes(clientes)
    print(f"\n✅ Salvo em {ARQ_ENV.parent}/  (.env + clientes.json)")
    testar()
    print("\nPronto! Já dá pra usar as ferramentas. Ex:")
    print('   .venv/bin/python "Ferramentas/Validadas/consultar_loja.py" producao\n')


if __name__ == "__main__":
    if "--status" in sys.argv:
        status()
    else:
        try:
            wizard()
        except (KeyboardInterrupt, EOFError):
            print("\n\nCancelado — nada foi salvo nesta rodada.")
            sys.exit(1)
