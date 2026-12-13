"""Verify every chunk stored in the built mod equals the imported .uasset."""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RETOC = os.path.join(ROOT, "tools", "retoc", "retoc.exe")
MOD = os.path.join(ROOT, "work", "build", "mod_out", "FF7Rebirth_ES_Mod_P.utoc")
manifest = json.load(open(os.path.join(ROOT, "work", "build", "mod_raw", "manifest.json"), encoding="utf-8"))
tmp = os.path.join(ROOT, "work", "build", "verify.bin")
ok = bad = 0
for cid, path in manifest["chunk_paths"].items():
    subprocess.run([RETOC, "get", MOD, cid, tmp], check=True, capture_output=True)
    stored = open(tmp, "rb").read()
    name = os.path.basename(path)[:-7]
    imported = open(os.path.join(ROOT, "work", "build", "import", name, "out", os.path.basename(path)), "rb").read()
    if stored == imported:
        ok += 1
    else:
        bad += 1
        print("MISMATCH:", path)
os.remove(tmp)
print(f"verified {ok} chunks identical, {bad} mismatched")
