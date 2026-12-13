import json, sys

n = int(sys.argv[1])
base = r'F:\Opencode Projects\ff7rebirth-es\work'
src = base + r'\tr'
dst = base + r'\tr_split'
t = json.load(open(src + f'\\b{n:03d}.json', encoding='utf-8'))
d = json.load(open(base + f'\\batches\\Resident_TxtRes\\b{n:03d}_in.json', encoding='utf-8'))
keys = {e['id'] for e in d['entries']} | {e['id'] + '::' + s['id'] for e in d['entries'] for s in (e.get('subs') or [])}
part = {k: v for k, v in t.items() if k in keys}
extra = [k for k in t if k not in keys]
json.dump(part, open(f'{dst}\\b{n:03d}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'b{n:03d}: {len(part)} used, {len(extra)} extra')
