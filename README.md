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
- `tool/` — rendering helpers (later). `kit/parts.html` — shopping list for all cards.

## Read first (any agent)
`HANDOUT.md` → `CONVENTIONS.md` → `ROADMAP.md` → `docs/card-spec.md` → `font/glyph-inventory.md`.

## Status
| Strand | State |
| --- | --- |
| ST First steps | cards ST1–ST4 built, not tested on the table |
| EL Electricity | cards EL1–EL14 built; EL8–EL14 not tested on the table |
| MO Motion & magnetism | cards MO1–MO10 built, not tested on the table |
| TI SO TR RA SE LO BI MB | all cards built, not tested on the table |

## License
TBD. (Note: any reuse of third-party educational material carries its own licence.)
