# Circuit Font

**LoopMeUp Circuit Tile**: a font of square tiles that draws circuits. Type `──{lamp}──` and get a lamp.
Tile standard and words: `encoding.md`. See it: open `proof.html`.

## Files
- `src/LoopMeUp-Circuit-Tile.vfj`: the source, for FontLab. All strokes are live, one element per
  pen (`wire`, `body`, `plate`, `pack`, `fine`, `chip`, `text`).
- `draw.py`: draws new glyphs into the VFJ. It leaves existing glyphs alone.
- `export_fontlab.py`: runs inside FontLab, exports the OTF to `build/` (not in git).
- `finish.py`: checks the grid and writes `../cards/circuit-font.css`, with the font inside.
- `glyph-inventory.md`: the first plan. `specimen.html`: the old placeholder drawings.

## Build
1. Edit and save the VFJ in FontLab. Or close it, run `python font/draw.py`, and open it again.
2. Make the tile font the active font. Run `export_fontlab.py` in FontLab (Scripting panel or MCP). Over MCP the call can report a
   timeout although the file is written. Right after opening the VFJ it can also time out with
   no file: run it again. `finish.py` stops if the OTF is older than the VFJ.
3. Run `python font/finish.py` (needs `fonttools` and `brotli`).

`python font/draw.py --redraw res.h` draws a glyph again and **discards hand edits** to it.
Vassil has edited `npn`, `npn_left` and `compass` by hand. Do not redraw them.

## Scope
141 glyphs: every part that the cards use, wires, letters and figures.
Plans: `wght` axis, then COLR colour with a mono fallback, `SCHM` and `LIT`.
