# Card Spec

A "card" is an A4 print handout (front, optionally back). See the canonical build at
`cards/EL/EL3/card-EL3.html`.

## Front
1. **Header** — black ID block, breadcrumb path (`Електроника / <strand> / <ID>`), title, subtitle.
2. **Circuit** — takes all the height that the text leaves; schematic in the circuit font (`font/encoding.md`); neutral netlist line below.
3. **Three columns** — `8–14 · с думи` (water model), `14+ · с математика` (terms + Ohm's law),
   `Части` (parts checklist).

A card without a useful schematic has a drawing in that place, tagged `КАРТИНКА` (ST4, EL14, MO9).
MB cards have code (`14+ · с код`) in the second column.

## Back (additional info)
`Задача` · `Внимавай` · `Опитай още` · `В дървото` (prev/next links) · `Речник` · `Бележки` (lines to write on; fills the rest of the page).

## History page, and guide (ST2, ST3)
After the back, in the same HTML file. `Кога и къде` (dates) · `Историята` · a small box if useful ·
`Прочети още` (Wikipedia link as text and QR code). Written by `tool/stories.py`.

## Rules
Bulgarian content; English tooling. Shared style: `cards/card.css`. New cards come from
`tool/cards.py` (see `/HANDOUT.md`).

## Print style (home B&W laser)
- Pure black and white. A laser turns grey into coarse dots, so tone comes from hatching,
  stripes and hazard tape (`--hatch`, `--rules`, `--hazard`).
- Draw patterns as CSS gradients with hard stops. The browser turns SVG tiles into blurry bitmaps.
- Solid black only in small pieces: ID block, title bars, step numbers, shadows.
- Keep all ink about 10 mm from the paper edge. Lines 0.3 mm or thicker, text 8.5 pt or larger.
- The fonts load from Google, so print with an internet connection. Offline, Arial replaces them.
- Print at 100 % scale, with margins set to "Default" or "None".
