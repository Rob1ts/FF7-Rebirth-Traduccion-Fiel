import json, glob, os

w = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for f in sorted(glob.glob(os.path.join(w, 'work/json/JP/JP/*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    n = chars = 0
    for e in d.get('entries') or []:
        for t in [e['text']] + [s['text'] for s in e.get('sub_entries') or []]:
            if t.strip():
                n += 1
                chars += len(t)
    rows.append((os.path.basename(f), n, chars))
rows.sort(key=lambda r: -r[2])
total = sum(r[2] for r in rows)
for name, n, c in rows[:16]:
    print(f'{name:40s} entries={n:6d} chars={c:7d}')
print('TOTAL entries/chars:', sum(r[1] for r in rows), total)
