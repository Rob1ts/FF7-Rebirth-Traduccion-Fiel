"""Print a batch in readable form: python show.py N [M ...]"""
import json
import sys

BASE = r"F:\Opencode Projects\ff7rebirth-es\work\batches\8200-JUNOE_TxtRes"

for arg in sys.argv[1:]:
    n = int(arg)
    d = json.load(open(f"{BASE}/b{n:03d}_in.json", encoding="utf-8"))
    print(f"===== batch {n}  ({d['file']})  {len(d['entries'])} entries")
    for i, e in enumerate(d["entries"]):
        print(f"[{i}] {e['id']}")
        print(f"  JP: {e['text']!r}")
        for s in e.get("subs") or []:
            print(f"  SUB {s['id']}: {s['text']!r}")
        if e.get("es"):
            print(f"  ESref: {e['es']!r}")
