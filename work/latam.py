"""Print every occurrence of a Latin-American word with its context and sources.
Usage: python latam.py [word]
"""
import glob, json, os, re, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
word = sys.argv[1] if len(sys.argv) > 1 else None
WORDS = ['manejar', 'carro', 'cuadra', 'colectivo', 'jugo', 'playera', 'celular', 'pileta', 'aterrizar']
rx = re.compile(r'\b(' + '|'.join(WORDS) + r')\b', re.I)
count = 0
for f in sorted(glob.glob(r'out\ES\*.json')):
    name = os.path.basename(f)
    jp = {e['id']: e for e in json.load(open('json/JP/JP/' + name, encoding='utf-8')).get('entries') or []}
    es = {}
    if os.path.exists('json/ES/ES/' + name):
        es = {e['id']: e for e in json.load(open('json/ES/ES/' + name, encoding='utf-8')).get('entries') or []}
    for e in json.load(open(f, encoding='utf-8')).get('entries') or []:
        for t in [e['text']] + [s['text'] for s in e.get('sub_entries') or []]:
            m = rx.search(t)
            if m and (word is None or m.group(1).lower() == word):
                print(f"{name} [{e['id']}]  -> {m.group(1)}")
                print('   JP:', jp.get(e['id'], {}).get('text', '')[:100].replace('\r\n', ' / '))
                print('   ES:', es.get(e['id'], {}).get('text', '')[:100].replace('\r\n', ' / '))
                print('   NU:', t[:100].replace('\r\n', ' / '))
                count += 1
                if count >= 25:
                    sys.exit()
