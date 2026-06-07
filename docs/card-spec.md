# Card Spec

A "card" is an A4 print handout (front, optionally back). See the canonical build at
`cards/EL/EL3/card-EL3.html`.

## Front
1. **Header** — breadcrumb path (`Електроника / <strand> / <ID>`), ID badge, title,
   page `x/y` (hidden unless the handout is multiple sheets).
2. **Circuit** — ~half page; box-drawing schematic now → grid font later; neutral netlist line below.
3. **Three columns** — `8–14 · с думи` (water model), `14+ · с математика` (terms + Ohm's law),
   `Части` (parts checklist).

## Back (additional info)
`Задача` · `Внимавай` · `Опитай още` · `В дървото` (prev/next links) · `Речник`.

## Rules
B&W laser-friendly; Bulgarian content; English tooling. TODO: extract a reusable
`cards/_template/` from EL3 once a second card confirms the structure.
