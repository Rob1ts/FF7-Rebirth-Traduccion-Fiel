# -*- coding: utf-8 -*-
"""Progreso de traduccion: por lote, cuantos slots no vacios tienen ya
traduccion explicita en <dir_tr>/bNNN_tr.txt y cuales faltan.

Uso:
    python progress.py <dir_batches> <dir_tr> [NNN ...]
"""
import json
import os
import re
import sys


def main():
    dir_batches, dir_tr = sys.argv[1], sys.argv[2]
    only = set(sys.argv[3:])
    tot = done = 0
    for name in sorted(os.listdir(dir_batches)):
        if not name.endswith('_in.json'):
            continue
        nnn = name[1:4]
        if only and nnn not in only:
            continue
        with open(os.path.join(dir_batches, name), encoding='utf-8') as f:
            data = json.load(f)
        needed = []
        ln = 0
        for e in data['entries']:
            ln += 1
            if e.get('text'):
                needed.append((ln, e['text']))
            for s in e.get('subs', []):
                ln += 1
                if s.get('text') and s['id'] != 'ACTOR':
                    needed.append((ln, s['text']))
        have = set()
        tr_path = os.path.join(dir_tr, 'b%s_tr.txt' % nnn)
        if os.path.exists(tr_path):
            with open(tr_path, encoding='utf-8') as f:
                for raw in f.read().split('\n'):
                    m = re.match(r'^L(\d+):', raw)
                    if m:
                        have.add(int(m.group(1)))
        missing = [(l, t) for l, t in needed if l not in have]
        tot += len(needed)
        done += len(needed) - len(missing)
        if missing or not only:
            print('b%s: %d/%d' % (nnn, len(needed) - len(missing), len(needed)))
            for l, t in missing:
                print('   falta L%d: %s' % (l, t.replace('\r\n', '\\n')))
    if only:
        print('TOTAL: %d/%d' % (done, tot))


if __name__ == '__main__':
    main()
