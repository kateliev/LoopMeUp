# Conventions

## Language
- Card content (everything the family reads): **Bulgarian**.
- Tooling, specs, code, comments, handles, docs: **English**.
- Netlist identifiers: neutral English tokens.
- BG⇄EN technical terms: keep consistent; reference https://slovored.com/polytechnical/.

## IDs
Strand prefix + number. Strands: EL MO TI SO SE TR LO BI MB. Example: EL3.

## Card format (A4 HTML, B&W laser)
- Ink, greys, light tints only; toner-light (hairlines, outlined badges).
- Header: folder-style breadcrumb + ID badge + title + page x/y (only if > 1 sheet).
- Body: ~half-page circuit; then 3 columns — `8–14 · с думи`, `14+ · с математика`, `Части`.
- Back: Задача / Внимавай / Опитай още / В дървото / Речник.
- Canonical example: cards/EL/EL3/card-EL3.html.

## Schematics
- Now: monospace box-drawing; wires reuse Unicode box-drawing codepoints.
- Later: grid-locked circuit font; component glyphs via handles (font/glyph-inventory.md).
- Cell model: one glyph per cell; stubs attach at N/E/S/W edge midpoints.

## Netlist
- Arrow form: `A → B → C`.
- Named terminals: LED.anode, LED.cathode, POT.wiper, BAT.+ , BAT.−
- Neutral tokens: BAT SW R LED POT LAMP PROBE; nodes A/B.

## Print/colour
- Monochrome-first. The colour (COLR) font falls back to mono outline for B&W print.

## Principle
Reusable palette: each card mostly reuses parts introduced earlier.
