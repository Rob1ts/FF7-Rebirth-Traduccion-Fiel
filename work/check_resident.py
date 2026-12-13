import json, os

d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'batches', 'Resident_TxtRes')
bad = []
for f in sorted(os.listdir(d)):
    if not f.endswith('_out.json'):
        continue
    inp = os.path.join(d, f.replace('_out', '_in'))
    out = os.path.join(d, f)
    a = json.load(open(inp, encoding='utf-8'))['entries']
    b = json.load(open(out, encoding='utf-8'))['entries']
    if [x['id'] for x in a] != [x['id'] for x in b] or any(
            [s['id'] for s in x.get('subs') or []] != [s['id'] for s in y.get('subs') or []]
            for x, y in zip(a, b)):
        bad.append(f)
print('incomplete _out files:', len(bad))
print(bad[:20])
