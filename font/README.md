# Circuit Font

**LoopMeUp Circuit**: a monospace font that draws circuits. Type `──(*)──` and get a lamp.
Cell standard and tokens: `encoding.md`. See it: open `proof.html`.

## Files
- `src/LoopMeUp-Circuit.vfj`: the source, for FontLab. All strokes are live, one element per
  pen (`wire`, `body`, `plate`, `fine`, `text`).
- `draw.py`: draws new glyphs into the VFJ. It leaves existing glyphs alone.
- `export_fontlab.py`: runs inside FontLab, exports the OTF to `build/` (not in git).
- `finish.py`: checks the grid and writes `../cards/circuit-font.css`, with the font inside.
- `glyph-inventory.md`: the full plan. `specimen.html`: the old placeholder drawings.

## Build
1. Edit and save the VFJ in FontLab. Or close it, run `python font/draw.py`, and open it again.
2. Run `export_fontlab.py` in FontLab (Scripting panel or MCP). Over MCP the call can report a
   timeout although the file is written. Right after opening the VFJ it can also time out with
   no file: run it again. `finish.py` stops if the OTF is older than the VFJ.
3. Run `python font/finish.py` (needs `fonttools` and `brotli`).

`python font/draw.py --redraw res.h` draws a glyph again and **discards hand edits** to it.

## Scope
The set has every part of strand EL (EL1-EL7).
Plans: `wght` axis, then COLR colour with a mono fallback, `SCHM` and `LIT`.
