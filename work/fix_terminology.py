"""Apply the terminology map to finished batch files (and optionally re-merge).

Usage: python fix_terminology.py <name.json> [...]   or   python fix_terminology.py --all
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH_DIR = os.path.join(ROOT, "work", "batches")
OUT_DIR = os.path.join(ROOT, "work", "out", "ES")

# Whole-word wrong variants -> canonical form (order matters: longer first).
TERMINOLOGY = [
    (r"Sephirothh", "Sephiroth"),
    (r"Sefirot", "Sephiroth"),
    (r"Sephirot", "Sephiroth"),
    (r"Sefiroth", "Sephiroth"),
    (r"Aerith", "Aeris"),
    (r"Barrett", "Barret"),
    (r"Barett", "Barret"),
    (r"Tiffa", "Tifa"),
    (r"Yuffi", "Yuffie"),
    (r"Yufi", "Yuffie"),
    (r"Kirie", "Kyrie"),
    (r"Caith Sith", "Cait Sith"),
    (r"Midgard", "Midgar"),
    (r"Shin-Ra", "Shinra"),
]
COMPILED = [(re.compile(r"\b" + p + r"\b"), r) for p, r in TERMINOLOGY]


def fix(text):
    for rx, right in COMPILED:
        text = rx.sub(right, text)
    return text


def fix_file(name):
    d = os.path.join(BATCH_DIR, name[:-5])
    if not os.path.isdir(d):
        return 0
    changes = 0
    for f in sorted(os.listdir(d)):
        if not f.endswith("_out.json"):
            continue
        path = os.path.join(d, f)
        data = json.load(open(path, encoding="utf-8"))
        for e in data.get("entries") or []:
            t = fix(e["text"])
            if t != e["text"]:
                e["text"] = t
                changes += 1
            for s in e.get("subs") or []:
                t = fix(s["text"])
                if t != s["text"]:
                    s["text"] = t
                    changes += 1
        json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{name}: fixed {changes} texts")
    return changes


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--all"]:
        args = sorted(os.listdir(BATCH_DIR))
    for name in args:
        fix_file(name)
