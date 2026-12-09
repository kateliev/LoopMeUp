# LoopMeUp: Electronics for Kids

69 printable electronics cards for a child of 8 and up and a parent, in **English** and **Bulgarian**.
They start with a battery and a lamp. They end with a calculator made of five transistors and a micro:bit project.

![The front of cards EL3, ST4 and BI6 in English](docs/img/cards-en.png)

Each card is one A4 sheet, and one more page tells the history behind it. The front has the circuit, an explanation in simple words for ages 8-14,
the mathematics for 14+, and the parts. The back has the steps, the dangers, more experiments and a glossary.
The circuits are typed as text, in a font made for this project.

## Use the cards
1. Download the repository and open the contents in a browser:
   [`i18n/en/cards/index.html`](i18n/en/cards/index.html) in English, [`cards/index.html`](cards/index.html) in Bulgarian.
2. Print one card from its own page, or many at once with the [print tool](#print-the-cards).
3. Buy the parts: [`i18n/en/kit/parts.html`](i18n/en/kit/parts.html) (English) or [`kit/parts.html`](kit/parts.html) (Bulgarian)
   lists them for all cards, in three levels.

**An adult must build each circuit first.** The cards are calculated, not yet tested on the table.

## Print the cards
`tool/preflight.py` collects all pages from the folders into one document, checks them and opens it in
the browser. You need [Python 3](https://www.python.org/downloads/), with no extra packages, and an
internet connection (the text fonts come from Google).

1. In the main folder, run `python tool/preflight.py --lang en` for the English cards, or `python tool/preflight.py`
   for the Bulgarian cards. You can also double-click the file: it makes the Bulgarian document.
2. Choose in the panel at the top of the page:
   - **What**: contents, parts list, cards, guides, stories.
   - **Which cards**: a whole strand, or single cards.
   - **Order**: each story after its card, or all stories at the end as a book.
   - **Paper**: two-sided or one-sided. For two-sided paper the tool adds blank pages, so that each card starts on a new sheet.
3. Read **Check**. It must say "All is well." If not, it names the card and the problem:
   a page that is too long, a font that did not load, a broken circuit, a missing page.
4. Press **Print**. In the print window set A4, scale 100 %, margins "Default" or "None".
   For two-sided paper, flip on the long edge.
5. Print one card first. If it looks right, print the rest.

The document is `print-en.html` (English) or `print.html` (Bulgarian) in the main folder. Run the tool again after
you change a card. You can send the document to someone as one file: they need only a browser and internet.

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

- All 69 cards are built, and all pass the diagram check and the print check.
- The circuit of BI6 and BI7 was also simulated.
- The English translation is complete: all 69 cards, the stories, the guides, the contents and the parts list.
  The print check of the English pages is not done yet.
- Next: build the circuits on the table, and proofread the Bulgarian and the English text. See [`ROADMAP.md`](ROADMAP.md).

## Map
- [`cards/`](cards/README.md): the cards, one folder per strand.
- [`kit/`](kit/README.md): the shopping list.
- [`font/`](font/README.md): LoopMeUp Circuit Tile, the circuit font. Type `──{lamp}──` and get a lamp.
- [`tool/`](tool/README.md): Python scripts that write, check and print the cards.
- [`i18n/`](i18n/README.md): translations. All texts of a language are in one catalog, so you can correct them
  in one place. **English** is complete. To add a language, read [`i18n/README.md`](i18n/README.md).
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
