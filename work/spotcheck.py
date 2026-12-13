import json, sys
name = sys.argv[1] if len(sys.argv) > 1 else '4000-MIDGR_TxtRes.json'
n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
step = int(sys.argv[3]) if len(sys.argv) > 3 else 97
jp = json.load(open(r'json\JP\JP\\' + name, encoding='utf-8'))['entries']
es = json.load(open(r'out\ES\\' + name, encoding='utf-8'))['entries']
shown = 0
for i in range(0, len(jp), step):
    a, b = jp[i], es[i]
    if not a['text'].strip():
        continue
    print('[' + a['id'] + ']')
    print('JP:', a['text'].replace('\r\n', ' / '))
    print('ES:', b['text'].replace('\r\n', ' / '))
    for sa, sb in zip(a.get('sub_entries') or [], b.get('sub_entries') or []):
        if sa['text'].strip():
            print(f"  {sa['id']}: {sa['text']}  ->  {sb['text']}")
    print()
    shown += 1
    if shown >= n:
        break
