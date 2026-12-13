import json

base = r'F:\Opencode Projects\ff7rebirth-es\work\tr'

s = json.load(open(f'{base}\\b1017.json', encoding='utf-8'))
d = json.load(open(f'{base}\\b1016.json', encoding='utf-8'))
for k in ['$tutorial_World_0030_01', '$tutorial_World_0030_02', '$tutorial_World_0040',
          '$tutorial_World_0040_00', '$tutorial_World_0050']:
    d[k] = s.pop(k)
json.dump(d, open(f'{base}\\b1016.json', 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
json.dump(s, open(f'{base}\\b1017.json', 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(len(d), len(s))

din = json.load(open(r'F:\Opencode Projects\ff7rebirth-es\work\batches\Resident_TxtRes\b1015_in.json', encoding='utf-8'))
for e in din['entries']:
    if e['id'] == '$tutorial_GF_06_0010':
        print('IN', e['text'].count('\r\n'))
t = json.load(open(f'{base}\\b1015.json', encoding='utf-8'))
print('OUT', t['$tutorial_GF_06_0010'].count('\r\n'))
