# -*- coding: utf-8 -*-
"""Leitor seguro de concorrentes da 99Food via celular Android conectado no USB (ADB).

Somente leitura de tela (`adb exec-out uiautomator dump /dev/tty`) + rolagem opcional.
Não depende de pacotes externos (apenas biblioteca padrão do Python 3).
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

DEFAULT_URL_CONCORRENTES = "http://127.0.0.1:8770/api/v1/fruta-baixa/99food/concorrentes"
DEFAULT_SAIDA_DIR = Path(r"E:\Banco de Dados Monavi\relatorio_manual\99food")

_RX_PRECO = re.compile(r"R\$\s*(\d{1,4}(?:[.,]\d{1,2})?)")
_RX_TEMPO = re.compile(r"\b(\d{1,3}(?:\s*[-–a]\s*\d{1,3})?\s*min)\b", re.I)
_RX_NOTA = re.compile(r"(?<!\d)([1-4][.,]\d|5[.,]0)(?!\d)")
_RX_AVAL = re.compile(r"\((\d{1,5})\+?\)|(\d{1,5})\+?\s*(?:avalia[çc][õo]es|notas?)\b", re.I)
_RX_BOUNDS = re.compile(r"\d+")

_UI_NOISE_EXACT = {
    "buscar",
    "pesquisar",
    "inicio",
    "início",
    "pedidos",
    "perfil",
    "filtros",
    "ordenar",
    "adicionar",
    "sacola",
    "ver sacola",
    "entrega",
    "retirada",
    "patrocinado",
    "fechado",
    "aberto",
    "gratis",
    "grátis",
    "taxa de entrega",
    "voltar",
    "compartilhar",
    "favoritar",
}

_CAT_HINTS_RX = re.compile(
    r"\b(destaque\w*|mais\s+pedid\w*|mais\s+vendid\w*|campe[aã]s?|combos?|pizzas?\s*(grandes?|pequenas?|tradicionais?|especiais?|doces?|salgadas?)|"
    r"promoc[õo]es|ofertas?|bebidas?|refrigerantes?|sucos?|bordas?|card[aá]pio)\b",
    re.I,
)


def _norm(txt: str | None) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", str(txt or "").lower()) if not unicodedata.combining(c)
    ).strip()


def _parse_float_ptbr(s: str) -> float | None:
    try:
        return round(float(str(s).replace(".", "").replace(",", ".")), 2) if ("," in str(s) and "." in str(s)) else round(float(str(s).replace(",", ".")), 2)
    except ValueError:
        return None


_RX_NOISE_99 = re.compile(
    r"^(?:-\d+%$|a\s*partir(?:\s+de|\s*\.\.\.)?$|adicione.*valor\s+minimo|\d+[ºo°]?\s*mais\s*vendid\w*$|min$)"
)
_RX_NOT_CAT_99 = re.compile(
    r"[+.]|\d+\s*cm|\b[12]\s*l\b|\bfatias\b|\bpedacos?\b|"
    r"\b(calabresa|frango|mussarela|mucarela|carne\s+de\s+sol|portuguesa|marguerita|popao)\b"
)


def _eh_noise_ui(texto: str) -> bool:
    t = _norm(texto)
    if not t or len(t) <= 1:
        return True
    if t in _UI_NOISE_EXACT:
        return True
    if _RX_NOISE_99.match(t):
        return True
    if re.match(r"^\d{1,2}:\d{2}$", t):  # relógio da barra superior
        return True
    return False


def extrair_elementos_xml(xml_texto: str) -> list[dict]:
    """Extrai elementos visíveis (texto/descrição + coordenadas) do XML do uiautomator."""
    raw = str(xml_texto or "")
    pos_xml = raw.find("<?xml")
    pos_hier = raw.find("<hierarchy")
    inicio = pos_xml if pos_xml >= 0 else pos_hier
    if inicio < 0:
        return []
    xml_limpo = raw[inicio:]
    # Alguns aparelhos terminam com texto após </hierarchy>
    fim = xml_limpo.rfind("</hierarchy>")
    if fim >= 0:
        xml_limpo = xml_limpo[: fim + len("</hierarchy>")]

    try:
        root = ET.fromstring(xml_limpo)
    except ET.ParseError:
        return []

    elementos: list[dict] = []
    for node in root.iter():
        text = str(node.attrib.get("text") or "").strip()
        desc = str(node.attrib.get("content-desc") or "").strip()
        label = text or desc
        if not label:
            continue
        nums = _RX_BOUNDS.findall(str(node.attrib.get("bounds") or ""))
        if len(nums) >= 4:
            x1, y1, x2, y2 = (int(nums[0]), int(nums[1]), int(nums[2]), int(nums[3]))
        else:
            x1 = y1 = x2 = y2 = 0
        elementos.append({
            "text": text,
            "content_desc": desc,
            "label": label,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
        })

    elementos.sort(key=lambda e: (e["y1"], e["x1"]))
    return elementos


def _extrair_loja_de_linhas(linhas: list[str]) -> dict | None:
    bloco = " · ".join(linhas)
    nota = None
    m_nota = _RX_NOTA.search(bloco)
    if m_nota:
        val_n = _parse_float_ptbr(m_nota.group(1))
        if val_n and 1.0 <= val_n <= 5.0:
            nota = val_n

    avaliacoes = None
    m_aval = _RX_AVAL.search(bloco)
    if m_aval:
        aval_str = m_aval.group(1) or m_aval.group(2)
        if aval_str:
            avaliacoes = int(aval_str)

    tempo_entrega = None
    m_tempo = _RX_TEMPO.search(bloco)
    if m_tempo:
        tempo_entrega = m_tempo.group(1).strip()

    taxa_entrega = None
    bloco_n = _norm(bloco)
    if "entrega gratis" in bloco_n or "frete gratis" in bloco_n or re.search(r"\bgratis\b", bloco_n):
        taxa_entrega = 0.0
    else:
        m_taxa = _RX_PRECO.search(bloco)
        if m_taxa:
            taxa_entrega = _parse_float_ptbr(m_taxa.group(1))

    nome = ""
    for l in linhas:
        # Acessibilidade costuma concatenar "Pizzaria X, 4.8 estrelas, 30-45 min"
        cand = l.split(",")[0].split("·")[0].strip()
        if not cand or _eh_noise_ui(cand):
            continue
        if _RX_PRECO.search(cand) or _RX_TEMPO.fullmatch(cand) or _RX_NOTA.fullmatch(cand):
            continue
        if re.match(r"^\(?\d+\+?\)?$", cand.strip()):
            continue
        if re.match(r"^(taxa|entrega|pedido\s+min|abre\s+as|fechad|a\s+partir|todos\s+os\s+restaurantes|vr$|itens\s+com|retirada|novo$|cupom|desconto)", _norm(cand)):
            continue
        nome = cand
        break

    if not nome:
        return None

    return {
        "nome": nome,
        "nota": nota,
        "avaliacoes": avaliacoes,
        "tempo_entrega": tempo_entrega,
        "taxa_entrega": taxa_entrega,
    }


def parsear_lista_lojas_99food(telas_elementos: list[list[dict]]) -> list[dict]:
    """Lê cards de pizzarias da lista/busca da 99Food em uma ou mais capturas de tela."""
    lojas_map: dict[str, dict] = {}
    for elementos in telas_elementos or []:
        filtrados = [
            e for e in elementos
            if not _eh_noise_ui(e.get("label", "")) and (e.get("y2", 999) > 90)
        ]
        if not filtrados:
            continue

        # Caso 1: cada card tem uma linha accessibility completa (ex.: "Pizzaria X, 4.8, 30-45 min, Grátis")
        grupos: list[list[str]] = []
        atual: list[dict] = []

        def _flush():
            if atual:
                grupos.append([x["label"] for x in atual])
                atual.clear()

        for el in filtrados:
            lbl = el["label"]
            primeiro_seg = lbl.split(", ")[0].strip() if ", " in lbl else ""
            tem_combo_meta = bool(
                primeiro_seg
                and not _eh_noise_ui(primeiro_seg)
                and not _RX_PRECO.search(primeiro_seg)
                and not _RX_TEMPO.search(primeiro_seg)
                and not _RX_NOTA.fullmatch(primeiro_seg)
                and (_RX_TEMPO.search(lbl) or _RX_NOTA.search(lbl))
            )
            if tem_combo_meta:
                _flush()
                grupos.append([lbl])
                continue
            if not atual:
                atual.append(el)
                continue
            gap_y = el["y1"] - max(x["y2"] for x in atual)
            # Se o bloco anterior já fechou meta (tempo ou taxa) e o gap subiu, começa novo card
            texto_atual = _norm(" ".join(x["label"] for x in atual))
            ja_tem_meta = bool(_RX_TEMPO.search(texto_atual) or "gratis" in texto_atual or "r$" in texto_atual)
            if gap_y > 48 or (ja_tem_meta and gap_y > 16 and not _RX_PRECO.search(lbl) and not _RX_TEMPO.search(lbl)):
                _flush()
            atual.append(el)
        _flush()

        for g in grupos:
            info = _extrair_loja_de_linhas(g)
            if not info:
                continue
            # Lista de lojas deve ter pelo menos algum sinal de loja (nota, tempo ou taxa)
            if info["nota"] is None and info["tempo_entrega"] is None and info["taxa_entrega"] is None:
                continue
            chave = _norm(info["nome"])
            ant = lojas_map.get(chave)
            if not ant:
                lojas_map[chave] = info
            else:
                for k in ("nota", "avaliacoes", "tempo_entrega", "taxa_entrega"):
                    if ant.get(k) is None and info.get(k) is not None:
                        ant[k] = info[k]

    return list(lojas_map.values())


def _parece_cabecalho_categoria(el: dict, elementos: list[dict], idx: int) -> bool:
    lbl = str(el.get("label") or "").strip()
    if not lbl or _RX_PRECO.search(lbl) or len(lbl) > 55:
        return False
    if _RX_NOT_CAT_99.search(_norm(lbl)):
        return False
    if _CAT_HINTS_RX.search(lbl):
        # Checa se logo abaixo (<= 95px) existe um preco — se tiver preco colado, provavelmente e nome de prato
        for prox in elementos[idx + 1 : idx + 4]:
            if prox["y1"] - el["y2"] <= 70 and _RX_PRECO.search(prox.get("label", "")):
                # Excecao: se esse proximo tambem tem outro titulo no meio, entao este eh categoria!
                return False
        return True
    return False


def parsear_cardapio_loja_99food(
    nome_loja: str,
    telas_elementos: list[list[dict]],
    meta_loja: dict | None = None,
) -> dict:
    """Extrai itens, preços (com preço riscado), categorias e destaques do cardápio aberto na 99Food."""
    meta = dict(meta_loja or {})
    itens_vistos: dict[str, dict] = {}
    destaques_vistos: dict[str, dict] = {}
    cardapio_lista: list[dict] = []
    destaques_lista: list[dict] = []
    categoria_atual = "Cardápio"

    for tela_idx, elementos in enumerate(telas_elementos or []):
        visiveis = [
            e for e in elementos
            if not _eh_noise_ui(e.get("label", "")) and (e.get("y2", 999) > 90)
        ]
        # No topo da 1a tela, tenta capturar meta da loja se estiver faltando
        if tela_idx == 0:
            topo_linhas = [e["label"] for e in visiveis if e["y1"] < 520]
            meta_topo = _extrair_loja_de_linhas(topo_linhas)
            if meta_topo:
                for k in ("nota", "avaliacoes", "tempo_entrega", "taxa_entrega"):
                    if meta.get(k) is None and meta_topo.get(k) is not None:
                        meta[k] = meta_topo[k]

        precos_usados: set[int] = set()
        i = 0
        while i < len(visiveis):
            if i in precos_usados:
                i += 1
                continue
            el = visiveis[i]
            lbl = el["label"]
            if _parece_cabecalho_categoria(el, visiveis, i):
                categoria_atual = lbl
                i += 1
                continue

            precos_no_lbl = [_parse_float_ptbr(x) for x in _RX_PRECO.findall(lbl)]
            precos_no_lbl = [p for p in precos_no_lbl if p and p > 0]
            if not precos_no_lbl:
                i += 1
                continue

            # Ignora textos de taxa de entrega / pedido mínimo como se fossem itens
            lbl_n = _norm(lbl)
            if any(k in lbl_n for k in ("taxa", "entrega", "pedido minimo", "sacola", "frete")):
                i += 1
                continue

            # Janela de textos pertencentes ao mesmo card acima deste preço (até 175px acima)
            el_cx = (el["x1"] + el["x2"]) // 2
            card_els = []
            for j in range(max(0, i - 5), i):
                ant = visiveis[j]
                if ant["y1"] >= el["y1"] - 175 and not _RX_PRECO.search(ant["label"]) and not _parece_cabecalho_categoria(ant, visiveis, j):
                    card_els.append(ant)

            # Olha também se logo ao lado/abaixo (<= 50px) existe um 2o preço riscado
            precos_card = list(precos_no_lbl)
            for k in range(i + 1, min(len(visiveis), i + 4)):
                prox = visiveis[k]
                if abs(prox["y1"] - el["y1"]) <= 50:
                    p2s = [_parse_float_ptbr(x) for x in _RX_PRECO.findall(prox["label"])]
                    p2s = [p for p in p2s if p and p > 0]
                    if p2s:
                        precos_card.extend(p2s)
                        precos_usados.add(k)

            # Se nao achou titulo acima (comum nos carrosseis "Mais vendidos"), busca abaixo alinhado na coluna
            if not card_els:
                for k in range(i + 1, min(len(visiveis), i + 7)):
                    cand = visiveis[k]
                    if _RX_PRECO.search(cand["label"]) or _parece_cabecalho_categoria(cand, visiveis, k):
                        continue
                    cand_cx = (cand["x1"] + cand["x2"]) // 2
                    if 0 <= cand["y1"] - el["y2"] <= 135 and abs(cand_cx - el_cx) <= 190:
                        card_els.append(cand)

            # Limpa preço embutido caso título e preço estejam no mesmo node
            titulo_limpo_lbl = _RX_PRECO.sub("", lbl).strip(" -·|")
            textos_card = [c["label"] for c in card_els]
            if titulo_limpo_lbl and len(titulo_limpo_lbl) > 2 and not _eh_noise_ui(titulo_limpo_lbl):
                textos_card.insert(0, titulo_limpo_lbl)

            if not textos_card:
                i += 1
                continue

            nome_item = textos_card[0].strip()
            desc_item = " ".join(textos_card[1:]).strip() if len(textos_card) > 1 else ""
            if _eh_noise_ui(nome_item) or any(k in _norm(nome_item) for k in ("taxa", "entrega", "pedido minimo")):
                i += 1
                continue

            preco_atual = min(precos_card)
            preco_ant = max(precos_card) if len(precos_card) >= 2 and max(precos_card) > min(precos_card) * 1.02 else None

            it_obj = {
                "categoria": categoria_atual,
                "item": nome_item,
                "descricao": desc_item[:180],
                "preco": preco_atual,
                "preco_anterior": preco_ant,
                "tem_foto": True,
            }
            chave_u = f"{_norm(nome_item)}|{preco_atual}"
            if chave_u not in itens_vistos:
                itens_vistos[chave_u] = it_obj
                cardapio_lista.append(it_obj)

            if re.search(r"\b(destaque\w*|mais\s+pedid\w*|campe\w*|mais\s+vendid\w*|promoc\w*|oferta\w*)\b", _norm(categoria_atual)):
                if chave_u not in destaques_vistos:
                    destaques_vistos[chave_u] = it_obj
                    destaques_lista.append(it_obj)

            i += 1

    return {
        "nome": str(nome_loja or meta.get("nome") or "Pizzaria 99Food").strip(),
        "nota": meta.get("nota"),
        "avaliacoes": meta.get("avaliacoes"),
        "taxa_entrega": meta.get("taxa_entrega"),
        "pedido_minimo": meta.get("pedido_minimo"),
        "tempo_entrega": meta.get("tempo_entrega"),
        "destaques": destaques_lista[:10],
        "cardapio": cardapio_lista,
    }


def montar_payload_concorrentes_99food(lojas: list[dict], rodada_id: str | None = None) -> dict:
    agora = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    return {
        "rodada_id": rodada_id or f"99-{agora}",
        "origem": "adb_99food",
        "lojas": list(lojas or []),
    }


def _achar_adb() -> str | None:
    return shutil.which("adb")


def verificar_adb() -> dict:
    adb = _achar_adb()
    if not adb:
        return {
            "ok": False,
            "erro": "ADB não encontrado no PATH.",
            "instrucao": "Instale com: winget install Google.PlatformTools (ou baixe o Android Platform-Tools e adicione ao PATH).",
            "dispositivos": [],
        }
    proc = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=10)
    dispositivos = []
    for linha in (proc.stdout or "").splitlines()[1:]:
        linha = linha.strip()
        if not linha:
            continue
        partes = linha.split()
        if len(partes) >= 2:
            dispositivos.append({"serial": partes[0], "status": partes[1]})
    autorizados = [d for d in dispositivos if d["status"] == "device"]
    return {
        "ok": bool(autorizados),
        "adb": adb,
        "dispositivos": dispositivos,
        "instrucao": "" if autorizados else "Conecte o cabo USB, ative 'Depuração USB' nas Opções do desenvolvedor e aceite o aviso na tela do celular.",
    }


def _capturar_xml_tela(adb: str) -> str:
    proc = subprocess.run(
        [adb, "exec-out", "uiautomator", "dump", "/dev/tty"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        timeout=15,
    )
    return proc.stdout or ""


def _rolar_tela(adb: str) -> None:
    subprocess.run(
        [adb, "shell", "input", "swipe", "540", "1650", "540", "520", "450"],
        capture_output=True,
        timeout=10,
    )
    time.sleep(1.1)


def capturar_telas(adb: str, rolagens: int = 3) -> list[list[dict]]:
    telas = []
    qtd = max(1, int(rolagens) + 1)
    for idx in range(qtd):
        xml_txt = _capturar_xml_tela(adb)
        els = extrair_elementos_xml(xml_txt)
        if els:
            telas.append(els)
        if idx < qtd - 1:
            _rolar_tela(adb)
    return telas


def enviar_para_gestao_certa(payload: dict, url: str = DEFAULT_URL_CONCORRENTES) -> dict:
    dados = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=dados,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _salvar_json_saida(payload: dict, caminho: Path) -> Path:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return caminho


def _rodar_sessao_guiada(adb: str, rolagens_lista: int, rolagens_loja: int, saida: Path, url_envio: str | None) -> int:
    print("\n=== SESSÃO GUIADA — CONCORRENTES 99FOOD (SOMENTE LEITURA DE TELA) ===")
    input("1) Abra a lista de PIZZARIAS na 99Food no seu celular e aperte [Enter] para ler...")
    telas_lista = capturar_telas(adb, rolagens=rolagens_lista)
    lojas_meta = parsear_lista_lojas_99food(telas_lista)
    print(f"-> Encontradas {len(lojas_meta)} loja(s) na lista inicial.")
    meta_por_nome = {_norm(l["nome"]): l for l in lojas_meta}

    lojas_completas: list[dict] = []
    while True:
        nome = input("\n2) Abra uma pizzaria concorrente no celular e digite o NOME dela (ou [Enter] vazio para finalizar): ").strip()
        if not nome:
            break
        telas_lj = capturar_telas(adb, rolagens=rolagens_loja)
        meta = meta_por_nome.get(_norm(nome))
        loja_obj = parsear_cardapio_loja_99food(nome, telas_lj, meta_loja=meta)
        lojas_completas.append(loja_obj)
        print(f"   ✓ {loja_obj['nome']}: {len(loja_obj['cardapio'])} itens lidos ({len(loja_obj['destaques'])} destaques).")

    if not lojas_completas and lojas_meta:
        lojas_completas = [
            {
                **m,
                "destaques": [],
                "cardapio": [],
            }
            for m in lojas_meta
        ]

    if not lojas_completas:
        print("Nenhuma loja capturada. Encerrando sem salvar.")
        return 1

    payload = montar_payload_concorrentes_99food(lojas_completas)
    arq = _salvar_json_saida(payload, saida)
    print(f"\n✓ Arquivo salvo em: {arq}")

    alvo = url_envio or DEFAULT_URL_CONCORRENTES
    resp_usr = input(f"Deseja enviar agora para {alvo}? [s/N]: ").strip().lower()
    if resp_usr == "s":
        try:
            res = enviar_para_gestao_certa(payload, url=alvo)
            print(f"✓ Enviado! Nicho={res.get('qtd_lojas_nicho')} | Top10={res.get('qtd_top10')}")
        except (urllib.error.URLError, Exception) as exc:
            print(f"! Não consegui enviar para {alvo}: {exc}")
            print("  Você pode importar esse JSON direto na aba Concorrentes → 🟡 Concorrentes 99Food no site!")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Leitor de concorrentes da 99Food via Android USB (ADB).")
    parser.add_argument("--checar", action="store_true", help="Verifica se o ADB está instalado e o celular autorizado.")
    parser.add_argument("--sessao-guiada", action="store_true", help="Modo interativo passo a passo.")
    parser.add_argument("--capturar-lista", action="store_true", help="Captura lista visível de lojas na 99Food.")
    parser.add_argument("--capturar-loja", type=str, default="", help="Captura o cardápio da loja aberta com o nome informado.")
    parser.add_argument("--rolagens", type=int, default=4, help="Quantidade de rolagens de tela (padrão: 4).")
    parser.add_argument("--saida", type=str, default="", help="Caminho do JSON de saída.")
    parser.add_argument("--enviar-url", type=str, default="", help="URL da API POST /api/v1/fruta-baixa/99food/concorrentes.")
    args = parser.parse_args(argv)

    if args.checar:
        st = verificar_adb()
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0 if st["ok"] else 1

    st = verificar_adb()
    if not st["ok"]:
        print(f"ERRO: {st['erro']}\n{st['instrucao']}", file=sys.stderr)
        return 1
    adb = st["adb"]
    agora = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    saida = Path(args.saida) if args.saida else (DEFAULT_SAIDA_DIR / f"concorrentes_99food_{agora}.json")

    if args.sessao_guiada:
        return _rodar_sessao_guiada(adb, args.rolagens, max(4, args.rolagens), saida, args.enviar_url or None)

    if args.capturar_lista:
        telas = capturar_telas(adb, rolagens=args.rolagens)
        lojas = parsear_lista_lojas_99food(telas)
        payload = montar_payload_concorrentes_99food(lojas)
        _salvar_json_saida(payload, saida)
        print(f"Capturadas {len(lojas)} loja(s) em: {saida}")
        if args.enviar_url:
            res = enviar_para_gestao_certa(payload, url=args.enviar_url)
            print("Enviado:", res)
        return 0

    if args.capturar_loja:
        telas = capturar_telas(adb, rolagens=args.rolagens)
        loja = parsear_cardapio_loja_99food(args.capturar_loja, telas)
        payload = montar_payload_concorrentes_99food([loja])
        _salvar_json_saida(payload, saida)
        print(f"Capturada {loja['nome']} ({len(loja['cardapio'])} itens) em: {saida}")
        if args.enviar_url:
            res = enviar_para_gestao_certa(payload, url=args.enviar_url)
            print("Enviado:", res)
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
