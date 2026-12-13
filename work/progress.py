"""Inventory of translation progress per file (batches done / total)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH_DIR = os.path.join(ROOT, "work", "batches")
OUT_DIR = os.path.join(ROOT, "work", "out", "ES")

rows = []
for name in sorted(os.listdir(BATCH_DIR)):
    d = os.path.join(BATCH_DIR, name)
    if not os.path.isdir(d):
        continue
    ins = [f for f in os.listdir(d) if f.endswith("_in.json")]
    outs = {f[:-9] for f in os.listdir(d) if f.endswith("_out.json")}
    done = sum(1 for f in ins if f[:-8] in outs)
    merged = os.path.exists(os.path.join(OUT_DIR, name + ".json"))
    rows.append((name, done, len(ins), merged))
for name, done, total, merged in rows:
    pct = 100 * done / total if total else 0
    state = "COMPLETO" if done == total else "parcial"
    print(f"{name:28s} {done:4d}/{total:<4d} ({pct:5.1f}%) {state:9s} fusionado={'sí' if merged else 'no'}")
print(f"\nTotal: {sum(r[1] for r in rows)}/{sum(r[2] for r in rows)} lotes")
