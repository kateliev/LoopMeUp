# encoding: utf-8
"""FontLab's OTF -> cards/circuit-font.css (the font inside, as WOFF2) + grid checks.

    python font/finish.py

Cards link that one CSS file, so they open and print anywhere, with no font to install.
"""
import base64
import io
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OTF = HERE / 'build' / 'LoopMeUpCircuitTile' / 'LoopMeUp-Circuit-Tile.otf'
VFJ = HERE / 'src' / 'LoopMeUp-Circuit-Tile.vfj'
CSS = HERE.parent / 'cards' / 'circuit-font.css'
TILE, AXIS = 1000, 280

CSS_TEXT = """/* Written by font/finish.py. Do not edit. */
@font-face{{font-family:"LoopMeUp Circuit";src:url(data:font/woff2;base64,{}) format("woff2")}}
"""


def check(font):
    """The grid only works if every one of these holds."""
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    hhea = font['hhea']
    assert hhea.ascent - hhea.descent + hhea.lineGap == TILE, 'line height is not one tile'
    assert hhea.ascent + hhea.descent == 2 * AXIS, 'wire axis is not the middle of the tile'
    for code, name in cmap.items():
        if code < 0x20:
            continue            # NUL and CR come from FontLab
        assert font['hmtx'][name][0] == TILE, name + ': advance is not one tile'
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        x0, y0, x1, y1 = pen.bounds or (0, 0, 0, 0)
        assert min(x0, y0 - hhea.descent, TILE - x1, hhea.ascent - y1) >= -5, name + ': hangs out of its tile'
    # every wire reaches its tile edges
    for code, sides in {0x2500: 'EW', 0x2502: 'NS', 0x250C: 'ES', 0x2510: 'WS', 0x2514: 'NE', 0x2518: 'NW', 0x251C: 'NSE',
                        0x2524: 'NSW', 0x252C: 'EWS', 0x2534: 'EWN', 0x253C: 'NESW',
                        **{c: 'EW' for c in cmap if 0xE100 <= c < 0xE120}}.items():
        pen = BoundsPen(glyphs)
        glyphs[cmap[code]].draw(pen)
        x0, y0, x1, y1 = pen.bounds
        reach = {'W': x0 <= 0, 'E': x1 >= font['hmtx'][cmap[code]][0], 'S': y0 <= hhea.descent, 'N': y1 >= hhea.ascent}
        assert all(reach[s] for s in sides), 'U+{:04X}: wire stops before the edge'.format(code)
    assert 'rlig' in {f.FeatureTag for f in font['GSUB'].table.FeatureList.FeatureRecord}, 'the words are missing'


def main():
    if OTF.stat().st_mtime < VFJ.stat().st_mtime:
        raise SystemExit('The OTF is older than the VFJ: run font/export_fontlab.py in FontLab first.')
    font = TTFont(OTF)
    check(font)
    font.flavor = 'woff2'
    data = io.BytesIO()
    font.save(data)
    CSS.write_text(CSS_TEXT.format(base64.b64encode(data.getvalue()).decode()), 'utf-8', newline='\n')
    print('{}: {} glyphs, {:.1f} KB'.format(CSS.name, len(font.getGlyphOrder()), CSS.stat().st_size / 1024))


if __name__ == '__main__':
    main()
