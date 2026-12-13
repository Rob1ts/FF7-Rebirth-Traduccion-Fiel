import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
name = sys.argv[1]
ids = sys.argv[2:]
jp = {e['id']: e for e in json.load(open('json/JP/JP/' + name, encoding='utf-8')).get('entries') or []}
out = {e['id']: e for e in json.load(open('out/ES/' + name, encoding='utf-8')).get('entries') or []}
es = {}
if os.path.exists('json/ES/ES/' + name):
    es = {e['id']: e for e in json.load(open('json/ES/ES/' + name, encoding='utf-8')).get('entries') or []}
for i in ids:
    print(i)
    print('  JP:', repr(jp.get(i, {}).get('text', '')))
    print('  ES of:', repr(es.get(i, {}).get('text', '')))
    print('  NU:', repr(out.get(i, {}).get('text', '')))
