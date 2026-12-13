import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import json, re, glob, os
D = os.path.join(ROOT, 'work', 'batches', '8300-CORLE_TxtRes')
JA = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")
TAG = re.compile(r"<[^>]*>")
bad = 0
for n in range(230, 349):
    i = json.load(open(os.path.join(D, f"b{n:03d}_in.json"), encoding="utf-8"))
    o = json.load(open(os.path.join(D, f"b{n:03d}_out.json"), encoding="utf-8"))
    errs = []
    if len(i["entries"]) != len(o["entries"]):
        errs.append("num entries")
    for a, b in zip(i["entries"], o["entries"]):
        if a["id"] != b["id"]:
            errs.append(f"id {a['id']} != {b['id']}")
            continue
        sa, sb = a.get("subs", []), b.get("subs", [])
        if [x["id"] for x in sa] != [x["id"] for x in sb]:
            errs.append(f"subs ids {a['id']}")
            continue
        pairs = [(a["text"], b["text"])] + [(x["text"], y["text"]) for x, y in zip(sa, sb)]
        for src, dst in pairs:
            if TAG.findall(src) != TAG.findall(dst):
                errs.append(f"tags {a['id']}")
            if src.count("\r\n") != dst.count("\r\n"):
                errs.append(f"breaks {a['id']}")
            if JA.search(dst) or "\u3000" in dst or "\u2026" in dst or "\u300c" in dst:
                errs.append(f"chars {a['id']}")
    if errs:
        bad += 1
        print(n, errs[:5])
print("lotes con problemas:", bad)
