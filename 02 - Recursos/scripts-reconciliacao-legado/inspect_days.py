from reconcile_engine import results_by_day, DAYS

for d in DAYS:
    r = results_by_day[d]
    print(f"=== Dia {d} ===")
    print(f"Matched: {len(r['matched'])} | Unmatched Rede: {len(r['unmatched_rede'])} | Unmatched Pendentes: {len(r['unmatched_pendentes'])}")
    for m in r['matched']:
        p = m['p']
        tx = m['tx']
        print(f"  #{p['display_id']}: R$ {tx['val']:.2f} | {tx['modalidade']} | {tx['bandeira']} | Rede {tx['hora_str']} | CW {p['created_at'][11:19]}")
    if r['unmatched_rede']:
        print("  Unmatched Rede:")
        for t in r['unmatched_rede']:
            print(f"    Rede {t['hora_str']} | R$ {t['val']:.2f} | {t['modalidade']} | {t['bandeira']} | NSU: {t['nsu']}")
    if r['unmatched_pendentes']:
        print("  Unmatched Pendentes:")
        for p in r['unmatched_pendentes']:
            print(f"    Monavi #{p['display_id']}: R$ {p['valor_base_rs']:.2f} | {p['modalidade_original']} | CW {p['created_at'][11:19]} | cliente={p['cliente_nome']}")
