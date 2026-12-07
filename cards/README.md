# Cards

Per strand: a source file `exercises-<STRAND>.md` (the written content) and one folder per
built card `<ID>/` containing the A4 `card-<ID>.html`.

`index.html` is the contents page, with a link to every built card. `finish()` in `tool/cards.py` rebuilds its rows.

Strands & order follow `docs/tech-tree.svg` and `docs/curriculum-toc.md`.
Authored so far: **EL** (source) + **EL1–EL7** (built). All 69 cards of the curriculum are built.
**Everything except EL1–EL7 is untested**: build each circuit on the table before giving the card to a child.

Format & language rules: see `/CONVENTIONS.md` and `docs/card-spec.md`.
