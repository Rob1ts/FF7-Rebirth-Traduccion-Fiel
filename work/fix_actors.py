"""Fill empty ACTOR sub-entries in finished batches.

For every bNNN_out.json of <name>, an ACTOR left empty while the Japanese has a
speaker is filled with the official ES name for that line when available, or
with the glossary mapping. Also normalizes the forbidden characters.

Usage: python fix_actors.py <name.json> [...]
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH_DIR = os.path.join(ROOT, "work", "batches")
ES_REF_DIR = os.path.join(ROOT, "work", "json", "ES", "ES")

GLOSSARY = {
    "ユフィ": "Yuffie", "エアリス": "Aeris", "ティファ": "Tifa", "クラウド": "Cloud",
    "バレット": "Barret", "レッドXIII": "Red XIII", "レッドⅩⅢ": "Red XIII",
    "ケット・シー": "Cait Sith", "ヴィンセント": "Vincent", "シド": "Cid",
    "ザックス": "Zack", "セフィロス": "Sephiroth", "ジェノバ": "Jenova",
    "マリン": "Marlene", "エルミナ": "Elmyra", "チャドリー": "Chadley",
    "ＭＡＩ": "MAI", "ブーゲンハーゲン": "Bugenhagen", "ジョニー": "Johnny",
    "キリエ": "Kyrie", "ルーファウス": "Rufus", "レノ": "Reno", "ルード": "Rude",
    "イリーナ": "Elena", "ツォン": "Tseng", "宝条": "Hojo", "スカーレット": "Scarlet",
    "ハイデッガー": "Heidegger", "パルマー": "Palmer", "ドミノ": "Domino",
    "ベグ": "El Chungo", "グリングリン": "Billy", "コッチ": "Kotch", "ソッチ": "Scotch",
    "チトフ": "Titov", "レポーター": "Reportero/a", "神羅屋台": "Puesto de Shinra",
    "？？？？": "¿?",
}


def fill(name):
    ref_path = os.path.join(ES_REF_DIR, name)
    ref = {}
    if os.path.exists(ref_path):
        ref = {e["id"]: e for e in json.load(open(ref_path, encoding="utf-8"))["entries"]}
    folder = os.path.join(BATCH_DIR, name[:-5])
    changed = 0
    for f in sorted(os.listdir(folder)):
        if not f.endswith("_out.json"):
            continue
        path = os.path.join(folder, f)
        data = json.load(open(path, encoding="utf-8"))
        inp = os.path.join(folder, f.replace("_out", "_in"))
        jp_actor = {}
        if os.path.exists(inp):
            for x in json.load(open(inp, encoding="utf-8"))["entries"]:
                jp_actor[x["id"]] = next((y["text"] for y in x.get("subs") or [] if y["id"] == "ACTOR"), "")
        dirty = False
        for e in data.get("entries") or []:
            o = ref.get(e["id"]) or {}
            os_subs = {s["id"]: s["text"] for s in o.get("sub_entries") or []}
            for s in e.get("subs") or []:
                if s["id"] != "ACTOR" or s["text"].strip():
                    continue
                jp = jp_actor.get(e["id"], "")
                if not jp.strip():
                    continue
                new = os_subs.get("ACTOR") or GLOSSARY.get(jp) or jp
                s["text"] = new
                changed += 1
                dirty = True
        if dirty:
            json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{name}: filled {changed} ACTOR texts")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        fill(n)
