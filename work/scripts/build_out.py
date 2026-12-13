# -*- coding: utf-8 -*-
"""Construye bNNN_out.json a partir de bNNN_in.json y de un fichero de
traducciones.

Uso:
    python build_out.py <dir_batches> <dir_tr> <NNN>

<dir_tr>/bNNN_tr.txt contiene traducciones EXPLICITAS en UTF-8, una por linea:
    L<linea de slot>: <texto>
donde <linea de slot> es la linea (1-based) del slot dentro del lote: se cuenta
1 por el text de cada entrada y 1 por cada sub-entrada, en orden. La secuencia
literal \\n se convierte en \\r\\n.

Los subs ACTOR cuyo nombre japones tiene una unica traduccion oficial conocida
se rellenan automaticamente. Todo lo demas (textos principales y ACTOR
ambiguos) debe venir en el fichero; si falta algo, el script falla.
"""
import json
import os
import re
import sys

KANA_KANJI = re.compile('[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]')
TAG = re.compile(r'<[^>]*>')

# Nombres de hablante con traduccion canonica fija (guia de estilo). Se aplican
# siempre a los subs ACTOR, aunque el modelo proponga otra cosa.
CANON_ACTOR = {
    'ユフィ': 'Yuffie',
    'エアリス': 'Aeris',
    'ティファ': 'Tifa',
    'レッドXIII': 'Red XIII',
    'バレット': 'Barret',
    'クラウド': 'Cloud',
    'セフィロス': 'Sephiroth',
    'ケット・シー': 'Cait Sith',
    'ヴィンセント': 'Vincent',
    'シド': 'Cid',
    'ザックス': 'Zack',
    'ジェノバ': 'Jenova',
    '神羅': 'Shinra',
    'ディオ': 'Dio',
    'イリーナ': 'Elena',
    'ルード': 'Rude',
    'ツォン': 'Tseng',
    'ルーファウス': 'Rufus',
    'コルネオ': 'Don Corneo',
    'スカーレット': 'Escarlata',
    'パルマー': 'Palmer',
    'マム': 'Madame M',
    'アニヤン': 'Andreas',
    'Ｇモーグリ': 'Moguía',
    'サボテンダー': 'Cactilio',
    'チョコボ': 'Chocobo',
    'ダイン': 'Dyne',
    'レズリー': 'Leslie',
    'コッチ': 'Kotch',
    'ソッチ': 'Scotch',
    'コッチ＆ソッチ': 'Kotch y Scotch',
    'ヴァルヴァドス': 'Varvados',
    'ガルム': 'Garm',
    'アルフリード': 'Alfredo',
    'ルーザ': 'Rosa',
    'ジョー': 'Joe',
    'ハゲタカ': 'Buitre',
    'ピコ': 'Piko',
    'エスト': 'Ester',
    'ブラザー・ガス': 'Hermano Gus',
    'ロンリー・ゲス': 'Gas el Ermitaño',
    'グリングリン': 'Billy',
    'サム': 'Sam, el experto en chocobos',
    '？？？？': '¿?',
    '<i>？？？？</i>': '<i>¿?</i>',
    '<i>ジェシー</i>': '<i>Jessie</i>',
    '<i>ケット・シー</i>': '<i>Cait Sith</i>',
    '<i>イリーナ</i>': '<i>Elena</i>',
    '<i>ルード</i>': '<i>Rude</i>',
    '<i>バレット</i>': '<i>Barret</i>',
    '<i>ティファ</i>': '<i>Tifa</i>',
    '<i>エアリス</i>': '<i>Aeris</i>',
    '<i>無線</i>': '<i>Radio</i>',
    'ティファ＆エアリス': 'Tifa y Aeris',
    '神羅ヘリ': 'Helicóptero de Shinra',
    '実況アナウンス': 'Locutor',
    'アナウンス': 'Megafonía',
    '観客': 'Espectador',
    '観光客': 'Turista',
    '乗客': 'Pasajero',
    '警備兵': 'Centinela',
    '警備員': 'Seguridad',
    '受付': 'Recepción',
    'フロント': 'Recepción',
    'ゲートスタッフ': 'Recepcionista',
    '係員': 'Auxiliar',
    '見張り番': 'Guardia',
    '追跡兵': 'Oficial motorizado',
    'チョコボショップ': 'Dependienta',
    '宿屋': 'Hostelero',
    '武器屋': 'Armero',
    'アイテム屋': 'Dependiente',
    '魔導書店員': 'Librera',
    '司会': 'Subastadora',
    'ダンサー': 'Bailarina',
    'カードコレクター': 'Coleccionista de cartas',
    '受講者': 'Aprendices',
    '百戦錬磨のトロイ': 'Trini la Curtida',
    '悪書家のソウ': 'Santi el Garabatos',
    '近視眼のラホ': 'Lena la Miope',
    '大言壮語のキョギ': 'Jorge el Fanfarrón',
    '詐欺師のカリオス': 'Carlos el Caradura',
    '酒浸りのウサン': 'Usain el Achispao',
}



def actor_defaults(dir_batches):
    """Nombre japones -> traduccion oficial, solo si es unica en todo el corpus."""
    values = {}
    for name in sorted(os.listdir(dir_batches)):
        if not name.endswith('_in.json'):
            continue
        with open(os.path.join(dir_batches, name), encoding='utf-8') as f:
            data = json.load(f)
        for e in data['entries']:
            for s in e.get('subs', []):
                if s['id'] != 'ACTOR':
                    continue
                vals = values.setdefault(s['text'], set())
                if s.get('es'):
                    vals.add(s['es'])
    return {k: next(iter(v)) for k, v in values.items() if len(v) == 1}


def build(dir_batches, dir_tr, nnn, defaults):
    in_path = os.path.join(dir_batches, 'b%s_in.json' % nnn)
    out_path = os.path.join(dir_batches, 'b%s_out.json' % nnn)
    tr_path = os.path.join(dir_tr, 'b%s_tr.txt' % nnn)
    with open(in_path, encoding='utf-8') as f:
        data = json.load(f)
    entries = data['entries']

    explicit = {}
    mem = {}
    mem_path = os.path.join(dir_tr, 'memoria.tsv')
    if os.path.exists(mem_path):
        with open(mem_path, encoding='utf-8') as f:
            for line in f.read().split('\n'):
                if '\t' in line:
                    k, v = line.split('\t', 1)
                    mem[k] = v
    if os.path.exists(tr_path):
        with open(tr_path, encoding='utf-8') as f:
            for raw in f.read().split('\n'):
                if not raw.strip():
                    continue
                m = re.match(r'^L(\d+): ?(.*)$', raw)
                if not m:
                    raise SystemExit('b%s: linea mal formada: %r' % (nnn, raw))
                ln = int(m.group(1))
                if ln in explicit:
                    raise SystemExit('b%s: linea L%d repetida' % (nnn, ln))
                explicit[ln] = m.group(2)

    used = set()
    out_entries = []
    problems = []
    ln = 0
    for e in entries:
        ln += 1
        jp = e.get('text', '')
        tr = explicit.get(ln, '') or mem.get(jp, '')
        if ln in explicit:
            used.add(ln)
        check(problems, e['id'], 'text', jp, tr)
        if jp and not tr:
            problems.append('%s text: falta traduccion (L%d)' % (e['id'], ln))
        new = {'id': e['id'], 'text': tr.replace('\\n', '\r\n')}
        subs = []
        for s in e.get('subs', []):
            ln += 1
            sjp = s.get('text', '')
            if ln in explicit:
                str_ = explicit[ln]
                used.add(ln)
            elif s['id'] == 'ACTOR' and sjp in CANON_ACTOR:
                str_ = CANON_ACTOR[sjp]
            elif s['id'] == 'ACTOR' and sjp in defaults:
                str_ = defaults[sjp]
            else:
                str_ = ''
            check(problems, e['id'], s['id'], sjp, str_)
            if sjp and not str_:
                problems.append('%s %s: falta traduccion (L%d: %s)'
                                % (e['id'], s['id'], ln, sjp))
            subs.append({'id': s['id'], 'text': str_.replace('\\n', '\r\n')})
        new['subs'] = subs
        out_entries.append(new)

    for extra_ln in sorted(set(explicit) - used):
        problems.append('L%d sobra (no existe ese slot o ya estaba vacio)' % extra_ln)

    if problems:
        print('b%s: INCIDENCIAS:' % nnn)
        for p in problems:
            print('  ' + p)
        raise SystemExit(1)

    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'batch': data['batch'], 'entries': out_entries},
                  f, ensure_ascii=False, indent=1)
    # cotejo de traducciones vacias contra el japones
    vacias = []
    for a, b in zip(entries, out_entries):
        if a.get('text') and not b['text']:
            vacias.append('%s text' % a['id'])
        for sa, sb in zip(a.get('subs', []), b['subs']):
            if sa.get('text') and not sb['text']:
                vacias.append('%s %s' % (a['id'], sa['id']))
    if vacias:
        print('b%s: traducciones vacias con japones no vacio: %s'
              % (nnn, ', '.join(vacias)))

    with open(out_path, encoding='utf-8') as f:
        chk = json.load(f)
    if len(chk['entries']) != len(entries):
        raise SystemExit('b%s: el _out tiene %d entradas y el _in %d'
                         % (nnn, len(chk['entries']), len(entries)))
    for a, b in zip(entries, chk['entries']):
        if a['id'] != b['id'] or len(a.get('subs', [])) != len(b['subs']):
            raise SystemExit('b%s: estructura del _out distinta en %s' % (nnn, a['id']))
        for sa, sb in zip(a.get('subs', []), b['subs']):
            if sa['id'] != sb['id']:
                raise SystemExit('b%s: sub-entradas distintas en %s' % (nnn, a['id']))
    print('b%s: OK (%d entradas)' % (nnn, len(entries)))


def check(problems, eid, field, jp, tr):
    if KANA_KANJI.search(tr):
        problems.append('%s %s: caracter japones en %r' % (eid, field, tr))
    if sorted(TAG.findall(tr)) != sorted(TAG.findall(jp)):
        problems.append('%s %s: etiquetas %r != %r'
                        % (eid, field, TAG.findall(tr), TAG.findall(jp)))
    if tr.replace('\\n', '\r\n').count('\r\n') != jp.count('\r\n'):
        problems.append('%s %s: saltos %d != %d'
                        % (eid, field, tr.replace('\\n', '\r\n').count('\r\n'),
                           jp.count('\r\n')))


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3], actor_defaults(sys.argv[1]))
