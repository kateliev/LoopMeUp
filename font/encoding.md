# Encoding & Cell Standard

Agreed with Vassil on 2026-12-06 (v0.1).

## Cell
- UPM 1000. One cell = **500 x 1000** (1:2), line height 1. Ascender 780, descender -220.
- The wire axis is y = 280: the middle of the cell and the middle of the capitals (560 high).
- Text and wires take one cell. **A part takes 5 cells** (the 3xAA pack takes 7).
- A part may reach 1200 above and below the axis. It hangs over the rows next to its own.
- Wires pass the cell edge by 10 units, so no gaps show on screen.

## Tokens
Type the token inside a wire. The `liga` feature swaps it for the part. The token has as
many characters as the part has cells, so the plain text lines up in any monospace editor.

| Token | Handle | Code | Part |
| --- | --- | --- | --- |
| `─(*)─` | `lamp.h` | E100 | lamp |
| `─[=]─` | `res.h` | E102 | resistor (IEC box) |
| `─./.─` | `sw.ho` | E104 | switch, open |
| `─.-.─` | `sw.hc` | E105 | switch, closed |
| `─...─` | `gap.h` | E116 | open clips: a gap to fill |
| `─[/]─` | `pot.h` | E114 | potentiometer, used as a variable resistor |
| `─*>\|─` | `led.r` | E108 | LED, current to the right |
| `─\|<*─` | `led.l` | E109 | LED, current to the left |
| `─+\|-─` | `batt.hp` | E10C | one cell, plus on the left |
| `─-\|+─` | `batt.hm` | E10D | one cell, plus on the right |
| `─+\|\|\|-─` | `pack3.hp` | E110 | 3xAA pack, plus on the left |
| `─-\|\|\|+─` | `pack3.hm` | E111 | 3xAA pack, plus on the right |

- `─` is U+2500. Each part needs its own `─` on both sides; two parts cannot share one.
- **No letters in tokens.** Browsers cut the text where the script changes. After a Cyrillic
  label or `Ω`, a Latin letter is shaped apart from its wire and the token stays plain text.
- Wires are the normal box-drawing codes: `─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼`. Tees and `┼` include the
  dot. A dot always means "joined".

## Labels
- Names go two rows below the wire, values one row below (only under the resistor).
- Write a space before the unit: `220 Ω`, `4.5 V`. Five characters centre under a part.
- For a label with an even number of letters, put `&thinsp;` (U+2009, half a cell) on both sides.

## Later
- Vertical parts: one cell wide, hanging over both sides, so the source still lines up.
