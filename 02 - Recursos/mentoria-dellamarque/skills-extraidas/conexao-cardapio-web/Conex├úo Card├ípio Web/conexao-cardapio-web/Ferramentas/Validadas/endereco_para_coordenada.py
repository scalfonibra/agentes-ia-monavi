"""
Ferramenta: Endereço (texto) → coordenada + CEP, ancorado na LOJA.

Resolve lat/long e CEP de um endereço em texto usando o Google Geocoding API,
ancorando a busca na PRÓPRIA LOJA (puxada do cadastro via GET /merchant):
  - um raio em volta da coordenada da loja  (parâmetro `bounds`)
  - a cidade/UF da loja                      (parâmetro `components`)

Isso desambigua ruas homônimas ("Rua XV existe em mil cidades") SEM hardcode de
cidade — funciona pra qualquer estabelecimento Cardápio Web, é só trocar o token
no .env. Devolve o endereço normalizado pra o agente confirmar com o cliente.

Validado contra gabarito real de Cruz Alta (2026-06-01): precisão de 0 a 48 m.
Motor: Google Geocoding API (GOOGLE_MAPS_API_KEY no .env). Modular — trocar de
motor é só reimplementar geocodificar().

Uso:
  python endereco_para_coordenada.py "Rua Mariz e Barros, 1201"
  python endereco_para_coordenada.py "Rua X, 100" --raio-km 15 --json
"""

import argparse
import json
import math
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

_PASTA = Path(__file__).resolve().parent
while not (_PASTA / "Configurações").exists():
    if _PASTA == _PASTA.parent:
        raise RuntimeError("Pasta Configurações não encontrada")
    _PASTA = _PASTA.parent
sys.path.insert(0, str(_PASTA / "Configurações"))
load_dotenv(_PASTA / "Configurações" / ".env")

from conexao import ConexaoCardapioWeb  # noqa: E402


def get_ancora_loja(ambiente="producao", cliente=None):
    """Puxa a âncora (coordenada + cidade/UF) do cadastro da loja autenticada."""
    m = ConexaoCardapioWeb(ambiente=ambiente, cliente=cliente).get("/api/partner/v1/merchant")
    a = m.get("address") or {}
    if not a.get("latitude") or not a.get("longitude"):
        raise RuntimeError("Cadastro da loja não tem coordenada (latitude/longitude).")
    return {
        "nome": m.get("name"),
        "city": a.get("city"), "state": a.get("state"), "country": "BR",
        "latitude": float(a["latitude"]), "longitude": float(a["longitude"]),
    }


def _comp(comps, *tipos, field="long_name"):
    for t in tipos:
        for c in comps:
            if t in c.get("types", []):
                return c.get(field)
    return None


def geocodificar(endereco, ancora=None, ambiente="producao", raio_km=12, cliente=None):
    """
    Endereço em texto -> dict com coordenada, CEP e componentes desmembrados.
    Ancora a busca na loja: bounds (raio) + components (cidade/UF da loja).
    Passe `ancora` pronta (de get_ancora_loja) pra evitar puxar o merchant toda vez.
    """
    key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not key:
        raise RuntimeError("GOOGLE_MAPS_API_KEY ausente no .env.")
    if ancora is None:
        ancora = get_ancora_loja(ambiente, cliente)

    lat0, lng0 = ancora["latitude"], ancora["longitude"]
    dlat = raio_km / 111.0
    dlng = raio_km / (111.0 * max(math.cos(math.radians(lat0)), 0.1))
    bounds = f"{lat0 - dlat},{lng0 - dlng}|{lat0 + dlat},{lng0 + dlng}"
    components = f"country:{ancora['country']}"
    if ancora.get("city"):
        components += f"|locality:{ancora['city']}"
    if ancora.get("state"):
        components += f"|administrative_area:{ancora['state']}"

    r = requests.get("https://maps.googleapis.com/maps/api/geocode/json", params={
        "address": endereco, "bounds": bounds, "components": components,
        "region": ancora["country"].lower(), "key": key,
    }, timeout=30)
    j = r.json()
    if j.get("status") != "OK":
        raise RuntimeError(f"Geocoding falhou: {j.get('status')} — {j.get('error_message', '')}")

    res = j["results"][0]
    loc = res["geometry"]["location"]
    comps = res.get("address_components", [])
    cep = (_comp(comps, "postal_code") or "").replace("-", "").replace(".", "").strip()

    return {
        "latitude": loc["lat"],
        "longitude": loc["lng"],
        "postal_code": cep or None,
        "street": _comp(comps, "route"),
        "number": _comp(comps, "street_number"),
        "neighborhood": _comp(comps, "sublocality_level_1", "sublocality", "neighborhood"),
        "city": _comp(comps, "administrative_area_level_2", "locality"),
        "state": _comp(comps, "administrative_area_level_1", field="short_name"),
        "formatted_address": res.get("formatted_address"),
        "confianca": res["geometry"].get("location_type"),
        "match_parcial": res.get("partial_match", False),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Endereço -> coordenada + CEP (âncora na loja)")
    ap.add_argument("endereco", help="Endereço em texto (ex: 'Rua X, 100')")
    ap.add_argument("--ambiente", default="producao", help="sandbox ou producao")
    ap.add_argument("--raio-km", type=float, default=12, help="Raio da âncora em volta da loja")
    ap.add_argument("--cliente", default=None, help="Nome do cliente em clientes.json (default: _default)")
    ap.add_argument("--json", action="store_true", help="Só o JSON cru")
    args = ap.parse_args()

    try:
        ancora = get_ancora_loja(args.ambiente, args.cliente)
        d = geocodificar(args.endereco, ancora=ancora, raio_km=args.raio_km)
        if args.json:
            print(json.dumps(d, ensure_ascii=False, indent=2))
        else:
            print(f"\n🏪 Âncora: {ancora['nome']} ({ancora['city']}/{ancora['state']}) "
                  f"@ {ancora['latitude']:.4f},{ancora['longitude']:.4f}  · raio {args.raio_km}km")
            alerta = ""
            if d["match_parcial"] or d["confianca"] != "ROOFTOP":
                alerta = "  ⚠️ confirme com atenção (match parcial / ponto aproximado)"
            print(f"📍 {d['formatted_address']}{alerta}")
            print(f"    coordenada: {d['latitude']}, {d['longitude']}  ({d['confianca']})")
            print(f"    CEP:        {d['postal_code']}")
            print(f"    rua:        {d['street']}, {d['number']}  ·  {d['neighborhood']}  ·  {d['city']}/{d['state']}\n")
    except Exception as e:
        print(f"❌ {e}")
        sys.exit(1)
