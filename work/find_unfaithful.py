"""Rank JP vs official ES pairs by divergence, to review by hand.

Lists entries where the official ES is much shorter or much longer than the
Japanese, ignoring very short lines, and prints them grouped by file.
"""
import glob
import json
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
FILES = ['4000-MIDGR_TxtRes.json', '8100-GRASE_TxtRes.json', '8200-JUNOE_TxtRes.json',
         '8300-CORLE_TxtRes.json', '8400-GOLDE_TxtRes.json', '8500-GONGE_TxtRes.json',
         '8600-COSME_TxtRes.json', '8700-NIBLE_TxtRes.json', '8800-FOREE_TxtRes.json']
rows = []
for name in FILES:
    jp = {e['id']: e['text'] for e in json.load(open('json/JP/JP/' + name, encoding='utf-8')).get('entries') or []}
    es = {e['id']: e['text'] for e in json.load(open('json/ES/ES/' + name, encoding='utf-8')).get('entries') or []}
    us = {}
    if os.path.exists('json/US/US/' + name):
        us = {e['id']: e['text'] for e in json.load(open('json/US/US/' + name, encoding='utf-8')).get('entries') or []}
    for k, j in jp.items():
        e = es.get(k, '')
        if len(j) < 8 or not e.strip():
            continue
        ratio = len(e) / len(j)
        if ratio < 0.45 or ratio > 2.2:
            rows.append((abs(ratio - 1), ratio, name, k, j, e, us.get(k, '')))
rows.sort(reverse=True)
print('candidatos:', len(rows))
for _, ratio, name, k, j, e, u in rows[:40]:
    print(f'--- {name} [{k}] ratio={ratio:.2f}')
    print('  JP:', j.replace('\r\n', ' / ')[:160])
    print('  ES:', e.replace('\r\n', ' / ')[:160])
    print('  EN:', u.replace('\r\n', ' / ')[:160])
