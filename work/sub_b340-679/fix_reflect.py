import json

FIX = {
    368: {'$bt_8eye_Guard': 'Anulación de Espejo', '$bt_8eye_Riflec': 'Activación de Espejo'},
    382: {'$bt_DGZako_Reflect': 'Espejo'},
    384: {'$bt_DeepGroundCommander_OrderReflec': 'Orden: Espejo'},
    388: {'$bt_Eligor_Reflect01': 'Espejo', '$bt_Eligor_Reflect02': 'Espejo',
          '$bt_Eligor_Reflect03': 'Espejo', '$bt_Eligor_Reflect04': 'Espejo'},
}

for n, fix in FIX.items():
    p = 'tr/b%03d_tr.json' % n
    d = json.load(open(p, encoding='utf-8'))
    for k, v in fix.items():
        print(n, k, d[k]['text'], '->', v)
        d[k]['text'] = v
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
