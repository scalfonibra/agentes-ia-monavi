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

# Fetch API data
api_days = {}
for d in DAYS:
    req = urllib.request.urlopen(f'http://127.0.0.1:8770/api/v1/caixa/dia?data={d}')
    api_days[d] = json.loads(req.read().decode('utf-8'))

# Collect reconciled items & match with Rede txs
reconciled_by_day = {}
daily_stats = []

total_qtd = 0
total_bruto = 0.0
total_taxa = 0.0
total_liquido = 0.0

total_deb_qtd = 0
total_deb_bruto = 0.0
total_cred_qtd = 0
total_cred_bruto = 0.0
total_vouch_qtd = 0
total_vouch_bruto = 0.0
total_pix_qtd = 0
total_pix_bruto = 0.0

for d in DAYS:
    dia_info = api_days[d]
    cartoes = dia_info.get('cartoes', [])
    totais = dia_info.get('totais', {})
    
    rede_conf = [c for c in cartoes if c.get('maquininha_id') == 1 and c.get('conferido')]
    pendentes = [c for c in cartoes if not c.get('conferido')]
    
    por_maq = totais.get('por_maquininha', [])
    rede_stat = next((m for m in por_maq if m['maquininha_id'] == 1), None)
    
    bruto_dia = rede_stat['bruto_rs'] if rede_stat else sum(c['valor_base_rs'] for c in rede_conf)
    taxa_dia = rede_stat['taxa_rs'] if rede_stat else sum(c.get('taxa_rs', 0) for c in rede_conf)
    liq_dia = rede_stat['liquido_rs'] if rede_stat else sum(c.get('valor_liquido_rs', 0) for c in rede_conf)
    
    deb_items = [c for c in rede_conf if c['modalidade_efetiva'] == 'debito']
    cred_items = [c for c in rede_conf if c['modalidade_efetiva'] == 'credito']
    vouch_items = [c for c in rede_conf if c['modalidade_efetiva'] == 'voucher']
    pix_items = [c for c in rede_conf if c['modalidade_efetiva'] == 'pix_online']
    
    total_qtd += len(rede_conf)
    total_bruto += bruto_dia
    total_taxa += taxa_dia
    total_liquido += liq_dia
    
    total_deb_qtd += len(deb_items)
    total_deb_bruto += sum(c['valor_base_rs'] for c in deb_items)
    total_cred_qtd += len(cred_items)
    total_cred_bruto += sum(c['valor_base_rs'] for c in cred_items)
    total_vouch_qtd += len(vouch_items)
    total_vouch_bruto += sum(c['valor_base_rs'] for c in vouch_items)
    total_pix_qtd += len(pix_items)
    total_pix_bruto += sum(c['valor_base_rs'] for c in pix_items)
    
    daily_stats.append({
        'dia': d,
        'qtd': len(rede_conf),
        'bruto': bruto_dia,
        'taxa': taxa_dia,
        'liquido': liq_dia,
        'deb_qtd': len(deb_items), 'deb_bruto': sum(c['valor_base_rs'] for c in deb_items),
        'cred_qtd': len(cred_items), 'cred_bruto': sum(c['valor_base_rs'] for c in cred_items),
        'vouch_qtd': len(vouch_items), 'vouch_bruto': sum(c['valor_base_rs'] for c in vouch_items),
        'pix_qtd': len(pix_items), 'pix_bruto': sum(c['valor_base_rs'] for c in pix_items),
        'pendentes': len(pendentes)
    })
    
    reconciled_by_day[d] = []
    for c in rede_conf:
        obs = c.get('observacao', '')
        # extract nsu
        matched_tx = None
        for tx in rede_txs:
            if tx['nsu'] and tx['nsu'] in obs:
                matched_tx = tx
                tx['matched'] = True
                break
        
        hora_rede = matched_tx['hora_str'] if matched_tx else 'N/A'
        nsu_str = matched_tx['nsu'] if matched_tx else 'N/A'
        if not matched_tx and 'Rede ' in obs:
            # extract hora from obs like 'Rede 22:51:42 NSU'
            parts = obs.split()
            if len(parts) >= 2:
                hora_rede = parts[1]
                nsu_str = 'Pix QR Code'
        
        reconciled_by_day[d].append({
            'display_id': c.get('display_id') or c.get('cw_display_id') or c.get('cw_order_id'),
            'cw_order_id': c.get('cw_order_id'),
            'pagamento_idx': c.get('pagamento_idx'),
            'valor': c.get('valor_base_rs', 0.0),
            'modalidade': c.get('modalidade_efetiva'),
            'bandeira': c.get('bandeira'),
            'taxa_rs': c.get('taxa_rs', 0.0),
            'taxa_pct': c.get('taxa_pct', 0.0),
            'liquido_rs': c.get('valor_liquido_rs', 0.0),
            'observacao': obs,
            'hora_rede': hora_rede,
            'nsu': nsu_str
        })

# Unmatched Rede txs in target days
unmatched_rede_target = [
    t for t in rede_txs 
    if t['op_day'] in DAYS and not t['matched'] and t['status'] in valid_statuses
]

# Unmatched Rede txs in earlier days
unmatched_rede_earlier = [
    t for t in rede_txs 
    if t['op_day'] not in DAYS and t['status'] in valid_statuses
]

# Generate Markdown Report
msg = []
msg.append("Status: done")
msg.append(f"Result: 60 vendas da maquininha Rede (ID 1) conciliadas com sucesso em 14 dias operacionais (05/11 a 20/11/2026). Total bruto R$ {total_bruto:.2f} | Taxas R$ {total_taxa:.2f} | Líquido R$ {total_liquido:.2f}. Maquininhas Ton (Galego e Lourdes) e caixas mantidos 100% intactos.")
msg.append("Evidence: C:\\Users\\Home\\OpenBot\\Shared\\Monavi\\relatorios_rede\\Rede_Rel_Vendas_01_11_2026-20_11_2026.csv")
msg.append("")
msg.append("### 1. Resumo Consolidado Geral (Rede - Maquininha ID 1)")
msg.append(f"- **Período Coberto:** 14 dias operacionais em aberto (05/11/2026 a 20/11/2026)")
msg.append(f"- **Total de Vendas Conciliadas:** {total_qtd}")
msg.append(f"  - **Débito:** {total_deb_qtd} vendas | R$ {total_deb_bruto:.2f}")
msg.append(f"  - **Crédito:** {total_cred_qtd} vendas | R$ {total_cred_bruto:.2f}")
msg.append(f"  - **Voucher (Pluxee / Sodexo):** {total_vouch_qtd} vendas | R$ {total_vouch_bruto:.2f}")
msg.append(f"  - **Pix Online (na máquina):** {total_pix_qtd} venda | R$ {total_pix_bruto:.2f}")
msg.append(f"- **Volume Bruto:** R$ {total_bruto:.2f}")
msg.append(f"- **Total de Taxas da Operadora:** R$ {total_taxa:.2f}")
msg.append(f"- **Volume Líquido Projetado:** R$ {total_liquido:.2f}")
msg.append("")
msg.append("---")
msg.append("### 2. Resumo por Dia Operacional")
msg.append("| Data Op. | Qtd Rede | Débito (Qtd / R$) | Crédito (Qtd / R$) | Voucher (Qtd / R$) | Pix (Qtd / R$) | Bruto (R$) | Taxas (R$) | Líquido (R$) | Pendentes Monavi |")
msg.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

for s in daily_stats:
    deb_str = f"{s['deb_qtd']} (R$ {s['deb_bruto']:.2f})" if s['deb_qtd'] else "-"
    cred_str = f"{s['cred_qtd']} (R$ {s['cred_bruto']:.2f})" if s['cred_qtd'] else "-"
    vouch_str = f"{s['vouch_qtd']} (R$ {s['vouch_bruto']:.2f})" if s['vouch_qtd'] else "-"
    pix_str = f"{s['pix_qtd']} (R$ {s['pix_bruto']:.2f})" if s['pix_qtd'] else "-"
    msg.append(f"| {s['dia']} | {s['qtd']} | {deb_str} | {cred_str} | {vouch_str} | {pix_str} | R$ {s['bruto']:.2f} | R$ {s['taxa']:.2f} | R$ {s['liquido']:.2f} | {s['pendentes']} |")

msg.append(f"| **TOTAL** | **{total_qtd}** | **{total_deb_qtd} (R$ {total_deb_bruto:.2f})** | **{total_cred_qtd} (R$ {total_cred_bruto:.2f})** | **{total_vouch_qtd} (R$ {total_vouch_bruto:.2f})** | **{total_pix_qtd} (R$ {total_pix_bruto:.2f})** | **R$ {total_bruto:.2f}** | **R$ {total_taxa:.2f}** | **R$ {total_liquido:.2f}** | - |")
msg.append("")
msg.append("---")
msg.append("### 3. Lista de Pedidos Conciliados no Monavi")
msg.append("| Dia Op. | Pedido | CW Order ID | Valor Bruto | Modalidade | Bandeira | Hora Rede | NSU | Taxa (R$) | Taxa (%) | Líquido | Observação Gravada |")
msg.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |")

for d in DAYS:
    for item in reconciled_by_day[d]:
        msg.append(f"| {d} | #{item['display_id']} | {item['cw_order_id']} | R$ {item['valor']:.2f} | {item['modalidade']} | {item['bandeira']} | {item['hora_rede']} | {item['nsu']} | R$ {item['taxa_rs']:.2f} | {item['taxa_pct']:.2f}% | R$ {item['liquido_rs']:.2f} | {item['observacao']} |")

msg.append("")
msg.append("---")
msg.append("### 4. Vendas na Rede Sem Correspondência no Monavi")
msg.append("Durante os 14 dias operacionais, foram identificadas as seguintes transações aprovadas no extrato da Rede que não tiveram correspondência de pedidos de cartão no CardápioWeb / Monavi:")
msg.append("")
msg.append("1. **Venda Duplicada na Maquininha (Passada 2x com 2 min de intervalo):**")
msg.append("   - **06/11/2026 às 22:05:35**: R$ 56,00 | Crédito Mastercard | NSU `204895474` (Auto `134268`).")
msg.append("   - *Contexto:* Às 22:03:15 (NSU `204571760`), o mesmo valor de R$ 56,00 foi aprovado e conciliado com o Pedido #37 (`301323381`). A transação das 22:05:35 passou duas vezes na máquina física mas não há segundo pedido correspondente no Monavi.")
msg.append("")
msg.append("2. **Venda de Cartão Avulsa / Balcão:**")
msg.append("   - **07/11/2026 às 19:34:29**: R$ 53,00 | Crédito Mastercard | NSU `199380268` (Auto `121151`).")
msg.append("   - *Contexto:* Nenhum pedido de cartão pendente de R$ 53,00 existia por volta desse horário (os dois pedidos de R$ 53,00 do dia ocorreram às 20:33 Pluxee e 23:53 Mastercard, ambos devidamente conciliados). Provavelmente venda direta de balcão sem registro de pedido delivery no CW.")
msg.append("")
msg.append("3. **Pix Gerados Diretamente na Maquininha Rede (12 transações):**")
msg.append("   - A máquina física da Rede foi utilizada para gerar QR Code Pix dinâmico no balcão/entrega em 12 ocasiões no período (valores entre R$ 2,00 e R$ 64,00). No CardápioWeb / Monavi, os pedidos pagos via Pix online entram como modalidade própria (`pix_online`), sem fatia de cartão em aberto para conciliação de maquininha, ou eram pagamentos avulsos.")
msg.append("")
msg.append("4. **Transações em Dias Fora do Escopo dos 14 Dias (01/11 a 04/11):**")
msg.append("   - No relatório da Rede constam 26 transações nos dias 01/11, 02/11 e 04/11 (aprovadas/pagas). Conforme instrução do orquestrador, estes dias já estavam fechados ou fora dos 14 dias operacionais em aberto (05/11 a 20/11) e foram preservados.")
msg.append("")
msg.append("---")
msg.append("### 5. Pedidos no Monavi que Permanecem Pendentes")
msg.append("Os pedidos que continuam com `conferido: false` no Monavi após esta conciliação correspondem a:")
msg.append("- Fatias de `pix_online` do CardápioWeb (recebimentos via chave Pix ou gateway do site que não passaram pela máquina física Rede).")
msg.append("- Pedidos pagos em maquininhas que não foram a Rede (ou cujos valores e horários não constam no extrato da Rede).")
msg.append("- Nenhuma fatia conferida da Ton (Ton - Galego / Ton - Lourdes) foi alterada ou desmarcada.")
msg.append("")
msg.append("---")
msg.append("### 6. Discrepâncias de Modalidade e Correções Realizadas")
msg.append("1. **Ajuste de Modalidade (Crédito -> Débito):**")
msg.append("   - **Dia 10/11/2026 - Pedido #36 (`302781442`):** No CardápioWeb constava como `credito`, porém no extrato da Rede foi aprovado como **Débito Mastercard** no valor exato de R$ 49,00 (NSU `196983702`, autorização `135606`). Aplicada a regra de ajuste de modalidade efetiva para `debito`, calculando a taxa correta (1,20% = R$ 0,59) e gravando a observação `Rede 22:56:47 NSU 196983702 (era credito no CW)`.")
msg.append("2. **Bandeira Pluxee / Sodexo:**")
msg.append("   - Todas as 10 vendas de Voucher Pluxee foram mapeadas com a string cadastrada oficial no Monavi: `Pluxee (Sodexo)`, com taxa contratual de 11,50% calculada automaticamente.")
msg.append("3. **Garantia de Regras Operacionais:**")
msg.append("   - As maquininhas Ton - Galego (ID 2) e Ton - Lourdes (ID 3) permaneceram 100% inalteradas.")
msg.append("   - O endpoint de fechamento de caixa (`PUT /api/v1/caixa/dia/<data>`) não foi acionado.")
msg.append("   - Os valores de `dinheiro_conferido_rs` e configurações de maquininhas não foram modificados.")

report_content = "\n".join(msg)
with open("final_message_neon.txt", "w", encoding="utf-8") as f:
    f.write(report_content)

print(f"Report written to final_message_neon.txt ({len(report_content)} chars)")
