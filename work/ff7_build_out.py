"""Build and verify one bNNN_out.json of a FF7 Rebirth translation batch.

  python ff7_build_out.py <dir> <NNN>

<dir> is the batch directory (e.g. .../work/batches/8500-GONGE_TxtRes) and <NNN>
the zero-padded batch number. Translations live in <dir>/translations/bNNN.json:

  {"batch": N,
   "entries": [{"id": "...", "text": "...", "subs": [{"id": "ACTOR", "text": "..."}]}]}

Only the `text` values are taken from there; ids, order and sub-entries come from
the _in.json, so they can never drift. A text missing from the translations file
falls back to the official Spanish when the Japanese is empty, and is reported as
an error otherwise. Writes bNNN_out.json and prints the verification report.
"""
import json
import os
import re
import sys

TAG_RE = re.compile(r"<[^<>\r\n]+>")
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    d, nnn = argv
    inp = json.load(open(os.path.join(d, f"b{nnn}_in.json"), encoding="utf-8"))
    tr_path = os.path.join(d, "translations", f"b{nnn}.json")
    tr = {"entries": []}
    if os.path.exists(tr_path):
        tr = json.load(open(tr_path, encoding="utf-8"))
    tr_entries = {e["id"]: e for e in tr.get("entries") or []}

    errors = []
    out_entries = []
    for e in inp["entries"]:
        t = tr_entries.get(e["id"])
        if t is None:
            errors.append(f"[{e['id']}] missing from translations")
            t = {}
        main = t.get("text")
        if main is None:
            if not e["text"].strip():
                main = e.get("es", "")
            else:
                errors.append(f"[{e['id']}] missing text")
                main = ""
        subs = []
        for s in e.get("subs") or []:
            ts = {x["id"]: x for x in t.get("subs") or []}.get(s["id"])
            val = None if ts is None else ts.get("text")
            if val is None:
                if not s["text"].strip():
                    val = s.get("es", "")
                else:
                    errors.append(f"[{e['id']}/{s['id']}] missing text")
                    val = ""
            subs.append({"id": s["id"], "text": val})
        out_entries.append({"id": e["id"], "text": main, "subs": subs})

    # Verification against the Japanese input.
    def units(entry):
        yield entry["id"], entry["text"]
        for s in entry.get("subs") or []:
            yield entry["id"] + "/" + s["id"], s["text"]

    in_flat = [x for e in inp["entries"] for x in units(e)]
    out_flat = [x for e in out_entries for x in units(e)]
    if [k for k, _ in in_flat] != [k for k, _ in out_flat]:
        errors.append("id list differs from the input")
    for (kid, jp), (kout, es) in zip(in_flat, out_flat):
        if kid != kout:
            continue
        if not jp.strip():
            continue
        if not es.strip():
            errors.append(f"[{kid}] empty translation")
            continue
        jt, et = sorted(TAG_RE.findall(jp)), sorted(TAG_RE.findall(es))
        if jt != et:
            errors.append(f"[{kid}] tags differ: JP={jt} ES={et}")
        jn = jp.count("\r\n") + jp.count("\n")
        en = es.count("\r\n") + es.count("\n")
        if jn != en:
            errors.append(f"[{kid}] line breaks: JP={jn} ES={en}")
        cjk = CJK_RE.findall(es)
        if cjk:
            errors.append(f"[{kid}] leftover Japanese {''.join(cjk[:8])!r}")

    if errors:
        print(f"b{nnn}: {len(errors)} error(s), nothing written")
        for x in errors:
            print("  ERROR", x)
        return 1
    dst = os.path.join(d, f"b{nnn}_out.json")
    json.dump({"batch": inp["batch"], "entries": out_entries},
              open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"b{nnn}: OK ({len(out_entries)} entries, {len(out_flat)} texts) -> {os.path.basename(dst)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
