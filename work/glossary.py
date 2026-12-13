"""Shared glossary and style rules for the Spanish (Spain) translation.

Imported by qa.py to flag inconsistent character names; also printed with
`python glossary.py` so every translator batch uses the same terms.
The starting point is the official Spanish localization's own naming
(seen in the ES reference files), corrected where it departs from the
Japanese original.
"""
import re

# Japanese (or English) source term -> canonical Spanish (Spain) term.
CHARACTERS = {
    "クラウド": "Cloud",
    "バレット": "Barret",
    "ティファ": "Tifa",
    "エアリス": "Aeris",
    "エアリスの母": "Ifalna",  # only if the Japanese says イファルナ
    "レッドXIII": "Red XIII",
    "ナナキ": "Nanaki",
    "ユフィ": "Yuffie",
    "ケット・シー": "Cait Sith",
    "ヴィンセント": "Vincent",
    "シド": "Cid",
    "ザックス": "Zack",
    "セフィロス": "Sephiroth",
    "ジェノバ": "Jenova",
    "神羅": "Shinra",
    "ルーファウス": "Rufus",
    "ハイデッガー": "Heidegger",
    "パルマー": "Palmer",
    "スカーレット": "Scarlet",
    "フー": "Hojo",
    "宝条": "Hojo",
    "ルード": "Rude",
    "レノ": "Reno",
    "イリーナ": "Elena",
    "ツォン": "Tseng",
    "エルミナ": "Elmyra",
    "マリン": "Marlene",
    "ベグ": "El Chungo",
    "チャドリー": "Chadley",
    "ＭＡＩ": "MAI",
    "ブーゲンハーゲン": "Bugenhagen",
    "ゴンガガ": "Gongaga",
    "ジョニー": "Johnny",
    "キリエ": "Kyrie",
    "ミッドガル": "Midgar",
    "ニブルヘイム": "Nibelheim",
    "ゴールドソーサー": "Gold Saucer",
    "コスタ・デル・ソル": "Costa del Sol",
    "ウォールマーケット": "Wall Market",
    "魔晄": "mako",
    "魔晄炉": "reactor de mako",
    "プレート": "placa",
    "セクター": "sector",
    "タークス": "los Turcos",
    "アバランチ": "Avalancha",
}

# Spanish variants that must never appear (other regions' vocabulary).
FORBIDDEN = {
    r"\bcomputadora\b": "ordenador",
    r"\bcarro\b": "coche",
    r"\bcelular\b": "móvil",
    r"\bmanejar\b": "conducir",
    r"\bplaticar\b": "hablar",
    r"\bniño qué\b": "?",
    r"\bplayera\b": "camiseta",
    r"\bjugo\b": "zumo",
    r"\bboleto\b": "billete",
}

STYLE = """\
- Español de España, registro de videojuego de Square Enix: natural, con personalidad,
  sin calcos del inglés ni del japonés.
- Fuente de verdad: el texto JAPONÉS. El inglés ('en') puede ayudar a desambiguar pero
  NO es el original; el español oficial ('es') sirve solo de referencia de terminología.
- Nombres: Cloud, Barret, Tifa, Aeris, Red XIII, Yuffie, Cait Sith, Vincent, Cid, Zack,
  Sephiroth, Jenova, Shinra, Midgar, Nibelheim, Gold Saucer, Costa del Sol.
- Tratamiento: tú/usted según la relación (usted para desconocidos, autoridades, medios;
  tú entre el grupo). El japonés usa 敬語 como pista.
- Conserva EXACTAMENTE las etiquetas (<color=...>, </color>, <i>, </i>, <button=...>,
  <count=...>, <object=...>, <aspace=...>), los saltos de línea \\r\\n en el mismo número
  y las secuencias {0}, %s, etc.
- ／・　(espacio ideográfico U+3000) y los puntos suspensivos japoneses «……」 se adaptan
  al español («...»), salvo que formen parte de una etiqueta.
- El campo ACTOR es el nombre del personaje o hablante: tradúcelo con la tabla de nombres
  (o déjalo vacío si el japonés está vacío).
"""


def check_names(es_text):
    """Return the list of Japanese/English character names still present in a Spanish text."""
    hits = []
    for jp, es in CHARACTERS.items():
        if jp in es_text:
            hits.append((jp, es))
    return hits


if __name__ == "__main__":
    print(STYLE)
    print("Nombres:")
    for k, v in CHARACTERS.items():
        print(f"  {k} -> {v}")
