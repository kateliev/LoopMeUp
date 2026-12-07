# LoopMeUp — Electronics for Kids

A multi-year, hands-on electronics curriculum for a child (8+), delivered as printable
A4 handout cards in Bulgarian, built from a reusable palette of discrete components,
progressing from simple circuits to binary logic and a micro:bit capstone. Schematics use
a custom grid-locked circuit font (v0.1 in `font/`).

## Two environments
- **Web Claude (chat):** planning, curriculum, card authoring → documents.
- **Claude Code (this repo):** building, rendering, validation.

## Map
- `ROADMAP.md` — phased plan and tracks.
- `CONVENTIONS.md` — language split, IDs, card format, netlist & schematic rules.
- `docs/` — curriculum index, tech tree, card spec, netlist schema, learning graph.
- `cards/` — per-strand source content (`exercises-<S>.md`) and built cards (`<ID>/`).
  Open `cards/index.html` in a browser for the contents page.
- `font/` — the grid-locked circuit font: glyph inventory, specimen, encoding, sources.
- `tool/` — rendering helpers (later). `kit/` — BOM & buying lists (later).

## Read first (any agent)
`CONVENTIONS.md` → `ROADMAP.md` → `docs/card-spec.md` → `font/glyph-inventory.md`.

## Status
| Strand | State |
| --- | --- |
| EL Electricity | source drafted; cards EL1–EL7 built |
| MO Motion & magnetism | source draft; cards MO1, MO2, MO5 built; MO3, MO4 wait for a table test |
| TI SO SE TR LO BI MB | pending |

## License
TBD. (Note: any reuse of third-party educational material carries its own licence.)
