ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
"""Build bNNN_out.json from bNNN_in.json plus translations in tNNN.py.

tNNN.py defines:
  T = {entry_id: "translated main text", ...}
  S = {(entry_id, sub_id): "translated sub text", ...}   (only where needed)

The ACTOR name table (actors.py) fills subs automatically.
Empty Japanese text -> empty translation.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(ROOT, 'work', 'batches', '8200-JUNOE_TxtRes')

sys.path.insert(0, HERE)
from actors import ACTOR  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(n):
    inp = json.load(open(f"{BASE}/b{n:03d}_in.json", encoding="utf-8"))
    tp = f"{HERE}/translations/t{n:03d}.py"
    mod = load(f"t{n:03d}", tp)
    T = getattr(mod, "T", {})
    S = getattr(mod, "S", {})
    missing = []
    out = {"batch": n, "entries": []}
    for e in inp["entries"]:
        jp = e["text"]
        if jp.strip() == "":
            text = ""
        else:
            text = T.get(e["id"])
            if text is None:
                missing.append(e["id"])
                text = ""
        subs = []
        for s in e.get("subs") or []:
            sjp = s["text"]
            if sjp.strip() == "":
                stext = ""
            else:
                key = (e["id"], s["id"])
                stext = S.get(key) or ACTOR.get(sjp)
                if stext is None:
                    missing.append(f"{e['id']}/{s['id']} ACTOR={sjp!r}")
                    stext = ""
            subs.append({"id": s["id"], "text": stext})
        item = {"id": e["id"], "text": text}
        if (e.get("subs") is not None):
            item["subs"] = subs
        out["entries"].append(item)
    if missing:
        print("MISSING TRANSLATIONS:")
        for m in missing:
            print("  ", m)
        sys.exit(1)
    with open(f"{BASE}/b{n:03d}_out.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"b{n:03d}_out.json written ({len(out['entries'])} entries)")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        build(int(a))
