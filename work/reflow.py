#!/usr/bin/env python3
# Ajusta los saltos de linea (\r\n) de los _out.json al numero del japones.
import json, os, sys

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "batches", "8200-JUNOE_TxtRes")

def nl(s):
    return s.count("\r\n") + s.count("\\r\\n")

def in_tag(text, idx):
    # True si idx esta dentro de un <...>
    a = text.rfind("<", 0, idx)
    b = text.rfind(">", 0, idx)
    return a > b

def split_words(text):
    # divide en palabras conservando indices
    words, i, n = [], 0, len(text)
    while i < n:
        if text[i] == " ":
            i += 1
            continue
        j = i
        while j < n and text[j] != " ":
            j += 1
        words.append((i, j))
        i = j
    return words

def reflow(ja, es):
    jn, en = nl(ja), nl(es)
    if jn == en:
        return es
    # normaliza a una linea
    flat = es.replace("\r\n", " ").replace("\\r\n", " ").replace("\\r\\n", " ")
    while "  " in flat:
        flat = flat.replace("  ", " ")
    if jn == 0:
        return flat
    # longitudes objetivo por linea segun el japones
    ja_lines = ja.replace("\\r\\n", "\r\n").split("\r\n")
    total = sum(len(l) for l in ja_lines) or 1
    lens = [len(l) / total for l in ja_lines]
    words = split_words(flat)
    if not words:
        return flat
    target = len(flat)
    # posiciones de corte objetivo (acumuladas)
    cuts = []
    acc = 0.0
    for k in range(jn):
        acc += lens[k]
        cuts.append(acc * target)
    # elegir espacios mas cercanos a cada corte, sin repetir
    spaces = [i for i in range(1, len(flat)) if flat[i] == " " and not in_tag(flat, i) and flat[i-1] != " "]
    chosen = []
    used = set()
    for c in cuts:
        best = None
        for sp in spaces:
            if sp in used:
                continue
            if best is None or abs(sp - c) < abs(best - c):
                best = sp
        if best is not None:
            used.add(best)
            chosen.append(best)
    chosen.sort()
    out = []
    prev = 0
    for c in chosen:
        out.append(flat[prev:c].strip())
        prev = c + 1
    out.append(flat[prev:].strip())
    return "\r\n".join(x for x in out)

def fix(n, write=True):
    inp = os.path.join(DIR, "b%03d_in.json" % n)
    outp = os.path.join(DIR, "b%03d_out.json" % n)
    a = json.load(open(inp, encoding="utf-8"))
    b = json.load(open(outp, encoding="utf-8"))
    changed = 0
    for ea, eb in zip(a["entries"], b["entries"]):
        if ea["text"].strip() and nl(ea["text"]) != nl(eb.get("text", "")):
            eb["text"] = reflow(ea["text"], eb["text"])
            changed += 1
        for sa, sb in zip(ea["subs"], eb.get("subs", [])):
            if sa["text"].strip() and nl(sa["text"]) != nl(sb.get("text", "")):
                sb["text"] = reflow(sa["text"], sb["text"])
                changed += 1
    if write and changed:
        json.dump(b, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return changed

if __name__ == "__main__":
    total = 0
    for s in sys.argv[1:]:
        total += fix(int(s))
    print("ajustes:", total)
