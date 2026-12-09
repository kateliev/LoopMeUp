# Tool

- `cards.py`: writes new cards (HTML, source text, contents page) from short Python calls.
- `stories.py`: adds the history page and the guide pages to a card. Needs `reportlab` for the QR codes.
- `check_diagrams.py`: checks that all wires of every diagram meet, and lists the connections.
- `preflight.py`: collects all printable pages into one document, `print.html`, checks them and opens it.
  A panel at the top chooses the cards, the order and one- or two-sided paper. Needs only Python.
  `preflight.css` and `preflight.js` are its panel.
- `print_check.py`: prints the cards, the contents and the parts list to PDF. Checks page count and margins.
  Needs Microsoft Edge on Windows, `pypdfium2` and `Pillow`.
- `sim_adder.py`: circuit simulation of the BI6/BI7 calculator.
- `i18n.py`: translations. Cuts the Bulgarian pages into texts, keeps them in a catalog per language
  (`i18n/<lang>/*.po`) and builds the translated pages from it. See `/i18n/README.md`.
  `preflight.py --lang en` and `print_check.py --lang en` work on the translated pages.

How they work together: `/HANDOUT.md`.
