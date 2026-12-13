import json, os

d = r'F:\Opencode Projects\ff7rebirth-es\work\batches\Resident_TxtRes'
for n in range(900, 1020):
    a = json.load(open(os.path.join(d, f'b{n:03d}_in.json'), encoding='utf-8'))
    ids = [e['id'] for e in a['entries']]
    subs = sum(len(e.get('subs') or []) for e in a['entries'])
    hint = ids[0].split('_')[1] if ids and ids[0].startswith('$') else ''
    print(f"{n:4d} {len(ids):3d} subs={subs:2d} {hint:22s} {ids[0]}")
