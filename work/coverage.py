import json, glob, os, re, collections

w = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
jp_files = sorted(glob.glob(os.path.join(w, 'work/json/JP/JP/*.json')))
us_files = sorted(glob.glob(os.path.join(w, 'work/json/US/US/*.json')))
print('JP files:', len(jp_files), 'US files:', len(us_files))
jp_names = {os.path.basename(f) for f in jp_files}
us_names = {os.path.basename(f) for f in us_files}
print('only JP:', sorted(jp_names - us_names)[:20])
print('only US:', sorted(us_names - jp_names)[:20])

empty = 0
lines = 0
for f in jp_files:
    d = json.load(open(f, encoding='utf-8'))
    for e in d.get('entries') or []:
        texts = [e['text']] + [s['text'] for s in e.get('sub_entries') or []]
        for t in texts:
            if not t.strip():
                empty += 1
            elif '\r\n' in t or '\n' in t:
                lines += 1
print('empty texts:', empty, 'multi-line texts:', lines)
