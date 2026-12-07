# Encoding & Tile Standard

Chosen by Vassil on 2026-12-07, over the first version with a 500 x 1000 cell (last in commit 38d9a9c).

## Tile
- UPM 1000. Every glyph is one square tile, **1000 x 1000**, line height 1. Nothing hangs out.
- Ascender 780, descender -220. Wires run at y = 280, the middle of the tile.
- Wires pass the tile edge by 5 units, so no gaps show on screen.

## Parts
Each part has a token (`liga`) and a code. The whole token becomes **one** tile.

| Token | Handle | Code | Part |
| --- | --- | --- | --- |
| `(*)` | `lamp.h` | E100, `⊗` | lamp |
| `[=]` | `res.h` | E102, `▭` | resistor (IEC box) |
| `[/]` | `pot.h` | E114 | potentiometer, used as a variable resistor |
| `./.` | `sw.ho` | E104 | switch, open |
| `.-.` | `sw.hc` | E105 | switch, closed |
| `...` | `gap.h` | E116 | open clips: a gap to fill |
| `*>\|` | `led.r` | E108 | LED, current to the right |
| `\|<*` | `led.l` | E109 | LED, current to the left |
| `+\|-` | `batt.hp` | E10C | one cell, plus on the left |
| `-\|+` | `batt.hm` | E10D | one cell, plus on the right |
| `+\|\|\|-` | `pack3.hp` | E110 | 3xAA pack, plus on the left |
| `-\|\|\|+` | `pack3.hm` | E111 | 3xAA pack, plus on the right |

## Wires
Box-drawing characters, or the keyboard characters that look like them:

| Wire | `─` | `│` | `┌` | `┐` | `└` | `┘` | `├` | `┤` | `┬` | `┴` | `┼` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Key | `-` | `\|` | `r` | `7` | `L` | `J` | `E` | `3` | `T` | `^` | `+` |

Tees and `┼` include the dot. A dot always means "joined".

## Writing a diagram
Count tiles, not characters: a token is 3 or 5 characters but one tile. So rows with tokens
look longer in the editor than they are. This is EL3, 9 tiles wide:

```
┌./.──[=]──*>|┐
│       │
│       │
└───+|||-───┘
```

## Labels
Labels are normal text (`.diagram span` in `cards/card.css`), not part of the font.
`--r` and `--c` are the row and column of the tile, from 1. The label centres under it:

    <span style="--r:1;--c:5">РЕЗИСТОР<br>220&nbsp;Ω</span>

## Later
- Vertical parts: the same tiles, turned.
- Things that stretch (chips, long coils): left + middle + right tiles.
