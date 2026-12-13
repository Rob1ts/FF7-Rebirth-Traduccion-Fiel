import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import json, os, re, sys

d = os.path.join(ROOT, 'work', 'batches', 'Resident_TxtRes')
JP = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]')
TAG = re.compile(r'<[^>]*>')

def problem(n):
    inp = os.path.join(d, f'b{n:03d}_in.json')
    out = os.path.join(d, f'b{n:03d}_out.json')
    if not os.path.exists(inp):
        return 'NO IN'
    if not os.path.exists(out):
        return 'no out'
    try:
        a = json.load(open(inp, encoding='utf-8'))
        b = json.load(open(out, encoding='utf-8'))
    except Exception as e:
        return f'json error {e}'
    ea, eb = a.get('entries', []), b.get('entries', [])
    if b.get('batch') != n:
        return f'batch number {b.get("batch")}'
    if len(ea) != len(eb):
        return f'entries {len(ea)} vs {len(eb)}'
    for x, y in zip(ea, eb):
        if x['id'] != y.get('id'):
            return f"id {x['id']} vs {y.get('id')}"
        if not isinstance(y.get('text'), str):
            return f"missing text {x['id']}"
        if JP.search(y.get('text', '')):
            return f"jp text {x['id']}: {y['text'][:50]!r}"
        if sorted(TAG.findall(x.get('text', ''))) != sorted(TAG.findall(y.get('text', ''))):
            return f"tags {x['id']}: {TAG.findall(x.get('text',''))} vs {TAG.findall(y.get('text',''))}"
        if x.get('text', '').count('\r\n') != y.get('text', '').count('\r\n'):
            return f"newlines {x['id']}"
        sa, sb = x.get('subs') or [], y.get('subs') or []
        if len(sa) != len(sb):
            return f"subs count {x['id']}"
        for p, q in zip(sa, sb):
            if p['id'] != q.get('id'):
                return f"sub id {x['id']} {p['id']} vs {q.get('id')}"
            if JP.search(q.get('text', '')):
                return f"jp sub {x['id']} {p['id']}: {q['text'][:50]!r}"
            if sorted(TAG.findall(p.get('text', ''))) != sorted(TAG.findall(q.get('text', ''))):
                return f"sub tags {x['id']} {p['id']}"
            if p.get('text', '').count('\r\n') != q.get('text', '').count('\r\n'):
                return f"sub newlines {x['id']} {p['id']}"
        for p, q in zip(sa, sb):
            if p.get('text') == '' and q.get('text') != '':
                return f"sub empty expected {x['id']}"
    return None

if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    bad = []
    for n in range(lo, hi + 1):
        p = problem(n)
        if p:
            bad.append((n, p))
    print('PENDING', len(bad))
    for n, p in bad:
        print(n, p)
