# Kit

`parts.html`: the master shopping list for all 69 cards, grouped into three levels (two A4 pages in Bulgarian; the English edition at `i18n/en/kit/parts.html` is built from `i18n/en/documents.po`).
Check its layout with `python tool/print_check.py parts` (and `--lang en parts` for English).

Quantities reflect the maximum any single card needs at one time, with no spares. One spool of 0.25 mm enamelled copper wire covers
both 0.2 mm and 0.3 mm coils, and a single piezo disc serves as both sounder and contact microphone. The peak component counts come from BI7
(13 × 10 kΩ resistors, 5 × BC547B transistors, 4 two-way switches), BI1 (4 LEDs with 220 Ω resistors), TI2 (9 crocodile clip leads) and MO10 (2 battery boxes).
A two-way (SPDT) switch can also stand in for any simple on/off switch.

`parts.html` is maintained by hand: whenever a card's parts list changes, update `kit/parts.html` and run `python tool/i18n.py update en`. Supplier links and prices are not included yet.
