import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import json, os, sys

d = os.path.join(ROOT, 'work', 'batches', 'Resident_TxtRes')
tr = os.path.join(ROOT, 'work', 'tr')

def build(n):
    a = json.load(open(os.path.join(d, f'b{n:03d}_in.json'), encoding='utf-8'))
    t = json.load(open(os.path.join(tr, f'b{n:03d}.json'), encoding='utf-8'))
    out = []
    for e in a['entries']:
        if e['id'] not in t:
            raise SystemExit(f'missing translation for {e["id"]} in b{n:03d}')
        o = {'id': e['id'], 'text': t[e['id']], 'subs': []}
        for s in e.get('subs') or []:
            key = e['id'] + '::' + s['id']
            if key not in t:
                raise SystemExit(f'missing sub translation {key} in b{n:03d}')
            o['subs'].append({'id': s['id'], 'text': t[key]})
        out.append(o)
    extra = set(t) - {e['id'] for e in a['entries']} - {
        e['id'] + '::' + s['id'] for e in a['entries'] for s in (e.get('subs') or [])}
    if extra:
        raise SystemExit(f'extra keys in b{n:03d}: {sorted(extra)}')
    with open(os.path.join(d, f'b{n:03d}_out.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'batch': n, 'entries': out}, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(f'b{n:03d}_out.json written ({len(out)} entries)')

if __name__ == '__main__':
    for arg in sys.argv[1:]:
        build(int(arg))
