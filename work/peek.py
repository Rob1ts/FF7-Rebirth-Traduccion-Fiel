import json, os
d = r'F:\Opencode Projects\ff7rebirth-es\work\batches\Resident_TxtRes'
for n in (1015, 1016, 1017, 1018):
    a = json.load(open(os.path.join(d, f'b{n:03d}_in.json'), encoding='utf-8'))
    print('====', n)
    for e in a['entries']:
        print(e['id'], '|', e['text'].replace('\r\n', ' / '), '|REF:', e.get('es', '').replace('\r\n', ' / '))
