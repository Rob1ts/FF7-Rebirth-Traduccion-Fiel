import json

p = r'F:\Opencode Projects\ff7rebirth-es\work\tr\b1015.json'
t = json.load(open(p, encoding='utf-8'))
v = t['$tutorial_GF_06_0010']
v = v.replace("Nota: también puedes elegir habilidades de portal con <button=L2><button=R2>.",
              "<color=orange>Nota: también puedes elegir habilidades de portal con <button=L2><button=R2>.</color>")
t['$tutorial_GF_06_0010'] = v
json.dump(t, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
open(p, 'a', encoding='utf-8', newline='\n').write('\n')
print(v.count('\r\n'))
