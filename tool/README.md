# Tool

- `cards.py`: scaffolds new cards (HTML, draft markdown and contents rows) from concise Python definitions.
- `stories.py`: appends history and troubleshooting guide pages to a card. Requires `reportlab` to generate SVG QR codes.
- `check_diagrams.py`: verifies that every wire in every circuit diagram connects cleanly, and prints the resulting net connections.
- `preflight.py`: bundles all printable pages into a single HTML file (`print.html` or `print-en.html`), runs structural checks and opens it in the browser.
  An interactive bar at the top selects strands/cards, story ordering and one- or two-sided pagination. Uses only the Python standard library;
  `preflight.css` and `preflight.js` implement the browser UI.
- `print_check.py`: renders cards, contents and the shopping list to PDF via headless Microsoft Edge, then checks page counts and A4 margins (`pypdfium2` + `Pillow`).
- `sim_adder.py`: electrical simulation verifying the five-transistor BI6/BI7 binary adder.
- `i18n.py`: translation pipeline. Extracts Bulgarian strings into gettext catalogues (`i18n/<lang>/*.po`)
  and builds translated HTML pages from them. See `/i18n/README.md`.
  Both `preflight.py --lang en` and `print_check.py --lang en` check the built English pages.

End-to-end authoring workflow: `/HANDOUT.md`.
