# Handout for the next agent

State on 2026-12-10. Read this first, then `CONVENTIONS.md`, `docs/card-spec.md` and `font/encoding.md`.

## The project
Electronics cards in Bulgarian for a child (8+), printed on A4 with a home black-and-white laser.
69 cards in 11 strands: ST EL MO TI SO TR RA SE LO BI MB. Open `cards/index.html`.
The circuits are typed in our own font (`{lamp}`, `{resistor}`, wires as `─ │ ┌ ┐ └ ┘`).

Look at `git status` before each commit: he may have saved the font while you worked.

Vassil owns the project, is a type designer and knows FontLab well. He writes in Bulgarian or
English: answer in the language of his last message. He likes simple circuits with few parts
(he sent back a 15-transistor calculator; the 5-transistor one was right).
For the lesson work so far he asked to commit, merge into `main` and push after each stage.

## Where things stand
The 17 cards that Vassil approved (ST1-ST4, EL8-EL14, MO8-MO10, SO5, SE5, SE6) are built.
Not built on the table yet. Choices to know about:
- MO10 is a coil around the reed switch of MO5, not the strip of MO4: 45 ampere-turns against 10-30 needed.
- SO5 clicks from the battery through 100 Ω; music needs a small amplifier (PAM8403).
- SE6 uses a 38 kHz receiver (TSOP38238), not a phototransistor.
- The contents have two pages: `PAGES` in `tool/cards.py`.

Do not make cards with mains voltage, electrolysis of salt water (chlorine) or burning steel wool.

The shopping list for all cards is `kit/parts.html`. Shops and prices are not in it.

## How to make a card
```python
import sys; sys.path.insert(0, r'D:\Remote\GitHub\LoopMeUp\tool')
from cards import *
card('EL10', 'Заглавие', 'подзаглавие',
     ring('┌s──R──>┐'),                                    # one character per tile, see SHORT in tool/cards.py
     [(1, 2, 'КЛЮЧЕ'), (1, 5, '220&nbsp;Ω'), (4, 5, BAT)],  # labels: row, column, text[, class]
     'BAT.+ → SW → R → LED → BAT.−',
     ['с думи, 8-14'], ['14+:', '=I = 2.5 / 220'],          # '=' makes a formula box, '`' a code box
     [BOX, 'части'], ['задача'], ['внимавай'], ['опитай още'],
     [(PREV, '<b>EL2</b>')], [('дума', 'значение')], tile=54, tier=T1)
finish()
```
1. `card()` refuses a diagram with a loose wire.
2. `python tool/check_diagrams.py EL10` lists the connections. Compare them with the circuit you
   meant. The tool cannot know whether the circuit works.
3. `python tool/print_check.py EL10`, then **look at** `tool/out/EL10.png`. Make `tile` smaller if
   the page is too long (54 for simple rings, 28-40 for chips).
4. Run Python with `PYTHONIOENCODING=utf8`.

- Label classes: none = under the tile, `e` / `w` = beside a standing part, `in` = centred on a point
  (fractions allowed), `pin`, `chip`.
- `art=` puts a picture (SVG) or table under the diagram, or in its place when the rows are `[]`.
  `extra=` puts a table after the steps of `Задача` (EL9, ST4).
- In `Задача` and `Части` the list items are grids: text mixed with `<b>` breaks apart. Wrap it in one `<span>`.
- **The HTML is the source after it is written.** Do not run `card()` again for a card that may have
  been corrected by hand. `cards/*/exercises-*.md` does not update the cards.

## History pages and guides
Every card file also has a history page after the back, between `<!-- STORY -->` and `<!-- /STORY -->`.
ST2 and ST3 have a guide to fault finding with the ammeter (`<!-- GUIDE -->`, one and two pages).
Vassil has not decided yet if they print with the cards or become a separate book, linked by the card IDs.
- `tool/stories.py` writes them. After that the HTML is the source, as with the cards.
- At most one extra sheet (two sides) of story for a card. HTML only, no PDF files to deliver.
- Style: serious and lively, for a small adult. No baby talk. Years, names and places. No illustrations.
  Legends are marked as such ("според разказите").
- Dates and names were compared with Wikipedia in part; the rest is from general knowledge.

## Print everything
`python tool/preflight.py` reads the folders and writes `print.html` (not in git). Any HTML file with
`<article class="sheet">` pages is found by itself. `--no-open` only lists the problems: run it before a commit.

## Translations
`i18n/README.md` explains the workflow in full. In short: `tool/i18n.py` extracts every translatable string from the Bulgarian HTML into
`i18n/<lang>/*.po` (one gettext entry per unique Bulgarian string), and builds the translated HTML pages from those catalogues.
- Edit translations in `i18n/en/*.po`, then run `python tool/i18n.py build en`. Never edit generated files under `i18n/en/cards/` or `i18n/en/kit/` by hand.
- After changing any Bulgarian HTML file, run `python tool/i18n.py update en`. Modified strings are marked `#, fuzzy` and
  fall back to Bulgarian in the built output until checked and unfuzzied.
- To translate a card quickly: `sheet en EL4 > file`, replace the Bulgarian lines with translations, then `fill en file`.
- To review or edit in a spreadsheet: `export en EL4.csv EL4` (Bulgarian and English side by side), then `import en EL4.csv`.
- State on 2026-12-10: English is complete across all 69 cards (with stories and guides), the contents,
  the shopping list and the print tool. Both Bulgarian technical terminology and British English fluency have been reviewed across all 11 strands, and all 71 pages pass `preflight.py` and `print_check.py` in both languages (`--lang en` for English).
- Translations are adapted culturally where literal Bulgarian references would not travel: RA2 (local MW stations and `predavatel.com` become region-independent instructions),
  SO3 (the Bulgarian children's song becomes “Twinkle, Twinkle, Little Star”). EL9 keeps the Bulgarian Morse table order, mapping each Cyrillic letter to the Latin letter that shares the same Morse code.

## Text style
(For the card pages. The history pages have their own style, above.)
Short sentences, "ти", the water model (battery = push, resistor = narrow pipe, switch = bridge).
Ask the child to guess before trying. `Внимавай` holds the real dangers, the worst one first.

## New symbols in the font
1. Check in FontLab (MCP) whether the VFJ is open **with unsaved changes**. Vassil works there too,
   and other fonts of his may be open. Never close or change those.
2. Close the VFJ. Add the recipe to `font/draw.py`, just before the line `# Letters and figures`,
   so the codes of the old glyphs stay the same. Run `python font/draw.py`.
3. Open the VFJ, make it the active font, run `font/export_fontlab.py` in it. A timeout message is
   normal. Right after opening it may do nothing: run it again.
   Vassil has edited `npn`, `npn_left` and `compass` by hand: never `--redraw` them, nor `all`.
4. `python font/finish.py` checks the grid and writes `cards/circuit-font.css`. It stops if the
   export is old.
5. Add the word to `SHORT` in `tool/cards.py`, to `font/encoding.md` and `font/proof.html`. If its
   terminals are not left and right (or up and down for `_v`, `_up`, `_down`), add it to `PARTS` in
   `tool/check_diagrams.py`.

Tokens are lowercase words in braces, in `rlig`. Letters a-z and figures show the word while typing.

## Known risks
- **Nothing has been built on the table yet.** BI6 and BI7 were simulated; the others were only calculated.
- Least certain: MO3 (weak magnet with the lamp in the loop), MO4 (may not buzz), MO6 (needs fast
  spinning), SO4, RA2 (needs a station nearby; the motor test always gives it something to hear).
- New and uncertain: ST1 (dim, needs a dark room), EL12 (depends on the pencil), MO9 (needs patience), EL13 (needs real sun).
- Vassil has not yet given final author sign-off on all the Bulgarian and English text.
- The optional TI3b (two-transistor blinker) in `docs/curriculum-toc.md` was never made.
- Old local branches are all merged and can be deleted.
