import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import json, sys, os, re

BASE = os.path.join(ROOT, 'work', 'batches', '8100-GRASE_TxtRes')
TR = os.path.join(ROOT, 'work', 'tr')

TAG_RE = re.compile(r"<[^>]*>")
JP_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")

def verify(batch, src, out):
    problems = []
    se, oe = src["entries"], out["entries"]
    if len(se) != len(oe):
        problems.append(f"entry count {len(se)} != {len(oe)}")
    for i, (a, b) in enumerate(zip(se, oe)):
        if a["id"] != b["id"]:
            problems.append(f"entry {i} id {a['id']} != {b['id']}")
        sa, sb = a.get("subs", []), b.get("subs", [])
        if len(sa) != len(sb):
            problems.append(f"entry {i} subs count {len(sa)} != {len(sb)}")
        for j, (x, y) in enumerate(zip(sa, sb)):
            if x["id"] != y["id"]:
                problems.append(f"entry {i} sub {j} id {x['id']} != {y['id']}")
            if x["text"].count("\r\n") != y["text"].count("\r\n"):
                problems.append(f"entry {i} sub {j} newlines {x['text'].count(chr(13)+chr(10))} != {y['text'].count(chr(13)+chr(10))}")
            if sorted(TAG_RE.findall(x["text"])) != sorted(TAG_RE.findall(y["text"])):
                problems.append(f"entry {i} sub {j} tags {TAG_RE.findall(x['text'])} != {TAG_RE.findall(y['text'])}")
            if JP_RE.search(y["text"]):
                problems.append(f"entry {i} sub {j} japanese left: {y['text'][:40]!r}")
            if x["text"] == "" and y["text"] != "":
                problems.append(f"entry {i} sub {j} empty source but translation not empty")
        if a["text"].count("\r\n") != b["text"].count("\r\n"):
            problems.append(f"entry {i} newlines {a['text'].count(chr(13)+chr(10))} != {b['text'].count(chr(13)+chr(10))}")
        if sorted(TAG_RE.findall(a["text"])) != sorted(TAG_RE.findall(b["text"])):
            problems.append(f"entry {i} tags {TAG_RE.findall(a['text'])} != {TAG_RE.findall(b['text'])}")
        if JP_RE.search(b["text"]):
            problems.append(f"entry {i} japanese left: {b['text'][:40]!r}")
        if a["text"] == "" and b["text"] != "":
            problems.append(f"entry {i} empty source but translation not empty")
    return problems

def merge(n):
    name = f"b{n:03d}"
    src = json.load(open(os.path.join(BASE, name + "_in.json"), encoding="utf-8"))
    tr = json.load(open(os.path.join(TR, name + ".json"), encoding="utf-8"))
    if len(tr) != len(src["entries"]):
        sys.exit(f"{name}: translation list has {len(tr)} items, source has {len(src['entries'])}")
    entries = []
    for a, b in zip(src["entries"], tr):
        subs = []
        for x, y in zip(a.get("subs", []), b.get("s", [])):
            subs.append({"id": x["id"], "text": y})
        entries.append({"id": a["id"], "text": b["t"], "subs": subs})
    out = {"batch": src["batch"], "entries": entries}
    problems = verify(n, src, out)
    if problems:
        print(f"{name}: PROBLEMS")
        for p in problems:
            print("  " + p)
        return 1
    with open(os.path.join(BASE, name + "_out.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"{name}: OK ({len(entries)} entries)")
    return 0

def verify_out(n):
    name = f"b{n:03d}"
    src = json.load(open(os.path.join(BASE, name + "_in.json"), encoding="utf-8"))
    out = json.load(open(os.path.join(BASE, name + "_out.json"), encoding="utf-8"))
    problems = verify(n, src, out)
    if problems:
        print(f"{name}: PROBLEMS")
        for p in problems:
            print("  " + p)
        return 1
    print(f"{name}: verificado")
    return 0

if __name__ == "__main__":
    rc = 0
    for arg in sys.argv[1:]:
        if arg.startswith("v"):
            rc |= verify_out(int(arg[1:]))
        else:
            rc |= merge(int(arg))
    sys.exit(rc)
