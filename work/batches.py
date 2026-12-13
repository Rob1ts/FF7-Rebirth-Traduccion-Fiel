"""Split a JP JSON file into translation batches and assemble them back.

  python batches.py split <name.json> [--size 25]
      -> work/batches/<name>/bNNN_in.json  ({"batch": n, "entries": [{id, text, subs:[{id,text}]}]})
  python batches.py merge <name.json>
      -> work/out/ES/<name.json>, rebuilt from the JP file with the translations of
         every bNNN_out.json (same ids, same order, same sub-entries).

A batch is complete only when its _out.json exists and has every id of its _in.json.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP_DIR = os.path.join(ROOT, "work", "json", "JP", "JP")
ES_REF_DIR = os.path.join(ROOT, "work", "json", "ES", "ES")
BATCH_DIR = os.path.join(ROOT, "work", "batches")
OUT_DIR = os.path.join(ROOT, "work", "out", "ES")


def units(entries):
    """Number of translatable units (main text + every sub-entry)."""
    return sum(1 + len(e.get("sub_entries") or []) for e in entries)


def split(name, size):
    src = json.load(open(os.path.join(JP_DIR, name), encoding="utf-8"))
    es_path = os.path.join(ES_REF_DIR, name)
    es_ref = {}
    if os.path.exists(es_path):
        es_ref = {e["id"]: e for e in json.load(open(es_path, encoding="utf-8")).get("entries") or []}
    entries = src.get("entries") or []
    out_dir = os.path.join(BATCH_DIR, name[:-5])
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    cur = []
    def flush():
        nonlocal n, cur
        if not cur:
            return
        items = []
        for e in cur:
            o = es_ref.get(e["id"]) or {}
            subs_es = {s["id"]: s["text"] for s in o.get("sub_entries") or []}
            items.append({
                "id": e["id"],
                "text": e["text"],
                "subs": [{"id": s["id"], "text": s["text"], "es": subs_es.get(s["id"], "")}
                         for s in e.get("sub_entries") or []],
                "es": o.get("text", ""),
            })
        path = os.path.join(out_dir, f"b{n:03d}_in.json")
        # ASCII-escaped: the Japanese survives byte for byte and the file is pure ASCII,
        # so the translator can never mangle it while copying.
        json.dump({"batch": n, "file": name, "entries": items}, open(path, "w", encoding="utf-8"),
                  ensure_ascii=True, indent=1)
        n += 1
        cur = []
    for e in entries:
        cur.append(e)
        if units(cur) >= size:
            flush()
    flush()
    print(f"{name}: {len(entries)} entries, {units(entries)} units -> {n} batches in {out_dir}")


def normalize(text):
    """Characters the official Spanish never uses (the font may not have them)."""
    return (text.replace("\u3000", " ").replace("\u00a0", " ")
            .replace("«", '"').replace("»", '"')
            .replace("…", "...")
            .replace("–", "-").replace("—", "-"))


def merge(name, force=False):
    src = json.load(open(os.path.join(JP_DIR, name), encoding="utf-8"))
    # The asset stores the language code: it must be the TARGET language (ES),
    # not the Japanese of the source file, or the game treats the text as JP.
    src["language"] = "ES"
    es_path = os.path.join(ES_REF_DIR, name)
    es_ref = {}
    if os.path.exists(es_path):
        es_ref = {e["id"]: e for e in json.load(open(es_path, encoding="utf-8")).get("entries") or []}
    out_dir = os.path.join(BATCH_DIR, name[:-5])
    translated = {}
    pending = []
    for b in sorted(f for f in os.listdir(out_dir) if f.endswith("_in.json")):
        base = b[:-8]
        inp = json.load(open(os.path.join(out_dir, b), encoding="utf-8"))
        outp = os.path.join(out_dir, base + "_out.json")
        if not os.path.exists(outp):
            pending.append(base)
            continue
        out = json.load(open(outp, encoding="utf-8"))
        ids = {e["id"]: e for e in out.get("entries") or []}
        for e in inp["entries"]:
            t = ids.get(e["id"])
            if t is None:
                pending.append(base)
                continue
            translated[e["id"]] = t
    for e in src.get("entries") or []:
        t = translated.get(e["id"])
        if t is not None:
            e["text"] = normalize(t["text"])
            subs = {s["id"]: normalize(s["text"]) for s in t.get("subs") or []}
            for s in e.get("sub_entries") or []:
                if s["id"] in subs:
                    s["text"] = subs[s["id"]]
    # Where the Japanese is empty the official Spanish may still have text
    # (added by the official translators): keep it instead of erasing it.
    kept = 0
    for e in src.get("entries") or []:
        o = es_ref.get(e["id"])
        if not o:
            continue
        if not e["text"].strip() and o["text"].strip():
            e["text"] = o["text"]
            kept += 1
        os_subs = {s["id"]: s["text"] for s in o.get("sub_entries") or []}
        for s in e.get("sub_entries") or []:
            if not s["text"].strip() and os_subs.get(s["id"], "").strip():
                s["text"] = os_subs[s["id"]]
                kept += 1
    if kept:
        print(f"{name}: kept official Spanish for {kept} texts that are empty in Japanese")
    os.makedirs(OUT_DIR, exist_ok=True)
    dst = os.path.join(OUT_DIR, name)
    if pending and not force:
        print(f"{name}: NOT merged, {len(pending)} batches pending ({pending[:5]}...). "
              f"The output would mix Japanese into the game. Use --force to merge anyway.")
        return
    json.dump(src, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{name}: wrote {dst}" + (f" (pending batches: {pending})" if pending else " (all batches merged)"))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "split":
        size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 25
        split(name, size)
    elif cmd == "merge":
        merge(name, force="--force" in sys.argv)
    else:
        print(__doc__)
        sys.exit(2)
