"""Build the installable Spanish (Spain) mod for FINAL FANTASY VII REBIRTH.

For every translated JSON in work/out/ES that has an official ES asset:
  1. import the JSON into a copy of the official ES .uasset (ff7r-text-tool),
  2. store the result under the same IoStore chunk id the game uses for that
     package (taken from the unpacked original container manifest),
Then pack every chunk into one IoStore container (retoc pack-raw) and add the
empty companion .pak, exactly like the game's own containers.

Usage: python build_mod.py [--install]
"""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_PAKS = r"E:\Juegos\FINAL FANTASY VII REBIRTH\End\Content\Paks"
TOOLS = os.path.join(ROOT, "tools")
TEXTTOOL = os.path.join(TOOLS, "texttool", "ff7r-text-tool.exe")
RETOC = os.path.join(TOOLS, "retoc", "retoc.exe")
REPAK = os.path.join(TOOLS, "repak", "repak.exe")
ES_ASSETS = os.path.join(ROOT, "extract", "chunk1", "Text", "ES")
RAW_CHUNK1 = os.path.join(ROOT, "work", "raw_chunk1")
OUT_JSON = os.path.join(ROOT, "work", "out", "ES")
BUILD = os.path.join(ROOT, "work", "build")
MOD_NAME = "FF7Rebirth_ES_Mod_P"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("FAILED:", " ".join(cmd))
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        sys.exit(1)
    return r.stdout


def ensure_raw_chunk1():
    if os.path.exists(os.path.join(RAW_CHUNK1, "manifest.json")):
        return
    os.makedirs(os.path.dirname(RAW_CHUNK1), exist_ok=True)
    run([RETOC, "unpack-raw", os.path.join(GAME_PAKS, "pakchunk1-WindowsNoEditor.utoc"), RAW_CHUNK1])


def main():
    install = "--install" in sys.argv
    ensure_raw_chunk1()
    paths = json.load(open(os.path.join(RAW_CHUNK1, "manifest.json"), encoding="utf-8"))
    chunk_id_by_path = {v.replace("../../../", "").replace("/", os.sep).lower(): k
                        for k, v in paths["chunk_paths"].items()}

    files = sorted(f for f in os.listdir(OUT_JSON) if f.endswith(".json"))
    print(f"translated files: {len(files)}")

    shutil.rmtree(BUILD, ignore_errors=True)
    mod_raw = os.path.join(BUILD, "mod_raw")
    os.makedirs(os.path.join(mod_raw, "chunks"))
    used, skipped = {}, []
    for f in files:
        asset = os.path.join(ES_ASSETS, f[:-5] + ".uasset")
        if not os.path.exists(asset):
            skipped.append((f, "no ES asset"))
            continue
        rel = os.path.join("End", "Content", "Text", "ES", f[:-5] + ".uasset")
        cid = chunk_id_by_path.get(rel.lower())
        if not cid:
            skipped.append((f, "no chunk id"))
            continue
        imp_dir = os.path.join(BUILD, "import", f[:-5])
        os.makedirs(imp_dir)
        src_asset = os.path.join(imp_dir, os.path.basename(asset))
        shutil.copy(asset, src_asset)
        run([TEXTTOOL, "-m", "import", "-f", "json", "-o", os.path.join(imp_dir, "out"),
             os.path.join(OUT_JSON, f), src_asset])
        shutil.copy(os.path.join(imp_dir, "out", os.path.basename(asset)),
                    os.path.join(mod_raw, "chunks", cid))
        used[f] = cid

    if not used:
        print("nothing to pack")
        return
    manifest = {"chunk_paths": {cid: "../../../" + os.path.join("End", "Content", "Text", "ES", f[:-5] + ".uasset").replace(os.sep, "/")
                                for f, cid in used.items()},
                "version": paths["version"], "mount_point": paths["mount_point"]}
    json.dump(manifest, open(os.path.join(mod_raw, "manifest.json"), "w", encoding="utf-8"), indent=1)

    mod_out = os.path.join(BUILD, "mod_out")
    os.makedirs(mod_out)
    run([RETOC, "pack-raw", mod_raw, os.path.join(mod_out, MOD_NAME + ".utoc")])
    empty = os.path.join(BUILD, "empty")
    os.makedirs(empty, exist_ok=True)
    run([REPAK, "pack", "-m", "/", "--version", "V11", empty, os.path.join(mod_out, MOD_NAME + ".pak")])

    print(f"packed {len(used)} text files into {mod_out}")
    for f, why in skipped:
        print(f"  skipped {f}: {why}")
    if install:
        dest = os.path.join(GAME_PAKS, "~mods")
        os.makedirs(dest, exist_ok=True)
        for ext in (".pak", ".utoc", ".ucas"):
            shutil.copy(os.path.join(mod_out, MOD_NAME + ext), dest)
        print(f"installed to {dest}")


if __name__ == "__main__":
    main()
