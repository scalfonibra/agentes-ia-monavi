import urllib.request
import json
from reconcile_engine import rede_txs

for d in ['2026-11-04', '2026-11-03', '2026-11-02', '2026-11-01']:
    req = urllib.request.urlopen(f'http://127.0.0.1:8770/api/v1/caixa/dia?data={d}')
    data = json.loads(req.read().decode('utf-8'))
    cartoes = data.get('cartoes', [])
    pendentes = [c for c in cartoes if not c['conferido']]
    day_txs = [t for t in rede_txs if t['op_day'] == d]
    print(f"=== Dia {d} ===")
    print(f"Rede txs: {len(day_txs)}, Monavi cartoes: {len(cartoes)}, Pendentes: {len(pendentes)}")
    for t in day_txs:
        print(f"  Rede {t['hora_str']} | R$ {t['val']:.2f} | {t['modalidade']} | {t['bandeira']} | NSU: {t['nsu']}")
    for p in pendentes:
        print(f"  Monavi #{p['display_id']} ({p['cw_order_id']}): R$ {p['valor_base_rs']:.2f} | {p['modalidade_original']} | {p['created_at']}")
