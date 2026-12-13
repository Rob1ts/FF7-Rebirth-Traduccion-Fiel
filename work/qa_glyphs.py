"""Glyph risk: characters used by our translation that never appear in the
official ES text nor in ASCII (the font may not have them)."""
import glob
import json
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
official = set()
for f in glob.glob(r'json\ES\ES\*.json'):
    d = json.load(open(f, encoding='utf-8'))
    for e in d.get('entries') or []:
        official.update(e['text'])
        for s in e.get('sub_entries') or []:
            official.update(s['text'])
official.update(chr(c) for c in range(128))

risky = {}
for f in glob.glob(r'out\ES\*.json'):
    name = os.path.basename(f)
    d = json.load(open(f, encoding='utf-8'))
    for e in d.get('entries') or []:
        for t in [e['text']] + [s['text'] for s in e.get('sub_entries') or []]:
            for ch in t:
                if ch not in official:
                    risky.setdefault(ch, []).append((name, e['id']))
print('caracteres que el español oficial no usa:', len(risky))
for ch, where in sorted(risky.items(), key=lambda x: -len(x[1]))[:25]:
    print(f'  {ch!r} U+{ord(ch):04X} x{len(where)}  ej. {where[0]}')
