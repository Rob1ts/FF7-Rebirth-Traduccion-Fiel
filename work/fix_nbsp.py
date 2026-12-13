"""Remove <nbsp> tags from translations where the Japanese original has none.

<nbsp> is a hard space tag the official ES uses heavily; where the Japanese does
not use it, the faithful translation keeps a plain space instead.

Usage: python fix_nbsp.py <name.json> [...]
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH_DIR = os.path.join(ROOT, "work", "batches")


def fix(name):
    folder = os.path.join(BATCH_DIR, name[:-5])
    changed = 0
    for f in sorted(os.listdir(folder)):
        if not f.endswith("_out.json"):
            continue
        inp = os.path.join(folder, f.replace("_out", "_in"))
        if not os.path.exists(inp):
            continue
        jp = {e["id"]: e for e in json.load(open(inp, encoding="utf-8"))["entries"]}
        path = os.path.join(folder, f)
        data = json.load(open(path, encoding="utf-8"))
        dirty = False
        for e in data["entries"]:
            o = jp.get(e["id"]) or {}
            jp_text = o.get("text", "")
            jp_subs = {s["id"]: s["text"] for s in o.get("subs") or []}
            if "<nbsp>" in e["text"] and "<nbsp>" not in jp_text:
                e["text"] = e["text"].replace("<nbsp>", " ")
                changed += 1
                dirty = True
            for s in e.get("subs") or []:
                if "<nbsp>" in s["text"] and "<nbsp>" not in jp_subs.get(s["id"], ""):
                    s["text"] = s["text"].replace("<nbsp>", " ")
                    changed += 1
                    dirty = True
        if dirty:
            json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{name}: removed {changed} <nbsp> tags")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        fix(n)
