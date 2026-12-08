# Tool

- `cards.py`: writes new cards (HTML, source text, contents page) from short Python calls.
- `stories.py`: adds the history page and the guide pages to a card. Needs `reportlab` for the QR codes.
- `check_diagrams.py`: checks that all wires of every diagram meet, and lists the connections.
- `print_check.py`: prints the cards, the contents and the parts list to PDF. Checks page count and margins.
  Needs Microsoft Edge on Windows, `pypdfium2` and `Pillow`.
- `sim_adder.py`: circuit simulation of the BI6/BI7 calculator.

How they work together: `/HANDOUT.md`.
