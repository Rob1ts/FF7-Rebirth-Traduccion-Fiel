"""Cross-file consistency check of speaker/character names.

Builds the JP-name -> ES-name mapping from every merged file and reports:
  - one Japanese name translated with several different Spanish names,
  - Spanish names that the official ES localization never uses for that speaker.
"""
import collections
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP_DIR = os.path.join(ROOT, "work", "json", "JP", "JP")
ES_REF_DIR = os.path.join(ROOT, "work", "json", "ES", "ES")
OUT_DIR = os.path.join(ROOT, "work", "out", "ES")


def actor_map(path):
    m = {}
    for e in json.load(open(path, encoding="utf-8")).get("entries") or []:
        for s in e.get("sub_entries") or []:
            if s["id"] == "ACTOR":
                m[e["id"]] = s["text"]
    return m


def main():
    jp_es = collections.defaultdict(collections.Counter)
    official = collections.defaultdict(collections.Counter)
    for f in sorted(glob.glob(os.path.join(OUT_DIR, "*.json"))):
        name = os.path.basename(f)
        jp = actor_map(os.path.join(JP_DIR, name))
        es = actor_map(f)
        ref_path = os.path.join(ES_REF_DIR, name)
        ref = actor_map(ref_path) if os.path.exists(ref_path) else {}
        for k, j in jp.items():
            if not j.strip():
                continue
            jp_es[j][es.get(k, "")] += 1
            if k in ref:
                official[j][ref[k]] += 1
    print(f"{'JP name':14s} {'our translations':40s} official ES")
    inconsistent = 0
    for j, counter in sorted(jp_es.items(), key=lambda x: -sum(x[1].values())):
        ours = ", ".join(f"{v} x{n}" for v, n in counter.most_common(4))
        off = ", ".join(f"{v} x{n}" for v, n in official[j].most_common(3))
        if len([v for v in counter if v]) > 1:
            inconsistent += 1
            print(f"! {j:12s} {ours:40s} {off}")
        else:
            print(f"  {j:12s} {ours:40s} {off}")
    print(f"\n{inconsistent} Japanese names with more than one Spanish translation")


if __name__ == "__main__":
    main()
