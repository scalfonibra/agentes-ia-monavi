#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cliente CLI texto-puro para o Agente de Atendimento do Gestão Certa (Monavi).

Permite que o Muse ou qualquer agente externo leia conversas pendentes do iFood/99Food,
consulte o Raio-X ao vivo (CW + KDS + GPS), responda clientes, acione trava humana
e responda alertas de entregadores 100% por texto — SEM abrir telas e SEM prints.

Uso rápido:
  python atendimento_agente.py inbox
  python atendimento_agente.py inbox --json --canal ifood
  python atendimento_agente.py responder 12 "Olá! Seu pedido já saiu para entrega."
  python atendimento_agente.py travar 12 "pedido faltando item" --avisar
  python atendimento_agente.py resolver 12
  python atendimento_agente.py alertar-entregador 3 "Cliente informou portão azul"
  python atendimento_agente.py confirmar-alerta 45
  python atendimento_agente.py logs-ponte --canal ifood --limite 20
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

URL_PADRAO = "https://app.gestaocerta.io"
RAIZ_WORKSPACE = Path(r"E:\Agentes IA Monavi")
ENV_ATENDIMENTO = RAIZ_WORKSPACE / ".env.atendimento"
ENV_GERAL = RAIZ_WORKSPACE / ".env.gestaocerta"


def _configurar_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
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


def carregar_config(env_path: str | None = None, url_arg: str | None = None) -> tuple[str, str]:
    env_data: dict[str, str] = {}
    if env_path:
        env_data = _ler_env_arquivo(Path(env_path))
    else:
        for cand in (ENV_GERAL, ENV_ATENDIMENTO):
            env_data.update(_ler_env_arquivo(cand))

    url = (
        url_arg
        or os.environ.get("GESTAOCERTA_URL")
        or env_data.get("GESTAOCERTA_URL")
        or URL_PADRAO
    ).strip().rstrip("/")
    api_key = (
        os.environ.get("GESTAOCERTA_ATENDIMENTO_API_KEY")
        or os.environ.get("GESTAOCERTA_API_KEY")
        or os.environ.get("GESTAOCERTA_API_TOKEN")
        or env_data.get("GESTAOCERTA_ATENDIMENTO_API_KEY")
        or env_data.get("GESTAOCERTA_API_KEY")
        or env_data.get("GESTAOCERTA_API_TOKEN")
        or ""
    ).strip()
    return url, api_key


def _chamar_api(
    base_url: str,
    api_key: str,
    metodo: str,
    caminho: str,
    corpo: dict | None = None,
    esperar_texto: bool = False,
) -> tuple[int, str | dict]:
    if not api_key:
        raise RuntimeError(
            "Chave de API não configurada. Crie uma chave com escopo 'atendimento_agente' em Configurações -> Usuários & API e salve GESTAOCERTA_API_KEY em E:\\Agentes IA Monavi\\.env.atendimento"
        )
    data = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    headers = {
        "X-API-Key": api_key,
        "Accept": "text/plain, application/json",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(f"{base_url}{caminho}", data=data, headers=headers, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            if esperar_texto:
                return resp.status, raw
            return resp.status, json.loads(raw) if raw.strip() else {"ok": True}
    except urllib.error.HTTPError as exc:
        raw_err = exc.read().decode("utf-8", errors="replace")
        try:
            err_obj = json.loads(raw_err)
            msg = err_obj.get("erro") or raw_err
        except Exception:
            msg = raw_err or f"HTTP {exc.code}"
        raise RuntimeError(f"HTTP {exc.code}: {msg}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Falha de conexão com {base_url}: {exc.reason}") from exc


def main(argv: list[str] | None = None) -> int:
    _configurar_utf8()
    parser = argparse.ArgumentParser(
        prog="atendimento_agente.py",
        description="Cliente texto-puro para o Agente de Atendimento Gestão Certa (sem leitura de tela).",
    )
    parser.add_argument("--url", help="URL base do Gestão Certa (padrão: https://app.gestaocerta.io)")
    parser.add_argument("--env", help="Caminho de arquivo .env customizado")

    sub = parser.add_subparsers(dest="comando", required=True)

    p_in = sub.add_parser("inbox", help="Lista conversas pendentes + Raio-X + alertas do entregador")
    p_in.add_argument("--json", action="store_true", help="Retorna JSON completo em vez de texto enxuto")
    p_in.add_argument("--canal", choices=["ifood", "food99"], help="Filtra por canal")
    p_in.add_argument("--todas", action="store_true", help="Inclui conversas abertas mesmo já respondidas")

    p_resp = sub.add_parser("responder", help="Enfileira resposta de texto para o cliente no portal")
    p_resp.add_argument("conversa_id", type=int)
    p_resp.add_argument("texto")
    p_resp.add_argument("--origem", default="ia_auto", choices=["ia_auto", "humano"])

    p_tr = sub.add_parser("travar", help="Aciona trava humana na conversa e opcionalmente avisa o cliente")
    p_tr.add_argument("conversa_id", type=int)
    p_tr.add_argument("motivo")
    p_tr.add_argument("--avisar", action="store_true", help="Envia 'Aguarda um momentinho que eu vou verificar o seu caso!'")

    p_res = sub.add_parser("resolver", help="Marca conversa como resolvida (ou reabre)")
    p_res.add_argument("conversa_id", type=int)
    p_res.add_argument("--status", default="resolvida", choices=["resolvida", "aberta"])

    p_al = sub.add_parser("alertar-entregador", help="Envia alerta direto ao aplicativo do entregador")
    p_al.add_argument("entregador_id", type=int)
    p_al.add_argument("mensagem")
    p_al.add_argument("--titulo", default="📍 Orientação do Cliente")
    p_al.add_argument("--nivel", default="urgente", choices=["urgente", "aviso", "info"])

    p_conf = sub.add_parser("confirmar-alerta", help="Confirma leitura de alerta enviado pelo entregador")
    p_conf.add_argument("alerta_id", type=int)

    p_logs = sub.add_parser("logs-ponte", help="Lista logs de erro recentes enviados pelo robô da pizzaria")
    p_logs.add_argument("--canal", choices=["ifood", "food99"], help="Filtra por canal")
    p_logs.add_argument("--limite", type=int, default=20, help="Quantidade máxima de registros (padrão: 20)")
    p_logs.add_argument("--json", action="store_true", help="Retorna JSON completo")

    args = parser.parse_args(argv)
    base_url, api_key = carregar_config(env_path=args.env, url_arg=args.url)

    try:
        if args.comando == "inbox":
            qs: dict[str, str] = {"formato": "json" if args.json else "texto"}
            if args.canal:
                qs["canal"] = args.canal
            if args.todas:
                qs["todas"] = "1"
            _, res = _chamar_api(
                base_url,
                api_key,
                "GET",
                f"/api/v1/atendimento/agente/inbox?{urllib.parse.urlencode(qs)}",
                esperar_texto=not args.json,
            )
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                print(str(res), end="" if str(res).endswith("\n") else "\n")
            return 0

        if args.comando == "responder":
            _, res = _chamar_api(
                base_url,
                api_key,
                "POST",
                f"/api/v1/atendimento/conversas/{args.conversa_id}/responder",
                {"texto": args.texto, "origem": args.origem},
            )
            print(json.dumps(res, ensure_ascii=False))
            return 0

        if args.comando == "travar":
            _, res = _chamar_api(
                base_url,
                api_key,
                "POST",
                f"/api/v1/atendimento/conversas/{args.conversa_id}/travar",
                {"motivo": args.motivo, "avisar_cliente": bool(args.avisar)},
            )
            print(json.dumps(res, ensure_ascii=False))
            return 0

        if args.comando == "resolver":
            _, res = _chamar_api(
                base_url,
                api_key,
                "POST",
                f"/api/v1/atendimento/conversas/{args.conversa_id}/resolver",
                {"status": args.status, "liberar_trava": args.status == "resolvida"},
            )
            print(json.dumps(res, ensure_ascii=False))
            return 0

        if args.comando == "alertar-entregador":
            _, res = _chamar_api(
                base_url,
                api_key,
                "POST",
                "/api/v1/despacho/alertas/enviar",
                {
                    "destino": "entregador",
                    "entregador_id": args.entregador_id,
                    "titulo": args.titulo,
                    "mensagem": args.mensagem,
                    "nivel": args.nivel,
                },
            )
            print(json.dumps(res, ensure_ascii=False))
            return 0

        if args.comando == "confirmar-alerta":
            _, res = _chamar_api(
                base_url,
                api_key,
                "POST",
                f"/api/v1/despacho/alertas/{args.alerta_id}/confirmar",
                {},
            )
            print(json.dumps(res, ensure_ascii=False))
            return 0

        if args.comando == "logs-ponte":
            qs: dict[str, str] = {"limite": str(max(1, min(100, int(args.limite or 20))))}
            if args.canal:
                qs["canal"] = args.canal
            _, res = _chamar_api(
                base_url,
                api_key,
                "GET",
                f"/api/v1/atendimento/agente/ponte-logs?{urllib.parse.urlencode(qs)}",
            )
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                logs = (res or {}).get("logs") or [] if isinstance(res, dict) else []
                if not logs:
                    print("Nenhum log de erro registrado para a ponte.")
                else:
                    for item in logs:
                        ped = f" #{item['codigo_pedido_externo']}" if item.get("codigo_pedido_externo") else ""
                        det = f" | {item['detalhe']}" if item.get("detalhe") else ""
                        print(f"[{item['id']}] {item['criado_em']} | {item['canal']}{ped} [{item['nivel']}] {item['evento']}{det}")
            return 0
    except Exception as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
