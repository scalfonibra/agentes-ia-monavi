#!/usr/bin/env python3
"""Gateway seguro e portável de escrita para Meta Marketing API.

Por padrão, comandos de mutação apenas simulam. Escrita real exige --execute;
ativação e orçamento exigem confirmações adicionais. Não há operação DELETE nem
update de conteúdo de criativo.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping


DEFAULT_VERSION = "v25.0"
BUDGET_FIELDS = {"daily_budget", "lifetime_budget", "daily_min_spend_target", "lifetime_min_spend_target"}
VALID_OBJECTIVES = {
    "OUTCOME_AWARENESS", "OUTCOME_TRAFFIC", "OUTCOME_ENGAGEMENT",
    "OUTCOME_LEADS", "OUTCOME_SALES", "OUTCOME_APP_PROMOTION",
}

CREATE_FIELDS = {
    "campaign": {
        "name", "objective", "status", "special_ad_categories", "daily_budget", "lifetime_budget",
        "bid_strategy", "is_adset_budget_sharing_enabled", "buying_type",
    },
    "adset": {
        "name", "campaign_id", "status", "daily_budget", "lifetime_budget", "billing_event",
        "optimization_goal", "bid_strategy", "bid_amount", "promoted_object", "targeting",
        "attribution_spec", "start_time", "end_time", "pacing_type", "adset_schedule",
        "daily_min_spend_target", "lifetime_min_spend_target", "destination_type",
    },
    "creative": {
        "name", "object_story_spec", "object_story_id", "source_instagram_media_id",
        "instagram_user_id", "call_to_action", "link_url", "url_tags", "asset_feed_spec",
        "degrees_of_freedom_spec",
    },
    "ad": {"name", "adset_id", "creative", "status", "tracking_specs"},
}

UPDATE_FIELDS = {
    "campaign": {"name", "status", "daily_budget", "lifetime_budget", "bid_strategy", "is_adset_budget_sharing_enabled"},
    "adset": {
        "name", "status", "daily_budget", "lifetime_budget", "billing_event", "optimization_goal",
        "bid_strategy", "bid_amount", "promoted_object", "targeting", "start_time", "end_time",
        "pacing_type", "adset_schedule", "daily_min_spend_target", "lifetime_min_spend_target",
        "destination_type",
    },
    "ad": {"name", "status", "creative", "tracking_specs"},
}

DETAIL_FIELDS = {
    "account": "id,name,account_status,disable_reason,currency,timezone_name,amount_spent,spend_cap,balance,funding_source_details",
    "campaign": "id,name,objective,status,effective_status,daily_budget,lifetime_budget,bid_strategy,is_adset_budget_sharing_enabled,created_time,updated_time",
    "adset": "id,name,campaign_id,status,effective_status,daily_budget,lifetime_budget,billing_event,optimization_goal,bid_strategy,bid_amount,promoted_object,targeting,attribution_spec,start_time,end_time,destination_type,pacing_type,adset_schedule",
    "ad": "id,name,campaign_id,adset_id,status,effective_status,creative{id,name},tracking_specs,created_time,updated_time",
    "creative": "id,name,object_story_spec,object_story_id,source_instagram_media_id,effective_object_story_id,url_tags,asset_feed_spec",
}

ASSET_QUERIES = {
    "pages": (
        "me/accounts",
        "id,name,instagram_business_account{id,username,name}",
    ),
    "pixels": (
        "{account}/adspixels",
        "id,name,last_fired_time,is_unavailable",
    ),
    "audiences": (
        "{account}/customaudiences",
        "id,name,subtype,operation_status,approximate_count_lower_bound,approximate_count_upper_bound",
    ),
}


class MetaAdsError(RuntimeError):
    def __init__(self, kind: str, message: str, **details: Any) -> None:
        super().__init__(message)
        self.kind = kind
        self.message = message
        self.details = details

    def as_dict(self) -> dict[str, Any]:
        return {"ok": False, "error": {"kind": self.kind, "message": self.message, **self.details}}


@dataclass(frozen=True)
class Config:
    access_token: str
    ad_account_id: str
    api_version: str = DEFAULT_VERSION

    @property
    def account_path(self) -> str:
        return self.ad_account_id if self.ad_account_id.startswith("act_") else f"act_{self.ad_account_id}"


def load_config(environ: Mapping[str, str] | None = None) -> Config:
    env = environ or os.environ
    data: dict[str, Any] = {}
    config_path = env.get("META_ADS_CONFIG", "").strip()
    if config_path:
        try:
            loaded = json.loads(Path(config_path).expanduser().read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise MetaAdsError("CONFIG_ERROR", f"Não consegui ler META_ADS_CONFIG: {exc}") from exc
        if not isinstance(loaded, dict):
            raise MetaAdsError("CONFIG_ERROR", "META_ADS_CONFIG precisa conter um objeto JSON")
        data = loaded
    token = env.get("META_ADS_ACCESS_TOKEN") or data.get("access_token")
    account = env.get("META_ADS_ACCOUNT_ID") or data.get("ad_account_id")
    version = env.get("META_GRAPH_API_VERSION") or data.get("api_version") or DEFAULT_VERSION
    if not token or not account:
        raise MetaAdsError("CONFIG_ERROR", "Faltam token e/ou ad_account_id da conexão Meta Ads")
    if not str(version).startswith("v"):
        raise MetaAdsError("CONFIG_ERROR", "api_version deve ter formato vNN.N")
    return Config(str(token), str(account), str(version))


class GraphClient:
    def __init__(
        self,
        config: Config,
        opener: Callable[..., Any] = urllib.request.urlopen,
        timeout: int = 45,
    ) -> None:
        self.config = config
        self.opener = opener
        self.timeout = timeout
        self.base = f"https://graph.facebook.com/{config.api_version}"

    def _request(self, request: urllib.request.Request) -> dict[str, Any]:
        try:
            with self.opener(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise _http_error(exc.code, body) from exc
        except urllib.error.URLError as exc:
            raise MetaAdsError("NETWORK_ERROR", str(exc.reason)) from exc
        except json.JSONDecodeError as exc:
            raise MetaAdsError("RESPONSE_ERROR", "A Meta retornou conteúdo que não é JSON") from exc
        if isinstance(payload, dict) and isinstance(payload.get("error"), dict):
            raise _graph_error(payload["error"])
        if not isinstance(payload, dict):
            raise MetaAdsError("RESPONSE_ERROR", "Resposta inesperada da Meta")
        return payload

    def get(self, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        query = _encode(params or {})
        url = f"{self.base}/{path.lstrip('/')}" + (f"?{query}" if query else "")
        request = urllib.request.Request(url, headers=self._headers(), method="GET")
        return self._request(request)

    def get_all(self, path: str, params: Mapping[str, Any] | None = None) -> list[dict[str, Any]]:
        current = dict(params or {})
        output: list[dict[str, Any]] = []
        seen: set[str] = set()
        while True:
            payload = self.get(path, current)
            output.extend(item for item in payload.get("data", []) if isinstance(item, dict))
            paging = payload.get("paging") if isinstance(payload.get("paging"), dict) else {}
            cursors = paging.get("cursors") if isinstance(paging.get("cursors"), dict) else {}
            after = cursors.get("after")
            if not paging.get("next") or not after or str(after) in seen:
                return output
            seen.add(str(after))
            current["after"] = after

    def post(self, path: str, payload: Mapping[str, Any], api_version: str | None = None) -> dict[str, Any]:
        data = _encode(payload).encode("utf-8")
        base = f"https://graph.facebook.com/{api_version}" if api_version else self.base
        request = urllib.request.Request(
            f"{base}/{path.lstrip('/')}",
            data=data,
            headers={**self._headers(), "Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        return self._request(request)

    def upload_image(self, path: Path) -> dict[str, Any]:
        boundary = f"----MetaAds{secrets.token_hex(12)}"
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        body = _multipart_file(boundary, "filename", path.name, mime, path.read_bytes())
        request = urllib.request.Request(
            f"{self.base}/{self.config.account_path}/adimages",
            data=body,
            headers={**self._headers(), "Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        return self._request(request)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.config.access_token}", "Accept": "application/json"}


def _encode(values: Mapping[str, Any]) -> str:
    encoded: dict[str, str] = {}
    for key, value in values.items():
        if value is None:
            continue
        encoded[key] = (
            json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            if isinstance(value, (dict, list, tuple, bool))
            else str(value)
        )
    return urllib.parse.urlencode(encoded)


def _multipart_file(boundary: str, field: str, filename: str, mime: str, content: bytes) -> bytes:
    prefix = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{field}"; filename="{filename}"\r\n'
        f"Content-Type: {mime}\r\n\r\n"
    ).encode("utf-8")
    return prefix + content + f"\r\n--{boundary}--\r\n".encode("utf-8")


def _graph_error(error: Mapping[str, Any]) -> MetaAdsError:
    return MetaAdsError(
        "GRAPH_API_ERROR",
        str(error.get("message") or "Erro da Meta Graph API"),
        code=error.get("code"),
        subcode=error.get("error_subcode"),
        type=error.get("type"),
        user_message=error.get("error_user_msg"),
        trace_id=error.get("fbtrace_id"),
    )


def _http_error(status: int, body: str) -> MetaAdsError:
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return MetaAdsError("HTTP_ERROR", f"HTTP {status}", status=status)
    if isinstance(payload, dict) and isinstance(payload.get("error"), dict):
        return _graph_error(payload["error"])
    return MetaAdsError("HTTP_ERROR", f"HTTP {status}", status=status)


def read_json(path: str) -> dict[str, Any]:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MetaAdsError("INPUT_ERROR", f"Não consegui ler {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise MetaAdsError("INPUT_ERROR", f"{path} precisa conter um objeto JSON")
    return payload


def validate_fields(kind: str, payload: Mapping[str, Any], allowed: Mapping[str, set[str]]) -> dict[str, Any]:
    unknown = sorted(set(payload) - allowed[kind])
    if unknown:
        raise MetaAdsError("INPUT_ERROR", f"Campos não permitidos para {kind}: {', '.join(unknown)}")
    return dict(payload)


def validate_create(kind: str, payload: Mapping[str, Any]) -> dict[str, Any]:
    clean = validate_fields(kind, payload, CREATE_FIELDS)
    required = {
        "campaign": {"name", "objective", "special_ad_categories"},
        "adset": {"name", "campaign_id", "billing_event", "optimization_goal"},
        "creative": {"name"},
        "ad": {"name", "adset_id", "creative"},
    }[kind]
    missing = sorted(
        field for field in required
        if field not in clean or clean[field] is None or clean[field] == ""
    )
    if missing:
        raise MetaAdsError("INPUT_ERROR", f"Campos obrigatórios ausentes em {kind}: {', '.join(missing)}")
    if kind in {"campaign", "adset", "ad"}:
        clean["status"] = "PAUSED"
    _validate_budget_values(clean)
    if kind == "campaign" and clean.get("daily_budget") and clean.get("lifetime_budget"):
        raise MetaAdsError("INPUT_ERROR", "Use daily_budget ou lifetime_budget, não os dois")
    if kind == "campaign" and clean.get("objective") not in VALID_OBJECTIVES:
        raise MetaAdsError("INPUT_ERROR", "Objetivo de campanha inválido para ODAX")
    if kind == "adset":
        targeting = clean.get("targeting")
        if isinstance(targeting, dict):
            automation = targeting.get("targeting_automation")
            if isinstance(automation, dict) and automation.get("advantage_audience") == 1:
                if int(targeting.get("age_max") or 0) != 65:
                    raise MetaAdsError("SAFETY_ERROR", "Advantage+ exige age_max=65")
            if "reels" in targeting.get("facebook_positions", []):
                raise MetaAdsError("SAFETY_ERROR", "reels não é posição válida em facebook_positions")
    if kind == "creative":
        sources = [
            name for name in ("object_story_spec", "object_story_id", "source_instagram_media_id", "asset_feed_spec")
            if clean.get(name)
        ]
        if len(sources) != 1:
            raise MetaAdsError("SAFETY_ERROR", "Criativo exige exatamente uma fonte de conteúdo")
    return clean


def validate_update(
    kind: str,
    changes: Mapping[str, Any],
    confirm_activation: bool,
    confirm_budget: bool,
) -> dict[str, Any]:
    clean = validate_fields(kind, changes, UPDATE_FIELDS)
    if not clean:
        raise MetaAdsError("INPUT_ERROR", "Nenhuma mudança foi informada")
    if "status" in clean and str(clean["status"]).upper() not in {"ACTIVE", "PAUSED"}:
        raise MetaAdsError("SAFETY_ERROR", "Esta skill só permite status ACTIVE ou PAUSED")
    if str(clean.get("status", "")).upper() == "ACTIVE" and not confirm_activation:
        raise MetaAdsError("SAFETY_ERROR", "Ativação exige --confirm-activation")
    if BUDGET_FIELDS.intersection(clean) and not confirm_budget:
        raise MetaAdsError("SAFETY_ERROR", "Mudança de orçamento exige --confirm-budget-change")
    _validate_budget_values(clean)
    if kind == "ad" and "tracking_specs" in clean and len(clean) != 1:
        raise MetaAdsError("SAFETY_ERROR", "Aplique tracking_specs em uma chamada isolada")
    if kind == "adset" and isinstance(clean.get("targeting"), dict):
        targeting = clean["targeting"]
        automation = targeting.get("targeting_automation")
        if isinstance(automation, dict) and automation.get("advantage_audience") == 1:
            if int(targeting.get("age_max") or 0) != 65:
                raise MetaAdsError("SAFETY_ERROR", "Advantage+ exige age_max=65")
        if "reels" in targeting.get("facebook_positions", []):
            raise MetaAdsError("SAFETY_ERROR", "reels não é posição válida em facebook_positions")
    return clean


def _validate_budget_values(payload: Mapping[str, Any]) -> None:
    for field in BUDGET_FIELDS.intersection(payload):
        value = payload[field]
        try:
            parsed = int(value)
        except (TypeError, ValueError) as exc:
            raise MetaAdsError("INPUT_ERROR", f"{field} precisa ser inteiro na unidade mínima da moeda") from exc
        if parsed <= 0:
            raise MetaAdsError("INPUT_ERROR", f"{field} precisa ser maior que zero")


def section_from_plan(plan: Mapping[str, Any], kind: str) -> dict[str, Any]:
    section = plan.get(kind)
    if not isinstance(section, dict):
        raise MetaAdsError("INPUT_ERROR", f"Plano não possui seção {kind}")
    return section


def dry_run(operation: str, endpoint: str, payload: Mapping[str, Any], **extra: Any) -> dict[str, Any]:
    return {
        "ok": True,
        "dry_run": True,
        "operation": operation,
        "method": "POST",
        "endpoint": endpoint,
        "payload": payload,
        **extra,
    }


def command_check(client: GraphClient) -> dict[str, Any]:
    identity = client.get("me", {"fields": "id,name"})
    permissions_payload = client.get("me/permissions")
    permissions = {
        str(row.get("permission")): row.get("status")
        for row in permissions_payload.get("data", [])
        if isinstance(row, dict) and row.get("permission")
    }
    if permissions.get("ads_management") != "granted":
        raise MetaAdsError("PERMISSION_ERROR", "O token não possui ads_management concedida", permissions=permissions)
    account = client.get(client.config.account_path, {"fields": DETAIL_FIELDS["account"]})
    return {"ok": True, "api_version": client.config.api_version, "identity": identity, "permissions": permissions, "account": account}


def command_list(client: GraphClient, level: str) -> dict[str, Any]:
    plural = {"campaign": "campaigns", "adset": "adsets", "ad": "ads"}[level]
    fields = DETAIL_FIELDS[level]
    data = client.get_all(f"{client.config.account_path}/{plural}", {"fields": fields, "limit": 100})
    return {"ok": True, "level": level, "count": len(data), "data": data}


def command_assets(client: GraphClient, asset_type: str) -> dict[str, Any]:
    path_template, fields = ASSET_QUERIES[asset_type]
    path = path_template.format(account=client.config.account_path)
    data = client.get_all(path, {"fields": fields, "limit": 100})
    return {"ok": True, "asset_type": asset_type, "count": len(data), "data": data}


def create_operation(client: GraphClient, args: argparse.Namespace, kind: str) -> dict[str, Any]:
    plan = read_json(args.plan)
    payload = validate_create(kind, section_from_plan(plan, kind))
    endpoint = f"{client.config.account_path}/{ {'campaign':'campaigns','adset':'adsets','creative':'adcreatives','ad':'ads'}[kind] }"
    if not args.execute:
        return dry_run(f"create-{kind}", endpoint, payload, forced_status="PAUSED" if kind != "creative" else None)
    return {"ok": True, "dry_run": False, "operation": f"create-{kind}", "response": client.post(endpoint, payload)}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Escrita segura na Meta Marketing API")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")

    list_parser = sub.add_parser("list")
    list_parser.add_argument("--level", choices=("campaign", "adset", "ad"), required=True)

    assets = sub.add_parser("assets")
    assets.add_argument("--type", choices=tuple(ASSET_QUERIES), required=True)

    details = sub.add_parser("details")
    details.add_argument("--type", choices=tuple(DETAIL_FIELDS), required=True)
    details.add_argument("--id", required=True)

    for command in ("create-campaign", "create-adset", "create-creative", "create-ad"):
        create = sub.add_parser(command)
        create.add_argument("--plan", required=True)
        create.add_argument("--execute", action="store_true")

    upload = sub.add_parser("upload-image")
    upload.add_argument("--file", required=True)
    upload.add_argument("--execute", action="store_true")

    update = sub.add_parser("update")
    update.add_argument("--type", choices=("campaign", "adset", "ad"), required=True)
    update.add_argument("--id", required=True)
    update.add_argument("--changes", required=True)
    update.add_argument("--execute", action="store_true")
    update.add_argument("--confirm-activation", action="store_true")
    update.add_argument("--confirm-budget-change", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        client = GraphClient(load_config())
        if args.command == "check":
            result = command_check(client)
        elif args.command == "list":
            result = command_list(client, args.level)
        elif args.command == "assets":
            result = command_assets(client, args.type)
        elif args.command == "details":
            object_id = client.config.account_path if args.type == "account" and args.id == "account" else args.id
            result = {"ok": True, "type": args.type, "data": client.get(object_id, {"fields": DETAIL_FIELDS[args.type]})}
        elif args.command.startswith("create-"):
            result = create_operation(client, args, args.command.removeprefix("create-"))
        elif args.command == "upload-image":
            path = Path(args.file).expanduser()
            if not path.is_file():
                raise MetaAdsError("INPUT_ERROR", f"Imagem não encontrada: {path}")
            endpoint = f"{client.config.account_path}/adimages"
            if not args.execute:
                result = dry_run("upload-image", endpoint, {"filename": path.name}, size_bytes=path.stat().st_size)
            else:
                result = {"ok": True, "dry_run": False, "operation": "upload-image", "response": client.upload_image(path)}
        else:
            changes = validate_update(
                args.type,
                read_json(args.changes),
                args.confirm_activation,
                args.confirm_budget_change,
            )
            if not args.execute:
                result = dry_run("update", args.id, changes, object_type=args.type)
            else:
                result = {
                    "ok": True,
                    "dry_run": False,
                    "operation": "update",
                    "api_version_used": client.config.api_version,
                    "response": client.post(args.id, changes),
                }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except MetaAdsError as exc:
        print(json.dumps(exc.as_dict(), ensure_ascii=False, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
