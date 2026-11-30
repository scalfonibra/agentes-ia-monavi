# -*- coding: utf-8 -*-
"""Importa captura_regiao_ifood.json dos Downloads e grava na pasta oficial Regiao/ via rodada.py."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(r"E:\Agentes IA Monavi")
SCRIPTS_REGIAO = RAIZ / ".claude" / "skills" / "estudar-regiao-ifood" / "scripts"
PASTA_LOJA = RAIZ / "Recursos" / "Rotinas" / "Rotina de Fruta Baixa" / "Pizzaria Monavi - Maceio"
FICHA = PASTA_LOJA / "loja.json"
HISTORICO = PASTA_LOJA / "Regiao" / "Historico da Regiao - Pizzaria Monavi.json"
RODADA_PY = SCRIPTS_REGIAO / "rodada.py"
RE_RID = re.compile(r"(REG-\d{8}-\d{6}(?:-\d+)?)")
RE_BLOCO = re.compile(r"RFB-INI\|([^|]+)\|([^|]+)\|(\d+/\d+)\|(.*?)\|RFB-FIM", re.S)


def achar_captura() -> Path | None:
    downs = Path.home() / "Downloads"
    cands = sorted(downs.glob("captura_regiao_ifood*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    return cands[0] if cands else None


def rodar(*args: str) -> str:
    cmd = [sys.executable, str(RODADA_PY), *args]
    res = subprocess.run(cmd, cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr, file=sys.stderr)
        raise SystemExit(res.returncode)
    return res.stdout


def reescrever_blocos(rid: str, blocos: list[str], dado: dict | None, prefixo_fallback: str, link: str) -> str:
    if blocos:
        out = []
        for b in blocos:
            out.append(RE_BLOCO.sub(lambda m: f"RFB-INI|{rid}|{m.group(2)}|{m.group(3)}|{m.group(4)}|RFB-FIM", str(b)))
        return "\n".join(out)
    if dado:
        if prefixo_fallback == "loja":
            m_uuid = re.search(r"/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", link, re.I)
            chave = f"loja.{m_uuid.group(1)}" if m_uuid else "loja.sem_id"
        else:
            chave = "busca.pizza"
        raw = json.dumps(dado, ensure_ascii=False)
        return f"RFB-INI|{rid}|{chave}|1/1|{raw}|RFB-FIM"
    return ""


def eh_pizzaria(titulo: str, dado: dict | None) -> bool:
    txt = f"{titulo} {(dado or {}).get('loja', '')}".lower()
    if any(t in txt for t in ("pizza", "pizzaria", "pizz")):
        return True
    itens = (dado or {}).get("itens") or []
    cats = (dado or {}).get("categorias") or []
    hits = sum(1 for c in cats if "pizz" in str(c).lower()) + sum(1 for i in itens if len(i) > 1 and "pizz" in str(i[1]).lower())
    return hits >= 3


def main() -> int:
    arq = achar_captura()
    if not arq:
        print("Nenhum arquivo captura_regiao_ifood*.json encontrado em Downloads.")
        return 1
    dados = json.loads(arq.read_text(encoding="utf-8"))
    lojas = list((dados.get("lojas") or {}).values()) if isinstance(dados.get("lojas"), dict) else list(dados.get("lojas") or [])
    buscas = list(dados.get("buscas") or [])
    if not lojas and not buscas:
        print("Captura vazia.")
        return 1

    out_abrir = rodar("abrir", "--historico", str(HISTORICO), "--ficha", str(FICHA), "--buscas", "pizza, pizzaria")
    m_rid = RE_RID.search(out_abrir)
    if not m_rid:
        print("Nao consegui obter o ID da rodada:", out_abrir)
        return 1
    rid = m_rid.group(1)

    with tempfile.TemporaryDirectory(prefix="ext_ifood_") as tmp:
        tmp_p = Path(tmp)
        for i, b in enumerate(buscas):
            f_txt = tmp_p / f"busca_{i}.txt"
            txt = reescrever_blocos(rid, b.get("blocos") or [], b.get("dado"), "busca", str(b.get("url") or ""))
            if not txt:
                continue
            f_txt.write_text(txt, encoding="utf-8")
            rodar("busca", "--historico", str(HISTORICO), "--rodada", rid, str(f_txt))

        for i, l in enumerate(lojas):
            f_txt = tmp_p / f"loja_{i}.txt"
            link = str(l.get("link") or "")
            txt = reescrever_blocos(rid, l.get("blocos") or [], l.get("dado"), "loja", link)
            if not txt:
                continue
            f_txt.write_text(txt, encoding="utf-8")
            eh_minha = "monavi" in str(l.get("titulo") or "").lower() or "monavi" in link.lower() or "monavi" in str((l.get("dado") or {}).get("loja") or "").lower()
            nicho = "sim" if (eh_minha or eh_pizzaria(str(l.get("titulo") or ""), l.get("dado"))) else "nao"
            motivo = "pizzaria" if nicho == "sim" else "nao e pizzaria"
            extra = ["--minha"] if eh_minha else []
            rodar("gravar", "--historico", str(HISTORICO), "--rodada", rid, "--link", link, "--nicho", nicho, "--motivo", motivo, *extra, str(f_txt))

    out_fechar = rodar("fechar", "--historico", str(HISTORICO), "--rodada", rid, "--busca-refeita", "sim" if buscas else "nao")
    print(out_fechar)
    print("CONCLUIDO! Arquivos gravados em:", PASTA_LOJA / "Regiao")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
