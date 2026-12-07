# Handout for the next agent

State on 2026-12-07. Read this first, then `CONVENTIONS.md`, `docs/card-spec.md` and `font/encoding.md`.

## The project
Electronics cards in Bulgarian for a child (8+), printed on A4 with a home black-and-white laser.
52 cards in 10 strands: EL MO TI SO TR RA SE LO BI MB. Open `cards/index.html`.
The circuits are typed in our own font (`{lamp}`, `{resistor}`, wires as `─ │ ┌ ┐ └ ┘`).

Vassil owns the project, is a type designer and knows FontLab well. He writes in Bulgarian or
English: answer in the language of his last message. He likes simple circuits with few parts
(he sent back a 15-transistor calculator; the 5-transistor one was right).
For the lesson work so far he asked to commit, merge into `main` and push after each stage.

## Your job: 17 new cards
Vassil approved all of them. The order is a suggestion. IDs are proposals.

### New strand `ST · Първи стъпки` (put it first in `ORDER`)
| Card | What | Notes |
| --- | --- | --- |
| ST1 | Лимонова батерия | Copper coin or wire + galvanised nail, about 0.9 V per lemon, far below 1 mA. 3-4 in series for a bright red LED, **no resistor**. Do not eat the lemon after. |
| ST2 | Мултиметърът | V, Ω, continuity, mA. Warn: never the A/mA socket across a battery, never a wall socket. |
| ST3 | Не работи! Какво сега? | Checklist: battery, direction, contact, resistor, short. May become the most used card. |
| ST4 | Цветовете на резистора | Colour code. The print is black and white: write the colour names. Values we use: 100, 220, 470, 1k, 1.5k, 4.7k, 10k, 22k, 47k, 68k, 100k, 1M. |

### Next to existing strands
| Card | What | Notes |
| --- | --- | --- |
| MO8 | Компасът и жицата | Comes before MO3. Keep the lamp in the loop (about 0.3 A). Keep the strong magnets away from the compass. |
| MO9 | Мотор, който сам навиваш | Coil, two safety pins, magnet, **one** 1.5 V cell. Scrape the enamel off only half of one end. The coil is nearly a short circuit: seconds only, it gets hot. |
| MO10 | Реле | MO3 coil + contact. One circuit switches another. MO4's `{strip}` + `{magnet_up}` can be a model. |
| EL8 | Стълбищна лампа | Two 2-way switches (the ones from BI6). Leads to LO6. Needs a 2-way switch symbol with 3 terminals. |
| EL9 | Телеграф с Морз | Button, buzzer, long wire, for two players. Use a ready-made 3-5 V active buzzer: MO4 may not work. Print the Morse table (Bulgarian). |
| EL10 | Не докосвай жицата | Wire-loop game. LED or lamp and buzzer. |
| EL11 | Викторина | Question and answer contacts behind cardboard. |
| EL12 | Молив вместо копче | Graphite line (soft pencil, 6B) as a resistor. Keep the 220 Ω. |
| EL13 | Слънчева клетка | Runs a motor. A normal toy motor needs far more current than a small cell gives: name a low-current solar motor. |
| EL14 | Статично електричество | Balloon, hair, paper. No circuit: the front needs a picture or a space to draw. |
| SO5 | Говорител от чашка | Coil, magnet, plastic cup. Drive it from something that can give the current: not from a phone output, not straight from a CMOS 555. |
| SE5 | Три цвята правят бяло | RGB LED, 3 potentiometers, a resistor per colour. Blue and green need about 3 V. |
| SE6 | Дистанционното | A phone camera sees the infrared (front cameras often better). Then a phototransistor or a 38 kHz receiver with an LED. |

`MO10` and `EL10` have two-digit numbers: the sorting in `finish()` (by text) and the width of the
ID block need a look.

**The contents page is full.** 17 more rows need a second page or three columns.

Do not make cards with mains voltage, electrolysis of salt water (chlorine) or burning steel wool.

Vassil said "not yet" to a shopping list for all cards, in the three kit tiers. Ask again after this.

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
- In `Задача` and `Части` the list items are grids: text mixed with `<b>` breaks apart. Wrap it in one `<span>`.
- **The HTML is the source after it is written.** Do not run `card()` again for a card that may have
  been corrected by hand. `cards/*/exercises-*.md` does not update the cards.

## Text style
Short sentences, "ти", the water model (battery = push, resistor = narrow pipe, switch = bridge).
Ask the child to guess before trying. `Внимавай` holds the real dangers, the worst one first.

## New symbols in the font
1. Check in FontLab (MCP) whether the VFJ is open **with unsaved changes**. Vassil works there too,
   and other fonts of his may be open. Never close or change those.
2. Close the VFJ. Add the recipe to `font/draw.py`, just before the line `# Letters and figures`,
   so the codes of the old glyphs stay the same. Run `python font/draw.py`.
3. Open the VFJ, make it the active font, run `font/export_fontlab.py` in it. A timeout message is
   normal. Right after opening it may do nothing: run it again.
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
- Vassil has not yet read all the Bulgarian text.
- `cards/EL/exercises-EL.md`, EL7, still suggests a motor on the potentiometer. That can burn it.
  The card does not say it. The line should go.
- The optional TI3b (two-transistor blinker) in `docs/curriculum-toc.md` was never made.
- Old local branches are all merged and can be deleted.
