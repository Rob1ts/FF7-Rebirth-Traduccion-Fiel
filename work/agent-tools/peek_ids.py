import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import json
BASE = os.path.join(ROOT, 'work', 'batches', '8200-JUNOE_TxtRes')
ids = [
    '$C2310_MAIN_1100_3300_00_ttv', '$C2310_MAIN_1100_3400_00_ttv', '$C2310_MAIN_1100_3500_00_ttv',
    '$C2310_MAIN_1100_3600_00_ttv', '$C2310_MAIN_1100_3700_00_ttv', '$C2310_MAIN_1100_3900_00_ttv',
    '$C2310_MAIN_1100_4000_00_ttv', '$C2310_MAIN_1100_4700_00_ttv', '$C2310_MAIN_1100_5200_00_ttv',
    '$C2310_MAIN_1100_5400_00_ttv', '$C2310_MAIN_1100_6600_00_ttv',
]
for n in (146, 147, 148, 149):
    d = json.load(open(rf'{BASE}/b{n:03d}_in.json', encoding='utf-8'))
    for e in d['entries']:
        if e['id'] in ids:
            print(e['id'], repr(e['text']))
