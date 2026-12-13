import json, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
name = '8800-FOREE_TxtRes.json'
ids = ['$CHADL_QST_03_4800_1600_00_gil', '$C3310_MAIN_1050_0200_00_sys', '$C3310_MAIN_1050_0300_00_sys', '$C3310_MAIN_1200_1300_00_art']
jp = {e['id']: e for e in json.load(open('json/JP/JP/' + name, encoding='utf-8'))['entries']}
es = {e['id']: e for e in json.load(open('json/ES/ES/' + name, encoding='utf-8'))['entries']}
out = {e['id']: e for e in json.load(open('out/ES/' + name, encoding='utf-8'))['entries']}
for i in ids:
    print(i)
    print('  JP:', jp[i]['text'])
    print('  ES oficial:', es[i]['text'])
    print('  Nuestra:', out[i]['text'])
