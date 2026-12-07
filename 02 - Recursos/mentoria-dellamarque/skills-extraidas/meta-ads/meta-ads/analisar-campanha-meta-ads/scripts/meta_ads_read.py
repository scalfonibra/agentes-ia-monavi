#!/usr/bin/env python3
"""Cliente de leitura portável para a Meta Marketing API.

Usa apenas a biblioteca padrão. O token viaja no header Authorization e nunca é
impresso. Toda saída funcional é JSON em stdout; erros também saem como JSON em
stderr para que agentes diferentes consigam tratar o mesmo contrato.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping


DEFAULT_VERSION = "v25.0"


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
        raw = self.ad_account_id.strip()
        return raw if raw.startswith("act_") else f"act_{raw}"


def load_config(environ: Mapping[str, str] | None = None) -> Config:
    env = environ or os.environ
    file_data: dict[str, Any] = {}
    config_path = env.get("META_ADS_CONFIG", "").strip()
    if config_path:
        path = Path(config_path).expanduser()
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise MetaAdsError("CONFIG_ERROR", f"Não consegui ler META_ADS_CONFIG: {exc}") from exc
        if not isinstance(loaded, dict):
            raise MetaAdsError("CONFIG_ERROR", "META_ADS_CONFIG precisa conter um objeto JSON")
        file_data = loaded

    token = env.get("META_ADS_ACCESS_TOKEN") or file_data.get("access_token")
    account = env.get("META_ADS_ACCOUNT_ID") or file_data.get("ad_account_id")
    version = env.get("META_GRAPH_API_VERSION") or file_data.get("api_version") or DEFAULT_VERSION
    if not token:
        raise MetaAdsError("CONFIG_ERROR", "Falta META_ADS_ACCESS_TOKEN ou access_token no config")
    if not account:
        raise MetaAdsError("CONFIG_ERROR", "Falta META_ADS_ACCOUNT_ID ou ad_account_id no config")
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

    def get(self, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        query = _encode_params(params or {})
        url = f"{self.base}/{path.lstrip('/')}"
        if query:
            url = f"{url}?{query}"
        request = urllib.request.Request(
            url,
            headers={"Authorization": f"Bearer {self.config.access_token}", "Accept": "application/json"},
            method="GET",
        )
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
        if isinstance(payload, dict) and payload.get("error"):
            raise _graph_error(payload["error"])
        if not isinstance(payload, dict):
            raise MetaAdsError("RESPONSE_ERROR", "A Meta retornou um formato inesperado")
        return payload

    def get_all(self, path: str, params: Mapping[str, Any] | None = None) -> list[dict[str, Any]]:
        current = dict(params or {})
        rows: list[dict[str, Any]] = []
        seen_after: set[str] = set()
        while True:
            payload = self.get(path, current)
            data = payload.get("data", [])
            if isinstance(data, list):
                rows.extend(item for item in data if isinstance(item, dict))
            paging = payload.get("paging") if isinstance(payload.get("paging"), dict) else {}
            cursors = paging.get("cursors") if isinstance(paging.get("cursors"), dict) else {}
            after = cursors.get("after")
            if not paging.get("next") or not after or after in seen_after:
                break
            seen_after.add(str(after))
            current["after"] = after
        return rows


def _encode_params(params: Mapping[str, Any]) -> str:
    encoded: dict[str, str] = {}
    for key, value in params.items():
        if value is None or value == "":
            continue
        if isinstance(value, (dict, list, tuple)):
            encoded[key] = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        else:
            encoded[key] = str(value)
    return urllib.parse.urlencode(encoded)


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


def action_map(value: Any) -> dict[str, float]:
    result: dict[str, float] = {}
    if not isinstance(value, list):
        return result
    for item in value:
        if not isinstance(item, dict) or not item.get("action_type"):
            continue
        try:
            result[str(item["action_type"])] = float(item.get("value") or 0)
        except (TypeError, ValueError):
            result[str(item["action_type"])] = 0.0
    return result


def normalize_insight(row: Mapping[str, Any]) -> dict[str, Any]:
    normalized = dict(row)
    normalized["_normalized"] = {
        "actions": action_map(row.get("actions")),
        "action_values": action_map(row.get("action_values")),
        "cost_per_action": action_map(row.get("cost_per_action_type")),
        "purchase_roas": action_map(row.get("purchase_roas")),
        "website_purchase_roas": action_map(row.get("website_purchase_roas")),
    }
    return normalized


ACCOUNT_FIELDS = (
    "id,name,account_status,disable_reason,currency,timezone_name,timezone_offset_hours_utc,"
    "amount_spent,spend_cap,balance,funding_source_details"
)
CAMPAIGN_FIELDS = "id,name,objective,status,effective_status,daily_budget,lifetime_budget,buying_type,created_time,updated_time"
ADSET_FIELDS = (
    "id,name,campaign_id,status,effective_status,daily_budget,lifetime_budget,optimization_goal,"
    "billing_event,bid_strategy,bid_amount,start_time,end_time,attribution_spec,promoted_object,targeting"
)
AD_FIELDS = "id,name,adset_id,campaign_id,status,effective_status,creative{id,name},created_time,updated_time"
INSIGHT_FIELDS = (
    "account_id,account_name,campaign_id,campaign_name,adset_id,adset_name,ad_id,ad_name,date_start,date_stop,"
    "spend,reach,impressions,frequency,clicks,unique_clicks,ctr,cpc,cpm,inline_link_clicks,"
    "inline_link_click_ctr,outbound_clicks,outbound_clicks_ctr,cost_per_outbound_click,actions,"
    "action_values,cost_per_action_type,purchase_roas,website_purchase_roas,attribution_setting"
)


def command_check(client: GraphClient) -> dict[str, Any]:
    identity = client.get("me", {"fields": "id,name"})
    permissions_payload = client.get("me/permissions")
    permissions = {
        str(row.get("permission")): row.get("status")
        for row in permissions_payload.get("data", [])
        if isinstance(row, dict) and row.get("permission")
    }
    if not any(permissions.get(name) == "granted" for name in ("ads_read", "ads_management")):
        raise MetaAdsError(
            "PERMISSION_ERROR",
            "O token não possui ads_read nem ads_management concedida",
            permissions=permissions,
        )
    account = client.get(client.config.account_path, {"fields": ACCOUNT_FIELDS})
    return {
        "ok": True,
        "api_version": client.config.api_version,
        "identity": identity,
        "permissions": permissions,
        "account": account,
    }


def command_list(client: GraphClient, level: str, parent_id: str | None) -> dict[str, Any]:
    if level == "campaign":
        path, fields = f"{client.config.account_path}/campaigns", CAMPAIGN_FIELDS
    elif level == "adset":
        path, fields = f"{parent_id or client.config.account_path}/adsets", ADSET_FIELDS
    else:
        path, fields = f"{parent_id or client.config.account_path}/ads", AD_FIELDS
    data = client.get_all(path, {"fields": fields, "limit": 100})
    return {"ok": True, "level": level, "count": len(data), "data": data}


def insight_params(args: argparse.Namespace) -> dict[str, Any]:
    params: dict[str, Any] = {"fields": args.fields or INSIGHT_FIELDS, "limit": 100}
    if args.since or args.until:
        if not (args.since and args.until):
            raise MetaAdsError("INPUT_ERROR", "Use --since e --until juntos")
        params["time_range"] = {"since": args.since, "until": args.until}
    else:
        params["date_preset"] = args.date_preset
    if args.time_increment:
        params["time_increment"] = args.time_increment
    if args.breakdowns:
        params["breakdowns"] = args.breakdowns
    return params


def command_insights(client: GraphClient, args: argparse.Namespace, snapshot: bool = False) -> dict[str, Any]:
    params = insight_params(args)
    if snapshot:
        params["level"] = args.level
        path = f"{client.config.account_path}/insights"
    else:
        path = f"{args.id}/insights"
    data = [normalize_insight(item) for item in client.get_all(path, params)]
    return {"ok": True, "level": getattr(args, "level", None), "count": len(data), "data": data}


def command_details(client: GraphClient, object_id: str, object_type: str) -> dict[str, Any]:
    fields = {"account": ACCOUNT_FIELDS, "campaign": CAMPAIGN_FIELDS, "adset": ADSET_FIELDS, "ad": AD_FIELDS}[object_type]
    resolved = client.config.account_path if object_type == "account" and object_id == "account" else object_id
    return {"ok": True, "type": object_type, "data": client.get(resolved, {"fields": fields})}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Leitura segura da Meta Marketing API")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")

    list_parser = sub.add_parser("list")
    list_parser.add_argument("--level", choices=("campaign", "adset", "ad"), required=True)
    list_parser.add_argument("--parent-id")

    details = sub.add_parser("details")
    details.add_argument("--id", required=True)
    details.add_argument("--type", choices=("account", "campaign", "adset", "ad"), required=True)

    for name in ("insights", "snapshot"):
        insight = sub.add_parser(name)
        if name == "insights":
            insight.add_argument("--id", required=True)
        else:
            insight.add_argument("--level", choices=("account", "campaign", "adset", "ad"), required=True)
        insight.add_argument("--date-preset", default="last_7d")
        insight.add_argument("--since")
        insight.add_argument("--until")
        insight.add_argument("--time-increment")
        insight.add_argument("--breakdowns")
        insight.add_argument("--fields")
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        client = GraphClient(load_config())
        if args.command == "check":
            result = command_check(client)
        elif args.command == "list":
            result = command_list(client, args.level, args.parent_id)
        elif args.command == "details":
            result = command_details(client, args.id, args.type)
        elif args.command == "insights":
            result = command_insights(client, args)
        else:
            result = command_insights(client, args, snapshot=True)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except MetaAdsError as exc:
        print(json.dumps(exc.as_dict(), ensure_ascii=False, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
