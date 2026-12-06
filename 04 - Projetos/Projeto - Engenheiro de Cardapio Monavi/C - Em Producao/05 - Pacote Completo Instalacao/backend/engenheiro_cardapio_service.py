"""
Camada de servico completa do Engenheiro de Cardapio Monavi (Modulo C2).

Pronta para ser copiada para `E:\\Banco de Dados Monavi\\app\\backend\\engenheiro_cardapio_service.py`.
Orquestra:
  - Banco SQLite (`ecm_config`, `ecm_diagnosticos`, `ecm_testes`, `ecm_medicoes`)
  - Motor puro (`engenheiro_cardapio_core.py`)
  - Ponte automatica com `fruta_baixa_service.obter_painel(de, ate)`
  - Agendamento semanal automatico (diagnostico + lembrete de medicoes 7/15/30d)
  - Ciclo completo: matriz -> diagnostico (Gemini API ou JSON) -> aprovacao -> medicao -> encerramento
"""

from __future__ import annotations

import datetime
import json
import sqlite3
from pathlib import Path
from typing import Any, Callable

from engenheiro_cardapio_core import (
    ECM_SCHEMA_SQL,
    avaliar_medicao_teste,
    avaliar_semaforo_conciliacao,
    calcular_matriz_kasavana_smith,
    chamar_gemini_api,
    detectar_alertas_p0,
    integrar_fruta_baixa,
    ler_chave_gemini,
    validar_resposta_ia,
)

# Configuracao padrao do agendamento semanal (segunda-feira, 09:00)
AGENDAMENTO_PADRAO = {
    "ativo": True,
    "dia_semana": 0,  # 0=segunda ... 6=domingo
    "hora": "09:00",
    "canais": ["cardapioweb", "ifood", "99food"],
    "janelas_medicao_dias": [7, 15, 30],
    "ultima_execucao_iso": None,
}


def _agora_iso() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def inicializar_tabelas(conn: sqlite3.Connection) -> None:
    """Cria as 4 tabelas ecm_* no SQLite (idempotente)."""
    conn.executescript(ECM_SCHEMA_SQL)
    conn.commit()


# ---------------------------------------------------------------------------
# 1. Configuracao e Agendamento Semanal
# ---------------------------------------------------------------------------

def obter_config(conn: sqlite3.Connection, chave: str, padrao: Any = None) -> Any:
    row = conn.execute("SELECT valor FROM ecm_config WHERE chave = ?", (chave,)).fetchone()
    if not row:
        return padrao
    try:
        return json.loads(row[0])
    except json.JSONDecodeError:
        return row[0]


def salvar_config(conn: sqlite3.Connection, chave: str, valor: Any) -> None:
    raw = json.dumps(valor, ensure_ascii=False) if not isinstance(valor, str) else valor
    conn.execute(
        """
        INSERT INTO ecm_config (chave, valor, atualizado_em)
        VALUES (?, ?, ?)
        ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor, atualizado_em = excluded.atualizado_em
        """,
        (chave, raw, _agora_iso()),
    )
    conn.commit()


def obter_agendamento(conn: sqlite3.Connection) -> dict[str, Any]:
    salvo = obter_config(conn, "agendamento_semanal", {})
    cfg = dict(AGENDAMENTO_PADRAO)
    if isinstance(salvo, dict):
        cfg.update(salvo)
    return cfg


def salvar_agendamento(conn: sqlite3.Connection, payload: dict[str, Any]) -> dict[str, Any]:
    atual = obter_agendamento(conn)
    for k in ("ativo", "dia_semana", "hora", "canais", "janelas_medicao_dias"):
        if k in payload and payload[k] is not None:
            atual[k] = payload[k]
    salvar_config(conn, "agendamento_semanal", atual)
    return atual


def listar_medicoes_pendentes(
    conn: sqlite3.Connection,
    hoje: datetime.date | None = None,
) -> list[dict[str, Any]]:
    """
    Identifica testes aprovados/em_medicao que ja completaram 7, 15 ou 30 dias
    desde `data_inicio_teste` e ainda nao possuem medicao registrada para aquela janela.
    """
    ref = hoje or datetime.date.today()
    rows = conn.execute(
        """
        SELECT id, canal, codigo_pdv, item_nome, data_inicio_teste, status
        FROM ecm_testes
        WHERE status IN ('aprovado', 'em_medicao') AND data_inicio_teste IS NOT NULL
        """
    ).fetchall()

    cfg = obter_agendamento(conn)
    janelas = tuple(int(j) for j in (cfg.get("janelas_medicao_dias") or (7, 15, 30)))

    pendentes: list[dict[str, Any]] = []
    for tid, canal, pdv, nome, inicio_str, status in rows:
        try:
            dt_ini = datetime.date.fromisoformat(str(inicio_str)[:10])
        except ValueError:
            continue
        dias_corridos = (ref - dt_ini).days
        feitas = {
            r[0]
            for r in conn.execute(
                "SELECT janela_dias FROM ecm_medicoes WHERE teste_id = ?", (tid,)
            ).fetchall()
        }
        for janela in janelas:
            if dias_corridos >= janela and janela not in feitas:
                pendentes.append({
                    "teste_id": tid,
                    "canal": canal,
                    "codigo_pdv": pdv,
                    "item_nome": nome,
                    "data_inicio_teste": str(inicio_str)[:10],
                    "dias_corridos": dias_corridos,
                    "janela_devida": janela,
                })
    return pendentes


def verificar_agendamento_devido(
    conn: sqlite3.Connection,
    agora: datetime.datetime | None = None,
) -> dict[str, Any]:
    """
    Verifica se a rotina semanal esta devida agora (sem alterar cardapio automaticamente).
    Usa a semana ISO (ano, semana) para garantir no maximo 1 disparo por semana
    e nunca entrar em loop por causa de medicoes pendentes.
    """
    now = agora or datetime.datetime.now()
    cfg = obter_agendamento(conn)
    medicoes = listar_medicoes_pendentes(conn, hoje=now.date())
    if not cfg.get("ativo"):
        return {
            "devido": False,
            "motivo": "Agendamento desativado.",
            "tem_medicoes_pendentes": len(medicoes) > 0,
            "medicoes_pendentes": medicoes,
        }

    ultima = cfg.get("ultima_execucao_iso")
    ja_rodou_esta_semana = False
    if ultima:
        try:
            dt_ult = datetime.datetime.fromisoformat(str(ultima))
            ja_rodou_esta_semana = now.isocalendar()[:2] == dt_ult.isocalendar()[:2]
        except ValueError:
            pass

    dia_alvo = int(cfg.get("dia_semana", 0))
    hora_str = str(cfg.get("hora", "09:00"))
    try:
        hh, mm = [int(x) for x in hora_str.split(":")[:2]]
    except ValueError:
        hh, mm = 9, 0

    passou_horario = (now.weekday() == dia_alvo and (now.hour, now.minute) >= (hh, mm)) or (
        now.weekday() > dia_alvo
    )
    devido = (not ja_rodou_esta_semana) and passou_horario

    return {
        "devido": devido,
        "ja_rodou_esta_semana": ja_rodou_esta_semana,
        "tem_medicoes_pendentes": len(medicoes) > 0,
        "agendamento": cfg,
        "medicoes_pendentes": medicoes,
    }


def marcar_rotina_semanal_executada(conn: sqlite3.Connection, agora: datetime.datetime | None = None) -> dict[str, Any]:
    cfg = obter_agendamento(conn)
    cfg["ultima_execucao_iso"] = (agora or datetime.datetime.now()).isoformat(timespec="seconds")
    salvar_config(conn, "agendamento_semanal", cfg)
    return cfg


# ---------------------------------------------------------------------------
# 2. Montagem do Pacote Semanal (Raio-X + Fruta Baixa + Matriz + P0)
# ---------------------------------------------------------------------------

def montar_pacote_matriz(
    canal: str,
    periodo_inicio: str,
    periodo_fim: str,
    itens_raiox: list[dict[str, Any]],
    pedidos_app_pendentes: int = 0,
    pagamentos_diretos_nao_conferidos: int = 0,
    painel_fruta_baixa: dict[str, Any] | None = None,
    grupo: str | None = None,
) -> dict[str, Any]:
    """
    Gera o payload oficial de GET /api/engenheiro-cardapio/matriz.
    Recebe os itens ja lidos do Raio-X (cw_service.py) e, no canal iFood,
    o retorno de fruta_baixa_service.obter_painel(de, ate).
    """
    canal_norm = (canal or "").strip().lower()
    semaforo = avaliar_semaforo_conciliacao(
        canal=canal_norm,
        pedidos_app_pendentes=pedidos_app_pendentes,
        pagamentos_diretos_nao_conferidos=pagamentos_diretos_nao_conferidos,
    )
    alertas_p0 = detectar_alertas_p0(itens_raiox, canal=canal_norm)
    matriz = calcular_matriz_kasavana_smith(itens_raiox)
    fruta_baixa = (
        integrar_fruta_baixa(painel_fruta_baixa)
        if canal_norm == "ifood"
        else integrar_fruta_baixa(None)
    )

    return {
        "canal": canal_norm,
        "grupo": grupo or "todos_comparaveis",
        "periodo": {"de": periodo_inicio, "ate": periodo_fim},
        "semaforo_conciliacao": semaforo,
        "alertas_p0": alertas_p0,
        "matriz_kasavana_smith": matriz,
        "fruta_baixa": fruta_baixa,
    }


def carregar_painel_fruta_baixa_real(de: str, ate: str) -> dict[str, Any] | None:
    """Helper publico para server.py importar fruta_baixa_service com seguranca no Gestao Certa."""
    try:
        import fruta_baixa_service  # type: ignore

        return fruta_baixa_service.obter_painel(de=de, ate=ate)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 3. Persistencia de Diagnosticos (Gemini API ou Fallback JSON)
# ---------------------------------------------------------------------------

def salvar_diagnostico_e_propostas(
    conn: sqlite3.Connection,
    pacote_matriz: dict[str, Any],
    analise_ia: dict[str, Any],
) -> dict[str, Any]:
    """Valida o JSON da IA, salva em ecm_diagnosticos e cria os registros em ecm_testes."""
    ok, erros = validar_resposta_ia(analise_ia)
    if not ok:
        raise ValueError("JSON de diagnostico invalido: " + "; ".join(erros))

    agora = _agora_iso()
    canal = pacote_matriz["canal"]
    per = pacote_matriz["periodo"]
    status_conc = pacote_matriz["semaforo_conciliacao"]["status"]

    cur = conn.execute(
        """
        INSERT INTO ecm_diagnosticos
        (criado_em, canal, periodo_inicio, periodo_fim, status_conciliacao, resumo_json, analise_ia_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            agora,
            canal,
            per["de"],
            per["ate"],
            status_conc,
            json.dumps(pacote_matriz, ensure_ascii=False),
            json.dumps(analise_ia, ensure_ascii=False),
        ),
    )
    diag_id = cur.lastrowid

    testes_criados = []
    for p in analise_ia.get("propostas_teste") or []:
        t_cur = conn.execute(
            """
            INSERT INTO ecm_testes
            (diagnostico_id, criado_em, canal, codigo_pdv, item_nome, prioridade, tipo_mudanca,
             hipotese, fonte_base, antes_json, depois_json, efeito_substitutos,
             metrica_principal, guardrail, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'proposto')
            """,
            (
                diag_id,
                agora,
                p.get("canal") or canal,
                p.get("codigo_pdv"),
                p["item_nome"],
                p["prioridade"],
                p["tipo_mudanca"],
                p["problema_observado"],
                p.get("fonte_especialista") or "",
                json.dumps(p["antes"], ensure_ascii=False),
                json.dumps(p["depois"], ensure_ascii=False),
                p["efeito_substitutos"],
                p["metrica_principal"],
                p["guardrail"],
            ),
        )
        testes_criados.append(t_cur.lastrowid)

    conn.commit()
    return {
        "diagnostico_id": diag_id,
        "status_conciliacao": status_conc,
        "testes_criados": testes_criados,
        "analise_ia": analise_ia,
    }


def executar_analise_com_gemini(
    conn: sqlite3.Connection,
    pacote_matriz: dict[str, Any],
    caminho_secrets: Path | None = None,
    modelo: str | None = None,
    chamador_ia: Callable[..., dict[str, Any]] = chamar_gemini_api,
) -> dict[str, Any]:
    """Orquestra a chamada oficial a Gemini API e grava diagnostico + propostas."""
    api_key = ler_chave_gemini(caminho_secrets)
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY nao configurada. Salve em .secrets/gemini_api_key.txt "
            "ou use o modo fallback (Importar JSON)."
        )
    mod = modelo or str(obter_config(conn, "gemini_modelo", "gemini-2.5-flash"))
    analise = chamador_ia(pacote_matriz, api_key=api_key, modelo=mod)
    return salvar_diagnostico_e_propostas(conn, pacote_matriz, analise)


# ---------------------------------------------------------------------------
# 4. Ciclo de Vida dos Testes (Aprovar, Medir 7/15/30d, Encerrar)
# ---------------------------------------------------------------------------

def listar_testes(conn: sqlite3.Connection, canal: str | None = None) -> list[dict[str, Any]]:
    sql = """
        SELECT id, diagnostico_id, criado_em, aprovado_em, canal, codigo_pdv, item_nome,
               prioridade, tipo_mudanca, hipotese, fonte_base, antes_json, depois_json,
               efeito_substitutos, metrica_principal, guardrail, status, data_inicio_teste,
               decisao_final, observacoes
        FROM ecm_testes
    """
    params: tuple[Any, ...] = ()
    if canal:
        sql += " WHERE canal = ?"
        params = (canal.strip().lower(),)
    sql += " ORDER BY id DESC"

    rows = conn.execute(sql, params).fetchall()
    out = []
    for r in rows:
        out.append({
            "id": r[0],
            "diagnostico_id": r[1],
            "criado_em": r[2],
            "aprovado_em": r[3],
            "canal": r[4],
            "codigo_pdv": r[5],
            "item_nome": r[6],
            "prioridade": r[7],
            "tipo_mudanca": r[8],
            "hipotese": r[9],
            "fonte_base": r[10],
            "antes": json.loads(r[11]),
            "depois": json.loads(r[12]),
            "efeito_substitutos": r[13],
            "metrica_principal": r[14],
            "guardrail": r[15],
            "status": r[16],
            "data_inicio_teste": r[17],
            "decisao_final": r[18],
            "observacoes": r[19],
        })
    return out


def decidir_teste(
    conn: sqlite3.Connection,
    teste_id: int,
    aprovado: bool,
    data_inicio_teste: str | None = None,
    observacoes: str | None = None,
) -> dict[str, Any]:
    """Aprova ou rejeita uma proposta de teste (regra: nunca altera cardapio sem aprovacao)."""
    novo_status = "aprovado" if aprovado else "rejeitado"
    agora = _agora_iso()
    dt_ini = (data_inicio_teste or datetime.date.today().isoformat()) if aprovado else None
    cur = conn.execute(
        """
        UPDATE ecm_testes
        SET status = ?, aprovado_em = ?, data_inicio_teste = ?, observacoes = COALESCE(?, observacoes)
        WHERE id = ?
        """,
        (novo_status, agora if aprovado else None, dt_ini, observacoes, teste_id),
    )
    if cur.rowcount == 0:
        raise LookupError(f"Teste {teste_id} nao encontrado.")
    conn.commit()
    return {"teste_id": teste_id, "status": novo_status, "data_inicio_teste": dt_ini}


def registrar_medicao_teste(
    conn: sqlite3.Connection,
    teste_id: int,
    janela_dias: int,
    unidades_antes: float,
    margem_unit_antes: float,
    unidades_depois: float,
    margem_unit_depois: float,
    margem_categoria_antes: float | None = None,
    margem_categoria_depois: float | None = None,
    custo_campanha_depois: float = 0.0,
    guardrails_pioraram: bool = False,
    status_conciliacao: str = "conciliado",
) -> dict[str, Any]:
    """Calcula a medicao 7/15/30d e grava em ecm_medicoes, atualizando o teste para em_medicao."""
    if janela_dias not in (7, 15, 30):
        raise ValueError("janela_dias deve ser 7, 15 ou 30.")

    avaliacao = avaliar_medicao_teste(
        unidades_antes=unidades_antes,
        margem_unit_antes=margem_unit_antes,
        unidades_depois=unidades_depois,
        margem_unit_depois=margem_unit_depois,
        margem_categoria_antes=margem_categoria_antes,
        margem_categoria_depois=margem_categoria_depois,
        custo_campanha_depois=custo_campanha_depois,
        guardrails_pioraram=guardrails_pioraram,
        status_conciliacao=status_conciliacao,
    )

    cur = conn.execute(
        """
        INSERT INTO ecm_medicoes
        (teste_id, janela_dias, medido_em, unidades_antes, unidades_depois,
         margem_unit_antes, margem_unit_depois, margem_total_antes, margem_total_depois,
         margem_categoria_antes, margem_categoria_depois, status_conciliacao, recomendacao_sistema)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            teste_id,
            janela_dias,
            _agora_iso(),
            unidades_antes,
            unidades_depois,
            margem_unit_antes,
            margem_unit_depois,
            avaliacao["margem_total_antes"],
            avaliacao["margem_total_depois_liquida"],
            margem_categoria_antes,
            margem_categoria_depois,
            status_conciliacao,
            avaliacao["recomendacao"],
        ),
    )
    conn.execute(
        "UPDATE ecm_testes SET status = 'em_medicao' WHERE id = ? AND status = 'aprovado'",
        (teste_id,),
    )
    conn.commit()
    return {"medicao_id": cur.lastrowid, "teste_id": teste_id, "janela_dias": janela_dias, **avaliacao}


def encerrar_teste(
    conn: sqlite3.Connection,
    teste_id: int,
    decisao_final: str,
    observacoes: str | None = None,
) -> dict[str, Any]:
    """Marca teste como 'mantido' ou 'revertido'."""
    dec = decisao_final.strip().lower()
    if dec not in ("mantido", "revertido"):
        raise ValueError("decisao_final deve ser 'mantido' ou 'revertido'.")
    cur = conn.execute(
        """
        UPDATE ecm_testes
        SET status = ?, decisao_final = ?, observacoes = COALESCE(?, observacoes)
        WHERE id = ?
        """,
        (dec, dec, observacoes, teste_id),
    )
    if cur.rowcount == 0:
        raise LookupError(f"Teste {teste_id} nao encontrado.")
    conn.commit()
    return {"teste_id": teste_id, "status": dec, "decisao_final": dec}
