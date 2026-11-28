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
    val = parse_val(r['valor da venda atualizado'])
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
        'data_str': r['data da venda'],
        'matched': False
    })

# Fetch current API state
api_days = {}
for d in DAYS:
    req = urllib.request.urlopen(f'http://127.0.0.1:8770/api/v1/caixa/dia?data={d}')
    api_days[d] = json.loads(req.read().decode('utf-8'))

# Identify matched items in API
total_rede_conferidos = 0
total_bruto = 0.0
total_taxa = 0.0
total_liquido = 0.0

daily_summary = []
reconciled_details = []

for d in DAYS:
    dia_info = api_days[d]
    cartoes = dia_info.get('cartoes', [])
    totais = dia_info.get('totais', {})
    
    # Conferidos na Rede (maquininha_id == 1)
    rede_conf = [c for c in cartoes if c.get('maquininha_id') == 1 and c.get('conferido')]
    pendentes = [c for c in cartoes if not c.get('conferido')]
    
    # Stats from por_maquininha
    por_maq = totais.get('por_maquininha', [])
    rede_stat = next((m for m in por_maq if m['maquininha_id'] == 1), None)
    
    qtd_deb = len([c for c in rede_conf if c['modalidade_efetiva'] == 'debito'])
    bruto_deb = sum(c['valor_base_rs'] for c in rede_conf if c['modalidade_efetiva'] == 'debito')
    
    qtd_cred = len([c for c in rede_conf if c['modalidade_efetiva'] == 'credito'])
    bruto_cred = sum(c['valor_base_rs'] for c in rede_conf if c['modalidade_efetiva'] == 'credito')
    
    qtd_vouch = len([c for c in rede_conf if c['modalidade_efetiva'] == 'voucher'])
    bruto_vouch = sum(c['valor_base_rs'] for c in rede_conf if c['modalidade_efetiva'] == 'voucher')
    
    qtd_pix = len([c for c in rede_conf if c['modalidade_efetiva'] == 'pix_online'])
    bruto_pix = sum(c['valor_base_rs'] for c in rede_conf if c['modalidade_efetiva'] == 'pix_online')
    
    bruto_dia = rede_stat['bruto_rs'] if rede_stat else sum(c['valor_base_rs'] for c in rede_conf)
    taxa_dia = rede_stat['taxa_rs'] if rede_stat else sum(c.get('taxa_descontada_rs', 0) for c in rede_conf)
    liq_dia = rede_stat['liquido_rs'] if rede_stat else sum(c.get('valor_liquido_rs', 0) for c in rede_conf)
    
    total_rede_conferidos += len(rede_conf)
    total_bruto += bruto_dia
    total_taxa += taxa_dia
    total_liquido += liq_dia
    
    daily_summary.append({
        'dia': d,
        'qtd': len(rede_conf),
        'deb_qtd': qtd_deb, 'deb_bruto': bruto_deb,
        'cred_qtd': qtd_cred, 'cred_bruto': bruto_cred,
        'vouch_qtd': qtd_vouch, 'vouch_bruto': bruto_vouch,
        'pix_qtd': qtd_pix, 'pix_bruto': bruto_pix,
        'bruto': bruto_dia,
        'taxa': taxa_dia,
        'liquido': liq_dia,
        'pendentes_qtd': len(pendentes)
    })
    
    for c in rede_conf:
        # Match with Rede tx by NSU in observacao
        obs = c.get('observacao', '')
        nsu_found = None
        for tx in rede_txs:
            if tx['nsu'] and tx['nsu'] in obs:
                nsu_found = tx
                tx['matched'] = True
                break
        
        reconciled_details.append({
            'dia': d,
            'display_id': c.get('display_id') or c.get('cw_display_id') or c.get('cw_order_id'),
            'cw_order_id': c.get('cw_order_id'),
            'pagamento_idx': c.get('pagamento_idx'),
            'valor': c.get('valor_base_rs'),
            'modalidade': c.get('modalidade_efetiva'),
            'bandeira': c.get('bandeira'),
            'taxa_rs': c.get('taxa_descontada_rs'),
            'taxa_pct': c.get('taxa_aplicada_pct'),
            'liquido_rs': c.get('valor_liquido_rs'),
            'observacao': obs,
            'hora_rede': nsu_found['hora_str'] if nsu_found else 'N/A',
            'nsu': nsu_found['nsu'] if nsu_found else 'N/A'
        })

# Unmatched Rede txs in target operational days
unmatched_rede_target_days = [
    t for t in rede_txs 
    if t['op_day'] in DAYS and not t['matched'] and t['status'] in valid_statuses
]

# Unmatched Rede txs in other days
unmatched_rede_other_days = [
    t for t in rede_txs 
    if t['op_day'] not in DAYS and t['status'] in valid_statuses
]

print(f"Total Conferidos Rede: {total_rede_conferidos}")
print(f"Total Bruto: R$ {total_bruto:.2f}")
print(f"Total Taxa: R$ {total_taxa:.2f}")
print(f"Total Líquido: R$ {total_liquido:.2f}")
print(f"Unmatched Rede (Target Days): {len(unmatched_rede_target_days)}")
for u in unmatched_rede_target_days:
    print(f"  - Dia {u['op_day']} {u['dt'].strftime('%d/%m %H:%M:%S')} NSU {u['nsu']} {u['modalidade']} {u['bandeira']} R$ {u['val']:.2f} ({u['status']})")
print(f"Unmatched Rede (Other Days): {len(unmatched_rede_other_days)}")
for u in unmatched_rede_other_days:
    print(f"  - Dia {u['op_day']} {u['dt'].strftime('%d/%m %H:%M:%S')} NSU {u['nsu']} {u['modalidade']} {u['bandeira']} R$ {u['val']:.2f} ({u['status']})")
