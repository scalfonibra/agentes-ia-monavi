# -*- coding: utf-8 -*-
"""
Radar Deterministico de Retencao Comercial da Pizzaria Monavi (Livro III 3:3).

Opera 100% em modo somente leitura (`?mode=ro`, `uri=True`) sobre o backup
off-site mais recente em `backups-vps-offsite/` (ou caminho `--db` informado).
Nao altera bancos de producao, nao cria agendamentos e nao envia mensagens:
gera um relatorio Markdown com 3 blocos acionaveis para envio manual assistido
pelo operador no WhatsApp.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import re
import shutil
import sqlite3
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

WORKSPACE_DIR = Path(r"E:\Agentes IA Monavi")
OFFSITE_BACKUP_DIR = WORKSPACE_DIR / "backups-vps-offsite"
DEFAULT_OUT_DIR = WORKSPACE_DIR / "05 - Trabalho" / "Retencao Comercial Monavi" / "C - Pronto"

IGNORED_STATUSES = ("canceled", "cancelled", "cancelado")
MARKETPLACE_CHANNELS = ("food99", "ifood")
PROPRIO_CHANNELS = ("catalog", "whatsapp_extension", "portal")
PLACEHOLDER_NAME_TERMS = (
    "teste",
    "balcao",
    "balcão",
    "consumidor",
    "equipe",
    "lanche",
    "retirada balcao",
)

CHANNEL_LABELS = {
    "catalog": "Cardapio Web",
    "food99": "99Food",
    "ifood": "iFood",
    "whatsapp_extension": "WhatsApp",
    "portal": "Portal/Balcao",
}


@dataclass(frozen=True)
class ClienteBloco:
    telefone_norm: str
    telefone_fmt: str
    wa_link: str
    nome: str
    primeiro_nome: str
    qtd_pedidos_bloco: int
    total_centavos_bloco: int
    ultimo_pedido_bloco: str
    dias_sem_bloco: int
    canais_label: str
    qtd_pedidos_geral: int
    ultimo_pedido_geral: str
    dias_sem_geral: int
    mensagem_whatsapp: str


def brl_c(centavos: int | None) -> str:
    if centavos is None:
        return "—"
    valor = abs(int(centavos)) / 100.0
    sinal = "-" if int(centavos) < 0 else ""
    txt = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sinal}R$ {txt}"


def normalizar_telefone(raw: str | None) -> str | None:
    """Normaliza telefone BR para 10 ou 11 digitos (DDD + numero), descartando invalidos/proxies."""
    digits = re.sub(r"\D+", "", str(raw or ""))
    if not digits:
        return None
    if digits.startswith("55") and len(digits) in (12, 13):
        digits = digits[2:]
    if digits.startswith("0") and len(digits) in (11, 12):
        digits = digits[1:]
    # Descarta 0800/800/400/300 e telefones fora do padrao DDD + 8/9 digitos
    if digits.startswith(("0800", "800", "400", "0300", "300")):
        return None
    if len(digits) not in (10, 11):
        return None
    ddd = int(digits[:2])
    if ddd < 11 or ddd > 99:
        return None
    # Celular de 11 digitos deve iniciar com 9 apos o DDD
    if len(digits) == 11 and digits[2] != "9":
        return None
    # Descarta placeholders repetidos (ex: 99999999999) ou sequencias obvias
    if len(set(digits)) <= 2 or len(set(digits[2:])) <= 2:
        return None
    if digits in ("1234567890", "12345678901", "01234567890"):
        return None
    return digits


def formatar_telefone(tel_norm: str) -> str:
    if len(tel_norm) == 11:
        return f"({tel_norm[:2]}) {tel_norm[2:7]}-{tel_norm[7:]}"
    return f"({tel_norm[:2]}) {tel_norm[2:6]}-{tel_norm[6:]}"


def extrair_primeiro_nome(nome_completo: str | None) -> str:
    limpo = re.sub(r"\s+", " ", str(nome_completo or "")).strip()
    if not limpo:
        return "cliente"
    primeiro = limpo.split(" ")[0]
    primeiro = re.sub(r"[^A-Za-zÀ-ÿ0-9_-]", "", primeiro)
    if not primeiro:
        return "cliente"
    if primeiro.isupper() or primeiro.islower():
        return primeiro.capitalize()
    return primeiro


def is_placeholder_name(nome: str | None) -> bool:
    low = re.sub(r"\s+", " ", str(nome or "")).strip().lower()
    if not low:
        return True
    return any(low == term or f" {term} " in f" {low} " for term in PLACEHOLDER_NAME_TERMS)


def localizar_backup_mais_recente(backup_dir: Path) -> Path:
    if not backup_dir.exists():
        raise FileNotFoundError(f"Diretorio de backups nao encontrado: {backup_dir}")
    # Aceita arquivos .db ou app_*.db.gz, priorizando pelo timestamp no nome e mtime
    candidatos_db = [
        p for p in backup_dir.glob("*.db")
        if p.is_file() and not p.name.startswith("empresa_") and not p.name.startswith("master_")
    ]
    candidatos_gz = [p for p in backup_dir.glob("app_*.db.gz") if p.is_file()]
    candidatos = candidatos_db + candidatos_gz
    if not candidatos:
        raise FileNotFoundError(
            f"Nenhum backup .db ou app_*.db.gz encontrado em {backup_dir}"
        )

    def sort_key(p: Path) -> tuple[str, float]:
        m = re.search(r"(\d{4}-\d{2}-\d{2}_\d{6})", p.name)
        ts = m.group(1) if m else ""
        return (ts, p.stat().st_mtime)

    candidatos.sort(key=sort_key, reverse=True)
    return candidatos[0]


def open_ro_conn(db_path: Path) -> sqlite3.Connection:
    """Abre SQLite estritamente em modo somente leitura via URI (?mode=ro)."""
    uri = f"{db_path.resolve().as_uri()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    return con


def formatar_canais(canais_set: set[str]) -> str:
    ordenado = sorted(canais_set)
    return " + ".join(CHANNEL_LABELS.get(c, c) for c in ordenado)


def msg_bloco_1(primeiro_nome: str, qtd_cw: int, dias_sem: int) -> str:
    return (
        f"Oi {primeiro_nome}, tudo bem? Aqui é da Pizzaria Monavi! "
        f"Notei que já faz {dias_sem} dias desde o seu último pedido e deu saudade de mandar uma pizza quentinha aí — "
        f"você já tem {qtd_cw} pedidos com a gente no Cardápio Web! "
        f"Se bater a vontade hoje a partir das 18h, chama a gente por aqui ou pede direto no nosso Cardápio Web."
    )


def msg_bloco_2(primeiro_nome: str, qtd_mkt: int, canais_label: str) -> str:
    return (
        f"Oi {primeiro_nome}, tudo bem? Aqui é da Pizzaria Monavi! "
        f"Vi aqui que você já pediu {qtd_mkt} vezes com a gente pelo {canais_label} — muito obrigado pela preferência! "
        f"Queria te convidar para conhecer nosso Cardápio Web oficial: lá os preços costumam ser melhores que nos apps e o pedido vai direto com a nossa equipe a partir das 18h. "
        f"Posso te mandar o link?"
    )


def msg_bloco_3(primeiro_nome: str, dias_sem: int) -> str:
    return (
        f"Oi {primeiro_nome}, tudo bem? Aqui é da Pizzaria Monavi! "
        f"Passando para saber como foi a sua experiência no seu primeiro pedido pelo nosso Cardápio Web há {dias_sem} dias. "
        f"Chegou tudo certinho e quentinho? Seu feedback ajuda muito a gente a melhorar!"
    )


def consultar_blocos(
    con: sqlite3.Connection,
    empresa_id: int,
    data_ref: dt.date,
    limite_bloco: int,
) -> dict:
    data_ref_str = data_ref.isoformat()

    row_meta = con.execute(
        """
        SELECT MIN(dia_operacional) AS min_dia,
               MAX(dia_operacional) AS max_dia,
               COUNT(*) AS total_pedidos_validos
          FROM cw_pedidos
         WHERE lower(ifnull(status, '')) NOT IN (?, ?, ?)
           AND COALESCE(eh_lanche_equipe, 0) = 0
           AND dia_operacional <= ?
        """,
        (*IGNORED_STATUSES, data_ref_str),
    ).fetchone()

    # Carrega pedidos validos vinculados a clientes da empresa e resolve cliente unificado + telefone principal
    rows = con.execute(
        """
        SELECT p.id AS pedido_id,
               p.sales_channel,
               p.dia_operacional,
               COALESCE(p.total_centavos, 0) AS total_centavos,
               COALESCE(c.unificado_em_cliente_id, p.cliente_id) AS cid_eff,
               COALESCE(c2.empresa_id, c.empresa_id, 1) AS empresa_eff,
               COALESCE(c2.ativo, c.ativo, 1) AS ativo_eff,
               COALESCE(c2.nome, c.nome, p.cliente_nome, '') AS nome_eff,
               (
                   SELECT ct.telefone_norm
                     FROM cliente_telefones ct
                    WHERE ct.cliente_id = COALESCE(c.unificado_em_cliente_id, p.cliente_id)
                      AND ct.empresa_id = ?
                    ORDER BY ct.principal DESC, ct.id ASC
                    LIMIT 1
               ) AS tel_norm_db
          FROM cw_pedidos p
          LEFT JOIN clientes c ON c.id = p.cliente_id
          LEFT JOIN clientes c2 ON c2.id = c.unificado_em_cliente_id
         WHERE lower(ifnull(p.status, '')) NOT IN (?, ?, ?)
           AND COALESCE(p.eh_lanche_equipe, 0) = 0
           AND p.cliente_id IS NOT NULL
           AND p.dia_operacional IS NOT NULL
           AND p.dia_operacional <= ?
        """,
        (empresa_id, *IGNORED_STATUSES, data_ref_str),
    ).fetchall()

    # Agrega por telefone normalizado (identidade canonica da pessoa entre canais)
    clientes_agg: dict[str, dict] = {}
    pedidos_sem_tel_valido = 0
    pedidos_ignorados_nome = 0

    for r in rows:
        if int(r["empresa_eff"]) != int(empresa_id) or int(r["ativo_eff"]) != 1:
            continue
        nome = re.sub(r"\s+", " ", str(r["nome_eff"] or "")).strip()
        if is_placeholder_name(nome):
            pedidos_ignorados_nome += 1
            continue
        tel = normalizar_telefone(r["tel_norm_db"])
        if not tel:
            pedidos_sem_tel_valido += 1
            continue

        canal = str(r["sales_channel"] or "").strip()
        dia = str(r["dia_operacional"])
        total = int(r["total_centavos"] or 0)

        entry = clientes_agg.get(tel)
        if entry is None:
            entry = {
                "nome": nome,
                "qtd_geral": 0,
                "total_geral": 0,
                "ultimo_geral": "",
                "canais_geral": set(),
                "qtd_cw": 0,
                "total_cw": 0,
                "ultimo_cw": "",
                "qtd_mkt": 0,
                "total_mkt": 0,
                "ultimo_mkt": "",
                "canais_mkt": set(),
            }
            clientes_agg[tel] = entry

        if len(nome) > len(entry["nome"]):
            entry["nome"] = nome

        entry["qtd_geral"] += 1
        entry["total_geral"] += total
        if dia > entry["ultimo_geral"]:
            entry["ultimo_geral"] = dia
        if canal:
            entry["canais_geral"].add(canal)

        if canal == "catalog":
            entry["qtd_cw"] += 1
            entry["total_cw"] += total
            if dia > entry["ultimo_cw"]:
                entry["ultimo_cw"] = dia
        elif canal in MARKETPLACE_CHANNELS:
            entry["qtd_mkt"] += 1
            entry["total_mkt"] += total
            if dia > entry["ultimo_mkt"]:
                entry["ultimo_mkt"] = dia
            entry["canais_mkt"].add(canal)

    bloco1_all: list[ClienteBloco] = []
    bloco2_all: list[ClienteBloco] = []
    bloco3_all: list[ClienteBloco] = []
    b1_cw_apenas_contagem = 0

    for tel, d in clientes_agg.items():
        tel_fmt = formatar_telefone(tel)
        wa_link = f"https://wa.me/55{tel}"
        primeiro = extrair_primeiro_nome(d["nome"])
        dias_sem_geral = (data_ref - dt.date.fromisoformat(d["ultimo_geral"])).days

        # Bloco 1: VIPs sumidos (> 21 dias sem comprar)
        # Requisito: >= 3 pedidos no Cardapio Web e ultima compra na pizzaria > 21 dias
        if d["qtd_cw"] >= 3:
            dias_sem_cw = (data_ref - dt.date.fromisoformat(d["ultimo_cw"])).days
            if dias_sem_cw > 21:
                b1_cw_apenas_contagem += 1
                if dias_sem_geral > 21:
                    bloco1_all.append(
                        ClienteBloco(
                            telefone_norm=tel,
                            telefone_fmt=tel_fmt,
                            wa_link=wa_link,
                            nome=d["nome"],
                            primeiro_nome=primeiro,
                            qtd_pedidos_bloco=d["qtd_cw"],
                            total_centavos_bloco=d["total_cw"],
                            ultimo_pedido_bloco=d["ultimo_cw"],
                            dias_sem_bloco=dias_sem_cw,
                            canais_label="Cardapio Web",
                            qtd_pedidos_geral=d["qtd_geral"],
                            ultimo_pedido_geral=d["ultimo_geral"],
                            dias_sem_geral=dias_sem_geral,
                            mensagem_whatsapp=msg_bloco_1(primeiro, d["qtd_cw"], dias_sem_geral),
                        )
                    )

        # Bloco 2: Recorrentes de Marketplace (iFood / 99Food) com 0 pedidos no Cardapio Web
        if d["qtd_mkt"] >= 2 and d["qtd_cw"] == 0:
            dias_sem_mkt = (data_ref - dt.date.fromisoformat(d["ultimo_mkt"])).days
            canais_mkt_lbl = formatar_canais(d["canais_mkt"])
            bloco2_all.append(
                ClienteBloco(
                    telefone_norm=tel,
                    telefone_fmt=tel_fmt,
                    wa_link=wa_link,
                    nome=d["nome"],
                    primeiro_nome=primeiro,
                    qtd_pedidos_bloco=d["qtd_mkt"],
                    total_centavos_bloco=d["total_mkt"],
                    ultimo_pedido_bloco=d["ultimo_mkt"],
                    dias_sem_bloco=dias_sem_mkt,
                    canais_label=canais_mkt_lbl,
                    qtd_pedidos_geral=d["qtd_geral"],
                    ultimo_pedido_geral=d["ultimo_geral"],
                    dias_sem_geral=dias_sem_geral,
                    mensagem_whatsapp=msg_bloco_2(primeiro, d["qtd_mkt"], canais_mkt_lbl),
                )
            )

        # Bloco 3: Pos-venda 1a compra no Cardapio Web (janela 5 a 10 dias ~ 7 dias)
        if d["qtd_cw"] == 1:
            dias_sem_cw = (data_ref - dt.date.fromisoformat(d["ultimo_cw"])).days
            if 5 <= dias_sem_cw <= 10:
                bloco3_all.append(
                    ClienteBloco(
                        telefone_norm=tel,
                        telefone_fmt=tel_fmt,
                        wa_link=wa_link,
                        nome=d["nome"],
                        primeiro_nome=primeiro,
                        qtd_pedidos_bloco=1,
                        total_centavos_bloco=d["total_cw"],
                        ultimo_pedido_bloco=d["ultimo_cw"],
                        dias_sem_bloco=dias_sem_cw,
                        canais_label=formatar_canais(d["canais_geral"]),
                        qtd_pedidos_geral=d["qtd_geral"],
                        ultimo_pedido_geral=d["ultimo_geral"],
                        dias_sem_geral=dias_sem_geral,
                        mensagem_whatsapp=msg_bloco_3(primeiro, dias_sem_cw),
                    )
                )

    bloco1_all.sort(
        key=lambda c: (-c.total_centavos_bloco, -c.qtd_pedidos_bloco, c.dias_sem_geral, c.nome.lower())
    )
    bloco2_all.sort(
        key=lambda c: (-c.qtd_pedidos_bloco, -c.total_centavos_bloco, c.dias_sem_bloco, c.nome.lower())
    )
    bloco3_all.sort(
        key=lambda c: (abs(c.dias_sem_bloco - 7), -c.total_centavos_bloco, c.nome.lower())
    )

    return {
        "min_dia": str(row_meta["min_dia"] or "—"),
        "max_dia": str(row_meta["max_dia"] or "—"),
        "total_pedidos_validos": int(row_meta["total_pedidos_validos"] or 0),
        "clientes_unicos_tel_valido": len(clientes_agg),
        "pedidos_sem_tel_valido": pedidos_sem_tel_valido,
        "pedidos_ignorados_nome": pedidos_ignorados_nome,
        "b1_cw_apenas_contagem": b1_cw_apenas_contagem,
        "bloco1_total": len(bloco1_all),
        "bloco2_total": len(bloco2_all),
        "bloco3_total": len(bloco3_all),
        "bloco1": bloco1_all[:limite_bloco],
        "bloco2": bloco2_all[:limite_bloco],
        "bloco3": bloco3_all[:limite_bloco],
    }


def render_bloco_section(
    titulo: str,
    regra: str,
    itens: list[ClienteBloco],
    total_elegivel: int,
    col_qtd_label: str,
    col_total_label: str,
    col_ultimo_label: str,
) -> list[str]:
    lines: list[str] = [
        f"## {titulo}",
        "",
        f"> **Regra:** {regra} | **Exibidos:** `{len(itens)}` de `{total_elegivel}` elegiveis.",
        "",
    ]
    if not itens:
        lines.append("_Nenhum cliente elegivel encontrado para este bloco na janela analisada._")
        lines.append("")
        return lines

    lines.extend(
        [
            f"| # | Cliente | Telefone | {col_qtd_label} | {col_total_label} | {col_ultimo_label} | Dias sem comprar | Canal | Link conferencia |",
            "|---:|---|---|---:|---:|---|---:|---|---|",
        ]
    )
    for idx, c in enumerate(itens, 1):
        lines.append(
            f"| {idx} | {c.nome} | `{c.telefone_fmt}` | {c.qtd_pedidos_bloco} | "
            f"{brl_c(c.total_centavos_bloco)} | {c.ultimo_pedido_bloco} | {c.dias_sem_bloco}d | "
            f"{c.canais_label} | [WhatsApp]({c.wa_link}) |"
        )

    lines.extend(["", "### Textos prontos para envio manual (copiar e revisar no WhatsApp)", ""])
    for idx, c in enumerate(itens, 1):
        lines.append(f"{idx}. **{c.nome}** (`{c.telefone_fmt}`):")
        lines.append(f"   > {c.mensagem_whatsapp}")
    lines.append("")
    return lines


def render_markdown(
    dados: dict,
    db_origem: Path,
    empresa_id: int,
    data_ref: dt.date,
    limite_bloco: int,
) -> str:
    agora = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    defasagem = (data_ref - dt.date.fromisoformat(dados["max_dia"])).days if dados["max_dia"] != "—" else 0
    nota_data = (
        f"Ultimo `dia_operacional` valido no backup e `{dados['max_dia']}` "
        f"({defasagem} dia(s) antes de `data_ref={data_ref.isoformat()}` — esperado quando o backup da madrugada precede a abertura das 18h)."
    )

    lines: list[str] = [
        f"# Radar de Retencao Comercial Monavi — {data_ref.isoformat()}",
        "",
        f"- **Gerado em:** `{agora}`",
        f"- **Data de referencia (`--data-ref`):** `{data_ref.isoformat()}`",
        f"- **Banco lido (estritamente `?mode=ro`):** `{db_origem.name}` (`{db_origem}`)",
        f"- **Empresa ID:** `{empresa_id}` | **Limite exibido por bloco:** `{limite_bloco}`",
        f"- **Periodo coberto na base:** `{dados['min_dia']}` a `{dados['max_dia']}` (`{dados['total_pedidos_validos']}` pedidos validos, sem cancelados e sem lanche de equipe)",
        f"- **Cobertura de contato:** `{dados['clientes_unicos_tel_valido']}` clientes unicos com telefone valido normalizado (`{dados['pedidos_sem_tel_valido']}` pedidos sem telefone real — majoritariamente iFood mascarado / balcao — ignorados; `{dados['pedidos_ignorados_nome']}` pedidos de nomes placeholder ignorados)",
        f"- **Nota de data:** {nota_data}",
        "",
        "> **TRAVA OPERACIONAL (100% ASSISTIDO):** Este relatorio NAO dispara mensagens automaticas. O operador (Joao/Leonardo) deve revisar manualmente cada contato, conferir se nao houve atendimento recente no WhatsApp e copiar/enviar um a um.",
        "",
        "## Resumo Executivo",
        "",
        "| Bloco | Publico-alvo | Elegiveis na base | Exibidos no relatorio | Acao manual recomendada |",
        "|---|---|---:|---:|---|",
        f"| **Bloco 1 — VIPs sumidos** | >= 3 pedidos no Cardapio Web e > 21 dias sem compra na pizzaria (`{dados['b1_cw_apenas_contagem']}` sumidos so do CW) | **{dados['bloco1_total']}** | {len(dados['bloco1'])} | Reativacao afetiva VIP no WhatsApp |",
        f"| **Bloco 2 — Migracao Marketplace -> CW** | >= 2 pedidos em 99Food/iFood com telefone valido e 0 pedidos no Cardapio Web | **{dados['bloco2_total']}** | {len(dados['bloco2'])} | Convite para pedir direto no Cardapio Web |",
        f"| **Bloco 3 — Pos-venda 1a compra** | Exatamente 1 pedido no Cardapio Web ha 5 a 10 dias (janela ~7 dias) | **{dados['bloco3_total']}** | {len(dados['bloco3'])} | Check de satisfacao da 1a pizza |",
        "",
    ]

    lines.extend(
        render_bloco_section(
            titulo="Bloco 1 — VIPs sumidos (> 21 dias sem comprar)",
            regra=">= 3 pedidos no Cardapio Web (`catalog`) e ultima compra em qualquer canal > 21 dias antes da data de referencia; ordenado por maior faturamento no CW e recencia.",
            itens=dados["bloco1"],
            total_elegivel=dados["bloco1_total"],
            col_qtd_label="Pedidos CW",
            col_total_label="Total gasto CW",
            col_ultimo_label="Ultimo pedido",
        )
    )

    lines.extend(
        render_bloco_section(
            titulo="Bloco 2 — Recorrentes de Marketplace (0 pedidos no Cardapio Web)",
            regra=">= 2 pedidos em `food99`/`ifood`, telefone valido em `cliente_telefones` e 0 pedidos em `catalog`; ordenado por maior quantidade de pedidos e valor gasto.",
            itens=dados["bloco2"],
            total_elegivel=dados["bloco2_total"],
            col_qtd_label="Pedidos Mkt",
            col_total_label="Total gasto Mkt",
            col_ultimo_label="Ultimo pedido",
        )
    )

    lines.extend(
        render_bloco_section(
            titulo="Bloco 3 — Pos-venda 1a compra (janela ~7 dias)",
            regra="Exatamente 1 pedido no Cardapio Web (`catalog`) realizado entre 5 e 10 dias antes da data de referencia; ordenado por proximidade de 7 dias.",
            itens=dados["bloco3"],
            total_elegivel=dados["bloco3_total"],
            col_qtd_label="Pedidos CW",
            col_total_label="Valor 1o pedido",
            col_ultimo_label="Data 1o pedido",
        )
    )

    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gera relatorio read-only de retencao comercial da Pizzaria Monavi (3 blocos)."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="Caminho opcional para arquivo .db ou .db.gz (padrao: backup mais recente em backups-vps-offsite/).",
    )
    parser.add_argument(
        "--empresa-id",
        type=int,
        default=1,
        help="ID da empresa (padrao: 1).",
    )
    parser.add_argument(
        "--data-ref",
        type=str,
        default=None,
        help="Data de referencia YYYY-MM-DD (padrao: data de hoje).",
    )
    parser.add_argument(
        "--limite-bloco",
        type=int,
        default=25,
        help="Maximo de clientes exibidos por bloco (padrao: 25).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Arquivo Markdown de saida (padrao: 05 - Trabalho/Retencao Comercial Monavi/C - Pronto/Relatorio - Radar Retencao Comercial YYYY-MM-DD.md).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.limite_bloco <= 0:
        raise ValueError("--limite-bloco deve ser maior que zero.")

    data_ref = dt.date.fromisoformat(args.data_ref) if args.data_ref else dt.date.today()
    db_source = args.db.resolve() if args.db else localizar_backup_mais_recente(OFFSITE_BACKUP_DIR)
    if not db_source.exists():
        raise FileNotFoundError(f"Arquivo de banco nao encontrado: {db_source}")

    out_path = (
        args.out
        if args.out is not None
        else DEFAULT_OUT_DIR / f"Relatorio - Radar Retencao Comercial {data_ref.isoformat()}.md"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if db_source.suffix.lower() == ".gz":
        with tempfile.TemporaryDirectory(prefix="radar_retencao_ro_") as tmp_dir:
            tmp_db = Path(tmp_dir) / "monavi_backup_ro.db"
            with gzip.open(db_source, "rb") as f_in, open(tmp_db, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)
            con = open_ro_conn(tmp_db)
            try:
                dados = consultar_blocos(con, args.empresa_id, data_ref, args.limite_bloco)
            finally:
                con.close()
    else:
        con = open_ro_conn(db_source)
        try:
            dados = consultar_blocos(con, args.empresa_id, data_ref, args.limite_bloco)
        finally:
            con.close()

    md = render_markdown(dados, db_source, args.empresa_id, data_ref, args.limite_bloco)
    out_path.write_text(md, encoding="utf-8")
    print(f"Relatorio gerado com sucesso: {out_path}")
    print(
        f"Totais elegiveis -> Bloco 1: {dados['bloco1_total']} | "
        f"Bloco 2: {dados['bloco2_total']} | Bloco 3: {dados['bloco3_total']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
