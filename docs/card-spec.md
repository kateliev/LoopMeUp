# Card Spec

A "card" is an A4 print handout (front, optionally back). See the canonical build at
`cards/EL/EL3/card-EL3.html`.

## Front
1. **Header** — breadcrumb path (`Електроника / <strand> / <ID>`), ID badge, title,
   page `x/y` (hidden unless the handout is multiple sheets).
2. **Circuit** — ~half page; schematic in the circuit font (`font/encoding.md`); neutral netlist line below.
3. **Three columns** — `8–14 · с думи` (water model), `14+ · с математика` (terms + Ohm's law),
   `Части` (parts checklist).

## Back (additional info)
`Задача` · `Внимавай` · `Опитай още` · `В дървото` (prev/next links) · `Речник`.

## Rules
B&W laser-friendly; Bulgarian content; English tooling. Shared style:
`cards/card.css`. For a new card, copy EL1 and change the content. `.page` shows only when a
handout runs to more than one sheet.
