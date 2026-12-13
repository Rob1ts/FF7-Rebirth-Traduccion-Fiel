import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import json, os
d = os.path.join(ROOT, 'work', 'batches', 'Resident_TxtRes')
bad = 0
for n in list(range(908, 1000)) + list(range(1000, 1020)):
    t = json.load(open(os.path.join(d, f'b{n:03d}_out.json'), encoding='utf-8'))
    for e in t['entries']:
        texts = [e['text']] + [s['text'] for s in e.get('subs') or []]
        for s in texts:
            for ch in ('«', '»', '…', '\u3000'):
                if ch in s:
                    bad += 1
                    print(n, e['id'], repr(ch), s[:60])
print('BAD', bad)
