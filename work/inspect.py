"""Inspect a category from review.py in context: python inspect.py same_en|same_jp|latin FILE [n]"""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))

cat, name = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
jp = {e['id']: e for e in json.load(open('json/JP/JP/' + name, encoding='utf-8')).get('entries') or []}
es = {e['id']: e for e in json.load(open('json/ES/ES/' + name, encoding='utf-8')).get('entries') or []} if os.path.exists('json/ES/ES/' + name) else {}
us = {e['id']: e for e in json.load(open('json/US/US/' + name, encoding='utf-8')).get('entries') or []} if os.path.exists('json/US/US/' + name) else {}
out = {e['id']: e for e in json.load(open('out/ES/' + name, encoding='utf-8')).get('entries') or []}
shown = 0
for k, j in jp.items():
    t = out.get(k, {}).get('text', '')
    jt = j['text']
    hit = False
    if cat == 'same_en':
        hit = bool(us.get(k)) and t.strip() == us[k]['text'].strip() and jt != us[k]['text'] and len(t) > 40
    elif cat == 'same_jp':
        hit = t == jt and jt.strip()
    if not hit or not jt.strip():
        continue
    print(k)
    print('  JP:', repr(jt[:110]))
    print('  ES of:', repr(es.get(k, {}).get('text', '')[:110]))
    print('  EN :', repr(us.get(k, {}).get('text', '')[:110]))
    print('  NU :', repr(t[:110]))
    shown += 1
    if shown >= n:
        break
