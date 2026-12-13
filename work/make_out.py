import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import json, re, sys

BATCH_DIR = os.path.join(ROOT, 'work', 'batches', '8300-CORLE_TxtRes')
TR_DIR = os.path.join(ROOT, 'work', 'translations')

JA_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")
TAG_RE = re.compile(r"<[^>]*>")
NL = "\r\n"


def balance_lines(text, want):
    """Adjust the number of '\\r\\n' breaks in text to exactly `want`,
    keeping wording intact. Returns (new_text, changed)."""
    lines = text.split(NL)
    have = len(lines) - 1
    if have == want:
        return text, False
    if have > want:
        # merge shortest adjacent pair(s)
        while len(lines) - 1 > want:
            i = min(range(len(lines) - 1), key=lambda k: len(lines[k]) + len(lines[k + 1]))
            a, b = lines[i], lines[i + 1]
            sep = "" if (a.endswith(" ") or b.startswith(" ") or not a or not b) else " "
            if a.endswith(" "):
                sep = ""
            merged = a + sep + b
            lines[i:i + 2] = [merged]
        return NL.join(lines), True
    # need more breaks: split longest line at a space near proportional point
    while len(lines) - 1 < want:
        i = max(range(len(lines)), key=lambda k: len(lines[k]))
        line = lines[i]
        target = len(line) // 2
        best = None
        for m in re.finditer(r" ", line):
            if m.start() == 0 or m.start() == len(line) - 1:
                continue
            d = abs(m.start() - target)
            if best is None or d < best[1]:
                best = (m.start(), d)
        if best is None:
            return NL.join(lines), True
        pos = best[0]
        lines[i:i + 1] = [line[:pos], line[pos + 1:]]
    return NL.join(lines), True


def check_text(src, dst, where, problems, fix):
    if TAG_RE.findall(src) != TAG_RE.findall(dst):
        problems.append(f"{where}: etiquetas {TAG_RE.findall(src)} != {TAG_RE.findall(dst)}")
    if src.count(NL) != dst.count(NL):
        if fix:
            dst, changed = balance_lines(dst, src.count(NL))
            print(f"  ajustado {where}: '{dst}'")
            return dst
        problems.append(f"{where}: saltos de linea {src.count(NL)} != {dst.count(NL)}")
    if JA_RE.search(dst):
        problems.append(f"{where}: caracteres japoneses quedan: {JA_RE.findall(dst)!r}")
    if "\u3000" in dst:
        problems.append(f"{where}: espacio ideografico U+3000")
    if "\u2026" in dst:
        problems.append(f"{where}: puntos suspensivos U+2026")
    if "\u300c" in dst or "\u300d" in dst:
        problems.append(f"{where}: comillas japonesas")
    return dst


def main(n, fix=False):
    in_path = f"{BATCH_DIR}\\b{n:03d}_in.json"
    tr_path = f"{TR_DIR}\\b{n:03d}.json"
    out_path = f"{BATCH_DIR}\\b{n:03d}_out.json"
    data = json.load(open(in_path, encoding="utf-8"))
    tr = json.load(open(tr_path, encoding="utf-8"))
    entries = []
    problems = []
    for e in data["entries"]:
        t = tr.get(e["id"])
        if t is None:
            problems.append(f"falta traduccion para {e['id']}")
            t = {"text": "", "subs": {}}
        out = {"id": e["id"], "text": t.get("text", "")}
        out["text"] = check_text(e["text"], out["text"], e["id"], problems, fix)
        subs = []
        for s in e.get("subs", []):
            st = t.get("subs", {}).get(s["id"])
            if st is None:
                problems.append(f"falta traduccion de sub {e['id']}/{s['id']}")
                st = ""
            st = check_text(s["text"], st, f"{e['id']}/{s['id']}", problems, fix)
            subs.append({"id": s["id"], "text": st})
        if subs:
            out["subs"] = subs
        entries.append(out)
    if len(entries) != len(data["entries"]):
        problems.append("numero de entradas distinto")
    if problems:
        print("PROBLEMAS:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    json.dump({"batch": data["batch"], "entries": entries}, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"OK b{n:03d}: {len(entries)} entradas, {sum(len(e.get('subs', [])) for e in entries)} subs -> {out_path}")


if __name__ == "__main__":
    args = sys.argv[1:]
    fix = "--fix" in args
    n = int([a for a in args if a != "--fix"][0])
    main(n, fix)
