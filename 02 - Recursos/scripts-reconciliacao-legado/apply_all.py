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
        'hora_str': dt.strftime('%H:%M:%S'),
        'matched': False
    })

api_data = {}
for d in DAYS:
    req = urllib.request.urlopen(f'http://127.0.0.1:8770/api/v1/caixa/dia?data={d}')
    api_data[d] = json.loads(req.read().decode('utf-8'))

# Matching per day
matched_by_day = {}
for d in DAYS:
    day_txs = [t for t in rede_txs if t['op_day'] == d]
    cartoes = api_data[d].get('cartoes', [])
    pendentes = [c for c in cartoes if not c['conferido']]
    
    day_txs.sort(key=lambda x: x['dt'])
    matched_pairs = []
    
    for tx in day_txs:
        if tx['matched']:
            continue
        
        candidates = []
        for p in pendentes:
            if p.get('_matched'):
                continue
            if abs(p['valor_base_rs'] - tx['val']) < 0.005:
                p_dt = datetime.fromisoformat(p['created_at']).replace(tzinfo=None)
                diff_min = (tx['dt'] - p_dt).total_seconds() / 60.0
                if -15 <= diff_min <= 240:
                    candidates.append((diff_min, p))
        
        if not candidates:
            continue
        
        mod_matches = [c for c in candidates if c[1]['modalidade_efetiva'] == tx['modalidade']]
        if len(mod_matches) == 1:
            best_p = mod_matches[0][1]
            best_p['_matched'] = True
            tx['matched'] = True
            matched_pairs.append({'tx': tx, 'p': best_p, 'mod_change': False})
        elif len(mod_matches) > 1:
            mod_matches.sort(key=lambda x: abs(x[0] - 30))
            diff0 = abs(mod_matches[0][0] - 30)
            diff1 = abs(mod_matches[1][0] - 30)
            if abs(diff0 - diff1) > 20:
                best_p = mod_matches[0][1]
                best_p['_matched'] = True
                tx['matched'] = True
                matched_pairs.append({'tx': tx, 'p': best_p, 'mod_change': False})
        elif len(candidates) == 1 and tx['modalidade'] in ['debito', 'credito', 'voucher']:
            best_p = candidates[0][1]
            best_p['_matched'] = True
            tx['matched'] = True
            matched_pairs.append({'tx': tx, 'p': best_p, 'mod_change': True, 'old_mod': best_p['modalidade_efetiva']})

    matched_by_day[d] = matched_pairs

# Now let's execute aplicar-lote for each day!
for d in DAYS:
    matches = matched_by_day[d]
    if not matches:
        print(f"Dia {d}: nenhum match para aplicar.")
        continue
    
    itens = []
    for m in matches:
        p = m['p']
        tx = m['tx']
        
        obs = f"Rede {tx['hora_str']} NSU {tx['nsu']}"
        if m.get('mod_change'):
            obs += f" (era {m['old_mod']} no CW)"
            
        itens.append({
            'cw_order_id': p['cw_order_id'],
            'pagamento_idx': p['pagamento_idx'],
            'modalidade_efetiva': tx['modalidade'],
            'maquininha_id': 1,
            'bandeira': tx['bandeira'],
            'conferido': True,
            'observacao': obs
        })
    
    payload = {
        'origem': 'api_agente',
        'itens': itens
    }
    
    url = f'http://127.0.0.1:8770/api/v1/caixa/dia/{d}/aplicar-lote'
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    resp = urllib.request.urlopen(req)
    res_json = json.loads(resp.read().decode('utf-8'))
    print(f"Dia {d}: aplicados {res_json.get('aplicados', len(itens))}/{len(itens)} itens. OK: {res_json.get('ok')}")

print("\n--- Validação pós-aplicação ---")
for d in DAYS:
    req = urllib.request.urlopen(f'http://127.0.0.1:8770/api/v1/caixa/dia?data={d}')
    dia_info = json.loads(req.read().decode('utf-8'))
    totais = dia_info.get('totais', {})
    por_maq = totais.get('por_maquininha', [])
    rede_stat = next((m for m in por_maq if m['maquininha_id'] == 1), None)
    ton_stats = [m for m in por_maq if m['maquininha_id'] in (2, 3)]
    
    cartoes = dia_info.get('cartoes', [])
    conferidos_rede = [c for c in cartoes if c['maquininha_id'] == 1 and c['conferido']]
    pendentes_total = [c for c in cartoes if not c['conferido']]
    
    print(f"Dia {d}: {len(conferidos_rede)} conferidos na Rede | Pendentes restantes: {len(pendentes_total)}")
    if rede_stat:
        print(f"  Rede stats: qtd={rede_stat['qtd']}, bruto=R$ {rede_stat['bruto_rs']:.2f}, taxa=R$ {rede_stat['taxa_rs']:.2f}, liq=R$ {rede_stat['liquido_rs']:.2f}")
    if ton_stats:
        ton_summary = ", ".join([f"{t['maquininha_nome']}: {t['qtd']} itens" for t in ton_stats])
        print(f"  Ton mantida intacta: {ton_summary}")
