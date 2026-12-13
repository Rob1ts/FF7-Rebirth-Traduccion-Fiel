"""Targeted text corrections found during the review.

Each pair is (regex, replacement) applied to every translated text.
"""
import glob
import json
import os
import re

os.chdir(os.path.dirname(os.path.abspath(__file__)))
FIXES = [
    (r"\bcarro de combate\b", "tanque"),
    (r"\bropa playera\b", "ropa de playa"),
    (r"\bPileta de la purificación\b", "Pila de la purificación"),
    (r"\bManejar el bugui\b", "Conducir el bugui"),
    (r"\bManejar la moto\b", "Conducir la moto"),
    (r"\bManejar el chocobo\b", "Controlar el chocobo"),
    (r"\bManejar el delfín\b", "Controlar el delfín"),
    (r"\bManejar a Red XIII\b", "Controlar a Red XIII"),
    (r"\bsaben manejar una de esas\b", "saben pilotar una de esas"),
]
rx = [(re.compile(a), b) for a, b in FIXES]
hits = {}
for f in glob.glob(r'batches\*\*_out.json') + glob.glob(r'batches\*\*_out.json'):
    pass
count = 0
for f in glob.glob(os.path.join('batches', '*', '*_out.json')):
    d = json.load(open(f, encoding='utf-8'))
    dirty = False
    for e in d['entries']:
        for holder, key in [(e, 'text')] + [(s, 'text') for s in e.get('subs') or []]:
            t = holder[key]
            for a, b in rx:
                if a.search(t):
                    t = a.sub(b, t)
                    hits[b] = hits.get(b, 0) + 1
                    dirty = True
            holder[key] = t
    if dirty:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        count += 1
print('files updated:', count)
print(hits)
