import json, glob, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
# usage: python fix_text.py <name.json> <id> <new text>
name, target, new = sys.argv[1], sys.argv[2], sys.argv[3]
folder = os.path.join('batches', name[:-5])
done = 0
for f in sorted(glob.glob(os.path.join(folder, '*_out.json'))):
    d = json.load(open(f, encoding='utf-8'))
    changed = False
    for e in d['entries']:
        if e['id'] == target and e['text'] != new:
            print('old:', repr(e['text']))
            e['text'] = new
            changed = True
    if changed:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('updated', f)
        done += 1
print('files updated:', done)
