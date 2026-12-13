"""Replace characters the official ES never renders with safe equivalents."""
import glob, json, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPLACEMENTS = [
    ('《', ''), ('》', ''), ('【', ''), ('】', ''),
    ('※', '*'),
    ('●', '-'), ('·', '-'), ('─', '-'), ('−', '-'),
    ('～', ''),
    ('『', '"'), ('』', '"'), ('“', '"'), ('”', '"'),
    ('△ Marca de ficha', 'Marca de ficha (triángulo)'),
    ('○ Número', 'Número (círculo)'),
    ('□ Esquema', 'Esquema (cuadrado)'),
    ('△', 'triángulo'), ('○', 'círculo'), ('□', 'cuadrado'),
]
counts = {}
for f in glob.glob(os.path.join('batches', '*', '*_out.json')):
    d = json.load(open(f, encoding='utf-8'))
    dirty = False
    for e in d['entries']:
        for holder in [e] + list(e.get('subs') or []):
            for old, new in REPLACEMENTS:
                if old in holder['text']:
                    holder['text'] = holder['text'].replace(old, new)
                    counts[old] = counts.get(old, 0) + 1
                    dirty = True
    if dirty:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(counts)
