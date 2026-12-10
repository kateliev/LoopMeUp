# LoopMeUp: Electronics for Kids

69 printable electronics cards for children aged 8 and up (with a parent), in **English** and **Bulgarian**.
They begin with a battery and a bulb, and build up to a five-transistor binary calculator and a micro:bit project.

![The front of cards EL3, ST4 and BI6 in English](docs/img/cards-en.png)

Each card fills one double-sided A4 sheet, followed by a separate history page. The front shows the circuit diagram, a plain-language explanation for ages 8–14,
the maths for ages 14+, and the parts list. The back sets out the step-by-step build, safety warnings, further experiments and a glossary.
Every circuit diagram is typeset as plain text in a custom font designed for this project.

## Use the cards
1. Download the repository and open the table of contents in your browser:
   [`i18n/en/cards/index.html`](i18n/en/cards/index.html) in English, or [`cards/index.html`](cards/index.html) in Bulgarian.
2. Print a single card directly from its page, or combine several at once with the [print tool](#print-the-cards).
3. Gather the components: [`i18n/en/kit/parts.html`](i18n/en/kit/parts.html) (English) or [`kit/parts.html`](kit/parts.html) (Bulgarian)
   lists everything needed across all 69 cards, grouped into three levels.

**An adult must build and check each circuit first.** The circuits are calculated, not yet bench-tested on the table.

## Print the cards
`tool/preflight.py` gathers all printable pages into a single HTML document, checks them and opens the result in
your browser. You need [Python 3](https://www.python.org/downloads/) (standard library only, no extra packages) and an
internet connection so the text fonts can load from Google Fonts.

1. From the repository root, run `python tool/preflight.py --lang en` for the English cards, or `python tool/preflight.py`
   for the Bulgarian cards (double-clicking the script builds the Bulgarian document).
2. Use the bar at the top of the page to choose:
   - **What**: contents, parts list, cards, guides, stories.
   - **Which cards**: an entire strand, or individual cards.
   - **Order**: each story right after its card, or all stories collected at the end as a separate booklet.
   - **Paper**: two-sided or one-sided. In two-sided mode, blank backing pages are inserted automatically so every card starts on a fresh sheet.
3. Read **Check**: it should say "All is well." Otherwise it names the offending card and what went wrong
   (an overflowing page, an unloaded font, a disconnected wire or a missing page).
4. Click **Print**. In your browser's print dialogue, select **A4**, scale **100 %**, and margins **Default** or **None**.
   For two-sided printing, choose **Flip on long edge**.
5. Print one test card first; once it looks right, print the rest.

The generated file is saved in the root folder as `print-en.html` (English) or `print.html` (Bulgarian). Re-run the tool whenever
you edit a card. You can share that single HTML file with anyone — all they need is a browser and an internet connection.

## На български
69 карти по електроника за печат на A4 с домашен черно-бял принтер. Отвори [`cards/index.html`](cards/index.html).

![Лицето на картите EL3, ST4 и BI6 на български](docs/img/cards-bg.png)

За печат пусни `python tool/preflight.py` (или двоен клик върху файла). В страницата, която се отваря,
избери картите, подредбата и хартията. Виж дали „Проверка“ казва „Всичко е наред“ и натисни „Печат“.
Настройки: A4, мащаб 100 %, полета „По подразбиране“ или „Без“, при двустранен печат обръщане по дългата страна.
Отпечатай първо една карта за проба.

## Status (December 2026)
| Strand | Cards | Subject |
| --- | --- | --- |
| ST | 4 | First steps: lemon battery, multimeter, fault finding, resistor colours |
| EL | 14 | Electricity |
| MO | 10 | Motion and magnetism |
| TI | 4 | Time and charge |
| SO | 5 | Sound |
| TR | 4 | The transistor |
| RA | 3 | Radio |
| SE | 6 | Sensing |
| LO | 7 | Logic |
| BI | 7 | Binary and counting |
| MB | 5 | micro:bit |

- All 69 Bulgarian cards, stories, guides, contents and shopping list are built, reviewed for technical terminology, and pass both the diagram check and the A4 print check.
- The transistor adder circuits on BI6 and BI7 have also been verified in simulation (`tool/sim_adder.py`).
- The English edition is complete across all 69 cards, stories, guides, contents, shopping list and print tool, reviewed for British English fluency and verified with `preflight.py --lang en` and `print_check.py --lang en`.
- Next: build and bench-test every circuit on the table, followed by final author sign-off on the text. See [`ROADMAP.md`](ROADMAP.md).

## Map
- [`cards/`](cards/README.md): the Bulgarian source cards, one folder per strand.
- [`kit/`](kit/README.md): the master shopping list.
- [`font/`](font/README.md): LoopMeUp Circuit Tile, the circuit font — type `──{lamp}──` to get a bulb symbol.
- [`tool/`](tool/README.md): Python scripts that generate, check, translate and print the cards.
- [`i18n/`](i18n/README.md): gettext translation catalogues. Every string for a language lives in `.po` files so terminology stays consistent in one place. **English** is complete. To add another language, see [`i18n/README.md`](i18n/README.md).
- [`docs/`](docs/curriculum-toc.md): curriculum outline, card specification and early design notes.
- [`CONVENTIONS.md`](CONVENTIONS.md): language rules, card IDs and layout conventions.
- [`HANDOUT.md`](HANDOUT.md): maintainer notes on authoring and checking cards.
- [`AGENTS.md`](AGENTS.md): rules for AI agents (read first).

## License
Copyright 2026 Vassil Kateliev. Free for noncommercial use:

- **Cards, shopping list, documents, pictures and the font:** [CC BY-NC-SA 4.0](LICENSE). Print them, change
  them and share them. Name the author, do not use them commercially, and share your version under the same licence.
- **Scripts (all `.py` files):** [PolyForm Noncommercial 1.0.0](LICENSE-CODE.md).

For commercial use, ask the author.

*Картите са свободни за некомерсиална употреба. Можеш да ги печаташ, променяш и споделяш, но не и да печелиш от тях.*
