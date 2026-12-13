import json,sys
p=sys.argv[1]
d=json.load(open(p,encoding="utf-8"))
print("batch",d["batch"],d["file"],"entries",len(d["entries"]))
for e in d["entries"]:
    print("ID:",e["id"])
    print(" JA:",repr(e["text"]))
    for s in e.get("subs",[]):
        print(" SUB",s["id"],":",repr(s["text"]),"| ref:",repr(s.get("es","")))
    print(" REF:",repr(e.get("es","")))
