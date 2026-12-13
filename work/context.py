import json, glob, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
name, target = sys.argv[1], sys.argv[2]
folder = os.path.join('batches', name[:-5])
for f in sorted(glob.glob(os.path.join(folder, '*_out.json'))):
    d = json.load(open(f, encoding='utf-8'))
    ids = [e['id'] for e in d['entries']]
    if target in ids:
        i = ids.index(target)
        inp = json.load(open(f.replace('_out', '_in'), encoding='utf-8'))
        for k in range(max(0, i - 3), min(len(ids), i + 4)):
            mark = '>>' if k == i else '  '
            print(f"{mark} {ids[k]}")
            print(f"     JP: {inp['entries'][k]['text'].replace(chr(13)+chr(10), ' / ')}")
            print(f"     ES: {d['entries'][k]['text'].replace(chr(13)+chr(10), ' / ')}")
        break
