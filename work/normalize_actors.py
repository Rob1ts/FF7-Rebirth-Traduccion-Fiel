"""Unify ACTOR (speaker) names across all batches.

For every Japanese speaker name, pick one canonical Spanish name (our majority,
with manual corrections) and rewrite every ACTOR sub-entry whose text differs.

Usage: python normalize_actors.py          (report only)
       python normalize_actors.py --apply  (rewrite the batch files)
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH_DIR = os.path.join(ROOT, "work", "batches")

# Clear corrections over our majority.
OVERRIDE = {
    "セフィロス": "Sephiroth",
    "エアリス": "Aeris",
    "シスネ": "Cissnei",          # シスネ is Cissnei (a Turk); Shera is シエラ
    "ルード": "Rude",
    "グリングリン": "Billy",
    "？？？？": "¿?",
    "黒マントの男": "Hombre de la túnica negra",
    "レジー": "Regina",
    "スカーレット": "Escarlata",
}
TAG_RE = re.compile(r"<[^<>]+>")


def strip(text):
    return TAG_RE.sub("", text).strip()


def collect():
    ours = collections.defaultdict(collections.Counter)
    for name in os.listdir(BATCH_DIR):
        folder = os.path.join(BATCH_DIR, name)
        if not os.path.isdir(folder):
            continue
        for f in os.listdir(folder):
            if not f.endswith("_in.json"):
                continue
            inp = json.load(open(os.path.join(folder, f), encoding="utf-8"))["entries"]
            outp = os.path.join(folder, f.replace("_in", "_out"))
            if not os.path.exists(outp):
                continue
            out = {e["id"]: e for e in json.load(open(outp, encoding="utf-8"))["entries"]}
            for e in inp:
                osub = {s["id"]: s["text"] for s in (out.get(e["id"]) or {}).get("subs") or []}
                for s in e.get("subs") or []:
                    if s["id"] == "ACTOR" and s["text"].strip():
                        ours[strip(s["text"])][osub.get("ACTOR", "")] += 1
    return ours


def main():
    apply = "--apply" in sys.argv
    ours = collect()
    canonical = {jp: OVERRIDE[jp] for jp in ours if jp in OVERRIDE}
    changed = 0
    for jp, canon in sorted(canonical.items()):
        variants = {v: n for v, n in ours[jp].items() if v.strip() and strip(v) != strip(canon)}
        if variants:
            print(f"{jp} -> {canon!r}  (se cambian: {variants})")
            changed += sum(variants.values())
    print(f"\n{changed} ACTOR texts to change")
    if not apply:
        return
    for name in os.listdir(BATCH_DIR):
        folder = os.path.join(BATCH_DIR, name)
        if not os.path.isdir(folder):
            continue
        for f in os.listdir(folder):
            if not f.endswith("_in.json"):
                continue
            inp = json.load(open(os.path.join(folder, f), encoding="utf-8"))["entries"]
            jp_actor = {e["id"]: next((s["text"] for s in e.get("subs") or [] if s["id"] == "ACTOR"), "")
                        for e in inp}
            outp = os.path.join(folder, f.replace("_in", "_out"))
            if not os.path.exists(outp):
                continue
            data = json.load(open(outp, encoding="utf-8"))
            dirty = False
            for e in data["entries"]:
                jp = strip(jp_actor.get(e["id"], ""))
                if jp not in canonical:
                    continue
                for s in e.get("subs") or []:
                    if s["id"] == "ACTOR" and s["text"].strip() and strip(s["text"]) != strip(canonical[jp]):
                        s["text"] = canonical[jp]
                        dirty = True
            if dirty:
                json.dump(data, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("applied")


if __name__ == "__main__":
    main()
