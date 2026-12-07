# Circuit Font — Glyph Inventory & Spec

> **The first plan, kept for reference.** The font is built and has every part that the cards use.
> What is built, and where it differs from this plan (tile size,
> words for the parts, labels outside the font), is in `encoding.md`.

A monospace base typeface **+ a circuit-tile layer**. Wires reuse Unicode box-drawing
codepoints (U+2500–257F); components are new glyphs. Each glyph is one cell with
connection stubs at the **N / E / S / W edge-midpoints** — adjacency makes the connection,
exactly like `┼`. Orientation/state variants are **separate glyphs** (own codepoints);
horizontal ones may also get ligature shortcuts for readable ASCII source.

`Handle` = stable identifier I author against. You map handle → codepoint (+ optional
ligature). Stub column lists which edges carry a wire.

---

## A · Topology (map to box-drawing where shown)

| Handle        | Tile                         | Stubs       | Unicode |
| ------------- | ---------------------------- | ----------- | ------- |
| `wire.h`      | horizontal wire              | E,W         | ─ 2500  |
| `wire.v`      | vertical wire                | N,S         | │ 2502  |
| `cnr.tl`      | corner ┌                     | E,S         | 250C    |
| `cnr.tr`      | corner ┐                     | W,S         | 2510    |
| `cnr.bl`      | corner └                     | N,E         | 2514    |
| `cnr.br`      | corner ┘                     | N,W         | 2518    |
| `tee.t`       | tee ┬                        | E,W,S       | 252C    |
| `tee.b`       | tee ┴                        | E,W,N       | 2534    |
| `tee.l`       | tee ├                        | N,S,E       | 251C    |
| `tee.r`       | tee ┤                        | N,S,W       | 2524    |
| `cross`       | crossing (4-way)             | N,E,S,W     | ┼ 253C  |
| `node`        | junction dot ● (joined here) | overlay     | new     |
| `hop.h`/`hop.v` | wire crosses, **no** connect | E,W / N,S | new (2) |
| `term.n/e/s/w`| open terminal / clip point ○ | one edge    | new (4) |

## B · Two-terminal passives & sources

| Handle              | Component                    | Variants | Stubs   |
| ------------------- | ---------------------------- | -------- | ------- |
| `res.h` `res.v`     | resistor                     | 2        | inline  |
| `pot.h` `pot.v`     | potentiometer / rheostat (wiper arrow) | 2 | inline |
| `pot3`              | 3-terminal pot (optional)    | 1        | 3       |
| `cap.h` `cap.v`     | capacitor (non-polarised)    | 2        | inline  |
| `ecap.h` `ecap.v`   | electrolytic (polarised, + marked) | 2 (+2 if both polarities) | inline |
| `led.r/l/u/d`       | LED (bar = cathode, emission arrows) | 4 | inline |
| `dio.r/l/u/d`       | diode                        | 4        | inline  |
| `batt.h+ .h- .v+ .v-` | battery, single cell (polarity) | 4    | inline  |
| `lamp.h` `lamp.v`   | bulb ⊗                        | 2        | inline  |

> Battery **pack** (3×AA) and any multi-cell source: draw as a labelled box (group E) — not a single glyph.

## C · Electromechanical / switches / sensors / transducers

| Handle                    | Component                 | Variants | Stubs  |
| ------------------------- | ------------------------- | -------- | ------ |
| `sw.ho .hc .vo .vc`       | SPST switch (open/closed × H/V) | 4 | inline |
| `btn.h` `btn.v`           | push button               | 2        | inline |
| `reed.h` `reed.v`         | reed switch               | 2        | inline |
| `motor.h` `motor.v`       | DC motor (M)              | 2        | inline |
| `coil.h` `coil.v`         | inductor / electromagnet  | 2        | inline |
| `spk.h` `spk.v`           | speaker                   | 2        | inline |
| `piezo.h` `piezo.v`       | piezo                     | 2        | inline |
| `ldr.h` `ldr.v`           | photoresistor (LDR)       | 2        | inline |
| `ther.h` `ther.v`         | thermistor                | 2        | inline |

## D · Active / semiconductors / logic

| Handle        | Component                          | Variants | Stubs            |
| ------------- | ---------------------------------- | -------- | ---------------- |
| `npn.r` `npn.l` | BJT transistor (NPN), base side  | 2        | B, C, E (3)      |
| `gate.and`    | AND (D-shape)                      | 1        | in×2 L, out R    |
| `gate.or`     | OR                                 | 1        | in×2 L, out R    |
| `gate.xor`    | XOR                                | 1        | in×2 L, out R    |
| `gate.not`    | NOT / inverter (triangle+bubble)   | 1        | in L, out R      |
| `gate.nand`   | NAND                               | 1        | in×2 L, out R    |
| `gate.nor`    | NOR                                | 1        | in×2 L, out R    |
| `gate.xnor`   | XNOR (optional)                    | 1        | in×2 L, out R    |
| `bubble`      | inversion bubble (attachable, optional) | 1   | overlay          |

> Gates are likely 1.5–2 cells wide (the D-shape). Facing right for v1; add up/down later only if a card needs it.

## E · ICs / boxes / displays / reference

| Handle                  | Tile                              | Variants | Notes |
| ----------------------- | --------------------------------- | -------- | ----- |
| `box.tl/tr/bl/br`       | chip-body corners (heavier)       | 4        | for 555, 4017, 4026/4511, micro:bit |
| `box.h` `box.v`         | chip-body edges                   | 2        | top/bottom, left/right |
| `pin.l/r/t/b`           | box-edge cell with a pin stub     | 4        | pin number set with text glyphs |
| `seg7`                  | 7-segment display block           | 1        | digit shown via adjacent label; optional per-segment set later |
| `gnd`                   | ground / common ⏚                  | 1        | micro:bit GND etc. |
| `vcc`                   | supply marker (optional)          | 1        | |

## F · Text & units (the monospace base)

Standard mono set: `A–Z`, `0–9`, punctuation `. , : ; ( ) [ ] / + − = ·` and space.
Unit/symbol glyphs the diagrams need: **Ω µ × ° ≈ →** plus polarity `+ −` and `|`.
Lowercase `a–z` optional. **Cyrillic optional** — only if you want localised labels *inside* diagrams; card prose is set in the body font, so the grid font can stay Latin+units.

---

## Scale

~80–90 new circuit glyphs (before orientation/state variants), riding on a standard
mono base you can extend rather than draw from scratch.

## Color (COLR/CPAL)

Layer each component for realism — resistor body + value-coloured bands, translucent LED
dome in its colour, battery casing, red/black polarity wires, metallic clip jaws, black IC
bodies. Two CPAL palettes worth having: **schematic** (mono / 2-tone) and **realistic**.
Key property: **COLR falls back to the base outline in non-colour contexts → it prints
clean black-and-white automatically.** One font, both jobs.

## Variable axes (staged)

1. `wght` — stroke weight (print vs screen, emphasis). **v1.**
2. `SCHM` (detail) — abstract symbol ↔ stylised pictorial. The kid↔adult collapse. **later.**
3. `LIT` (energize) — off ↔ powered: LED glows, lamp lights, flow-arrows appear. **later, playful.**

(COLRv1 supports variable, but variable-colour tooling is bleeding-edge — worth flagging.)

---

## What I need back (the handshake)

1. **Handle → codepoint map** (+ any ligature shortcuts). The authoring contract.
2. **Cell standard:** advance width × line-height (aspect), confirm stubs centred at edge
   midpoints, and that box-drawing codepoints map to the styled wire layer. So diagrams tile.
3. **Value-label convention:** I propose values typed as adjacent grid text in the same
   font (e.g. `220Ω` in the cells above the `res.h`). Confirm or specify a callout style.
4. **Monochrome-first** base with colour as the COLR layer on top — confirm the print
   fallback is acceptable as the working assumption.
5. **v1 scope:** ship monochrome + `wght`, defer `SCHM`/colour/`LIT`? (my recommendation)

Until the font ships I can keep authoring cards with box-drawing wires + the handles as
plain text; because wires already use box-drawing codepoints, the same source upgrades to
the real font with only the component handles swapping in.
