# Translations

The cards are authored in Bulgarian (`cards/` and `kit/` are the source of truth). Every other language lives in its own folder under `i18n/`:

```
i18n/en/
  common.po        strings shared by more than one page ("Внимавай", footers, card titles...)
  ST.po EL.po ...  strings unique to one strand
  documents.po     table of contents and shopping list
  tool.po          print-tool control bar and messages
  cards/...        generated HTML pages — BUILT from the catalogue, never edit by hand
  kit/...
```

The `.po` files form the **gettext catalogue** for that language. Open them in any UTF-8 text editor
or in [Poedit](https://poedit.net/). Each entry corresponds to one translatable element on a page — a paragraph, list item, diagram label or
table cell — with the Bulgarian source in `msgid` and the translation in `msgstr`:

```
#: EL3:/article.sheet.back[2]/div.box.care[2]/ul[1]/li[1]
msgid "Никога светодиод без резистора му — твърде много ток и изгаря."
msgstr "Never use an LED without its resistor: too much current, and it burns out."
```

- Identical Bulgarian strings share a single entry across all pages: refine "Be careful" once and all 69 cards update together.
- `{ID}` is a placeholder for the card code, so the footer "card {ID}" needs only one entry per strand.
- Preserve inline HTML tags and entities from `msgid` (`<b>`, `<br>`, `<sub>`, `&nbsp;`) in `msgstr`.
- For "Read more" URLs, supply the target-language Wikipedia URL; `build` regenerates the SVG QR code automatically.
- Page-specific overrides use `msgctxt "<PAGE_ID>"` (for example `msgctxt "EL3"`).

## Commands
Run them in the main folder. They need Python 3; `build` needs `reportlab` for the QR codes.

```
python tool/i18n.py update en          after a Bulgarian card changes: new texts in, old ones kept
python tool/i18n.py status en          how much of each page is translated
python tool/i18n.py sheet en EL4 > w   the texts of EL4 not yet translated, as a numbered list
python tool/i18n.py fill en w          put the translations written in that list into the catalog
python tool/i18n.py export en t.csv EL4  a table: Bulgarian and English side by side (EL: a strand, all: everything)
python tool/i18n.py import en t.csv    put the corrections made in that table into the catalog
python tool/i18n.py build en           write the pages of the language from the catalog
python tool/preflight.py --lang en     print the translated cards (writes print-en.html)
python tool/print_check.py --lang en EL3
```

`sheet` and `fill` are the quick way to translate a card. `sheet` writes each text under a line such as
`=== EL4 7 1a2b3c4d ===`. Write the translation in place of the text, keep the `===` lines, and give
the file to `fill`. Text left in Bulgarian is skipped. Add ` own` before the last `===` to keep a translation for that page only.
`learn en EL4 file.html` does the same from a whole page translated by hand (the tags must be the same).

## Correct in a table
To read or correct a whole card, a strand or everything, export a table. Open it in Excel, LibreOffice or
Google Sheets, correct the last column, save it as CSV, and import it:

```
python tool/i18n.py export en EL3.csv EL3
python tool/i18n.py import en EL3.csv
```

| Column | Meaning |
| --- | --- |
| `page`, `n`, `id` | where the text is. Do not change them: `import` finds the text by them. |
| `scope` | `all`: one translation for this text on every page. `page`: for this page only. `tool`: the print panel. |
| `status` | `ok`: checked. `check`: the Bulgarian changed, the translation is old. `new`: not translated. |
| `bg` | the Bulgarian text. Change it in the card, not here. |
| `en` | the translation. Correct it here, and keep the HTML tags. |

- Each text is in the table once, on the first page where it is. It is in the order of the page.
- A correction of a text with scope `all` changes it on every page. To change it only on one page, write `page` in `scope`.
- A changed translation is taken as checked. To keep an old translation without a change, write `ok` in `status`.
- Empty cells and rows that did not change are skipped. `import` then builds the pages again.
- If Excel shows all in one column, open the file with Data > From Text/CSV and choose UTF-8 and comma.
  `import` reads commas, semicolons and tabs.

## When the Bulgarian changes
Run `update`. A text that changed keeps its old translation, marked `#, fuzzy`, with the old Bulgarian in
`#| msgid`. Pages are **not** built from fuzzy entries: the Bulgarian text shows until somebody checks the
translation and removes the `#, fuzzy` line (or writes `ok` in the table). A changed warning never prints with an old meaning.

## What is built
A page is built when its `<title>` is translated. Texts still missing show in Bulgarian, and
`status` and the print tool list them. Links to cards that are not translated yet go to the Bulgarian card.
The styles and the circuit font are shared: the pages link to `cards/card.css` and `cards/circuit-font.css`.

## A new language
`python tool/i18n.py new de` makes `i18n/de/` with an empty catalog. Then translate `common.po` and
`tool.po` first: they cover the frame of every card.

## Rules for every translation
- Keep every `Внимавай` (Be careful) item, with the worst danger first. Do not add mains voltage.
- Keep the author's name and the licence line in the footer (CC BY-NC-SA 4.0, see `/AGENTS.md`). Say in
  your version that it is a translation, and by whom.
- Short sentences, "you" to the child, the water model: battery = push, resistor = narrow pipe, switch = bridge.
- Stories: serious and lively, for a small adult. Mark legends as legends.
- Diagram tokens (`{lamp}`) and the netlist (`BAT.+ → SW`) are not translated.

## English (en)
British spelling (`colour`, `metre`, `aluminium`, `enamelled`, `analogue`, `earpiece`, `aerial`, `earth`, `maths`). Units take a no-break space: `4.5&nbsp;V`.
Complete since 2026-12-09; reviewed for British English fluency and print-checked across all 71 pages (`print_check.py --lang en`) on 2026-12-10.

Adapted deliberately rather than translated word for word:
- RA2: Sofia-area MW stations and `predavatel.com` are replaced with region-independent instructions.
- SO3: the Bulgarian children's song becomes “Twinkle, Twinkle, Little Star”.
- EL9: the Morse table keeps the Bulgarian row order (the dot/dash patterns live in the HTML template, not the catalogue),
  mapping each Cyrillic letter to the Latin letter with the same Morse code via `msgctxt "EL9"`.
- MB1–MB3: code blocks use the official English MakeCode block names.
- Several “Read more” QR links point to a more specific English Wikipedia article (for example *Reed switch* rather than *Bell Labs*).

| Bulgarian | English |
| --- | --- |
| Електроника / направление / карта | Electronics / strand / card |
| Задача · Внимавай · Опитай още | Task · Be careful · Try more |
| В дървото · преди · следва · по-късно · не работи? | In the tree · before · next · later · not working? |
| Речник · Бележки | Glossary · Notes |
| с думи · с математика · с код | in words · with maths · with code |
| Части · Ниво 1 | Parts · Level 1 |
| СХЕМА · КАРТИНКА | CIRCUIT · PICTURE |
| Историята · Кога и къде · Прочети още | The story · When and where · Read more |
| история · гид · още | history · guide · more |
| ключе · бутон | switch · push button |
| крушка (с фасунга) | bulb (with holder) |
| светодиод | LED |
| кабелче с крокодилче | crocodile clip lead |
| кутийка 3×AA | 3×AA battery box |
| макетна платка · гнездо | breadboard · socket / hole |
| справочен лист | datasheet |
| напрежение · ток · съпротивление | voltage · current · resistance |
| пад на напрежение (в права посока) | (forward) voltage drop |
| вътрешно съпротивление | internal resistance |
| късо съединение · предпазител (бушон) | short circuit · fuse |
| последователно · успоредно | in series · in parallel |
| делител на напрежение | voltage divider |
| намотка · навивки · ампернавивки | coil · turns · ampere-turns |
| кондензатор · времеконстанта | capacitor · time constant |
| потенциометър · пиезоплочка | potentiometer · piezo disc |
| отпушен · запушен (транзистор) | on / conducting · cut off / off |
| таблица на истинност · тригер | truth table · flip-flop / latch |
| И · ИЛИ · НЕ · НЕ-И · НЕ-ИЛИ | AND · OR · NOT · NAND · NOR |
