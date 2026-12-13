# -*- coding: utf-8 -*-
"""Parte en trozos los textos japoneses no vacios de un lote (seleccionables por
linea de slot) para traducirlos con subtareas.

Uso:
    python chunk_slots.py <dir_batches> <NNN> <max_chars> [desde] [hasta]

desde/hasta: rango de lineas de slot (1-based, inclusive); por defecto todo.
Imprime cada trozo separado por una linea '----'.
"""
import json
import os
import sys


def main():
    dir_batches = sys.argv[1]
    nnn = sys.argv[2]
    maxc = int(sys.argv[3])
    lo = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    hi = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9
    path = os.path.join(dir_batches, 'b%s_in.json' % nnn)
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    items = []
    ln = 0
    for e in data['entries']:
        ln += 1
        if e.get('text'):
            items.append((ln, e['text'].replace('\r\n', '\\n')))
        for s in e.get('subs', []):
            ln += 1
            if s.get('text'):
                items.append((ln, s['text'].replace('\r\n', '\\n')))
    items = [it for it in items if lo <= it[0] <= hi]
    chunks = []
    cur = []
    size = 0
    for ln, t in items:
        if cur and size + len(t) > maxc:
            chunks.append(cur)
            cur = []
            size = 0
        cur.append((ln, t))
        size += len(t)
    if cur:
        chunks.append(cur)
    for c in chunks:
        print('---- (%d textos)' % len(c))
        for ln, t in c:
            print('L%d: %s' % (ln, t))


if __name__ == '__main__':
    main()
