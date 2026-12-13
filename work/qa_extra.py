"""Extra QA passes: line width, duplicated translations, key-term consistency."""
import collections
import glob
import json
import os
import re

os.chdir(os.path.dirname(os.path.abspath(__file__)))
FILES = sorted(glob.glob(r'out\ES\*.json'))
JP_DIR, ES_DIR = 'json/JP/JP/', 'json/ES/ES/'


def entries(path):
    return json.load(open(path, encoding='utf-8')).get('entries') or []


# 1. line width
official_max, our_max = collections.Counter(), collections.Counter()
longest = []
for f in FILES:
    name = os.path.basename(f)
    for lang, path, counter in [('es', ES_DIR + name, official_max), ('nu', f, our_max)]:
        if not os.path.exists(path):
            continue
        for e in entries(path):
            for line in e['text'].split('\r\n'):
                counter[len(line)] += 1
                if lang == 'nu' and len(line) > 65:
                    longest.append((len(line), name, e['id'], line[:90]))


def pct(counter, p):
    total = sum(counter.values())
    acc = 0
    for n in sorted(counter):
        acc += counter[n]
        if acc >= total * p:
            return n


print('longitud de línea  oficial p99:', pct(official_max, .99), ' nuestra p99:', pct(our_max, .99))
longest.sort(reverse=True)
print('líneas > 65 caracteres:', len(longest))
for x in longest[:8]:
    print('  ', x)

# 2. duplicated translations (same ES text for different JP ids)
dup_total = 0
for f in FILES:
    name = os.path.basename(f)
    jp = {e['id']: e['text'] for e in entries(JP_DIR + name)}
    seen = collections.defaultdict(list)
    for e in entries(f):
        t = e['text']
        if len(t) > 25 and t.strip():
            seen[t].append((e['id'], jp.get(e['id'], '')))
    for t, ids in seen.items():
        jps = {j for _, j in ids}
        if len(ids) > 1 and len(jps) > 1:
            dup_total += 1
            if dup_total <= 10:
                print('DUPLICADA:', name, repr(t[:70]), 'para', [i for i, _ in ids][:4])
print('textos duplicados con japonés distinto:', dup_total)

# 3. key terms
TERMS = ['materia', 'mako', 'Shinra', 'chocobo', 'Soldado', 'Turco', 'corriente vital', 'invocación']
counts = collections.Counter()
for f in FILES:
    for e in entries(f):
        for t in TERMS:
            counts[t] += len(re.findall(r'\b' + re.escape(t), e['text'], re.I))
print('términos clave:', dict(counts))
