# -*- coding: utf-8 -*-
"""Driver de traduccion para los lotes b340-b679 de Resident_TxtRes.

Uso: python driver.py NNN
Lee  bNNN_in.json  y  tr/bNNN_tr.json  (mapa id -> {"text": "...", "subs": ["..."]})
Escribe bNNN_out.json (UTF-8, ensure_ascii=False, indent=1) tras validar.
Las traducciones se escriben con \n y aqui se normalizan a \r\n.
"""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCHDIR = os.path.join(BASE, "batches", "Resident_TxtRes")
TRDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tr")

TAG_RE = re.compile(r"<[^>]*>")
JP_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\u3005\u3006]")


def norm(s):
    return s.replace("\r\n", "\n").replace("\r", "\n")


def check_text(ja, es, ctx, errs):
    if not ja:
        if es:
            errs.append(f"{ctx}: el japones esta vacio pero la traduccion no")
        return
    if not es:
        errs.append(f"{ctx}: traduccion vacia")
        return
    tja = sorted(TAG_RE.findall(ja))
    tes = sorted(TAG_RE.findall(es))
    if tja != tes:
        errs.append(f"{ctx}: etiquetas distintas {tja} != {tes}")
    if ja.count("\r\n") != es.count("\r\n"):
        errs.append(f"{ctx}: saltos de linea {ja.count(chr(13)+chr(10))} != {es.count(chr(13)+chr(10))}")
    if JP_RE.search(es):
        errs.append(f"{ctx}: quedan caracteres japoneses {JP_RE.findall(es)[:6]}")
    if "\u3000" in es:
        errs.append(f"{ctx}: queda espacio ideografico U+3000")
    if len(es) > 4 * len(ja) + 40:
        errs.append(f"{ctx}: traduccion sospechosamente larga ({len(es)} vs {len(ja)})")


def main(n):
    inp = os.path.join(BATCHDIR, "b%03d_in.json" % n)
    trp = os.path.join(TRDIR, "b%03d_tr.json" % n)
    out = os.path.join(BATCHDIR, "b%03d_out.json" % n)
    data = json.load(open(inp, encoding="utf-8"))
    tr = json.load(open(trp, encoding="utf-8"))
    entries = data["entries"]
    errs = []
    ids = [e["id"] for e in entries]
    missing = [i for i in ids if i not in tr]
    extra = [i for i in tr if i not in ids]
    if missing:
        errs.append(f"faltan ids: {missing[:5]}")
    if extra:
        errs.append(f"ids sobrantes: {extra[:5]}")
    if len(ids) != len(set(ids)):
        errs.append("ids duplicados en el _in")
    out_entries = []
    for e in entries:
        t = tr.get(e["id"])
        if t is None:
            out_entries.append({"id": e["id"], "text": ""})
            continue
        es = norm(t.get("text", "")).replace("\n", "\r\n")
        check_text(e["text"], es, e["id"], errs)
        oe = {"id": e["id"], "text": es}
        subs_in = e.get("subs") or []
        subs_tr = t.get("subs") or []
        if len(subs_in) != len(subs_tr):
            errs.append(f"{e['id']}: {len(subs_in)} subs en _in y {len(subs_tr)} traducidas")
        else:
            osubs = []
            for s, st in zip(subs_in, subs_tr):
                ses = norm(st).replace("\n", "\r\n")
                check_text(s["text"], ses, f"{e['id']}/{s['id']}", errs)
                osubs.append({"id": s["id"], "text": ses})
            if osubs:
                oe["subs"] = osubs
        out_entries.append(oe)
    if errs:
        print("ERRORES b%03d:" % n)
        for x in errs:
            print(" -", x)
        sys.exit(1)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"batch": n, "entries": out_entries}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("OK b%03d: %d entradas" % (n, len(out_entries)))


if __name__ == "__main__":
    for a in sys.argv[1:]:
        main(int(a))
