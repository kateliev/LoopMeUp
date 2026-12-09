# Conventions

## Language
- Card content (everything the family reads): **Bulgarian**.
- Tooling, specs, code, comments, handles, docs: **English**.
- Netlist identifiers: neutral English tokens.
- BG⇄EN technical terms: keep consistent; reference https://slovored.com/polytechnical/.
- Translations: `i18n/<lang>/`, a gettext catalog built into pages by `tool/i18n.py`. Bulgarian stays the source.
  Rules and the English term list: `i18n/README.md`.

## IDs
Strand prefix + number. Strands: ST EL MO TI SO TR RA SE LO BI MB. Example: EL3.

## Card format (A4 HTML, B&W laser)
- Neubrutalism in pure black and white: thick outlines, hard shadows, heavy type. No greys.
- Fonts from Google Fonts: Sofia Sans (Bulgarian letterforms, needs `lang="bg"`), JetBrains Mono.
- Header: ID block + breadcrumb + title + subtitle.
- Body: ~half-page circuit; then 3 columns — `8–14 · с думи`, `14+ · с математика`, `Части`.
- Back: Задача / Внимавай / Опитай още / В дървото / Речник / Бележки.
- Canonical example: cards/EL/EL3/card-EL3.html.

## Schematics
- Built cards use the circuit font: box-drawing wires + part names in braces such as `{lamp}` (font/encoding.md).
- Cards link `cards/circuit-font.css` (generated, font inside) and `cards/card.css`.
- Tile model: every wire and part is one square tile; wires meet at the tile edge midpoints.
- Labels are normal text over the diagram, not part of the font.

## Netlist
- Arrow form: `A → B → C`.
- Named terminals: LED.anode, LED.cathode, POT.wiper, BAT.+ , BAT.−
- Neutral tokens: BAT SW R LED POT LAMP PROBE; nodes A/B.

## Print/colour
- Monochrome-first. The colour (COLR) font falls back to mono outline for B&W print.

## Licence
CC BY-NC-SA 4.0 (`LICENSE`) for everything except the `.py` files: those are PolyForm Noncommercial 1.0.0 (`LICENSE-CODE.md`).
The footer of each printed page names the author and the licence.

## Principle
Reusable palette: each card mostly reuses parts introduced earlier.
