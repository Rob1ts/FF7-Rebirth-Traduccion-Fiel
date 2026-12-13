# -*- coding: utf-8 -*-
"""Extrae un lote como texto plano para traducirlo: una linea por slot no vacio
con su numero de linea, y solo los campos que hay que traducir.

Uso:
    python extract.py <dir_batches> <NNN>
"""
import json
import os
import sys


def main():
    dir_batches, nnn = sys.argv[1], sys.argv[2]
    with open(os.path.join(dir_batches, 'b%s_in.json' % nnn), encoding='utf-8') as f:
        data = json.load(f)
    ln = 0
    for e in data['entries']:
        ln += 1
        if e.get('text'):
            print('L%d [%s]\n%s\n' % (ln, e['id'],
                                      e['text'].replace('\r\n', '\\n')))
        for s in e.get('subs', []):
            ln += 1
            if s.get('text'):
                print('L%d [%s.%s]\n%s\n' % (ln, e['id'], s['id'],
                                            s['text'].replace('\r\n', '\\n')))


if __name__ == '__main__':
    main()
