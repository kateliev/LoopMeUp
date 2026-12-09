# Translations

The cards are written in Bulgarian. That text is the source. Each other language has a folder here:

```
i18n/en/
  common.po        texts used on more than one page ("Внимавай", the footers, the card titles...)
  ST.po EL.po ...  texts used on one card only, by strand
  documents.po     the contents and the parts list
  tool.po          the panel of the print tool
  cards/...        the translated pages, BUILT from the catalog: do not correct them by hand
  kit/...
```

The `.po` files are the **text database** of the language (gettext format). Open them in any text editor
or in [Poedit](https://poedit.net/). Each entry is one piece of a page: a paragraph, a list item, a label,
a table cell. The Bulgarian is `msgid`, the translation is `msgstr`:

```
#: EL3:/article.sheet.back[2]/div.box.care[2]/ul[1]/li[1]
msgid "Никога светодиод без резистора му — твърде много ток и изгаря."
msgstr "Never use an LED without its resistor: too much current, and it burns out."
```

- The same Bulgarian text is one entry for all pages. Correct "Be careful" once, and all 69 cards change.
- `{ID}` stands for the ID of the card, so the footer "card {ID}" is one entry for each strand.
- Keep the HTML tags of the `msgid` (`<b>`, `<br>`, `<sub>`, `&nbsp;`) in the `msgstr`.
- For the link of "Read more", write the Wikipedia address in the language. The QR code is made again from it.
- A translation for one page only: the same entry with `msgctxt "EL3"`.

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
British spelling (colour, metre, aluminium). Units with a no-break space: `4.5&nbsp;V`.
Complete since 2026-12-09, not yet proofread by a native speaker.

Adapted on purpose, not word for word:
- RA2: the stations near Sofia and predavatel.com became instructions that work anywhere.
- SO3: the Bulgarian children's song became “Twinkle, Twinkle, Little Star”.
- EL9: the Morse table keeps the Bulgarian order (the codes are in the page, not in the catalog).
  Each Bulgarian letter maps to the Latin letter with the same code, for EL9 only (`msgctxt "EL9"`).
- MB1–MB3: the code blocks use the English names of the MakeCode blocks.
- Some “Read more” links point to a closer English article (for example Reed switch instead of Bell Labs).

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
| кутийка 3×AA | battery box 3×AA |
| макетна платка | breadboard |
| напрежение · ток · съпротивление | voltage · current · resistance |
| късо съединение | short circuit |
| последователно · успоредно | in series · in parallel |
| намотка · кондензатор · потенциометър | coil · capacitor · potentiometer |
| И · ИЛИ · НЕ · НЕ-И · НЕ-ИЛИ | AND · OR · NOT · NAND · NOR |
