# Estado de la traducción

Traducción al español (España) de FINAL FANTASY VII REBIRTH a partir del japonés.
Todo el proyecto vive en `F:\Opencode Projects\ff7rebirth-es`.

## Estado: traducción completada y mod instalado

| Archivo                    | Lotes  | Estado      | Fusionado |
|----------------------------|--------|-------------|-----------|
| 0005-TITLB_TxtRes          | 2/2    | COMPLETO    | sí        |
| 4000-MIDGR_TxtRes          | 72/72  | COMPLETO    | sí        |
| 8100-GRASE_TxtRes          | 275/275| COMPLETO    | sí        |
| 8200-JUNOE_TxtRes          | 351/351| COMPLETO    | sí        |
| 8300-CORLE_TxtRes          | 349/349| COMPLETO    | sí        |
| 8400-GOLDE_TxtRes          | 430/430| COMPLETO    | sí        |
| 8500-GONGE_TxtRes          | 182/182| COMPLETO    | sí        |
| 8600-COSME_TxtRes          | 182/182| COMPLETO    | sí        |
| 8700-NIBLE_TxtRes          | 252/252| COMPLETO    | sí        |
| 8800-FOREE_TxtRes          | 199/199| COMPLETO    | sí        |
| 8900-CAPIT_TxtRes          | 25/25  | COMPLETO    | sí (sin asset ES: no aplicable) |
| Resident_TxtRes            | 1020/1020 | COMPLETO | sí       |

Total: 3339 / 3339 lotes. El QA (`python work\qa.py`) da 0 errores en los
12 archivos; los avisos restantes son informativos (líneas más largas que el
oficial, ACTOR «？？？？» -> «¿?», créditos idénticos al japonés...).

## Mod instalado

`E:\Juegos\FINAL FANTASY VII REBIRTH\End\Content\Paks\~mods\FF7Rebirth_ES_Mod_P.pak/.utoc/.ucas`

Contiene los 11 archivos de texto con asset español (CAPIT no tiene asset ES
en el juego y no se puede sobrescribir). Contenedor IoStore en el formato del
juego, verificado: los 11 chunks extraídos son idénticos byte a byte a los
`.uasset` importados.

## Revisión de calidad (2026-12-13)

Pasadas automáticas sobre los 12 archivos (`work/review.py`, `work/qa.py`,
`work/qa_names.py`) y lectura por muestras:

- Estructura, etiquetas, saltos de línea y japonés residual: 0 errores en los
  12 archivos.
- Nombres de hablante unificados (`work/normalize_actors.py`): se corrigieron
  549 casos, entre ellos 149 líneas de Cissnei (シスネ) atribuidas a «Shera»,
  que es otro personaje, más «Rude», «Billy», «Regina», «Escarlata», «¿?» y
  «Hombre de la túnica negra».
- Términos corregidos: «carro de combate» -> «tanque», «ropa playera» ->
  «ropa de playa», «pileta» -> «pila», «monoojo» -> «monocular», y controles
  de vehículo «manejar» -> «conducir/pilotar/controlar».
- Errores semánticos corregidos tras leer muestras: «いや　なんでもない»
  («No, nada»), la risa de Cait Sith (Kansai), la frase de Yuffie sobre
  quedarse atrás y la canción «You can fly» de Cloud.
- Vocabulario revisado: «carro» (carreta), «cuadra» (caballerizas),
  «aterrizar» o «celular» (celular) son correctos en España; no se cambiaron.

Avisos restantes (informativos): respuestas cortas «Sí/No», hablante
«？？？？» -> «¿?», créditos con nombres propios y algunas líneas algo más
largas que el español oficial porque recuperan detalles que este abreviaba.

## Prueba en el juego

- Verificada el 2026-12-13: el texto se muestra correctamente con el mod
  instalado. El primer intento mostró todo el texto invisible porque los
  assets se importaban con el código de idioma del japonés («JP») dentro del
  paquete; ahora la fusión fija el idioma destino «ES» (`work/batches.py`) y el
  QA lo exige (`work/qa.py`).

## Pendiente

- Revisión humana del estilo: 78 000 líneas traducidas por lotes con LLM;
  se revisaron muestras y se corrigieron errores detectados, pero una
  lectura completa en contexto sigue siendo recomendable.

## Cómo reanudar o rehacer

1. `python work\progress.py` muestra el avance por archivo.
2. Editar lotes en `work\batches\<archivo>\bNNN_out.json` siguiendo
   `work\TRANSLATOR_GUIDE.md`.
3. `python work\batches.py merge <archivo>.json` fusiona (se niega si faltan lotes).
4. `python work\qa.py work\out\ES\<archivo>.json` valida.
5. `python work\build_mod.py --install` reconstruye e instala el mod.
