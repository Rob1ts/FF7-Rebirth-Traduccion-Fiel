import json, glob, collections

w = r'F:\Opencode Projects\ff7rebirth-es'
chars = collections.Counter()
for f in glob.glob(w + r'\work\json\ES\ES\*.json'):
    d = json.load(open(f, encoding='utf-8'))
    for e in d.get('entries') or []:
        for t in [e['text']] + [s['text'] for s in e.get('sub_entries') or []]:
            chars.update(t)
interesting = '«»“”"…–—・áéíóúÁÉÍÓÚñÑüÜ¿¡'
print({c: chars[c] for c in interesting})
# non-ascii chars used by official spanish
nonascii = {c: n for c, n in chars.items() if ord(c) > 127 and not ('\u3000' <= c <= '\u9fff') and not ('\uff00' <= c <= '\uffef')}
print(sorted(nonascii.items(), key=lambda x: -x[1])[:30])
