# -*- coding: utf-8 -*-
"""Traduce TODOS los textos japoneses unicos de un archivo de lotes usando un
proveedor de LLM, en tandas, y los guarda en <dir_tr>/memoria.tsv.

Uso:
    python translate_memory.py <dir_batches> <dir_tr> <proveedor> <modelo>
      [--max <caracteres por tanda>] [--extra <fichero>]

Cada linea de memoria.tsv: <japonés en escapes json> TAB <espanol>
Se reanuda: los textos ya presentes en la memoria no se vuelven a pedir.
"""
import json
import os
import subprocess
import sys

SYSTEM = '''\
Eres traductor profesional de videojuegos: japones -> espanol de Espana.
Traduces lineas sueltas de FINAL FANTASY VII REBIRTH (Gold Saucer, un parque de
atracciones, y sus zonas subterraneas). Cada linea es independiente y muchas se
repiten en el juego, asi que deben ser traducciones consistentes y reutilizables.
Responde unicamente con la traduccion; no pidas contexto ni expliques nada.

Reglas:
- Espanol de Espana natural, sin calcos del ingles ni del japones.
- Tratamiento tu/usted segun a quien se dirigen (usted para clientes,
  desconocidos, autoridades y megafonia; tu entre el grupo y con amigos).
- Nombres canonicos: Cloud, Barret, Tifa, Aeris, Red XIII, Yuffie, Cait Sith,
  Vincent, Cid, Zack, Sephiroth, Jenova, Shinra, Midgar, Nibelheim, Gold Saucer,
  Costa del Sol, Wall Market, Dio, Madame M, Andreas.
- Conserva EXACTAMENTE las etiquetas (<color=...>, </color>, <i>, </i>,
  <button=...>, <count=...>, <object=...>, <aspace=...>) y el MISMO numero de
  saltos de linea; en la salida los saltos se escriben como la secuencia \\n.
- Puntos suspensivos japoneses -> ... ; comillas japonesas -> «».
'''

OUT_FMT = '''\
Responde SOLO con las lineas traducidas, mismo orden y misma numeracion:
L<n>: <traduccion>
Sin comentarios ni bloques de codigo.
'''


def collect(dir_batches):
    uniq = []
    seen = set()
    for name in sorted(os.listdir(dir_batches)):
        if not name.endswith('_in.json'):
            continue
        with open(os.path.join(dir_batches, name), encoding='utf-8') as f:
            data = json.load(f)
        for e in data['entries']:
            for t in [e.get('text', '')] + [s.get('text', '') for s in e.get('subs', [])]:
                if t and t not in seen:
                    seen.add(t)
                    uniq.append(t)
    return uniq


def load_memory(path):
    mem = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            for line in f.read().split('\n'):
                if '\t' not in line:
                    continue
                k, v = line.split('\t', 1)
                # Keys are stored JSON-escaped so that tabs/newlines in the
                # Japanese text cannot break the TSV format.
                if k.startswith('"'):
                    try:
                        k = json.loads(k)
                    except ValueError:
                        continue
                mem[k] = v
    return mem


def save_memory(path, mem):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for k in sorted(mem):
            v = mem[k]
            if '\n' in v or '\t' in v:
                raise SystemExit('traduccion con salto de linea o tabulador: %r' % v)
            f.write('%s\t%s\n' % (json.dumps(k, ensure_ascii=False), v))


def run(provider, model, prompt):
    bin_ = os.environ.get('OPENCODE_BIN') or 'opencode.cmd'
    td = os.path.join(os.environ.get('TEMP', '.'), 'ff7tr_work')
    os.makedirs(td, exist_ok=True)
    prompt_path = os.path.join(td, 'prompt_mem.txt')
    with open(prompt_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(prompt)
    cmd = [bin_, 'run', '-m', '%s/%s' % (provider, model),
           'Sigue al pie de la letra el fichero adjunto: traduce las lineas japonesas y responde solo con las lineas L<n>: <traduccion>. No pidas mas contexto ni expliques nada.',
           '-f', prompt_path]
    if os.name == 'nt':
        cmd = ['cmd', '/c'] + cmd
    p = subprocess.run(cmd, cwd=td, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise SystemExit('opencode run fallo (%d): %s' % (p.returncode, p.stderr[-1500:]))
    return p.stdout


def parse_args(argv):
    """Positionals plus --max N / --extra FILE, whatever their order."""
    positionals, options = [], {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ('--max', '--extra'):
            if i + 1 >= len(argv):
                raise SystemExit('%s necesita un valor' % a)
            options[a] = argv[i + 1]
            i += 2
            continue
        if a.startswith('--'):
            options[a] = True
            i += 1
            continue
        positionals.append(a)
        i += 1
    return positionals, options


def main():
    positionals, options = parse_args(sys.argv[1:])
    dir_batches, dir_tr, provider, model = positionals[:4]
    maxc = 6000
    extra = ''
    if '--max' in options:
        maxc = int(options['--max'])
    if '--extra' in options:
        with open(options['--extra'], encoding='utf-8') as f:
            extra = f.read()
    mem_path = os.path.join(dir_tr, 'memoria.tsv')
    mem = load_memory(mem_path)
    todo = [t for t in collect(dir_batches) if t not in mem]
    print('pendientes: %d' % len(todo))
    while todo:
        chunk = []
        size = 0
        for t in todo:
            if chunk and size + len(t) > maxc:
                break
            chunk.append(t)
            size += len(t)
        todo = todo[len(chunk):]
        esc = [t.replace('\r\n', '\\n') for t in chunk]
        body = '\n'.join('L%d: %s' % (i + 1, t) for i, t in enumerate(esc))
        out = run(provider, model, SYSTEM + '\n' + extra + '\n\nTraduce estas lineas:\n\n' + body + '\n\n' + OUT_FMT)
        got = {}
        for raw in out.split('\n'):
            raw = raw.strip()
            if raw.startswith('L') and ':' in raw:
                n, txt = raw[1:].split(':', 1)
                if n.isdigit():
                    got[int(n)] = txt.strip()
        missing = [i + 1 for i in range(len(chunk)) if i + 1 not in got]
        if missing:
            raise SystemExit('faltan lineas %s; memoria guardada hasta ahora' % missing[:10])
        for i, t in enumerate(chunk):
            mem[t] = got[i + 1]
        save_memory(mem_path, mem)
        print('memoria: %d traducciones' % len(mem))


if __name__ == '__main__':
    main()
