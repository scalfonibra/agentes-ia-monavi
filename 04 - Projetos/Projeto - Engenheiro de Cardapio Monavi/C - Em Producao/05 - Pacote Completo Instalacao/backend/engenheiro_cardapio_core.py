"""
Motor puro do Engenheiro de Cardapio Monavi (Modulo C2 — Gestao Certa).

Projetado para ser plugado diretamente em `E:\\Banco de Dados Monavi\\app\\backend\\`
sem dependencias externas (usa apenas biblioteca padrao do Python 3.11+).
Integra os calculos oficiais do Raio-X (`cw_service.py`), os relatorios do
Fruta Baixa (`fruta_baixa_service.py`) e a Gemini API oficial via REST.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# 1. Schema SQLite (pronto para db.py do Gestao Certa)
# ---------------------------------------------------------------------------

ECM_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS ecm_config (
    chave TEXT PRIMARY KEY,
    valor TEXT NOT NULL,
    atualizado_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ecm_diagnosticos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    criado_em TEXT NOT NULL,
    canal TEXT NOT NULL,
    periodo_inicio TEXT NOT NULL,
    periodo_fim TEXT NOT NULL,
    status_conciliacao TEXT NOT NULL,
    resumo_json TEXT NOT NULL,
    analise_ia_json TEXT
);

CREATE TABLE IF NOT EXISTS ecm_testes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    diagnostico_id INTEGER,
    criado_em TEXT NOT NULL,
    aprovado_em TEXT,
    canal TEXT NOT NULL,
    codigo_pdv TEXT,
    item_nome TEXT NOT NULL,
    prioridade TEXT NOT NULL,
    tipo_mudanca TEXT NOT NULL,
    hipotese TEXT NOT NULL,
    fonte_base TEXT,
    antes_json TEXT NOT NULL,
    depois_json TEXT NOT NULL,
    efeito_substitutos TEXT,
    metrica_principal TEXT NOT NULL,
    guardrail TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'proposto',
    data_inicio_teste TEXT,
    decisao_final TEXT,
    observacoes TEXT,
    FOREIGN KEY (diagnostico_id) REFERENCES ecm_diagnosticos(id)
);

CREATE TABLE IF NOT EXISTS ecm_medicoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teste_id INTEGER NOT NULL,
    janela_dias INTEGER NOT NULL,
    medido_em TEXT NOT NULL,
    unidades_antes REAL NOT NULL,
    unidades_depois REAL NOT NULL,
    margem_unit_antes REAL NOT NULL,
    margem_unit_depois REAL NOT NULL,
    margem_total_antes REAL NOT NULL,
    margem_total_depois REAL NOT NULL,
    margem_categoria_antes REAL,
    margem_categoria_depois REAL,
    status_conciliacao TEXT NOT NULL,
    recomendacao_sistema TEXT NOT NULL,
    FOREIGN KEY (teste_id) REFERENCES ecm_testes(id)
);
"""


# ---------------------------------------------------------------------------
# 2. Excecoes conhecidas de PDV e Higiene (Etapa 2 / Etapa 3)
# ---------------------------------------------------------------------------

EXCECOES_PDV_CONHECIDAS: dict[str, dict[str, Any]] = {
    "1556751": {
        "canais": {"ifood"},
        "prioridade": "P0",
        "motivo": "Colisao de PDV no iFood: dois combos distintos (Guarana 1l e Coca-Cola 1l) compartilham o codigo 1556751.",
        "bloquear_soma_automatica": True,
    },
    "2778251": {
        "canais": {"cardapioweb", "99food", "ifood"},
        "prioridade": "P0",
        "motivo": "Combo G fixo usa PDV 2778251 no Cardapio Web e 99Food, mas no iFood esta sob PDV 1556751.",
        "bloquear_soma_automatica": True,
    },
    "3600813": {
        "canais": {"cardapioweb", "ifood"},
        "prioridade": "P0",
        "motivo": "PDV 3600813 representa pizza configuravel (2 sabores) no Cardapio Web e sabor fixo no iFood; sem cadastro na 99Food.",
        "bloquear_soma_automatica": True,
    },
    "1658829": {
        "canais": {"cardapioweb"},
        "prioridade": "P0",
        "motivo": "No Cardapio Web, possui titulo homonimo ao cadastro 100016 (3600813); conferir IDs separadamente antes de somar ou testar no CW.",
        "bloquear_soma_automatica": True,
    },
}


# ---------------------------------------------------------------------------
# 3. Semaforo de Conciliacao e Alertas P0
# ---------------------------------------------------------------------------

def avaliar_semaforo_conciliacao(
    canal: str,
    pedidos_app_pendentes: int = 0,
    pagamentos_diretos_nao_conferidos: int = 0,
) -> dict[str, Any]:
    """
    Avalia se a margem do periodo pode ser usada para decisao de preco
    ou se deve ser marcada como PROVISORIA.
    Regra da Etapa 3: conferir planilhas de apps e conferido=1 nos canais proprios.
    """
    canal_norm = (canal or "").strip().lower()
    pendencias = []
    if canal_norm in ("ifood", "99food") and pedidos_app_pendentes > 0:
        pendencias.append(f"{pedidos_app_pendentes} pedidos de aplicativo aguardando planilha conciliada")
    if canal_norm in ("cardapioweb", "site", "whatsapp", "balcao") and pagamentos_diretos_nao_conferidos > 0:
        pendencias.append(f"{pagamentos_diretos_nao_conferidos} lancamentos diretos (cartao/Pix) com conferido=0")

    provisorio = len(pendencias) > 0
    return {
        "canal": canal_norm,
        "status": "provisorio" if provisorio else "conciliado",
        "pode_fechar_preco": not provisorio,
        "pendencias": pendencias,
        "aviso": (
            "MARGEM PROVISORIA: concluir conciliacao no Gestao Certa antes de fechar decisao de preco."
            if provisorio
            else "Periodo conciliado: margem exibida pelo Gestao Certa e a referencia oficial."
        ),
    }


def detectar_alertas_p0(itens: list[dict[str, Any]], canal: str) -> list[dict[str, Any]]:
    """
    Detecta excecoes de PDV, itens sem PDV e homonimos no mesmo canal.
    Cada item esperado: {'codigo_pdv': str|None, 'nome': str, 'id_interno': str|None}
    """
    canal_norm = (canal or "").strip().lower()
    alertas: list[dict[str, Any]] = []
    nomes_vistos: dict[str, list[str]] = {}

    for it in itens:
        pdv = str(it.get("codigo_pdv") or "").strip()
        nome = str(it.get("nome") or "").strip()
        id_ref = str(it.get("id_interno") or pdv or nome)

        if not pdv or pdv == "-":
            alertas.append({
                "prioridade": "P0",
                "tipo": "sem_pdv",
                "canal": canal_norm,
                "item": nome,
                "codigo_pdv": None,
                "motivo": "Item sem codigo PDV cadastrado; conciliacao automatica comprometida.",
            })
        elif pdv in EXCECOES_PDV_CONHECIDAS:
            regra = EXCECOES_PDV_CONHECIDAS[pdv]
            if canal_norm in regra["canais"]:
                alertas.append({
                    "prioridade": regra["prioridade"],
                    "tipo": "excecao_pdv",
                    "canal": canal_norm,
                    "item": nome,
                    "codigo_pdv": pdv,
                    "motivo": regra["motivo"],
                })

        chave_nome = nome.lower()
        if chave_nome:
            nomes_vistos.setdefault(chave_nome, []).append(id_ref)

    for chave_nome, ids in nomes_vistos.items():
        if len(set(ids)) > 1:
            alertas.append({
                "prioridade": "P0",
                "tipo": "homonimo_mesmo_canal",
                "canal": canal_norm,
                "item": chave_nome,
                "codigo_pdv": ",".join(sorted(set(ids))),
                "motivo": f"Dois ou mais cadastros ativos com o mesmo nome no canal ({', '.join(sorted(set(ids)))}); conferir IDs separadamente.",
            })

    return alertas


# ---------------------------------------------------------------------------
# 4. Matriz Kasavana & Smith adaptada ao Delivery
# ---------------------------------------------------------------------------

def calcular_matriz_kasavana_smith(
    itens_grupo: list[dict[str, Any]],
    fator_popularidade: float = 0.70,
) -> dict[str, Any]:
    """
    Aplica a matriz Kasavana & Smith adaptada ao delivery dentro de UM mesmo canal
    e UM mesmo grupo comparavel (ex.: Combos 1 Pizza G).

    Cada item deve conter:
      - codigo_pdv: str|None
      - nome: str
      - unidades: float (unidades concluidas no periodo, sem cancelados/equipe)
      - margem_unitaria: float (margem de contribuicao oficial do Gestao Certa)
      - cmv_completos: int|None (opcional, informativo — nao prova conciliacao)
    """
    validos = [it for it in itens_grupo if float(it.get("unidades") or 0) > 0]
    if not validos:
        return {
            "total_unidades": 0.0,
            "margem_total_grupo": 0.0,
            "corte_popularidade_unidades": 0.0,
            "corte_margem_unitaria": 0.0,
            "itens": [],
        }

    total_unidades = sum(float(it["unidades"]) for it in validos)
    margem_total_grupo = sum(float(it["unidades"]) * float(it["margem_unitaria"]) for it in validos)
    n = len(validos)

    # Corte classico Kasavana & Smith: 70% da participacao media (100% / n * 0.70)
    corte_pop_unidades = (total_unidades / n) * fator_popularidade
    corte_margem_unit = margem_total_grupo / total_unidades if total_unidades > 0 else 0.0

    classificados = []
    for it in validos:
        un = float(it["unidades"])
        mu = float(it["margem_unitaria"])
        mt = round(un * mu, 2)
        alta_pop = un >= corte_pop_unidades
        alta_margem = mu >= corte_margem_unit

        if alta_pop and alta_margem:
            classe = "estrela"
        elif alta_pop and not alta_margem:
            classe = "burro_de_carga"
        elif not alta_pop and alta_margem:
            classe = "quebra_cabeca"
        else:
            classe = "cao"

        classificados.append({
            "codigo_pdv": it.get("codigo_pdv"),
            "nome": it.get("nome"),
            "unidades": un,
            "participacao_pct": round((un / total_unidades) * 100.0, 2) if total_unidades > 0 else 0.0,
            "margem_unitaria": round(mu, 2),
            "margem_total": mt,
            "classificacao": classe,
            "cmv_completos": it.get("cmv_completos"),
        })

    classificados.sort(key=lambda x: x["margem_total"], reverse=True)

    return {
        "total_unidades": round(total_unidades, 2),
        "margem_total_grupo": round(margem_total_grupo, 2),
        "corte_popularidade_unidades": round(corte_pop_unidades, 2),
        "corte_margem_unitaria": round(corte_margem_unit, 2),
        "itens": classificados,
    }


# ---------------------------------------------------------------------------
# 5. Ponte com o modulo Fruta Baixa (relatorios completos do iFood)
# ---------------------------------------------------------------------------

def integrar_fruta_baixa(painel_fruta_baixa: dict[str, Any] | None) -> dict[str, Any]:
    """
    Extrai do retorno de `fruta_baixa_service.obter_painel(de, ate)` os dados
    que enriquecem o Engenheiro de Cardapio no canal iFood sem duplicar coleta:
      - funil (sua_loja vs concorrencia)
      - guardrails operacionais (cancelamentos, chamados, tempo aberto, atrasos)
      - marketing_30d e status Super
      - resumo de concorrencia regional
      - acoes ja executadas pelo dono ("fiz") para evitar conflito de testes
    """
    if not painel_fruta_baixa or not isinstance(painel_fruta_baixa, dict):
        return {
            "disponivel": False,
            "coleta_id": None,
            "coletado_em": None,
            "funil_ifood": {},
            "guardrails_ifood": {},
            "marketing_30d": {},
            "super": {},
            "regiao_resumo": {},
            "acoes_ja_feitas": [],
        }

    coleta = painel_fruta_baixa.get("coleta_portal") or {}
    acoes = painel_fruta_baixa.get("acoes") or []
    regiao = painel_fruta_baixa.get("regiao") or {}

    acoes_feitas = [
        {
            "chave": a.get("chave"),
            "titulo": a.get("titulo") or a.get("fazer"),
            "quando": a.get("decidido_em"),
        }
        for a in acoes
        if isinstance(a, dict) and a.get("decisao_do_dono") == "fiz"
    ]

    return {
        "disponivel": bool(coleta.get("coleta_id") or coleta.get("funil") or regiao),
        "coleta_id": coleta.get("coleta_id"),
        "coletado_em": coleta.get("coletado_em"),
        "funil_ifood": coleta.get("funil") or {},
        "guardrails_ifood": coleta.get("operacao") or {},
        "marketing_30d": coleta.get("marketing_30d") or {},
        "super": coleta.get("super") or {},
        "regiao_resumo": {
            "comparativo": regiao.get("comparativo") or {},
            "insights": (regiao.get("insights") or [])[:8],
        },
        "acoes_ja_feitas": acoes_feitas,
    }


# ---------------------------------------------------------------------------
# 6. Motor de Medicao de Testes (7, 15 e 30 dias)
# ---------------------------------------------------------------------------

def avaliar_medicao_teste(
    unidades_antes: float,
    margem_unit_antes: float,
    unidades_depois: float,
    margem_unit_depois: float,
    margem_categoria_antes: float | None = None,
    margem_categoria_depois: float | None = None,
    custo_campanha_depois: float = 0.0,
    guardrails_pioraram: bool = False,
    status_conciliacao: str = "conciliado",
    min_unidades_amostra: int = 10,
) -> dict[str, Any]:
    """
    Compara janela equivalente antes vs depois para decidir:
      - 'manter'
      - 'reverter'
      - 'estender'
    Respeita canibalizacao (margem da categoria), custo de campanha e guardrails.
    """
    mt_antes = round(unidades_antes * margem_unit_antes, 2)
    mt_depois_bruta = round(unidades_depois * margem_unit_depois, 2)
    mt_depois_liquida = round(mt_depois_bruta - max(0.0, custo_campanha_depois), 2)
    delta_item = round(mt_depois_liquida - mt_antes, 2)

    delta_categoria = None
    if margem_categoria_antes is not None and margem_categoria_depois is not None:
        delta_categoria = round((margem_categoria_depois - max(0.0, custo_campanha_depois)) - margem_categoria_antes, 2)

    if status_conciliacao != "conciliado":
        rec = "estender"
        motivo = "Periodo ainda com conciliacao pendente (margem provisoria)."
    elif guardrails_pioraram:
        rec = "reverter"
        motivo = "Guardrails operacionais pioraram durante o teste."
    elif unidades_depois < min_unidades_amostra:
        rec = "estender"
        motivo = f"Amostra insuficiente ({unidades_depois} unidades < minimo {min_unidades_amostra})."
    else:
        # Se houver margem da categoria, ela manda (controla canibalizacao de substitutos)
        referencia = delta_categoria if delta_categoria is not None else delta_item
        if referencia > 0:
            rec = "manter"
            motivo = "Margem liquida positiva sem piora nos guardrails."
        else:
            rec = "reverter"
            motivo = "Margem liquida nao superou o periodo anterior (ou houve canibalizacao)."

    return {
        "margem_total_antes": mt_antes,
        "margem_total_depois_bruta": mt_depois_bruta,
        "margem_total_depois_liquida": mt_depois_liquida,
        "delta_margem_item": delta_item,
        "delta_margem_categoria": delta_categoria,
        "recomendacao": rec,
        "motivo": motivo,
    }


# ---------------------------------------------------------------------------
# 7. Cliente REST oficial Gemini API + Validador de Contrato JSON
# ---------------------------------------------------------------------------

SYSTEM_PROMPT_ECM = """
Voce e o Engenheiro de Cardapio da Pizzaria Monavi (100% delivery: Cardapio Web, iFood e 99Food).
Regras obrigatorias:
1. Fale em portugues brasileiro, direto e claro.
2. Respeite rigorosamente a prioridade P0 (higiene/PDV/erros objetivos) -> P1 (alto volume x margem) -> P2 (descoberta/ticket) -> P3 (experimentos).
3. Proponha no maximo 1 mudanca isolada por item/teste (nunca mudar preco, foto e descricao juntos). Se propuser 2 testes no mesmo canal, nao podem atingir itens substitutos nem compartilhar o mesmo grupo de complementos.
4. Nunca recomende foto inteiramente gerada por IA (fidelidade ao produto e politica do iFood).
5. Nunca trate preco ancora ou produto isca como ganho garantido.
6. Respeite as acoes ja executadas pelo dono no Fruta Baixa para nao duplicar nem conflitar testes.
7. Responda EXCLUSIVAMENTE em JSON valido no contrato especificado.
""".strip()


def ler_chave_gemini(caminho_secrets: Path | None = None) -> str | None:
    """Le GEMINI_API_KEY da variavel de ambiente ou de .secrets/gemini_api_key.txt."""
    env_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if env_key:
        return env_key
    if caminho_secrets and caminho_secrets.exists():
        val = caminho_secrets.read_text(encoding="utf-8").strip()
        if val:
            return val
    return None


def validar_resposta_ia(payload: dict[str, Any]) -> tuple[bool, list[str]]:
    """Valida se o JSON retornado pela Gemini API (ou importado) segue o contrato da tela."""
    erros: list[str] = []
    if not isinstance(payload, dict):
        return False, ["Payload raiz deve ser um objeto JSON."]

    if not isinstance(payload.get("resumo_executivo"), str) or not payload["resumo_executivo"].strip():
        erros.append("Campo obrigatorio 'resumo_executivo' ausente ou vazio.")

    if not isinstance(payload.get("alertas_p0"), list):
        erros.append("Campo obrigatorio 'alertas_p0' deve ser uma lista.")

    propostas = payload.get("propostas_teste")
    if not isinstance(propostas, list):
        erros.append("Campo obrigatorio 'propostas_teste' deve ser uma lista.")
    else:
        campos_req = [
            "canal", "item_nome", "prioridade", "tipo_mudanca",
            "problema_observado", "antes", "depois",
            "efeito_substitutos", "metrica_principal", "guardrail",
        ]
        for idx, p in enumerate(propostas):
            if not isinstance(p, dict):
                erros.append(f"propostas_teste[{idx}] deve ser um objeto.")
                continue
            for c in campos_req:
                if c not in p or p[c] in (None, ""):
                    erros.append(f"propostas_teste[{idx}] sem campo obrigatorio '{c}'.")

    return len(erros) == 0, erros


CONTRATO_JSON_RESPOSTA_IA = """{
  "resumo_executivo": "Texto curto em portugues explicando o diagnostico da semana",
  "alertas_p0": [
    {"canal": "ifood", "item": "nome do item", "problema": "descricao", "acao_higiene": "o que corrigir"}
  ],
  "propostas_teste": [
    {
      "canal": "cardapioweb | ifood | 99food",
      "codigo_pdv": "codigo ou null",
      "item_nome": "nome exato do item",
      "prioridade": "P0 | P1 | P2 | P3",
      "tipo_mudanca": "foto | nome | descricao | preco | combo | complemento | destaque | higiene",
      "problema_observado": "dado proprio do Gestao Certa que confirma o problema",
      "fonte_especialista": "principio da Etapa 1 que apoia a hipotese",
      "antes": {"titulo": "...", "descricao": "...", "preco": "...", "observacao_foto": "..."},
      "depois": {"titulo": "...", "descricao": "...", "preco": "...", "observacao_foto": "..."},
      "efeito_substitutos": "possivel migracao de vendas e impacto na margem da categoria",
      "aviso_grupo_compartilhado": "indicar se altera grupo de complementos compartilhado",
      "metrica_principal": "ex.: Margem total do item e da categoria",
      "guardrail": "ex.: Cancelamentos pela loja e tempo de preparo",
      "janelas_medicao": [7, 15, 30]
    }
  ]
}"""


def chamar_gemini_api(
    pacote_semana: dict[str, Any],
    api_key: str,
    modelo: str = "gemini-2.5-flash",
    timeout_s: int = 45,
) -> dict[str, Any]:
    """
    Chama a API REST oficial do Google Gemini (sem libs externas) pedindo JSON estruturado.
    """
    if not api_key or not api_key.strip():
        raise ValueError("GEMINI_API_KEY nao configurada.")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={api_key.strip()}"
    body = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT_ECM}]},
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": (
                            "Analise o pacote semanal abaixo e retorne EXCLUSIVAMENTE um JSON "
                            "seguindo exatamente este contrato e nomes de chaves:\n"
                            + CONTRATO_JSON_RESPOSTA_IA
                            + "\n\nPacote semanal:\n"
                            + json.dumps(pacote_semana, ensure_ascii=False)
                        )
                    }
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json",
        },
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detalhe = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"Erro HTTP {exc.code} na Gemini API: {detalhe}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Falha de rede na Gemini API: {exc.reason}") from exc

    try:
        texto = raw["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(texto)
    except (KeyError, IndexError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Resposta inesperada da Gemini API: {exc}") from exc

    ok, erros = validar_resposta_ia(parsed)
    if not ok:
        raise RuntimeError("JSON da Gemini API fora do contrato: " + "; ".join(erros))
    return parsed
