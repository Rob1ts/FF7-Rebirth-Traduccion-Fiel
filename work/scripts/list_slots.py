# -*- coding: utf-8 -*-
"""Lista por lotes los textos japoneses no vacios con su numero de linea de slot.

Uso:
    python list_slots.py <dir_batches> <NNN> [<NNN> ...]

Imprime una linea por slot no vacio:
    <NNN> L<linea> <id>[.<sub>] <japonés>
 donde <linea> es la linea (1-based) del fichero de traduccion.
"""
import json
import os
import sys


def main():
    dir_batches = sys.argv[1]
    for nnn in sys.argv[2:]:
        path = os.path.join(dir_batches, 'b%s_in.json' % nnn)
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        ln = 0
        print('=== b%s' % nnn)
        for e in data['entries']:
            ln += 1
            if e.get('text'):
                print('%s L%d %s %s' % (nnn, ln, e['id'],
                                       e['text'].replace('\r\n', '\\n')))
            for s in e.get('subs', []):
                ln += 1
                if s.get('text'):
                    print('%s L%d %s.%s %s' % (nnn, ln, e['id'], s['id'],
                                              s['text'].replace('\r\n', '\\n')))


if __name__ == '__main__':
    main()
