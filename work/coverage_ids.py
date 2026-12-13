"""Coverage: JP entry ids that have no slot in the official ES asset."""
import glob, json, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
total_missing = 0
for f in sorted(glob.glob(r'out\ES\*.json')):
    name = os.path.basename(f)
    jp = {e['id'] for e in json.load(open('json/JP/JP/' + name, encoding='utf-8')).get('entries') or []}
    es_path = 'json/ES/ES/' + name
    if not os.path.exists(es_path):
        print(f'{name}: sin asset ES ({len(jp)} entradas JP)')
        total_missing += len(jp)
        continue
    es = {e['id'] for e in json.load(open(es_path, encoding='utf-8')).get('entries') or []}
    missing = jp - es
    if missing:
        print(f'{name}: {len(missing)} entradas JP sin hueco en ES')
        total_missing += len(missing)
print('TOTAL sin hueco en ES:', total_missing)
