"""Find objective divergences JP -> official ES: lost negation, lost numbers."""
import json
import os
import re

os.chdir(os.path.dirname(os.path.abspath(__file__)))
FILES = ['4000-MIDGR_TxtRes.json', '8100-GRASE_TxtRes.json', '8200-JUNOE_TxtRes.json',
         '8300-CORLE_TxtRes.json', '8400-GOLDE_TxtRes.json', '8500-GONGE_TxtRes.json',
         '8600-COSME_TxtRes.json', '8700-NIBLE_TxtRes.json', '8800-FOREE_TxtRes.json']
NEG_JP = re.compile(r'ない|ません|なさ|ねえ|ぬ|ダメ|だめ|無理')
NEG_ES = re.compile(r'\bno\b|nunca|ningún|ninguna|nada|tampoco|jamás|nadie|sin\b', re.I)
TAG = re.compile(r'<[^<>]+>')
num = re.compile(r'\d+')
neg_hits, num_hits = [], []
for name in FILES:
    jp = {e['id']: e['text'] for e in json.load(open('json/JP/JP/' + name, encoding='utf-8')).get('entries') or []}
    es = {e['id']: e['text'] for e in json.load(open('json/ES/ES/' + name, encoding='utf-8')).get('entries') or []}
    us = {}
    if os.path.exists('json/US/US/' + name):
        us = {e['id']: e['text'] for e in json.load(open('json/US/US/' + name, encoding='utf-8')).get('entries') or []}
    for k, j in jp.items():
        e = es.get(k, '')
        if len(j) < 10 or not e.strip():
            continue
        if NEG_JP.search(j) and not NEG_ES.search(TAG.sub('', e)):
            neg_hits.append((name, k, j, e, us.get(k, '')))
        jn, en = sorted(set(num.findall(TAG.sub('', j)))), sorted(set(num.findall(TAG.sub('', e))))
        if jn and not set(jn) <= set(en):
            num_hits.append((name, k, j, e, us.get(k, '')))
print(f'== negaciones perdidas: {len(neg_hits)} ==')
for name, k, j, e, u in neg_hits[:8]:
    print(f'--- {name} [{k}]')
    print('  JP:', j.replace('\r\n', ' / ')[:150])
    print('  ES:', e.replace('\r\n', ' / ')[:150])
    print('  EN:', u.replace('\r\n', ' / ')[:150])
print(f'== números perdidos: {len(num_hits)} ==')
for name, k, j, e, u in num_hits[:8]:
    print(f'--- {name} [{k}]')
    print('  JP:', j.replace('\r\n', ' / ')[:150])
    print('  ES:', e.replace('\r\n', ' / ')[:150])
