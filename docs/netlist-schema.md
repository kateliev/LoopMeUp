# Netlist Schema (an open idea)

> All 69 cards were built without a strict schema. Each card has an informal netlist line (below)
> for the reader. No tool reads it: `tool/check_diagrams.py` reads the diagram itself.

The idea: one netlist per card drives the schematic, a picture of the parts and the parts list.

## Current (informal) form
Arrow chains over named terminals and neutral component tokens:
`BAT.+ → SW → R(220Ω) → LED.anode → LED.cathode → BAT.−`
Branches: list multiple chains sharing nodes `A`/`B`.

## Open decisions (Vassil)
- Source format: Python DSL vs declarative data (YAML/JSON) + thin builder. (Lean: data-first.)
- Layout: author-driven (turtle/grid) vs auto-layout. (Lean: author-driven.)
- Value-label attachment on the grid.
