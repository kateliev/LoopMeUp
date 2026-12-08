# Cards

69 cards in 11 strands. Open `index.html`: it links to every card.

- `<STRAND>/<ID>/card-<ID>.html`: the card. **This is the source.** Correct it by hand.
  After the front and the back it has a history page. ST2 and ST3 also have a guide to the ammeter.
- `<STRAND>/exercises-<STRAND>.md`: the text as first written. It does not update the cards, and the cards do not update it.
- `card.css`: the style of all cards. `circuit-font.css`: the circuit font, written by `font/finish.py`.

New cards come from `tool/cards.py`. Its `finish()` also rebuilds the rows of `index.html`.

**No circuit has been tested on the table yet.** Build each one before you give the card to a child.

Lessons: `docs/curriculum-toc.md`. Format and language: `/CONVENTIONS.md` and `docs/card-spec.md`.
