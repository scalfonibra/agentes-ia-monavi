"""
Ferramenta: Criar pedido (RETIRADA ou ENTREGA) no Cardápio Web — Fase 2.

Endpoint: POST /api/partner/v1/orders  (dupla auth X-API-KEY + X-PARTNER-KEY)
Doc: Documentação/API Integradores - Criar Pedido.md

⚠️ A chave atual é de PRODUÇÃO. Criar pedido aqui é REAL (cai no painel do
   estabelecimento como `waiting_confirmation`). NÃO há sandbox funcional pra este
   endpoint. Por isso só ENVIA com --confirmar; sem ele, vira --dry-run.

Pensada pra um agente de atendimento: recebe ITENS, PAGAMENTO e (no delivery) o
CLIENTE + ENDEREÇO já geocodado. Calcula os totais sozinha, valida e envia.

Fluxo de delivery (decisão "b"): o agente roda `endereco_para_coordenada.py`,
CONFIRMA o endereço com o cliente, e passa aqui o delivery_address já resolvido
(com latitude/longitude). Esta ferramenta monta o `coordinates` aninhado da API.

JSON de entrada:
  {
    "order_type": "takeout" | "delivery",        // default takeout
    "items": [ {"name","quantity","unit_price", "options":[...]? , "item_id"? } ],
    "payments": [ {"payment_method_id", "total"?} ],   // total auto se 1 pagamento
    "observation"?, "display_id"?, "additional_fee"?, "discounts"?,

    // só delivery:
    "customer": {"phone", "name"?, "email"?, "document_number"?},
    "delivery_fee": 8.0,
    "delivery_address": {                         // formato do endereco_para_coordenada.py
      "street","number","neighborhood","city","state","postal_code",
      "latitude","longitude", "complement"?, "reference"?
    }
  }

Uso:
  python criar_pedido.py --exemplo takeout        # monta exemplo (dry-run)
  python criar_pedido.py --exemplo delivery
  python criar_pedido.py pedido.json --dry-run    # monta+valida, NÃO envia
  python criar_pedido.py pedido.json --confirmar  # cria de verdade (PRODUÇÃO real)
"""

import argparse
import json
import re
import sys
import uuid
from datetime import datetime
from pathlib import Path

_PASTA = Path(__file__).resolve().parent
while not (_PASTA / "Configurações").exists():
    if _PASTA == _PASTA.parent:
        raise RuntimeError("Pasta Configurações não encontrada")
    _PASTA = _PASTA.parent
sys.path.insert(0, str(_PASTA / "Configurações"))

from conexao import ConexaoCardapioWeb  # noqa: E402

ORDER_TYPES = {"takeout", "delivery", "onsite"}


def _dinheiro(x):
    return round(float(x or 0), 2)


def _so_digitos(s):
    return re.sub(r"\D", "", str(s or ""))


def _normaliza_telefone(raw):
    """Telefone do WhatsApp vem '+55 55 9...' (DDI). A API quer 11 dígitos limpos."""
    d = _so_digitos(raw)
    if len(d) == 13 and d.startswith("55"):   # tira DDI do Brasil de celular
        d = d[2:]
    return d


def _total_item(item):
    unit = _dinheiro(item.get("unit_price"))
    qtd = int(item.get("quantity", 1))
    opc = sum(int(o.get("quantity", 1)) * _dinheiro(o.get("unit_price"))
              for o in (item.get("options") or []))
    return _dinheiro((unit + opc) * qtd)


def _montar_items(itens_in):
    if not itens_in:
        raise ValueError("Informe ao menos 1 item em 'items'.")
    items = []
    for it in itens_in:
        if not it.get("name"):
            raise ValueError("Cada item precisa de 'name'.")
        if int(it.get("quantity", 0)) < 1:
            raise ValueError(f"Item '{it.get('name')}': quantity deve ser >= 1.")
        item = {
            "name": it["name"],
            "quantity": int(it["quantity"]),
            "unit_price": _dinheiro(it.get("unit_price")),
            "total_price": _total_item(it),
        }
        for opc in ("item_id", "external_code", "observation"):
            if it.get(opc) is not None:
                item[opc] = it[opc]
        if it.get("options"):
            item["options"] = [{
                "name": o["name"], "quantity": int(o.get("quantity", 1)),
                "unit_price": _dinheiro(o.get("unit_price")),
                **({"option_id": o["option_id"]} if o.get("option_id") else {}),
            } for o in it["options"]]
        items.append(item)
    return items


def _montar_payments(pgs_in, order_amount):
    if not pgs_in:
        raise ValueError("Informe ao menos 1 pagamento em 'payments'.")
    payments = []
    for i, pg in enumerate(pgs_in):
        if pg.get("payment_method_id") is None:
            raise ValueError(f"payments[{i}]: payment_method_id é obrigatório.")
        total = pg.get("total")
        if total is None:
            if len(pgs_in) == 1:
                total = order_amount
            else:
                raise ValueError("Com mais de 1 pagamento, informe o 'total' de cada um.")
        p = {"total": _dinheiro(total), "payment_method_id": pg["payment_method_id"]}
        for opc in ("brand_id", "change_for"):
            if pg.get(opc) is not None:
                p[opc] = pg[opc]
        payments.append(p)
    soma = _dinheiro(sum(p["total"] for p in payments))
    if abs(soma - order_amount) >= 0.01:
        raise ValueError(f"Soma dos pagamentos ({soma}) != total do pedido ({order_amount}).")
    return payments


def _montar_delivery_address(addr):
    """Aceita o formato do endereco_para_coordenada.py e monta o coordinates aninhado."""
    if not addr:
        raise ValueError("delivery exige 'delivery_address'.")
    obrig = ["state", "city", "neighborhood", "street", "postal_code"]
    falta = [c for c in obrig if not addr.get(c)]
    if falta:
        raise ValueError(f"delivery_address sem: {', '.join(falta)}.")
    cep = _so_digitos(addr["postal_code"])
    if len(cep) != 8:
        raise ValueError(f"postal_code deve ter 8 dígitos (tem {len(cep)}: {cep}).")
    lat, lng = addr.get("latitude"), addr.get("longitude")
    if lat is None or lng is None:                       # aceita coordinates aninhado também
        coord = addr.get("coordinates") or {}
        lat, lng = coord.get("latitude"), coord.get("longitude")
    if lat is None or lng is None:
        raise ValueError("delivery_address sem latitude/longitude. "
                         "Rode endereco_para_coordenada.py antes.")
    out = {
        "state": addr["state"], "city": addr["city"], "neighborhood": addr["neighborhood"],
        "street": addr["street"], "postal_code": cep,
        "coordinates": {"latitude": float(lat), "longitude": float(lng)},
    }
    for opc in ("number", "complement", "reference"):
        if addr.get(opc):
            out[opc] = str(addr[opc])
    return out


def montar_pedido(dados):
    """Monta o payload completo do POST a partir do dict simples (takeout ou delivery)."""
    order_type = dados.get("order_type", "takeout")
    if order_type not in ORDER_TYPES:
        raise ValueError(f"order_type inválido: {order_type!r}. Use {sorted(ORDER_TYPES)}.")

    items = _montar_items(dados.get("items"))
    additional = _dinheiro(dados.get("additional_fee"))
    discounts = _dinheiro(dados.get("discounts"))
    delivery_fee = _dinheiro(dados.get("delivery_fee")) if order_type == "delivery" else 0
    order_amount = _dinheiro(sum(i["total_price"] for i in items) + delivery_fee + additional - discounts)
    payments = _montar_payments(dados.get("payments"), order_amount)

    totals = {"order_amount": order_amount, "delivery_fee": delivery_fee}
    if additional:
        totals["additional_fee"] = additional
    if discounts:
        totals["discounts"] = discounts

    payload = {
        "order_id": dados.get("order_id")
        or "CW-" + datetime.now().strftime("%y%m%d%H%M%S") + "-" + uuid.uuid4().hex[:4],
        "display_id": str(dados.get("display_id") or datetime.now().strftime("%H%M%S")),
        "order_type": order_type,
        "items": items,
        "totals": totals,
        "payments": payments,
    }

    if order_type == "delivery":
        cust = dados.get("customer") or {}
        phone = _normaliza_telefone(cust.get("phone"))
        if len(phone) != 11:
            raise ValueError(f"customer.phone deve ter 11 dígitos após limpar (tem {len(phone)}: {phone}).")
        customer = {"phone": phone}
        for opc in ("name", "email", "document_number"):
            if cust.get(opc):
                customer[opc] = cust[opc]
        payload["customer"] = customer
        payload["delivery_address"] = _montar_delivery_address(dados.get("delivery_address"))

    if dados.get("observation"):
        payload["observation"] = dados["observation"]
    return payload


def criar_pedido(dados, ambiente="producao", cliente=None, dry_run=False):
    """Monta, valida e (se não dry_run) envia o pedido. Retorna a resposta da API."""
    payload = montar_pedido(dados)
    if dry_run:
        return {"_dry_run": True, "payload": payload}
    conexao = ConexaoCardapioWeb(ambiente=ambiente, cliente=cliente)
    return conexao.post("/api/partner/v1/orders", body=payload)


EXEMPLOS = {
    "takeout": {
        "order_type": "takeout",
        "items": [
            {"name": "Cookie de Pistache", "quantity": 2, "unit_price": 18.0},
            {"name": "Cookie de Chocolate", "quantity": 1, "unit_price": 12.0,
             "options": [{"name": "Extra recheio", "quantity": 1, "unit_price": 3.0}]},
        ],
        "payments": [{"payment_method_id": 185801}],
        "observation": "Retirar às 16h",
    },
    "delivery": {
        "order_type": "delivery",
        "customer": {"phone": "+55 55 99159-4942", "name": "Cliente Teste"},
        "delivery_fee": 8.0,
        "delivery_address": {
            "street": "Rua Mariz e Barros", "number": "1201", "neighborhood": "Azambuja",
            "city": "Cruz Alta", "state": "RS", "postal_code": "98010354",
            "latitude": -28.646524, "longitude": -53.614632,
            "complement": "Apto 2",
        },
        "items": [{"name": "Cookie de Pistache", "quantity": 1, "unit_price": 18.0}],
        "payments": [{"payment_method_id": 185801}],
    },
}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Criar pedido (retirada ou entrega)")
    ap.add_argument("arquivo", nargs="?", help="JSON do pedido")
    ap.add_argument("--exemplo", choices=["takeout", "delivery"], help="Monta um exemplo (dry-run)")
    ap.add_argument("--dry-run", action="store_true", help="Monta e valida SEM enviar")
    ap.add_argument("--confirmar", action="store_true", help="Cria de verdade (PRODUÇÃO real)")
    ap.add_argument("--cliente", default=None, help="Nome do cliente em clientes.json (default: _default)")
    args = ap.parse_args()

    try:
        if args.exemplo:
            dados = EXEMPLOS[args.exemplo]
            args.dry_run = True
        else:
            if not args.arquivo:
                ap.error("informe o JSON do pedido (ou use --exemplo takeout|delivery)")
            dados = json.loads(Path(args.arquivo).read_text(encoding="utf-8"))

        if not args.dry_run and not args.confirmar:
            print("⚠️  Sem --confirmar: mostrando o payload SEM enviar (produção é real).\n")
            args.dry_run = True

        res = criar_pedido(dados, cliente=args.cliente, dry_run=args.dry_run)
        if res.get("_dry_run"):
            print("🧪 DRY-RUN — payload montado e validado (nada enviado):\n")
            print(json.dumps(res["payload"], indent=2, ensure_ascii=False))
        else:
            print("✅ Pedido criado:")
            print(json.dumps(res, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"❌ {e}")
        sys.exit(1)
