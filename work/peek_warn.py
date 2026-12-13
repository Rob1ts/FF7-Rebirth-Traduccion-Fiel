import json, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
name = '8600-COSME_TxtRes.json'
ids = ['$C2910_MAIN_4800_0300_00_sys', '$C2910_MAIN_4800_0400_00_sys', '$C2910_MAIN_7700_0700_00_bgh',
       '$CHADL_QST_05_0700_2500_00_sys', '$CHADL_QST_05_0700_2600_00_sys']
jp = {e['id']: e for e in json.load(open('json/JP/JP/' + name, encoding='utf-8'))['entries']}
es = {e['id']: e for e in json.load(open('json/ES/ES/' + name, encoding='utf-8'))['entries']}
out = {e['id']: e for e in json.load(open('out/ES/' + name, encoding='utf-8'))['entries']}
for i in ids:
    print(i)
    print('  JP:', jp[i]['text'])
    print('  ES oficial:', es[i]['text'])
    print('  Nuestra:', out[i]['text'])
