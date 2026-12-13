import json, sys, os

d = r'F:\Opencode Projects\ff7rebirth-es\work\batches\Resident_TxtRes'
n = int(sys.argv[1])
a = json.load(open(os.path.join(d, f'b{n:03d}_in.json'), encoding='utf-8'))
for e in a['entries']:
    print('ID:', e['id'])
    print('JP:', e['text'].replace('\r\n', ' ⏎ '))
    for s in e.get('subs') or []:
        print('  SUB', s['id'], ':', s['text'].replace('\r\n', ' ⏎ '))
    print('REF:', e.get('es', '').replace('\r\n', ' ⏎ '))
    print()
