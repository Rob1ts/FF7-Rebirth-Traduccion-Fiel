import glob, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
chars = sys.argv[1] if len(sys.argv) > 1 else '《》'
n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
shown = 0
for f in sorted(glob.glob(r'out\ES\*.json')):
    name = os.path.basename(f)
    jp = {e['id']: e for e in json.load(open('json/JP/JP/' + name, encoding='utf-8')).get('entries') or []}
    for e in json.load(open(f, encoding='utf-8')).get('entries') or []:
        for t in [e['text']] + [s['text'] for s in e.get('sub_entries') or []]:
            if any(c in t for c in chars):
                print(name, e['id'])
                print('  JP:', jp.get(e['id'], {}).get('text', '')[:100].replace('\r\n', ' / '))
                print('  NU:', t[:140].replace('\r\n', ' / '))
                shown += 1
                if shown >= n:
                    sys.exit()
