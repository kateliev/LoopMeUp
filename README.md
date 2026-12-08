# LoopMeUp: Electronics for Kids

69 printable electronics cards in Bulgarian, for a child of 8 and up and a parent. They start with
a battery and a lamp. They end with a calculator made of five transistors and a micro:bit project.

*69 карти по електроника на български, за печат на A4 с домашен черно-бял принтер.*

![The front of cards EL3, ST4 and BI6](docs/img/cards.png)

Each card is one A4 sheet, and one more page tells the history behind it. The front has the circuit, an explanation in simple words for ages 8-14,
the mathematics for 14+, and the parts. The back has the steps, the dangers, more experiments and a glossary.
The circuits are typed as text, in a font made for this project.

## Use the cards
1. Download the repository and open [`cards/index.html`](cards/index.html) in a browser.
2. Print at 100 % scale, on both sides, with an internet connection (the text fonts come from Google).
   To print many cards at once, run `python tool/preflight.py` and choose them in the page that opens.
3. Buy the parts: [`kit/parts.html`](kit/parts.html) lists them for all cards, in three levels.

**An adult must build each circuit first.** The cards are calculated, not yet tested on the table.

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

- All 69 cards are built, and all pass the diagram check and the print check.
- The circuit of BI6 and BI7 was also simulated.
- Next: build the circuits on the table, and proofread the Bulgarian text. See [`ROADMAP.md`](ROADMAP.md).

## Map
- [`cards/`](cards/README.md): the cards, one folder per strand.
- [`kit/`](kit/README.md): the shopping list.
- [`font/`](font/README.md): LoopMeUp Circuit Tile, the circuit font. Type `──{lamp}──` and get a lamp.
- [`tool/`](tool/README.md): Python scripts that write and check the cards.
- [`docs/`](docs/curriculum-toc.md): the list of lessons, the card format and the first plans.
- [`CONVENTIONS.md`](CONVENTIONS.md): language, IDs, card format.
- [`HANDOUT.md`](HANDOUT.md): how to make a card.
- [`AGENTS.md`](AGENTS.md): AI agents read this first.

## License
Copyright 2026 Vassil Kateliev. Free for noncommercial use:

- **Cards, shopping list, documents, pictures and the font:** [CC BY-NC-SA 4.0](LICENSE). Print them, change
  them and share them. Name the author, do not use them commercially, and share your version under the same licence.
- **Scripts (all `.py` files):** [PolyForm Noncommercial 1.0.0](LICENSE-CODE.md).

For commercial use, ask the author.

*Картите са свободни за некомерсиална употреба. Можеш да ги печаташ, променяш и споделяш, но не и да печелиш от тях.*
