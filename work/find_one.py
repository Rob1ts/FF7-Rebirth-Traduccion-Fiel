import json, glob, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
target = '$CHADL_QST_05_0700_1600_05_prc'
for f in glob.glob(r'batches\8600-COSME_TxtRes\*_in.json'):
    d = json.load(open(f, encoding='utf-8'))
    for e in d['entries']:
        if e['id'] == target:
            print('batch:', os.path.basename(f))
            print('  JP text:', e['text'])
            print('  ES ref :', e['es'])
            for s in e['subs']:
                print('  sub', s['id'], 'JP:', s['text'], 'ES ref:', s['es'])
            out = f.replace('_in.json', '_out.json')
            if os.path.exists(out):
                o = json.load(open(out, encoding='utf-8'))
                for x in o['entries']:
                    if x['id'] == target:
                        print('  OUT:', x)
