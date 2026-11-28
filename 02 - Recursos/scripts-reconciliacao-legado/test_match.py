import urllib.request
import json
import csv
from datetime import datetime, timedelta

# Load API data for all 14 days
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

# Load CSV
csv_path = r'C:\Users\Home\OpenBot\Shared\Monavi\relatorios_rede\Rede_Rel_Vendas_01_11_2026-20_11_2026.csv'
with open(csv_path, encoding='utf-8') as f:
    rede_rows = list(csv.DictReader(f, delimiter=';'))

def parse_val(v_str):
    if not v_str:
        return 0.0
    return float(v_str.replace('.', '').replace(',', '.'))

def convert_time(data_str, hora_str):
    # data_str: DD/MM/YYYY, hora_str: HH:MM:SS (12h format without AM/PM)
    day, month, year = [int(x) for x in data_str.split('/')]
    h, m, s = [int(x) for x in hora_str.split(':')]
    
    # In 12-hour clock:
    # 12:xx is 00:xx (midnight)
    # 01..11:xx is 13..23 (PM evening)
    # Pizzaria opens ~18:00 and closes ~01:00/02:00
    if h == 12:
        h_24 = 0
    elif h < 6:
        # e.g. 05:57 could be 17:57 or 05:57
        # We will check context
        h_24 = h + 12
    else:
        h_24 = h + 12
    
    dt = datetime(year, month, day, h_24, m, s)
    return dt

def get_op_day(dt):
    # Operational day: 18:00 to 05:59:59 next day
    # If dt.hour < 6, belongs to previous day
    if dt.hour < 6:
        op_date = dt.date() - timedelta(days=1)
    else:
        op_date = dt.date()
    return op_date.strftime('%Y-%m-%d')

# Prepare valid Rede transactions
valid_statuses = {'aprovada', 'pago', 'em processamento'}
rede_txs = []
for r in rede_rows:
    status = r['status da venda'].strip()
    if status not in valid_statuses:
        continue
    val = parse_val(r['valor da venda atualizado'])
    if val <= 0:
        continue
    
    dt = convert_time(r['data da venda'], r['hora da venda'])
    op_day = get_op_day(dt)
    
    mod_raw = r['modalidade'].strip().lower()
    if 'd' in mod_raw and 'bito' in mod_raw:
        modalidade = 'debito'
    elif 'cr' in mod_raw:
        modalidade = 'credito'
    elif 'voucher' in mod_raw:
        modalidade = 'voucher'
    elif 'pix' in mod_raw:
        modalidade = 'pix_online'
    else:
        modalidade = mod_raw

    band_raw = r['bandeira'].strip()
    if modalidade == 'voucher' and ('Pluxee' in band_raw or 'Sodexo' in band_raw):
        bandeira = 'Pluxee (Sodexo)'
    elif band_raw in ['Mastercard', 'Visa', 'Elo', 'Amex']:
        bandeira = band_raw
    elif modalidade == 'pix_online':
        bandeira = 'Pix'
    else:
        bandeira = band_raw

    rede_txs.append({
        'raw': r,
        'dt': dt,
        'op_day': op_day,
        'val': round(val, 2),
        'modalidade': modalidade,
        'bandeira': bandeira,
        'nsu': r['NSU/CV'].strip(),
        'auth': r['número da autorização (Auto)'].strip(),
        'status': status,
        'hora_rede': f"{dt.strftime('%H:%M:%S')}",
        'matched': False
    })

print(f"Total valid Rede transactions: {len(rede_txs)}")

# Group Rede by op_day
rede_by_day = {}
for tx in rede_txs:
    rede_by_day.setdefault(tx['op_day'], []).append(tx)

for d in days:
    print(f"\n================ Dia {d} ================")
    txs = rede_by_day.get(d, [])
    print(f"Rede transactions in op_day {d}: {len(txs)}")
    for t in txs:
        print(f"  Rede {t['dt'].strftime('%Y-%m-%d %H:%M:%S')} | R$ {t['val']:6.2f} | {t['modalidade']:10} | {t['bandeira']:15} | NSU: {t['nsu']}")
    
    cartoes = api_data[d].get('cartoes', [])
    pendentes = [c for c in cartoes if not c['conferido']]
    print(f"Pending cartoes in Monavi {d}: {len(pendentes)}")
    for c in pendentes:
        print(f"  Monavi #{c['display_id']} ({c['cw_order_id']}): {c['created_at']} | R$ {c['valor_base_rs']:6.2f} | {c['modalidade_original']:10} (efetiva: {c['modalidade_efetiva']})")
