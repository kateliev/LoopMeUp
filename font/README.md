# Circuit Font

A monospace base + a circuit-tile layer. Each glyph is one grid cell; stubs attach at the
N/E/S/W edge midpoints; adjacency = connection. Wires reuse Unicode box-drawing; components
are new glyphs referenced by handle.

- `glyph-inventory.md` — the full glyph list (handles, variants, stubs).
- `specimen.html` — visual reference of the glyphs.
- `encoding.md` — the handle→codepoint (+ ligature) map and cell standard (to fill).
- `src/` — font sources (.glyphs/.ufo/.fea) later.

Plans: COLR/CPAL colour with automatic mono fallback for B&W print; variable axes
`wght` (v1), `SCHM` detail and `LIT` energize (later).
