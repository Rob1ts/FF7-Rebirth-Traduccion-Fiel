# -*- coding: utf-8 -*-
"""Detecta textos japoneses repetidos en varios lotes del mismo archivo.

Uso:
    python find_dups.py <dir_batches>

Imprime grupos (>=2 apariciones) con las lineas de slot de cada aparicion, para
poder traducirlos una vez y reutilizar la traduccion.
"""
import json
import os
import sys
import collections


def main():
    dir_batches = sys.argv[1]
    seen = collections.defaultdict(list)
    for name in sorted(os.listdir(dir_batches)):
        if not name.endswith('_in.json'):
            continue
        nnn = name[1:4]
        with open(os.path.join(dir_batches, name), encoding='utf-8') as f:
            data = json.load(f)
        ln = 0
        for e in data['entries']:
            ln += 1
            if e.get('text'):
                seen[e['text']].append((nnn, ln))
            for s in e.get('subs', []):
                ln += 1
                if s.get('text') and s['id'] != 'ACTOR':
                    seen[s['text']].append((nnn, ln))
    groups = [(k, v) for k, v in seen.items() if len(v) > 1]
    groups.sort(key=lambda kv: -len(kv[1]))
    for k, v in groups:
        print('%d x %r' % (len(v), k))
        print('   ' + ' '.join('b%s:L%d' % (a, b) for a, b in v))
    print('TOTAL grupos: %d' % len(groups))


if __name__ == '__main__':
    main()
