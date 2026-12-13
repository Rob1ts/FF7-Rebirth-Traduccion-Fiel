# -*- coding: utf-8 -*-
"""Traduce un lote entero con un proveedor de LLM (tarea pesada).

Uso:
    python translate_batch.py <dir_batches> <dir_tr> <NNN> <proveedor> <modelo>
      [--extra <fichero>] [--redo]
    python translate_batch.py <dir_batches> <dir_tr> <NNN> <proveedor> <modelo>
      --judge [--redo]

<proveedor>/<modelo> se pasan a `opencode run -m <proveedor>/<modelo>`.
--extra: fichero con contexto adicional (glosario, correcciones...) que se
    incrusta en el prompt.
--judge: no traduce; revisa criticamente la traduccion existente del lote.
--redo: descarta la traduccion actual del lote antes de empezar.

Requiere OPENCODE_BIN (ruta a opencode.exe) u `opencode` en el PATH.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

SYSTEM = '''\
Eres traductor profesional de videojuegos: japones -> espanol de Espana.
Traduces lineas de FINAL FANTASY VII REBIRTH (escenas y NPC del Gold Saucer,
un parque de atracciones, y sus zonas subterraneas). Responde unicamente con
la traduccion; no pidas contexto ni expliques nada.

Reglas:
- Espanol de Espana natural, con personalidad, sin calcos del ingles ni del japones.
- Tratamiento tu/usted segun la relacion (el japones es la pista): usted para
  desconocidos, autoridades y medios; tu entre el grupo y con amigos.
- Estilo por personaje: Cait Sith desenfadado y con retranca (habla con acento
  de Kansai: reflejalo con gracia, sin escoces); Red XIII formal y culto;
  Barret directo y campechano; Yuffie descarada y juvenil; Aeris calida y serena;
  Sephiroth frio y solemne; Cloud parco y seco; Tifa cercana; Dio grandilocuente
  y teatral.
- Nombres canonicos: Cloud, Barret, Tifa, Aeris, Red XIII, Yuffie, Cait Sith,
  Vincent, Cid, Zack, Sephiroth, Jenova, Shinra, Midgar, Nibelheim, Gold Saucer,
  Costa del Sol, Wall Market.
- ACTOR: nombre del hablante traducido (ユフィ -> Yuffie, エアリス -> Aeris,
  ティファ -> Tifa, クラウド -> Cloud, バレット -> Barret, レッドXIII -> Red XIII,
  ディオ -> Dio, セフィロス -> Sephiroth, ケット・シー -> Cait Sith,
  キャスト -> Animador/a o similar segun el caso, ？？？？ -> ¿?).
  Si esta vacio, vacio.
- Conserva EXACTAMENTE las etiquetas (<color=...>, </color>, <i>, </i>,
  <button=...>, <count=...>, <object=...>, <aspace=...>) y el MISMO numero de
  saltos de linea; en la salida los saltos se escriben como la secuencia \\n.
- Puntos suspensivos japoneses ...... -> ...; comillas japonesas -> «».
- Si el texto japones esta vacio, deja la traduccion vacia.
'''

OUT_FMT = '''\
Responde SOLO con las lineas traducidas, en el mismo orden y con el mismo numero
de linea, en este formato exacto (una linea por entrada):
L<n>: <traduccion>
Sin comentarios, sin bloques de codigo, sin la linea original.
'''


def count_slots(dir_batches, nnn):
    with open(os.path.join(dir_batches, 'b%s_in.json' % nnn), encoding='utf-8') as f:
        data = json.load(f)
    items = []
    ln = 0
    for e in data['entries']:
        ln += 1
        if e.get('text'):
            items.append((ln, e['text'].replace('\r\n', '\\n')))
        for s in e.get('subs', []):
            ln += 1
            if s.get('text'):
                items.append((ln, s['text'].replace('\r\n', '\\n')))
    return items


def write_tr(dir_tr, nnn, lines):
    path = os.path.join(dir_tr, 'b%s_tr.txt' % nnn)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join('L%d: %s' % (ln, t) for ln, t in lines) + '\n')


def parse_reply(out, expected):
    got = {}
    for raw in out.split('\n'):
        m = re.match(r'^L(\d+): ?(.*)$', raw.strip())
        if m:
            ln = int(m.group(1))
            if ln in got:
                raise SystemExit('linea L%d repetida en la respuesta' % ln)
            got[ln] = m.group(2)
    missing = [(ln, t) for ln, t in expected if ln not in got]
    extra = sorted(set(got) - {ln for ln, _ in expected})
    if missing or extra:
        msg = []
        if missing:
            msg.append('faltan: ' + ', '.join('L%d' % l for l, _ in missing))
        if extra:
            msg.append('sobran: ' + ', '.join('L%d' % l for l in extra))
        raise SystemExit('respuesta incompleta/mal numerada (' + '; '.join(msg) + ')')
    return [(ln, got[ln]) for ln, _ in expected]


def run(provider, model, prompt):
    bin_ = os.environ.get('OPENCODE_BIN') or 'opencode.cmd'
    td = os.path.join(os.environ.get('TEMP', '.'), 'ff7tr_work')
    os.makedirs(td, exist_ok=True)
    prompt_path = os.path.join(td, 'prompt.txt')
    with open(prompt_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(prompt)
    if os.environ.get('DEBUG'):
        with open(os.path.join(td, 'last_prompt.txt'), 'w', encoding='utf-8') as f:
            f.write(prompt)
    cmd = [bin_, 'run', '-m', '%s/%s' % (provider, model), 'Sigue al pie de la letra el fichero adjunto: traduce las lineas japonesas y responde solo con las lineas L<n>: <traduccion>. No pidas mas contexto ni expliques nada.', '-f', prompt_path]
    if os.name == 'nt':
        cmd = ['cmd', '/c'] + cmd
    p = subprocess.run(cmd, cwd=td, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if os.environ.get('DEBUG'):
        with open(os.path.join(td, 'last_output.txt'), 'w', encoding='utf-8') as f:
            f.write(p.stdout)
            f.write('\n--- STDERR ---\n' + p.stderr)
    if p.returncode != 0:
        raise SystemExit('opencode run fallo (%d): %s\n%s'
                         % (p.returncode, p.stdout[-2000:], p.stderr[-2000:]))
    return p.stdout


def parse_args(argv):
    """Positionals plus --extra FILE / --judge / --redo, whatever their order."""
    positionals, flags, extra = [], set(), None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--extra':
            if i + 1 >= len(argv):
                raise SystemExit('--extra necesita un valor')
            extra = argv[i + 1]
            i += 2
            continue
        if a.startswith('--'):
            flags.add(a)
            i += 1
            continue
        positionals.append(a)
        i += 1
    return positionals, flags, extra


def main():
    positionals, flags, extra_path = parse_args(sys.argv[1:])
    dir_batches, dir_tr, nnn, provider, model = positionals[:5]
    extra = ''
    if extra_path:
        with open(extra_path, encoding='utf-8') as f:
            extra = f.read()

    expected = count_slots(dir_batches, nnn)
    tr_path = os.path.join(dir_tr, 'b%s_tr.txt' % nnn)

    if '--judge' in flags:
        if not os.path.exists(tr_path):
            raise SystemExit('no hay traduccion que revisar')
        current = []
        with open(tr_path, encoding='utf-8') as f:
            for raw in f.read().split('\n'):
                m = re.match(r'^L(\d+): ?(.*)$', raw)
                if m:
                    current.append((int(m.group(1)), m.group(2)))
        jp = {ln: t for ln, t in expected}
        body = '\n\n'.join('L%d\nJAPONES: %s\nESPANOL: %s' % (ln, jp.get(ln, ''), es)
                           for ln, es in current if jp.get(ln))
        prompt = (SYSTEM + '\n' + extra + '\n\n'
                  'Revisa criticamente esta traduccion de un lote. Corrige errores '
                  'de sentido, calcos, registro, tratamiento, nombres canonicos, '
                  'etiquetas o saltos de linea. Devuelve la version final de TODAS '
                  'las lineas (aunque no cambien).\n\n' + body + '\n\n' + OUT_FMT)
    else:
        if '--redo' in flags and os.path.exists(tr_path):
            os.remove(tr_path)
        if os.path.exists(tr_path):
            raise SystemExit('b%s ya esta traducido (usa --redo)' % nnn)
        body = '\n'.join('L%d: %s' % (ln, t) for ln, t in expected)
        prompt = SYSTEM + '\n' + extra + '\n\nTraduce al espanol de Espana:\n\n' + body + '\n\n' + OUT_FMT

    out = run(provider, model, prompt)
    lines = parse_reply(out, expected)
    write_tr(dir_tr, nnn, lines)
    print('b%s: %d lineas escritas' % (nnn, len(lines)))


if __name__ == '__main__':
    main()
