#!/usr/bin/env python3
"""
Consolidador sob demanda de planilhas para o Gestão Certa (Monavi).

Projetado para rodar SOMENTE quando chamado pelo Muse (ou outro agente, ou
manualmente via Consolidar_Agora.bat) após baixar os relatórios no Brave:
1. Aguarda eventuais downloads em andamento (.crdownload / .tmp / .part).
2. Envia cada .xlsx, .xls ou .csv da pasta de entrada para
   POST /api/v1/canais/importar-universal (auto-detecção de 99Food, iFood,
   Rede, Tuna, Pluxee e CardápioWeb).
3. Move planilhas importadas para Processados\\AAAA-MM\\ (nunca reimporta).
4. Move planilhas inválidas para Erro\\ com um .erro.txt explicando o motivo.
5. Se houver queda de internet ou erro de chave (401/403), preserva os arquivos
   na pasta de entrada para não perder nada.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

PASTA_PADRAO = Path(r"E:\Agentes IA Monavi\Planilhas Monavi Entrada")
ENV_PADRAO = Path(r"E:\Agentes IA Monavi\.env.gestaocerta")
URL_PADRAO = "https://app.gestaocerta.io"

EXTENSOES_VALIDAS = {".xlsx", ".xls", ".csv", ".zip"}
EXTENSOES_EM_DOWNLOAD = {".crdownload", ".tmp", ".part"}
RE_RUN_ID = re.compile(r"^[A-Za-z0-9_-]{3,64}$")
RETER_DIAS_PADRAO = 90
TIMEOUT_ENVIO_SEG = 120


def _configurar_stdout_utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _registrar_log(log_path: Path, mensagem: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with log_path.open("a", encoding="utf-8") as fp:
            fp.write(f"[{ts}] {mensagem}\n")
    except OSError:
        pass


def _ler_env_arquivo(env_path: Path) -> dict[str, str]:
    valores: dict[str, str] = {}
    if not env_path.is_file():
        return valores
    try:
        conteudo = env_path.read_text(encoding="utf-8")
    except OSError:
        return valores
    for raw_line in conteudo.splitlines():
        linha = raw_line.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, _, val = linha.partition("=")
        chave = chave.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if chave:
            valores[chave] = val
    return valores


def _carregar_config(
    env_path: Path,
    url_arg: str | None = None,
    token_arg: str | None = None,
) -> tuple[str, str]:
    env_file = _ler_env_arquivo(env_path)
    url = (
        url_arg
        or os.environ.get("GESTAOCERTA_URL")
        or env_file.get("GESTAOCERTA_URL")
        or URL_PADRAO
    ).strip().rstrip("/")
    token = (
        token_arg
        or os.environ.get("GESTAOCERTA_API_TOKEN")
        or env_file.get("GESTAOCERTA_API_TOKEN")
        or ""
    ).strip()
    return url, token


def _salvar_env(env_path: Path, url: str, token: str) -> None:
    env_path.parent.mkdir(parents=True, exist_ok=True)
    conteudo = (
        "# Configuracao do consolidador de planilhas Monavi / Gestao Certa\n"
        f"GESTAOCERTA_URL={url.strip().rstrip('/')}\n"
        f"GESTAOCERTA_API_TOKEN={token.strip()}\n"
    )
    env_path.write_text(conteudo, encoding="utf-8")


def _extrair_erro_http(corpo_bytes: bytes) -> str:
    if not corpo_bytes:
        return "Sem detalhes no corpo da resposta."
    texto = corpo_bytes.decode("utf-8", errors="replace").strip()
    try:
        obj = json.loads(texto)
    except (ValueError, TypeError):
        return texto[:400] or "Erro desconhecido."
    if isinstance(obj, dict):
        for campo in ("erro", "message", "detalhe", "detail"):
            v = obj.get(campo)
            if v:
                return str(v)
    return texto[:400]


def _validar_chave_api(url: str, token: str) -> tuple[bool, str]:
    endpoint = f"{url}/api/v1/canais/faltantes"
    req = urllib.request.Request(
        endpoint,
        method="GET",
        headers={
            "Accept": "application/json",
            "X-API-Key": token,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status == 200:
                return True, "OK"
            return False, f"Resposta inesperada do servidor (HTTP {resp.status})."
    except urllib.error.HTTPError as exc:
        detalhe = _extrair_erro_http(exc.read())
        return False, f"HTTP {exc.code}: {detalhe}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, f"Falha de conexão com {url}: {exc}"


def _modo_configurar(env_path: Path, url_arg: str | None) -> int:
    url, _ = _carregar_config(env_path, url_arg=url_arg)
    print(f"Servidor Gestão Certa: {url}")
    print(f"Arquivo de configuração: {env_path}")
    print()
    print("Gere uma chave em: Configurações -> Integrações -> Chaves de API para Automação")
    print("Escopo recomendado: 'Importar planilhas e consultar faltantes'")
    print()
    try:
        bruto = input("Cole a Chave de API e aperte Enter: ").strip()
    except EOFError:
        print("Erro: nenhuma chave informada.", file=sys.stderr)
        return 1
    if len(bruto) >= 2 and bruto[0] == bruto[-1] and bruto[0] in ("'", '"'):
        bruto = bruto[1:-1].strip()
    if not bruto:
        print("Erro: chave vazia. Nada foi salvo.", file=sys.stderr)
        return 1

    print("Validando chave com o Gestão Certa...")
    ok, msg = _validar_chave_api(url, bruto)
    if not ok:
        print(f"Não foi possível validar a chave: {msg}", file=sys.stderr)
        print("A configuração anterior não foi alterada.", file=sys.stderr)
        return 1

    _salvar_env(env_path, url, bruto)
    print("Chave validada e salva com sucesso!")
    return 0


def _nome_unico(pasta_destino: Path, nome_arquivo: str) -> Path:
    pasta_destino.mkdir(parents=True, exist_ok=True)
    candidato = pasta_destino / nome_arquivo
    if not candidato.exists():
        return candidato
    base = Path(nome_arquivo).stem
    ext = Path(nome_arquivo).suffix
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    com_stamp = pasta_destino / f"{base}_{stamp}{ext}"
    if not com_stamp.exists():
        return com_stamp
    idx = 2
    while True:
        tentativa = pasta_destino / f"{base}_{stamp}_{idx}{ext}"
        if not tentativa.exists():
            return tentativa
        idx += 1


def _aguardar_downloads_em_andamento(pasta: Path, max_segundos: int) -> None:
    if max_segundos <= 0:
        return
    inicio = time.monotonic()
    avisou = False
    while True:
        pendentes = [
            item
            for item in pasta.iterdir()
            if item.is_file() and item.suffix.lower() in EXTENSOES_EM_DOWNLOAD
        ]
        if not pendentes:
            return
        if not avisou:
            nomes = ", ".join(p.name for p in pendentes[:3])
            print(f"Aguardando download(s) em andamento terminar(em): {nomes}...")
            avisou = True
        if (time.monotonic() - inicio) >= max_segundos:
            print(
                f"Aviso: tempo limite ({max_segundos}s) aguardando downloads parciais; seguindo com arquivos prontos."
            )
            return
        time.sleep(1.0)


def _limpar_processados_antigos(pasta_processados: Path, reter_dias: int) -> int:
    if reter_dias <= 0 or not pasta_processados.is_dir():
        return 0
    limite = time.time() - (reter_dias * 86400)
    removidos = 0
    for item in pasta_processados.rglob("*"):
        if not item.is_file():
            continue
        try:
            if item.stat().st_mtime < limite:
                item.unlink()
                removidos += 1
        except OSError:
            pass
    return removidos


def _extrair_run_id(run_id_arg: str | None = None, url_proto: str | None = None) -> str:
    if url_proto:
        try:
            parsed = urllib.parse.urlparse(str(url_proto).strip())
            qs = urllib.parse.parse_qs(parsed.query)
            cand = (qs.get("run_id") or [""])[0].strip()
            if RE_RUN_ID.match(cand):
                return cand
        except Exception:
            pass
    if run_id_arg:
        cand = str(run_id_arg).strip()
        if RE_RUN_ID.match(cand):
            return cand
    return f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def _reportar_status_pc(url: str, token: str, payload: dict) -> None:
    if not url or not token:
        return
    try:
        corpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            f"{url}/api/v1/canais/consolidacao-pc/status",
            data=corpo,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "X-API-Key": token,
            },
        )
        with urllib.request.urlopen(req, timeout=15) as _:
            pass
    except Exception:
        pass


def _enviar_planilha_universal(url: str, token: str, arq: Path) -> dict:
    conteudo = arq.read_bytes()
    b64 = base64.b64encode(conteudo).decode("ascii")
    payload = json.dumps(
        {
            "arquivo_nome": arq.name,
            "conteudo_base64": b64,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{url}/api/v1/canais/importar-universal",
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-API-Key": token,
        },
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT_ENVIO_SEG) as resp:
        raw = resp.read().decode("utf-8", errors="replace").strip()
        return json.loads(raw) if raw else {"ok": True}


def _fmt_data_br_curta(valor: object) -> str:
    txt = str(valor or "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", txt):
        y, m, d = txt.split("-")
        return f"{d}/{m}/{y}"
    return txt


def _montar_detalhe_importacao(resp: dict | None) -> str:
    if not isinstance(resp, dict):
        return "Importado e movido para Processados."

    def _int_opt(val: object) -> int | None:
        if val is None or val == "":
            return None
        try:
            return int(val)
        except (TypeError, ValueError):
            return None

    imp_sub = resp.get("importacao") if isinstance(resp.get("importacao"), dict) else {}
    total = _int_opt(resp.get("linhas_total"))
    if total is None:
        total = _int_opt(imp_sub.get("total_linhas"))
    if total is None:
        total = _int_opt(resp.get("importados"))
    novos = _int_opt(resp.get("novos"))
    atualizados = _int_opt(resp.get("atualizados"))
    casados_cw = _int_opt(resp.get("casados_cw"))
    sem_match_cw = _int_opt(resp.get("sem_match_cw"))
    pend_liq = _int_opt(resp.get("pendentes_liquidacao"))
    aprovadas_qtd = _int_opt(resp.get("aprovadas_qtd"))
    dt_ini = _fmt_data_br_curta(resp.get("data_inicio"))
    dt_fim = _fmt_data_br_curta(resp.get("data_fim"))

    partes: list[str] = []
    if total is not None:
        if novos is not None and atualizados is not None:
            partes.append(f"{total} registro(s) ({novos} novo(s), {atualizados} atualizado(s))")
        else:
            partes.append(f"{total} registro(s)")
    elif aprovadas_qtd is not None:
        partes.append(f"{aprovadas_qtd} aprovada(s)")

    if casados_cw is not None:
        cw_txt = f"{casados_cw} casado(s) com CardápioWeb"
        if sem_match_cw is not None and sem_match_cw > 0:
            cw_txt += f", {sem_match_cw} sem par"
        partes.append(cw_txt)

    if pend_liq is not None and pend_liq > 0:
        partes.append(f"{pend_liq} pendente(s) de liquidação")

    if dt_ini and dt_fim:
        partes.append(f"dia {dt_ini}" if dt_ini == dt_fim else f"{dt_ini} a {dt_fim}")

    if not partes:
        return "Importado e movido para Processados."
    return " · ".join(partes) + " · Movido para Processados."


def consolidar_pasta(
    *,
    pasta: Path,
    url: str,
    token: str,
    env_path: Path,
    aguardar_downloads: int = 30,
    reter_dias: int = RETER_DIAS_PADRAO,
    run_id: str | None = None,
) -> int:
    run_id_ef = _extrair_run_id(run_id)
    iniciado_em = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not pasta.is_dir():
        msg = f"Pasta de entrada não encontrada: {pasta}"
        print(f"Erro: {msg}", file=sys.stderr)
        _reportar_status_pc(
            url,
            token,
            {
                "run_id": run_id_ef,
                "status": "erro",
                "pasta": str(pasta),
                "iniciado_em": iniciado_em,
                "finalizado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "importadas": 0,
                "erros": 1,
                "resumo": msg,
                "itens": [],
            },
        )
        return 1

    log_path = pasta / "consolidacao.log"
    if not token:
        msg = (
            "Chave de API não configurada. Execute "
            r'"E:\Agentes IA Monavi\02 - Recursos\scripts\Configurar_Chave_API.bat"'
            f" (ou configure {env_path})."
        )
        print(msg, file=sys.stderr)
        _registrar_log(log_path, "ABORTADO: chave de API não configurada.")
        return 2

    _reportar_status_pc(
        url,
        token,
        {
            "run_id": run_id_ef,
            "status": "rodando",
            "pasta": str(pasta),
            "iniciado_em": iniciado_em,
            "finalizado_em": "",
            "importadas": 0,
            "erros": 0,
            "resumo": "Verificando pasta de entrada...",
            "itens": [],
        },
    )

    _aguardar_downloads_em_andamento(pasta, aguardar_downloads)

    arquivos = [
        item
        for item in pasta.iterdir()
        if item.is_file() and item.suffix.lower() in EXTENSOES_VALIDAS
    ]
    arquivos.sort(key=lambda p: (p.stat().st_mtime, p.name.lower()))

    if not arquivos:
        msg = f"Nenhuma planilha nova em {pasta}."
        print(msg)
        _registrar_log(log_path, msg)
        _limpar_processados_antigos(pasta / "Processados", reter_dias)
        _reportar_status_pc(
            url,
            token,
            {
                "run_id": run_id_ef,
                "status": "concluido",
                "pasta": str(pasta),
                "iniciado_em": iniciado_em,
                "finalizado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "importadas": 0,
                "erros": 0,
                "resumo": f"Nenhuma planilha nova encontrada em {pasta}.",
                "itens": [],
            },
        )
        return 0

    ok_count = 0
    err_count = 0
    itens_relatorio: list[dict] = []
    mes_pasta = datetime.now().strftime("%Y-%m")
    dir_proc_mes = pasta / "Processados" / mes_pasta
    dir_erro = pasta / "Erro"

    for arq in arquivos:
        try:
            idade_seg = time.time() - arq.stat().st_mtime
            if idade_seg < 1.0:
                time.sleep(0.5)
        except OSError:
            pass

        try:
            resp = _enviar_planilha_universal(url, token, arq)
            if isinstance(resp, dict) and resp.get("ok") is False:
                motivo = str(resp.get("erro") or resp.get("message") or "A API recusou a planilha.")
                dest_err = _nome_unico(dir_erro, arq.name)
                shutil.move(str(arq), str(dest_err))
                Path(f"{dest_err}.erro.txt").write_text(
                    f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Arquivo: {arq.name}\nMotivo: {motivo}\n",
                    encoding="utf-8",
                )
                linha = f"[ERRO] {arq.name} -> {motivo}"
                print(linha, file=sys.stderr)
                _registrar_log(log_path, linha)
                itens_relatorio.append(
                    {"arquivo": arq.name, "status": "erro", "canal": "Erro", "detalhe": motivo}
                )
                err_count += 1
                continue

            canal = (
                (resp.get("canal_detectado") if isinstance(resp, dict) else None)
                or (resp.get("canal") if isinstance(resp, dict) else None)
                or ((resp.get("importacao") or {}).get("canal") if isinstance(resp, dict) else None)
                or "Identificado"
            )
            dest_ok = _nome_unico(dir_proc_mes, arq.name)
            shutil.move(str(arq), str(dest_ok))
            try:
                os.utime(dest_ok, None)
            except OSError:
                pass
            detalhe_imp = _montar_detalhe_importacao(resp)
            linha = f"[OK] {arq.name} -> {canal} ({detalhe_imp})"
            print(linha)
            _registrar_log(log_path, linha)
            itens_relatorio.append(
                {
                    "arquivo": arq.name,
                    "status": "ok",
                    "canal": str(canal),
                    "detalhe": detalhe_imp,
                }
            )
            ok_count += 1

        except urllib.error.HTTPError as exc:
            detalhe = _extrair_erro_http(exc.read())
            if exc.code in (401, 403):
                linha = (
                    f"[AUTH HTTP {exc.code}] {detalhe}. "
                    "Rode Configurar_Chave_API.bat. Arquivos mantidos na pasta de entrada."
                )
                print(linha, file=sys.stderr)
                _registrar_log(log_path, linha)
                return 1

            motivo = f"HTTP {exc.code}: {detalhe}"
            dest_err = _nome_unico(dir_erro, arq.name)
            shutil.move(str(arq), str(dest_err))
            Path(f"{dest_err}.erro.txt").write_text(
                f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Arquivo: {arq.name}\nMotivo: {motivo}\n",
                encoding="utf-8",
            )
            linha = f"[ERRO] {arq.name} -> {motivo}"
            print(linha, file=sys.stderr)
            _registrar_log(log_path, linha)
            itens_relatorio.append(
                {"arquivo": arq.name, "status": "erro", "canal": "Erro", "detalhe": motivo}
            )
            err_count += 1

        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            linha = (
                f"[REDE] Falha de conexão ao enviar {arq.name}: {exc}. "
                "Arquivos mantidos na pasta de entrada."
            )
            print(linha, file=sys.stderr)
            _registrar_log(log_path, linha)
            return 1

    removidos = _limpar_processados_antigos(pasta / "Processados", reter_dias)
    resumo = f"Resumo: {ok_count} importada(s), {err_count} erro(s)."
    if removidos > 0:
        resumo += f" Limpeza automática: {removidos} arquivo(s) antigo(s) removido(s) de Processados."
    print(resumo)
    _registrar_log(log_path, resumo)
    _reportar_status_pc(
        url,
        token,
        {
            "run_id": run_id_ef,
            "status": "erro" if (err_count > 0 and ok_count == 0) else "concluido",
            "pasta": str(pasta),
            "iniciado_em": iniciado_em,
            "finalizado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "importadas": ok_count,
            "erros": err_count,
            "resumo": resumo,
            "itens": itens_relatorio,
        },
    )
    return 0 if err_count == 0 else 1


def main(argv: list[str] | None = None) -> int:
    _configurar_stdout_utf8()
    parser = argparse.ArgumentParser(
        description="Consolida planilhas da pasta de entrada direto via API do Gestão Certa."
    )
    parser.add_argument("--pasta", type=Path, default=PASTA_PADRAO, help="Pasta de entrada das planilhas.")
    parser.add_argument("--env", type=Path, default=ENV_PADRAO, help="Arquivo .env com URL e chave de API.")
    parser.add_argument("--url", type=str, default=None, help="URL base do Gestão Certa.")
    parser.add_argument("--token", type=str, default=None, help="Chave de API (X-API-Key).")
    parser.add_argument("--run-id", type=str, default=None, help="Identificador da execução para reportar no site.")
    parser.add_argument(
        "--url-protocolo",
        type=str,
        default=None,
        help="URL recebida pelo protocolo monaviconsolidar:// (extrai run_id com segurança).",
    )
    parser.add_argument(
        "--aguardar-downloads",
        type=int,
        default=30,
        help="Segundos máximos esperando downloads .crdownload/.tmp/.part terminarem.",
    )
    parser.add_argument(
        "--reter-dias",
        type=int,
        default=RETER_DIAS_PADRAO,
        help="Dias para manter arquivos na pasta Processados (0 = manter para sempre).",
    )
    parser.add_argument(
        "--configurar",
        action="store_true",
        help="Solicita, valida e salva a chave de API no arquivo de configuração.",
    )
    args = parser.parse_args(argv)

    if args.configurar:
        return _modo_configurar(args.env, args.url)

    url, token = _carregar_config(args.env, url_arg=args.url, token_arg=args.token)
    run_id = _extrair_run_id(args.run_id, args.url_protocolo)
    return consolidar_pasta(
        pasta=args.pasta,
        url=url,
        token=token,
        env_path=args.env,
        aguardar_downloads=args.aguardar_downloads,
        reter_dias=args.reter_dias,
        run_id=run_id,
    )


if __name__ == "__main__":
    raise SystemExit(main())
