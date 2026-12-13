"""Quality check for the Spanish (Spain) translation of FF7 Rebirth.

Compares each translated JSON against the Japanese source and reports:
  - missing / extra entry or sub-entry ids, or reordered ids
  - tags (<color=..>, <i>, <button=..>, <count=..>, <object=..>) lost or altered
  - line break count changed
  - empty text turned into text or vice versa
  - leftover CJK characters (untranslated Japanese)
  - suspiciously short translations (possible truncation)
  - exact copies of the Japanese source

Usage: python qa.py [file.json ...]     (defaults to every file under work/out/ES)
Exit code 1 if any file has errors, 0 otherwise.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "work", "json", "JP", "JP")
ES_REF_DIR = os.path.join(ROOT, "work", "json", "ES", "ES")
OUT_DIR = os.path.join(ROOT, "work", "out", "ES")

TAG_RE = re.compile(r"<[^<>\r\n]+>")
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff]")

# Wrong variants -> canonical form. Checked in every translated text (whole words).
TERMINOLOGY = {
    "Sefirot": "Sephiroth",
    "Sephirot": "Sephiroth",
    "Sephirothh": "Sephiroth",
    "Sefiroth": "Sephiroth",
    "Aerith": "Aeris",
    "Barrett": "Barret",
    "Barett": "Barret",
    "Tiffa": "Tifa",
    "Yufi": "Yuffie",
    "Yuffi": "Yuffie",
    "Kirie": "Kyrie",
    "Caith Sith": "Cait Sith",
    "Midgard": "Midgar",
    "Shin-Ra": "Shinra",
}
TERMINOLOGY_RE = {k: re.compile(r"\b" + re.escape(k) + r"\b") for k in TERMINOLOGY}


def flatten(entry):
    """[(logical_id, text)] for an entry and its sub-entries, in order."""
    out = [(entry["id"], entry["text"])]
    for s in entry.get("sub_entries") or []:
        out.append((entry["id"] + "/" + s["id"], s["text"]))
    return out


def qa_file(path):
    name = os.path.basename(path)
    src_path = os.path.join(SRC_DIR, name)
    errors, warnings = [], []
    if not os.path.exists(src_path):
        return [f"{name}: no Japanese source with the same name"], []
    src = json.load(open(src_path, encoding="utf-8"))
    out = json.load(open(path, encoding="utf-8"))
    es_path = os.path.join(ES_REF_DIR, name)
    es_ref = {}
    if os.path.exists(es_path):
        es_ref = {e["id"]: e for e in json.load(open(es_path, encoding="utf-8")).get("entries") or []}

    if out.get("language") != src.get("language"):
        errors.append(f"language field changed: {src.get('language')!r} -> {out.get('language')!r}")

    src_entries = src.get("entries") or []
    out_entries = out.get("entries") or []
    src_flat = [x for e in src_entries for x in flatten(e)]
    out_flat = [x for e in out_entries for x in flatten(e)]

    if [k for k, _ in src_flat] != [k for k, _ in out_flat]:
        s_ids, o_ids = [k for k, _ in src_flat], [k for k, _ in out_flat]
        missing = [k for k in s_ids if k not in set(o_ids)]
        extra = [k for k in o_ids if k not in set(s_ids)]
        errors.append(
            f"id list differs (order/shape): {len(s_ids)} JP vs {len(o_ids)} ES; "
            f"missing={missing[:5]} extra={extra[:5]}"
        )

    pairs = list(zip(src_flat, out_flat))
    es_flat = {k: v for e in (es_ref.values()) for k, v in flatten(e)}
    for (kid, jp), (kout, es) in pairs:
        if kid != kout:
            continue
        where = f"[{kid}]"
        jp_empty, es_empty = not jp.strip(), not es.strip()
        if jp_empty:
            # Japanese empty: the official Spanish text (if any) must be kept, never lost.
            official = es_flat.get(kid, "")
            if official.strip() and es_empty:
                errors.append(f"{where} official Spanish text was erased: {official!r}")
            elif es.strip() and not official.strip():
                warnings.append(f"{where} text invented where JP and official ES are empty: {es!r}")
            continue
        if es_empty:
            errors.append(f"{where} translation is empty but JP is {jp!r}")
            continue
        jp_tags, es_tags = sorted(TAG_RE.findall(jp)), sorted(TAG_RE.findall(es))
        if jp_tags != es_tags:
            errors.append(f"{where} tags differ: JP={jp_tags} ES={es_tags}")
        if jp.count("\r\n") + jp.count("\n") != es.count("\r\n") + es.count("\n"):
            warnings.append(f"{where} line breaks: JP={jp.count(chr(13) + chr(10))} ES={es.count(chr(13) + chr(10))}")
        cjk = CJK_RE.findall(es)
        if cjk:
            errors.append(f"{where} leftover Japanese {''.join(cjk[:8])!r} in {es!r}")
        bad = [ch for ch in "«»…\u3000\u00a0" if ch in es]
        if bad:
            warnings.append(f"{where} unsupported characters {bad} in {es!r}")
        for wrong, right in TERMINOLOGY.items():
            if TERMINOLOGY_RE[wrong].search(es):
                warnings.append(f"{where} uses {wrong!r}, should be {right!r}")
        if es.strip() == jp.strip():
            warnings.append(f"{where} identical to Japanese source")
        elif len(es) < max(3, len(jp) // 4):
            warnings.append(f"{where} very short: JP {len(jp)} chars -> ES {len(es)} chars")
        official = es_flat.get(kid, "")
        if official.strip() and len(es) > 1.6 * len(official) + 20:
            warnings.append(f"{where} much longer than official ES: {len(official)} -> {len(es)} chars")
    return errors, warnings


def main(argv):
    files = argv or sorted(glob.glob(os.path.join(OUT_DIR, "*.json")))
    total_err = total_warn = 0
    for f in files:
        errors, warnings = qa_file(f)
        total_err += len(errors)
        total_warn += len(warnings)
        status = "OK " if not errors else "ERR"
        print(f"{status} {os.path.basename(f)}: {len(errors)} errors, {len(warnings)} warnings")
        for e in errors[:15]:
            print("   ERROR ", e)
        if len(errors) > 15:
            print(f"   ... {len(errors) - 15} more errors")
        for w in warnings[:5]:
            print("   warn  ", w)
    print(f"\nTOTAL: {total_err} errors, {total_warn} warnings in {len(files)} files")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
