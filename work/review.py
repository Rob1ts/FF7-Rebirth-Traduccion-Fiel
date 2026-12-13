"""Automated review passes over every merged file (work/out/ES).

Checks:
  1. entries still identical to the Japanese (untranslated), grouped by file
  2. Spanish text identical to the official ENGLISH instead of the Japanese
     (a sign the line was copied from the English localization)
  3. leftover English sentences in the Spanish
  4. Latin-American vocabulary (should be Spain Spanish)
  5. key-game-term consistency (same Japanese term -> same Spanish term)
  6. length outliers vs the official Spanish (possible overflow)
  7. empty translations where the Japanese has text
"""
import collections
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP_DIR = os.path.join(ROOT, "work", "json", "JP", "JP")
ES_DIR = os.path.join(ROOT, "work", "json", "ES", "ES")
US_DIR = os.path.join(ROOT, "work", "json", "US", "US")
OUT_DIR = os.path.join(ROOT, "work", "out", "ES")

CJK = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff]")
ENG = re.compile(r"\b(the|you|your|and|with|that|this|have|will|from|what|there|they|would|could|should)\b", re.I)
LATAM = {
    r"\bcomputadora\b": "ordenador", r"\bcarro\b": "coche", r"\bcelular\b": "móvil",
    r"\bmanejar\b": "conducir", r"\bplaticar\b": "hablar", r"\bplayera\b": "camiseta",
    r"\bjugo\b": "zumo", r"\bboleto\b": "billete", r"\brentar\b": "alquilar",
    r"\baterrizar\b": "?", r"\bcuadra\b": "manzana", r"\bfrijoles\b": "alubias",
    r"\bheladera\b": "nevera", r"\bpileta\b": "piscina", r"\bcolectivo\b": "autobús",
    r"\bpibe\b": "chaval", r"\bchabón\b": "chaval", r"\bche\b": "?",
}
TERMS = {
    "マテリア": "materia", "魔晄": "mako", "神羅": "Shinra", "チョコボ": "chocobo",
    "召喚": "invocación", "リミット": "límite", "ソルジャー": "Soldado",
    "タークス": "Turcos", "ウェポン": "arma", "ライフストリーム": "corriente vital",
    "ジェノバ": "Jenova", "セフィロス": "Sephiroth", "エアリス": "Aeris",
}


def flat(path):
    out = []
    for e in json.load(open(path, encoding="utf-8")).get("entries") or []:
        out.append((e["id"], e["text"]))
        for s in e.get("sub_entries") or []:
            out.append((e["id"] + "/" + s["id"], s["text"]))
    return out


def main():
    identical = collections.Counter()
    from_english = collections.Counter()
    english_left = []
    latam = collections.Counter()
    term_variants = collections.defaultdict(collections.Counter)
    too_long = collections.Counter()
    empty = collections.Counter()
    for f in sorted(glob.glob(os.path.join(OUT_DIR, "*.json"))):
        name = os.path.basename(f)
        jp = dict(flat(os.path.join(JP_DIR, name)))
        out = dict(flat(f))
        es = dict(flat(os.path.join(ES_DIR, name))) if os.path.exists(os.path.join(ES_DIR, name)) else {}
        us = dict(flat(os.path.join(US_DIR, name))) if os.path.exists(os.path.join(US_DIR, name)) else {}
        for k, j in jp.items():
            t = out.get(k, "")
            if not j.strip():
                continue
            if not t.strip():
                empty[name] += 1
                continue
            if t == j:
                identical[name] += 1
            if us.get(k) and t.strip() == us[k].strip() and j != us[k]:
                from_english[name] += 1
            if not CJK.search(j) and ENG.search(j):
                pass
            elif ENG.search(t) and not CJK.search(t):
                english_left.append((name, k, t[:90]))
            for rx, good in LATAM.items():
                for m in re.finditer(rx, t, re.I):
                    latam[(m.group(0).lower(), good)] += 1
            if es.get(k):
                if len(t) > 1.8 * len(es[k]) + 30:
                    too_long[name] += 1
            for jp_term, es_term in TERMS.items():
                if jp_term in j:
                    m = re.search(es_term, t, re.I)
                    if m:
                        term_variants[jp_term][m.group(0).lower()] += 1
    print("== idénticos al japonés (sin traducir) ==")
    for n, c in identical.most_common():
        print(f"  {n}: {c}")
    print("== idénticos al inglés oficial ==")
    for n, c in from_english.most_common():
        print(f"  {n}: {c}")
    print("== textos vacíos con japonés no vacío ==")
    for n, c in empty.most_common():
        print(f"  {n}: {c}")
    print(f"== posibles restos de inglés: {len(english_left)} ==")
    for x in english_left[:15]:
        print("  ", x)
    print("== vocabulario no de España ==")
    for (w, good), c in latam.most_common(20):
        print(f"  {w} x{c} -> {good}")
    print("== variantes de términos clave ==")
    for jp_term, counter in term_variants.items():
        if len(counter) > 1:
            print(f"  {jp_term}: {dict(counter)}")
    print("== mucho más largos que el oficial ==")
    for n, c in too_long.most_common():
        print(f"  {n}: {c}")


if __name__ == "__main__":
    main()
