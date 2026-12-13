# Guía de traducción FF7 Rebirth al español de España

Traduces el texto de FINAL FANTASY VII REBIRTH al ESPAÑOL DE ESPAÑA partiendo
del JAPONÉS como fuente de verdad.

## Formato de los lotes

Ubicación: `F:\Opencode Projects\ff7rebirth-es\work\batches\<archivo>\bNNN_in.json`

```json
{"batch": N, "file": "4000-MIDGR_TxtRes.json", "entries": [
  {"id": "...", "text": "<japonés>",
   "subs": [{"id": "ACTOR", "text": "<japonés>", "es": "<español oficial>"}],
   "es": "<español oficial>"}]}
```

- `text` (y `subs[].text`) es el JAPONÉS original, guardado en escapes
  `\uXXXX` (el archivo es ASCII puro). NO lo toques, NO lo copies a tu salida y
  NO reescribas el archivo `_in`.
- `es` es la traducción oficial al español: solo referencia de terminología y
  nombres. No la copies: traduce desde el japonés.

## Salida

Por cada `bNNN_in.json`, crea `bNNN_out.json` en el mismo directorio:

```json
{"batch": N, "entries": [
  {"id": "<mismo id>", "text": "<traducción>",
   "subs": [{"id": "ACTOR", "text": "<traducción del hablante>"}]}]}
```

- Mismos ids, mismo orden y mismas sub-entradas que el `_in`.
- Solo traduces valores `text`; los ids quedan intactos.
- Si el japonés está vacío (`""`), deja la traducción vacía.
- Escribe siempre en UTF-8 con `ensure_ascii=False` (o equivalente).

Método recomendado: un script Python que cargue cada `_in.json`, sustituya solo
los valores `text` por tus traducciones y vuelque el `_out.json` con
`json.dump(..., ensure_ascii=False, indent=1)`. Así el japonés no se corrompe.

## Reglas de estilo

- Español de España, natural, con personalidad, sin calcos del inglés ni del japonés.
- Tratamiento tú/usted según la relación; el japonés (敬語) es la pista: usted para
  desconocidos, autoridades y medios; tú entre el grupo y con amigos.
- Conserva EXACTAMENTE las etiquetas (`<color=...>`, `</color>`, `<i>`, `</i>`,
  `<button=...>`, `<count=...>`, `<object=...>`, `<aspace=...>`) y el MISMO número de
  saltos de línea (`\r\n`) que el japonés.
- Puntos suspensivos japoneses «……」 -> «...»; comillas japonesas 「」 -> comillas rectas
  dobles ("). NUNCA uses «» ni …: la fuente del juego no los usa en español.
- U+3000 (espacio ideográfico) -> espacio normal.
- Nombres canónicos: Cloud, Barret, Tifa, Aeris, Red XIII, Yuffie, Cait Sith,
  Vincent, Cid, Zack, Sephiroth, Jenova, Shinra, Midgar, Nibelheim, Gold Saucer,
  Costa del Sol, Wall Market. OJO: el español oficial escribe «Sefirot» y «Aerith»;
  usa SIEMPRE «Sephiroth» y «Aeris» (fieles al japonés セフィロス / エアリス).
- `ACTOR`: nombre del hablante traducido (レポーター -> Reportero/a,
  セフィロス -> Sephiroth, クラウド -> Cloud...). Si está vacío, vacío.
- Cait Sith habla con acento de Kansai: refleja su habla desenfadada (no escocés).
  Red XIII es formal y culto. Barret es directo y campechano. Yuffie es descarada
  y juvenil. Aeris es cálida y serena. Sephiroth es frío y solemne.

## Verificación propia

Al acabar cada lote, comprueba con un script que:
- el número de entradas y de sub-entradas coincide con el `_in`,
- los ids coinciden y conservan el orden,
- las etiquetas `<...>` de cada texto son exactamente las mismas que en el japonés,
- el número de saltos de línea coincide,
- no quedan caracteres japoneses (kana o kanji) en tu traducción.
Corrige antes de pasar al siguiente lote.

Cuando termines todos los lotes del archivo, responde solo con: número de lotes
completados y cualquier incidencia.
