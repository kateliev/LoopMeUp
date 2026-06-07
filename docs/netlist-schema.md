# Netlist Schema (provisional — to be finalised)

One netlist per card is the source of truth; it drives the schematic, (later) the
pictorial, and the per-card BOM.

## Current (informal) form
Arrow chains over named terminals and neutral component tokens:
`BAT.+ → SW → R(220Ω) → LED.anode → LED.cathode → BAT.−`
Branches: list multiple chains sharing nodes `A`/`B`.

## Open decisions (Vassil)
- Source format: Python DSL vs declarative data (YAML/JSON) + thin builder. (Lean: data-first.)
- Layout: author-driven (turtle/grid) vs auto-layout. (Lean: author-driven.)
- Value-label attachment on the grid.

TODO: lock the schema before tool/card-rendering work.
