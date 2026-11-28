import urllib.request
import json
import csv
from datetime import datetime, timedelta

DAYS = [
    '2026-11-20', '2026-11-19', '2026-11-18', '2026-11-17',
    '2026-11-15', '2026-11-14', '2026-11-13', '2026-11-12',
    '2026-11-11', '2026-11-10', '2026-11-08', '2026-11-07',
    '2026-11-06', '2026-11-05'
]

CSV_PATH = r'C:\Users\Home\OpenBot\Shared\Monavi\relatorios_rede\Rede_Rel_Vendas_01_11_2026-20_11_2026.csv'

# Tax rates registered in Monavi for Rede (maquininha_id = 1)
TAXAS_REDE = {
    ('debito', 'Mastercard'): 1.20,
    ('debito', 'Visa'): 1.20,
    ('debito', 'Elo'): 2.00,
    ('credito', 'Mastercard'): 3.37,
    ('credito', 'Visa'): 3.37,
    ('credito', 'Elo'): 4.17,
    ('credito', 'Amex'): 4.17,
    ('voucher', 'Pluxee (Sodexo)'): 11.50,
    ('pix_online', 'Pix'): 1.10
}

def parse_val(v_str):
    if not v_str:
        return 0.0
    return float(v_str.replace('.', '').replace(',', '.'))

def convert_time(data_str, hora_str):
    day, month, year = [int(x) for x in data_str.split('/')]
    h, m, s = [int(x) for x in hora_str.split(':')]
    if h == 12:
        h_24 = 0
    elif h < 6:
        h_24 = h + 12
    else:
        h_24 = h + 12
    return datetime(year, month, day, h_24, m, s)

def get_op_day(dt):
    if dt.hour < 6:
        op_date = dt.date() - timedelta(days=1)
    else:
        op_date = dt.date()
    return op_date.strftime('%Y-%m-%d')

# Load CSV
with open(CSV_PATH, encoding='utf-8') as f:
    rede_rows = list(csv.DictReader(f, delimiter=';'))

valid_statuses = {'aprovada', 'pago', 'em processamento'}
rede_txs = []
for idx, r in enumerate(rede_rows):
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
        'id': idx,
        'dt': dt,
        'op_day': op_day,
        'val': round(val, 2),
        'modalidade': modalidade,
        'bandeira': bandeira,
        'nsu': r['NSU/CV'].strip(),
        'auth': r['número da autorização (Auto)'].strip(),
        'status': status,
        'taxa_mdr_csv': r['taxa MDR'].strip(),
        'valor_mdr_csv': r['valor MDR'].strip(),
        'hora_str': dt.strftime('%H:%M:%S'),
        'matched': False
    })

# Fetch Monavi API data
api_data = {}
for d in DAYS:
    req = urllib.request.urlopen(f'http://127.0.0.1:8770/api/v1/caixa/dia?data={d}')
    api_data[d] = json.loads(req.read().decode('utf-8'))

# Matching per day
results_by_day = {}

for d in DAYS:
    day_txs = [t for t in rede_txs if t['op_day'] == d]
    cartoes = api_data[d].get('cartoes', [])
    pendentes = [c for c in cartoes if not c['conferido']]
    
    matched_pairs = []
    ambiguous_cases = []
    
    # We sort transactions chronologically
    day_txs.sort(key=lambda x: x['dt'])
    
    # Process Débito, Crédito, Voucher
    # First pass: exact modality + exact value + compatible time
    for tx in day_txs:
        if tx['matched']:
            continue
        
        # Candidate pending orders with exact value
        candidates = []
        for p in pendentes:
            if p.get('_matched'):
                continue
            if abs(p['valor_base_rs'] - tx['val']) < 0.005:
                # check time: tx['dt'] should be reasonably around or after created_at
                # Parse created_at
                p_dt = datetime.fromisoformat(p['created_at'])
                # remove timezone for comparison
                p_dt_naive = p_dt.replace(tzinfo=None)
                diff_min = (tx['dt'] - p_dt_naive).total_seconds() / 60.0
                
                # Pizza delivery / takeout: payment usually happens 5 min to 120 min after order creation
                # (sometimes immediately or a bit before if pre-paid)
                if -15 <= diff_min <= 240:
                    candidates.append((diff_min, p))
        
        if not candidates:
            continue
        
        # Filter by modality match
        mod_matches = [c for c in candidates if c[1]['modalidade_efetiva'] == tx['modalidade']]
        
        if len(mod_matches) == 1:
            best_p = mod_matches[0][1]
            best_p['_matched'] = True
            tx['matched'] = True
            matched_pairs.append({
                'tx': tx,
                'p': best_p,
                'mod_change': False
            })
        elif len(mod_matches) > 1:
            # If multiple orders have exact same value and exact same modality,
            # sort by time difference
            mod_matches.sort(key=lambda x: abs(x[0] - 30)) # typical delivery ~30 min
            # Check if there is a distinct best or if ambiguous
            diff0 = abs(mod_matches[0][0] - 30)
            diff1 = abs(mod_matches[1][0] - 30)
            if abs(diff0 - diff1) > 20: # clear time separation
                best_p = mod_matches[0][1]
                best_p['_matched'] = True
                tx['matched'] = True
                matched_pairs.append({
                    'tx': tx,
                    'p': best_p,
                    'mod_change': False
                })
            else:
                ambiguous_cases.append({
                    'tx': tx,
                    'candidates': [m[1] for m in mod_matches],
                    'reason': 'Multiplos pedidos com mesmo valor e horario proximo'
                })
        elif len(candidates) == 1 and tx['modalidade'] in ['debito', 'credito', 'voucher']:
            # Unique candidate with different modality (e.g. was debito on CW, paid as credito/voucher on Rede)
            best_p = candidates[0][1]
            best_p['_matched'] = True
            tx['matched'] = True
            matched_pairs.append({
                'tx': tx,
                'p': best_p,
                'mod_change': True,
                'old_mod': best_p['modalidade_efetiva']
            })
        elif len(candidates) > 1:
            ambiguous_cases.append({
                'tx': tx,
                'candidates': [c[1] for c in candidates],
                'reason': 'Multiplos candidatos com modalidades diferentes'
            })

    unmatched_txs = [t for t in day_txs if not t['matched']]
    unmatched_pendentes = [p for p in pendentes if not p.get('_matched')]
    
    results_by_day[d] = {
        'matched': matched_pairs,
        'ambiguous': ambiguous_cases,
        'unmatched_rede': unmatched_txs,
        'unmatched_pendentes': unmatched_pendentes
    }

# Print summary
total_matched = sum(len(r['matched']) for r in results_by_day.values())
print(f"\n================ RESUMO GERAL ================")
print(f"Total conciliado: {total_matched}")

for d in DAYS:
    r = results_by_day[d]
    print(f"\n--- {d} ---")
    print(f"Conciliados: {len(r['matched'])} | Rede sem par: {len(r['unmatched_rede'])} | Pendentes sem par: {len(r['unmatched_pendentes'])} | Ambíguos: {len(r['ambiguous'])}")
    for m in r['matched']:
        p = m['p']
        tx = m['tx']
        mod_str = f"{tx['modalidade']}" if not m.get('mod_change') else f"{tx['modalidade']} (era {m['old_mod']} no CW)"
        taxa_pct = TAXAS_REDE.get((tx['modalidade'], tx['bandeira']), 0.0)
        taxa_rs = round(tx['val'] * (taxa_pct / 100.0), 2)
        liq_rs = round(tx['val'] - taxa_rs, 2)
        print(f"  OK Order #{p['display_id']} ({p['cw_order_id']}): R$ {tx['val']:.2f} | {mod_str} | {tx['bandeira']} | Rede {tx['hora_str']} | NSU {tx['nsu']} | Taxa {taxa_pct}% (R$ {taxa_rs:.2f}) -> Liq R$ {liq_rs:.2f}")
    if r['unmatched_rede']:
        print("  Rede não casada:")
        for t in r['unmatched_rede']:
            print(f"    Rede {t['dt'].strftime('%H:%M:%S')} | R$ {t['val']:.2f} | {t['modalidade']} | {t['bandeira']} | NSU: {t['nsu']} | status: {t['status']}")
    if r['ambiguous']:
        print("  Casos ambíguos:")
        for a in r['ambiguous']:
            print(f"    Tx Rede {a['tx']['hora_str']} R$ {a['tx']['val']} vs {[c['display_id'] for c in a['candidates']]}")
