# FINAL FANTASY VII REBIRTH - Traducción al español (España) desde el japonés

Retraducción del texto de FINAL FANTASY VII REBIRTH partiendo del **japonés original**
en lugar del inglés, usando el español oficial solo como referencia de terminología.
Se distribuye como mod de texto para la versión de PC.


## Características

- Fuente de verdad: los archivos japoneses del juego (`Text/JP`), no el inglés.
- Español de España: vocabulario, tratamiento tú/usted y registro propios.
- Conserva las etiquetas del juego (`<color>`, `<button>`, `<count>`...) y los saltos de línea.
- Usa solo caracteres que la fuente del juego ya muestra en español.

## Herramientas usadas

| Herramienta | Uso |
|---|---|
| [retoc](https://github.com/trumank/retoc) | Leer y escribir los contenedores IoStore (`.utoc`/`.ucas`) del juego. |
| [repak](https://github.com/trumank/repak) | Generar el `.pak` auxiliar que acompaña al contenedor. |
| [ff7r-text-tool](https://github.com/matyamod/ff7r-text-tool) | Exportar/importar el texto de los assets `*_TxtRes.uasset`. |
| [FModel](https://fmodel.app/) | Explorar la estructura de assets (fase de investigación). |
| [UnrealReZen](https://github.com/rm-NoobInCoding/UnrealReZen) | Probado para empaquetar; no fue viable con esta versión del juego. |
| Oodle (`oo2core_9_win64.dll`) | Descompresión de los contenedores. No se redistribuye. |
| SubQ Savant 1.4 | Modelo de IA usado para traducir por lotes, revisados después. |

Los scripts de este repositorio (`work/*.py`) son el proceso completo: extracción del
texto, división en lotes, fusión, control de calidad, empaquetado y verificación del mod.

## Diferencias principales respecto a la traducción original

La traducción oficial española se hizo a partir del inglés y toma bastantes libertades
respecto al japonés. Algunos ejemplos verificados uno a uno:

1. **Nombres propios.** El oficial usa «Sefirot» (セフィロス → *Sephiroth*) y «Aerith»
   (エアリス → *Aeris*). Aquí se usan las formas fieles al japonés: **Sephiroth** y **Aeris**.
2. **Se recupera información omitida.** Ejemplo: ドミノ市長と市当局は神羅カンパニーの助言を得て
   («el alcalde Domino y las autoridades, siguiendo el consejo de Shinra...») aparece en el
   oficial como «La alcaldía, junto a la compañía Shinra, ha declarado...».
3. **Se elimina contenido inventado.** Ejemplo: お客様と再会できる日を心待ちにしています
   («espero con ganas el día de volver a verles») es en el oficial una rima sobre arrestos
   que no existe en el original.
4. **Se mantiene el significado original.** Ejemplo: 腹筋なら負けない («en abdominales
   no me ganas») es en el oficial «Lo único que me hace sudar es el ejercicio».
5. **Tono y registro por personaje.** Se respeta el habla desenfadada de Cait Sith (su
   acento de Kansai no se sustituye por un estereotipo escocés), la formalidad de Red XIII,
   la franqueza de Barret, etc.
6. **Tratamiento tú/usted** coherente según el 敬語 japonés (usted para autoridades,
   medios y desconocidos; tú entre el grupo).

**Limitaciones conocidas**

- `8900-CAPIT` está traducido, pero el juego no incluye asset español para ese archivo:
  no se puede aplicar.
- Las 870 películas (`.emov`) y los textos pintados en texturas no se modifican.
- Los textos que existen solo en japonés (sin hueco en el asset español) no se pueden añadir.

## Instalación

1. Asegúrate de tener el juego con el **texto en español** seleccionado.
2. Crea la carpeta `~mods` si no existe:
   `...\FINAL FANTASY VII REBIRTH\End\Content\Paks\~mods`
3. Copia dentro los tres archivos del mod:
   - `FF7Rebirth_ES_Mod_P.pak`
   - `FF7Rebirth_ES_Mod_P.utoc`
   - `FF7Rebirth_ES_Mod_P.ucas`
4. Inicia el juego.

Para desinstalarlo, borra esos tres archivos: el juego vuelve a su texto original.

## Compilación del mod

Requisitos: los archivos del juego extraídos (ver `PROGRESS.md`), los `.json`
traducidos de `work/out/ES` y las herramientas de `tools/` (no incluidas en el
repositorio: retoc, repak y ff7r-text-tool).

Los scripts de `work/` calculan la raíz del repositorio a partir de su propia
ubicación, así que se pueden ejecutar desde cualquier directorio.

```pwsh
python work\qa.py                                   # control de calidad
python work\build_mod.py --install                   # empaqueta e instala en ~mods
python work\verify_mod.py                           # verifica el contenedor
```

La guía de estilo y el formato de los lotes están en `work/TRANSLATOR_GUIDE.md`.

## Aviso legal

Proyecto de fans, sin ánimo de lucro y no afiliado a Square Enix. Requiere una copia
legítima del juego; no contiene assets del juego. FINAL FANTASY VII y todos los
nombres y personajes relacionados son propiedad de Square Enix.

## Licencia

Este repositorio se distribuye bajo la [GNU General Public License v3.0](LICENSE)
(GPL-3.0). Puedes usar, estudiar, modificar y redistribuir su contenido siempre que
respetes los términos de esa licencia.

## Créditos

- Traducción al español oficial: Square Enix (referencia de terminología).
- Comunidad de modding de FF VII Rebirth (MatyaModding, not3d y otros) por sus
  herramientas y guías.
