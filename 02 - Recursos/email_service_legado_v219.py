# -*- coding: utf-8 -*-
"""Serviço reutilizável de envio de e-mail (SMTP padrão / SSL / STARTTLS e Resend HTTP API).

Zero dependência externa (usa apenas a biblioteca padrão do Python).
Ordem de prioridade da configuração:
1. Variáveis de ambiente: SMTP_HOST, SMTP_PORT (default 587), SMTP_USER, SMTP_PASS,
   SMTP_FROM (default SMTP_USER), SMTP_TLS (1/0), SMTP_SSL (1/0) ou RESEND_API_KEY + EMAIL_FROM.
2. Arquivo JSON opcional <secrets_dir>/email_smtp.json (usando MONAVI_SECRETS_DIR ou APP_ROOT/.secrets),
   aceitando host, port, user, password, from, use_ssl, use_tls, resend_api_key.
Nunca expõe nem registra senhas, tokens ou chaves de API.
"""
from __future__ import annotations

from email.message import EmailMessage
import json
import os
from pathlib import Path
import re
import smtplib
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import db
from fichas_service import Erro

APP_ROOT = Path(__file__).resolve().parent.parent
_RE_EMAIL = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)
_RE_ANGULAR = re.compile(r"<([^<>]+)>")


def _extrair_endereco_puro(remetente: str | None) -> str:
    s = str(remetente or "").strip()
    if not s:
        return ""
    m = _RE_ANGULAR.search(s)
    if m:
        return m.group(1).strip()
    return s


def email_valido(email: str) -> bool:
    s = str(email or "").strip()
    if not s or len(s) > 254 or " " in s or ".." in s:
        return False
    return bool(_RE_EMAIL.match(s))


def mascarar_email(email: str) -> str:
    s = _extrair_endereco_puro(email)
    if not s or "@" not in s:
        return ""
    local, _, dominio = s.partition("@")
    local = local.strip()
    dominio = dominio.strip()
    if not local or not dominio:
        return ""
    prefixo = local[:2] if len(local) >= 2 else local[:1]
    return f"{prefixo}***@{dominio}"


def _parse_bool(valor, padrao: bool) -> bool:
    if valor is None or valor == "":
        return bool(padrao)
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, (int, float)):
        return int(valor) != 0
    s = str(valor).strip().lower()
    if s in ("1", "true", "sim", "yes", "on"):
        return True
    if s in ("0", "false", "nao", "não", "no", "off"):
        return False
    return bool(padrao)


def _parse_port(valor, padrao: int = 587) -> int:
    if valor is None or str(valor).strip() == "":
        return int(padrao)
    try:
        p = int(str(valor).strip())
        return p if 1 <= p <= 65535 else int(padrao)
    except (TypeError, ValueError):
        return int(padrao)


def _caminhos_json_email() -> list[Path]:
    caminhos: list[Path] = []
    try:
        caminhos.append(db.secrets_dir_atual() / "email_smtp.json")
    except Exception:
        pass
    env_sec = (os.environ.get("MONAVI_SECRETS_DIR") or "").strip()
    if env_sec:
        p_env = Path(env_sec) / "email_smtp.json"
        if p_env not in caminhos:
            caminhos.append(p_env)
    try:
        p_def = db.default_secrets_dir() / "email_smtp.json"
        if p_def not in caminhos:
            caminhos.append(p_def)
    except Exception:
        pass
    p_root = APP_ROOT / ".secrets" / "email_smtp.json"
    if p_root not in caminhos:
        caminhos.append(p_root)
    return caminhos


def _ler_json_email() -> dict:
    for cam in _caminhos_json_email():
        try:
            if cam.exists() and cam.is_file():
                bruto = cam.read_text(encoding="utf-8").strip()
                if not bruto:
                    continue
                dados = json.loads(bruto)
                if isinstance(dados, dict):
                    return dados
        except (OSError, ValueError, TypeError):
            continue
    return {}


def _carregar_config_email() -> dict:
    arq = _ler_json_email()

    env_host = (os.environ.get("SMTP_HOST") or "").strip()
    env_port = (os.environ.get("SMTP_PORT") or "").strip()
    env_user = (os.environ.get("SMTP_USER") or "").strip()
    env_pass = os.environ.get("SMTP_PASS")
    env_from = (os.environ.get("SMTP_FROM") or os.environ.get("EMAIL_FROM") or "").strip()
    env_tls = os.environ.get("SMTP_TLS")
    env_ssl = os.environ.get("SMTP_SSL")
    env_resend = (os.environ.get("RESEND_API_KEY") or "").strip()

    # 1. Prioridade: variáveis de ambiente (SMTP_HOST ou RESEND_API_KEY)
    if env_host:
        port = _parse_port(env_port or arq.get("port"), 587)
        user = env_user if "SMTP_USER" in os.environ else str(arq.get("user") or "").strip()
        password = (
            str(env_pass)
            if env_pass is not None
            else str(arq.get("password") or arq.get("pass") or "")
        )
        remetente = (
            env_from
            or user
            or str(arq.get("from") or arq.get("email_from") or "").strip()
        )
        use_ssl = _parse_bool(
            env_ssl if env_ssl is not None else arq.get("use_ssl"),
            port == 465,
        )
        use_tls = _parse_bool(
            env_tls if env_tls is not None else arq.get("use_tls"),
            not use_ssl,
        )
        rem_puro = _extrair_endereco_puro(remetente)
        cred_ok = (not user) or bool(password)
        cfg_ok = bool(env_host and port > 0 and rem_puro and cred_ok)
        return {
            "configurado": cfg_ok,
            "provedor": "smtp" if cfg_ok else None,
            "host": env_host if cfg_ok else None,
            "porta": port if cfg_ok else None,
            "user": user,
            "password": password,
            "remetente": remetente or rem_puro,
            "remetente_email": rem_puro,
            "use_ssl": use_ssl,
            "use_tls": use_tls,
            "resend_api_key": "",
        }

    if env_resend:
        remetente = (
            env_from
            or str(arq.get("from") or arq.get("email_from") or "").strip()
        )
        rem_puro = _extrair_endereco_puro(remetente)
        cfg_ok = bool(env_resend and rem_puro)
        return {
            "configurado": cfg_ok,
            "provedor": "resend" if cfg_ok else None,
            "host": "api.resend.com" if cfg_ok else None,
            "porta": 443 if cfg_ok else None,
            "user": "",
            "password": "",
            "remetente": remetente or rem_puro,
            "remetente_email": rem_puro,
            "use_ssl": True,
            "use_tls": True,
            "resend_api_key": env_resend,
        }

    # 2. Fallback: arquivo JSON opcional <secrets_dir>/email_smtp.json
    arq_host = str(arq.get("host") or "").strip()
    arq_resend = str(arq.get("resend_api_key") or "").strip()

    if arq_host:
        port = _parse_port(arq.get("port"), 587)
        user = str(arq.get("user") or "").strip()
        password = str(arq.get("password") or arq.get("pass") or "")
        remetente = (
            env_from
            or str(arq.get("from") or arq.get("email_from") or user or "").strip()
        )
        use_ssl = _parse_bool(arq.get("use_ssl"), port == 465)
        use_tls = _parse_bool(arq.get("use_tls"), not use_ssl)
        rem_puro = _extrair_endereco_puro(remetente)
        cred_ok = (not user) or bool(password)
        cfg_ok = bool(arq_host and port > 0 and rem_puro and cred_ok)
        return {
            "configurado": cfg_ok,
            "provedor": "smtp" if cfg_ok else None,
            "host": arq_host if cfg_ok else None,
            "porta": port if cfg_ok else None,
            "user": user,
            "password": password,
            "remetente": remetente or rem_puro,
            "remetente_email": rem_puro,
            "use_ssl": use_ssl,
            "use_tls": use_tls,
            "resend_api_key": "",
        }

    if arq_resend:
        remetente = (
            env_from
            or str(arq.get("from") or arq.get("email_from") or "").strip()
        )
        rem_puro = _extrair_endereco_puro(remetente)
        cfg_ok = bool(arq_resend and rem_puro)
        return {
            "configurado": cfg_ok,
            "provedor": "resend" if cfg_ok else None,
            "host": "api.resend.com" if cfg_ok else None,
            "porta": 443 if cfg_ok else None,
            "user": "",
            "password": "",
            "remetente": remetente or rem_puro,
            "remetente_email": rem_puro,
            "use_ssl": True,
            "use_tls": True,
            "resend_api_key": arq_resend,
        }

    return {
        "configurado": False,
        "provedor": None,
        "host": None,
        "porta": None,
        "user": "",
        "password": "",
        "remetente": "",
        "remetente_email": "",
        "use_ssl": False,
        "use_tls": True,
        "resend_api_key": "",
    }


def obter_status_email() -> dict:
    """Retorna o status seguro da configuração de envio de e-mail (sem senhas ou chaves)."""
    cfg = _carregar_config_email()
    if not cfg["configurado"]:
        return {
            "configurado": False,
            "provedor": None,
            "host": None,
            "porta": None,
            "remetente_mascarado": None,
        }
    return {
        "configurado": True,
        "provedor": cfg["provedor"],
        "host": cfg["host"],
        "porta": int(cfg["porta"]) if cfg["porta"] is not None else None,
        "remetente_mascarado": mascarar_email(cfg["remetente_email"]) or None,
    }


def enviar_email(
    para: str,
    assunto: str,
    texto: str,
    html: str | None = None,
) -> dict:
    """Envia um e-mail via SMTP ou Resend HTTP API conforme configuração do servidor."""
    dest = str(para or "").strip()
    if not email_valido(dest):
        raise Erro(400, "Informe um endereço de e-mail de destino válido.")

    cfg = _carregar_config_email()
    if not cfg["configurado"]:
        raise Erro(
            503,
            "O envio de e-mail ainda não está configurado no servidor. Peça ao administrador para configurar o envio de e-mail.",
        )

    assunto_limpo = " ".join(str(assunto or "").splitlines()).strip() or "Notificação"
    texto_corpo = str(texto or "")

    if cfg["provedor"] == "resend":
        payload: dict = {
            "from": cfg["remetente"],
            "to": [dest],
            "subject": assunto_limpo,
            "text": texto_corpo,
        }
        if html:
            payload["html"] = str(html)
        dados = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = Request(
            "https://api.resend.com/emails",
            data=dados,
            headers={
                "Authorization": f"Bearer {cfg['resend_api_key']}",
                "Content-Type": "application/json; charset=utf-8",
                "Accept": "application/json",
                "User-Agent": "GestaoCerta-EmailService/2.19",
            },
            method="POST",
        )
        try:
            with urlopen(req, timeout=15) as resp:
                status_http = getattr(resp, "status", 200)
                if status_http < 200 or status_http >= 300:
                    raise Erro(
                        502,
                        "O provedor de e-mail recusou o envio no momento. Tente novamente em instantes.",
                    )
        except Erro:
            raise
        except HTTPError as exc:
            raise Erro(
                502,
                f"Falha ao enviar e-mail pelo provedor HTTP (código {exc.code}). Verifique o remetente e a configuração do servidor.",
            ) from None
        except (URLError, OSError):
            raise Erro(
                502,
                "Não foi possível conectar ao provedor de e-mail. Verifique a conexão do servidor.",
            ) from None
        except Exception:
            raise Erro(
                502,
                "Erro inesperado ao processar o envio de e-mail.",
            ) from None

        return {
            "ok": True,
            "provedor": "resend",
            "email_mascarado": mascarar_email(dest),
        }

    # Provedor SMTP (padrão, SSL ou STARTTLS)
    msg = EmailMessage()
    msg["Subject"] = assunto_limpo
    msg["From"] = cfg["remetente"]
    msg["To"] = dest
    msg.set_content(texto_corpo)
    if html:
        msg.add_alternative(str(html), subtype="html")

    host = str(cfg["host"])
    port = int(cfg["porta"] or 587)
    use_ssl = bool(cfg["use_ssl"] or port == 465)
    use_tls = bool(cfg["use_tls"] and not use_ssl)
    user = str(cfg["user"] or "")
    password = str(cfg["password"] or "")

    try:
        if use_ssl:
            with smtplib.SMTP_SSL(host, port, timeout=15) as srv:
                srv.ehlo()
                if user and password:
                    srv.login(user, password)
                srv.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=15) as srv:
                srv.ehlo()
                if use_tls:
                    srv.starttls()
                    srv.ehlo()
                if user and password:
                    srv.login(user, password)
                srv.send_message(msg)
    except Erro:
        raise
    except smtplib.SMTPAuthenticationError:
        raise Erro(
            502,
            "Falha de autenticação no servidor de e-mail (SMTP). Verifique as credenciais configuradas no servidor.",
        ) from None
    except smtplib.SMTPRecipientsRefused:
        raise Erro(
            502,
            "O servidor de e-mail recusou o endereço de destino informado.",
        ) from None
    except (smtplib.SMTPException, OSError):
        raise Erro(
            502,
            "Não foi possível entregar o e-mail pelo servidor SMTP configurado. Verifique a conexão e tente novamente.",
        ) from None
    except Exception:
        raise Erro(
            502,
            "Erro ao enviar o e-mail pelo servidor configurado.",
        ) from None

    return {
        "ok": True,
        "provedor": "smtp",
        "email_mascarado": mascarar_email(dest),
    }
