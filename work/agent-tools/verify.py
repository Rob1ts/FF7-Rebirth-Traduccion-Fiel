"""Verify bNNN_out.json against bNNN_in.json: python verify.py N [M ...]"""
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import json
import re
import sys

BASE = os.path.join(ROOT, 'work', 'batches', '8200-JUNOE_TxtRes')
TAG_RE = re.compile(r"<[^<>\r\n]+>")
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff]")
ok_all = True

for arg in sys.argv[1:]:
    n = int(arg)
    inp = json.load(open(f"{BASE}/b{n:03d}_in.json", encoding="utf-8"))
    try:
        out = json.load(open(f"{BASE}/b{n:03d}_out.json", encoding="utf-8"))
    except FileNotFoundError:
        print(f"b{n:03d}: ERR no _out.json")
        ok_all = False
        continue
    errs = []
    ie, oe = inp["entries"], out.get("entries") or []
    if [e["id"] for e in ie] != [e["id"] for e in oe]:
        errs.append("entry ids differ or reordered")
    for a, b in zip(ie, oe):
        if a["id"] != b["id"]:
            continue
        jp, es, where = a["text"], b["text"], a["id"]
        if jp.strip() and not es.strip():
            errs.append(f"[{where}] empty translation for JP {jp!r}")
        if not jp.strip() and es.strip():
            errs.append(f"[{where}] text where JP is empty: {es!r}")
        if sorted(TAG_RE.findall(jp)) != sorted(TAG_RE.findall(es)):
            errs.append(f"[{where}] tags differ JP={sorted(TAG_RE.findall(jp))} ES={sorted(TAG_RE.findall(es))}")
        if jp.count("\r\n") + jp.count("\n") != es.count("\r\n") + es.count("\n"):
            errs.append(f"[{where}] line breaks differ JP={jp.count(chr(13)+chr(10))}n ES={es.count(chr(13)+chr(10))}n (JP {jp.count(chr(10))} vs ES {es.count(chr(10))})")
        cjk = CJK_RE.findall(es)
        if cjk:
            errs.append(f"[{where}] leftover Japanese {''.join(cjk[:8])!r} in {es!r}")
        sa = a.get("subs") or []
        sb = b.get("subs") or []
        if [s["id"] for s in sa] != [s["id"] for s in sb]:
            errs.append(f"[{a['id']}] sub ids differ")
        for x, y in zip(sa, sb):
            jp, es = x["text"], y["text"]
            if jp.strip() and not es.strip():
                errs.append(f"[{a['id']}/{x['id']}] empty sub translation for JP {jp!r}")
            if not jp.strip() and es.strip():
                errs.append(f"[{a['id']}/{x['id']}] sub text where JP empty: {es!r}")
            if sorted(TAG_RE.findall(jp)) != sorted(TAG_RE.findall(es)):
                errs.append(f"[{a['id']}/{x['id']}] sub tags differ JP={sorted(TAG_RE.findall(jp))} ES={sorted(TAG_RE.findall(es))}")
            cjk = CJK_RE.findall(es)
            if cjk:
                errs.append(f"[{a['id']}/{x['id']}] leftover Japanese in sub {es!r}")
    if errs:
        ok_all = False
        print(f"b{n:03d}: {len(errs)} ERRORS")
        for e in errs:
            print("   ", e)
    else:
        print(f"b{n:03d}: OK ({len(ie)} entries)")

sys.exit(0 if ok_all else 1)
