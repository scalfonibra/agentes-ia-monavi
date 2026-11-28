import urllib.request
import json
import csv
from datetime import datetime

# 1. Fetch days from API
days = [
    '2026-11-20', '2026-11-19', '2026-11-18', '2026-11-17',
    '2026-11-15', '2026-11-14', '2026-11-13', '2026-11-12',
    '2026-11-11', '2026-11-10', '2026-11-08', '2026-11-07',
    '2026-11-06', '2026-11-05'
]

api_data = {}
for d in days:
    req = urllib.request.urlopen(f'http://127.0.0.1:8770/api/v1/caixa/dia?data={d}')
    api_data[d] = json.loads(req.read().decode('utf-8'))

# 2. Load Rede CSV
csv_path = r'C:\Users\Home\OpenBot\Shared\Monavi\relatorios_rede\Rede_Rel_Vendas_01_11_2026-20_11_2026.csv'
with open(csv_path, encoding='utf-8') as f:
    rede_rows = list(csv.DictReader(f, delimiter=';'))

print(f"Loaded {len(rede_rows)} Rede rows.")

for d in days:
    cartoes = api_data[d].get('cartoes', [])
    pendentes = [c for c in cartoes if not c['conferido']]
    conferidos = [c for c in cartoes if c['conferido']]
    print(f"\n================ Dia {d} ================")
    print(f"Total cartoes: {len(cartoes)} | Pendentes: {len(pendentes)} | Conferidos: {len(conferidos)}")
    for c in pendentes:
        print(f"  [PENDENTE] Order #{c['display_id']} ({c['cw_order_id']}): created={c['created_at']} | R$ {c['valor_base_rs']} | {c['modalidade_original']} (efetiva: {c['modalidade_efetiva']}) | cliente={c['cliente_nome']}")
