import json, glob, os, re, collections, sys

w = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tot_entries = tot_chars = 0
tags = collections.Counter()
for f in glob.glob(os.path.join(w, 'work/json/JP/JP/*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for e in d.get('entries') or []:
        texts = [e['text']] + [s['text'] for s in e.get('sub_entries') or []]
        for t in texts:
            tot_entries += 1
            tot_chars += len(t)
            for m in re.findall(r'<[^>]*>|\{[^}]*\}|\[[^\]]*\]', t):
                tags[m] += 1
print('entries:', tot_entries, 'chars:', tot_chars)
print(tags.most_common(60))
