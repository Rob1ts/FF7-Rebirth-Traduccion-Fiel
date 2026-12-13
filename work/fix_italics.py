"""Wrap ACTOR translations in the same <i> tags the Japanese speaker name has."""
import glob, json, os, re

os.chdir(os.path.dirname(os.path.abspath(__file__)))
fixed = 0
for f in glob.glob(r'batches\*\*_in.json'):
    inp = json.load(open(f, encoding='utf-8'))['entries']
    outp = f.replace('_in', '_out')
    if not os.path.exists(outp):
        continue
    data = json.load(open(outp, encoding='utf-8'))
    jp = {e['id']: next((s['text'] for s in e.get('subs') or [] if s['id'] == 'ACTOR'), '') for e in inp}
    dirty = False
    for e in data['entries']:
        j = jp.get(e['id'], '')
        for s in e.get('subs') or []:
            if s['id'] != 'ACTOR' or not s['text'].strip():
                continue
            if '<i>' in j and '<i>' not in s['text']:
                s['text'] = '<i>' + s['text'] + '</i>'
                fixed += 1
                dirty = True
    if dirty:
        json.dump(data, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrapped', fixed)
