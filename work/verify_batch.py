#!/usr/bin/env python3
# Verifica bNNN_out.json contra bNNN_in.json
import json, re, sys, os, glob

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "batches", "8200-JUNOE_TxtRes")
TAG = re.compile(r"<[^>]+>")
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff66-\uff9f]")

def check_batch(n):
    inp = os.path.join(DIR, "b%03d_in.json" % n)
    outp = os.path.join(DIR, "b%03d_out.json" % n)
    errs = []
    if not os.path.exists(outp):
        return ["FALTA b%03d_out.json" % n]
    a = json.load(open(inp, encoding="utf-8"))
    b = json.load(open(outp, encoding="utf-8"))
    if a["batch"] != b.get("batch"):
        errs.append("batch distinto")
    if len(a["entries"]) != len(b["entries"]):
        errs.append("nº entradas %d != %d" % (len(a["entries"]), len(b["entries"])))
    for i, (ea, eb) in enumerate(zip(a["entries"], b["entries"])):
        tag = "%s[%d]" % (ea["id"], i)
        if ea["id"] != eb["id"]:
            errs.append(tag + " id distinto: " + eb["id"])
        if len(ea["subs"]) != len(eb.get("subs", [])):
            errs.append(tag + " nº subs distinto")
        pairs = [(ea["text"], eb.get("text", ""), tag + " text")]
        for sa, sb in zip(ea["subs"], eb.get("subs", [])):
            if sa["id"] != sb["id"]:
                errs.append(tag + " sub id distinto")
            pairs.append((sa["text"], sb.get("text", ""), tag + " sub " + sa["id"]))
        for ja, es, where in pairs:
            if ja.strip() == "":
                if es != "":
                    errs.append(where + " debería estar vacío")
                continue
            if es.strip() == "":
                errs.append(where + " traducción vacía")
            if TAG.findall(ja) != TAG.findall(es):
                errs.append(where + " etiquetas: %s != %s" % (TAG.findall(ja), TAG.findall(es)))
            ja_n = ja.count("\r\n") + ja.count("\\r\\n")
            es_n = es.count("\r\n") + es.count("\\r\\n")
            if ja_n != es_n:
                errs.append(where + " saltos de línea %d != %d" % (ja_n, es_n))
            m = JP.search(es)
            if m:
                errs.append(where + " carácter japonés restante: " + repr(m.group()))
    return errs

if __name__ == "__main__":
    nums = sys.argv[1:]
    if not nums:
        nums = sorted(int(os.path.basename(p)[1:4]) for p in glob.glob(os.path.join(DIR, "b*_out.json")))
    bad = 0
    for s in nums:
        n = int(s)
        errs = check_batch(n)
        if errs:
            bad += 1
            print("b%03d: %d errores" % (n, len(errs)))
            for e in errs[:12]:
                print("  -", e)
        else:
            print("b%03d OK" % n)
    sys.exit(1 if bad else 0)
