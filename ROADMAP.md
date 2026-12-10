# Roadmap

State on 2026-12-10. The original plan from June 2026 is preserved in the git history of this file.

## Done
- The card format: A4, black and white, front and back, plus history and guide pages (`docs/card-spec.md`).
- The circuit font, covering every schematic symbol used across the cards (`font/`).
- 69 cards across 11 strands in Bulgarian (`cards/`), reviewed for technical accuracy and A4 print fit.
- Complete British English edition (`i18n/en/`), reviewed for fluency and verified with `preflight.py --lang en` and `print_check.py --lang en`.
- Build, wiring-check, translation, preflight and print-check tooling (`tool/`).
- The three-level shopping list in Bulgarian and English (`kit/parts.html`, `i18n/en/kit/parts.html`).

## Next
1. Build and bench-test every circuit on the table, adjusting component values or notes where needed (starting with the uncertain circuits listed under "Known risks" in `HANDOUT.md`).
2. Final author review of the Bulgarian and English text.

## Later, if wanted
- Shops and prices for the parts.
- A new tech tree. `docs/tech-tree.svg` shows the first 34 cards only.
- TI3b, a blinker from two transistors.
- Font: a weight axis, then colour with a black-and-white fallback.

## Planned in June, not started
The cards were finished without these:
- A drawing tool for pictures of the real parts and clip leads. The circuit font draws the diagrams instead.
- A strict netlist format that feeds several renderers (`docs/netlist-schema.md`).
- A graph of concepts under the lessons (`docs/learning-graph/`).
- Breadboard pictures and small simulations.
