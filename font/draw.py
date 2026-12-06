# encoding: utf-8
"""LoopMeUp Circuit: draws the glyph set as live strokes into a FontLab VFJ.

    python font/draw.py                 add the glyphs that the VFJ does not have yet
    python font/draw.py --redraw A res.h    redraw these glyphs (hand edits to them are lost)
    python font/draw.py --redraw all        redraw everything, font info included

The VFJ is the source: edit it in FontLab freely. This script never touches a glyph
that already exists unless it is named in --redraw. The liga feature is always rewritten
(in the VFJ, with a readable copy in src/liga.fea). Close the VFJ in FontLab first.

Every shape is a centreline: a polyline whose corners are bent with a radius, like a
pipe. The pens are in PENS. One FontLab element per pen, named after the pen.
VFJ stroke rules come from IconRig (Fontlab/figma2vfj/f2v/vfj.py).
"""
import argparse
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).parent
VFJ = HERE / 'src' / 'LoopMeUp-Circuit.vfj'
FEA = HERE / 'src' / 'liga.fea'
FAMILY, MASTER = 'LoopMeUp Circuit', 'Regular'

# - Cell ----------------------------------------------------------------------
W, H = 500, 1000            # one cell: advance x line height (1:2)
AXIS = 280                  # wires run here = middle of the capitals = middle of the cell
TOP, BOT = AXIS + H // 2, AXIS - H // 2     # 780, -220 = ascender, descender
CAP = 2 * AXIS              # 560, ink height of the capitals
MID = W // 2
LAP = 10                    # wires pass the cell edge by this much: no hairline gaps on screen
BEND = 150                  # bend of the round letters
WBEND = 240                 # bend of the wire corners, the most a cell can hold

# - Pens ----------------------------------------------------------------------
# name: (thickness, round caps?)
PENS = {'wire': (84, False),    # wires and component leads
        'body': (110, True),    # component bodies
        'plate': (200, False),  # short (minus) battery plate
        'fine': (84, True),     # light rays, polarity signs
        'text': (64, True)}     # letters, figures, punctuation
T, B = CAP - PENS['text'][0] // 2, PENS['text'][0] // 2     # 528, 32: text centrelines
OV = 8                      # overshoot of round letters

# - Centreline primitives -----------------------------------------------------
def num(v):
    v = round(v, 1)
    return str(int(v)) if v == int(v) else str(v)

def pt(p):
    return '{} {}'.format(num(p[0]), num(p[1]))

def path(*points, closed=False):
    """Polyline of (x, y) or (x, y, radius); a radius bends that corner."""
    out, n = [], len(points)
    for i, p in enumerate(points):
        xy, r = p[:2], p[2] if len(p) > 2 else 0
        if not r:
            out.append(pt(xy))
            continue
        prev, nxt = points[i - 1][:2], points[(i + 1) % n][:2]
        a, b = math.dist(prev, xy), math.dist(nxt, xy)
        ua = ((prev[0] - xy[0]) / a, (prev[1] - xy[1]) / a)
        ub = ((nxt[0] - xy[0]) / b, (nxt[1] - xy[1]) / b)
        half = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
        cut = r / math.tan(half)                        # corner to tangent point
        hand = 4 / 3 * math.tan((math.pi / 2 - half) / 2) * r   # handle of the arc
        at = lambda u, d: (xy[0] + u[0] * d, xy[1] + u[1] * d)
        assert cut <= a + .5 and cut <= b + .5, 'bend {} does not fit at {}'.format(r, xy)
        start = pt(at(ua, cut)) + ' s'
        if not out or out[-1].replace(' s', '').split('  ')[-1] != start[:-2]:
            out.append(start)                           # else: two bends meet, no double node
        out.append('  '.join(map(pt, (at(ua, cut - hand), at(ub, cut - hand), at(ub, cut)))) + ' s')
    if closed and out[-1].replace(' s', '').split('  ')[-1] == out[0].replace(' s', ''):
        out[-1] = '  '.join(out[-1].split('  ')[:2]) + ' c'     # closing curve
    return {'nodes': out} if closed else {'open': True, 'nodes': out}

def loop(x0, y0, x1, y1, r):
    return path((x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r), closed=True)

def ring(x, y, r):
    return loop(x - r, y - r, x + r, y + r, r)

def h(x0, x1, y=AXIS):
    return path((x0, y), (x1, y))

def v(y0, y1, x=MID):
    return path((x, y0), (x, y1))

# - Glyphs --------------------------------------------------------------------
GLYPHS = []                 # (name, unicode or None, cells, [(pen, [contours])] or component name)
LIGA = []                   # (ASCII token, glyph)

def glyph(name, uni, *parts, cells=1, token=None):
    GLYPHS.append((name, uni, cells, parts))
    if token:
        assert len(token) == cells, token           # the plain text keeps its columns
        assert not any(c.isalpha() for c in token), token
        LIGA.append((token, name))

def text(name, uni, *contours):
    glyph(name, ord(uni), ('text', contours))

def same(name, uni, source):
    GLYPHS.append((name, ord(uni), 1, source))

def flip(parts, width):
    """Mirror a tile left-right."""
    def node(s):
        tail = s[-2:] if s[-2:] in (' s', ' c') else ''
        pairs = [q.split() for q in s[:len(s) - len(tail)].split('  ')]
        return '  '.join('{} {}'.format(num(width - float(x)), y) for x, y in pairs) + tail
    return [(pen, [dict(c, nodes=[node(s) for s in c['nodes']]) for c in cs]) for pen, cs in parts]

# Topology. Tees and the cross carry the dot: a dot always means "joined".
N, S, E, WW = TOP + LAP, BOT - LAP, W + LAP, -LAP
DOT = ('dot', [ring(MID, AXIS, 135)])
glyph('wire.h', 0x2500, ('wire', [h(WW, E)]))
glyph('wire.v', 0x2502, ('wire', [v(S, N)]))
glyph('cnr.tl', 0x250C, ('wire', [path((E, AXIS), (MID, AXIS, WBEND), (MID, S))]))
glyph('cnr.tr', 0x2510, ('wire', [path((WW, AXIS), (MID, AXIS, WBEND), (MID, S))]))
glyph('cnr.bl', 0x2514, ('wire', [path((E, AXIS), (MID, AXIS, WBEND), (MID, N))]))
glyph('cnr.br', 0x2518, ('wire', [path((WW, AXIS), (MID, AXIS, WBEND), (MID, N))]))
glyph('tee.l', 0x251C, ('wire', [v(S, N), h(MID, E)]), DOT)
glyph('tee.r', 0x2524, ('wire', [v(S, N), h(WW, MID)]), DOT)
glyph('tee.t', 0x252C, ('wire', [h(WW, E), v(S, AXIS)]), DOT)
glyph('tee.b', 0x2534, ('wire', [h(WW, E), v(AXIS, N)]), DOT)
glyph('cross', 0x253C, ('wire', [h(WW, E), v(S, N)]), DOT)

# Components: 5 cells wide (the battery pack 7), centred on the axis. A part may reach
# 1200 above and below it, so it hangs over the rows next to its own. Names go two rows
# down, all on one line. A part up to 400 high (resistor) has room for its value one row down.
# Token = the drawing in ASCII, with one wire cell on each side. NO LETTERS in tokens: browsers
# cut the text where the script changes, so after a Cyrillic label or an ohm sign a Latin
# letter is shaped apart from its wire and the ligature never forms.
C5 = 5 * W
R5 = C5 + LAP
CX = C5 // 2

r, d = 920, 920 * math.sqrt(.5)
glyph('lamp.h', 0xE100, ('wire', [h(WW, CX - r), h(CX + r, R5)]),
      ('body', [ring(CX, AXIS, r), path((CX - d, AXIS - d), (CX + d, AXIS + d)),
                path((CX - d, AXIS + d), (CX + d, AXIS - d))]), cells=5, token='─(*)─')

res = (('wire', [h(WW, 330), h(C5 - 330, R5)]),
       ('body', [path((330, AXIS - 390), (C5 - 330, AXIS - 390), (C5 - 330, AXIS + 390), (330, AXIS + 390), closed=True)]))
glyph('res.h', 0xE102, *res, cells=5, token='─[=]─')

SWL, SWR, SWK = 480, C5 - 480, 135      # contacts and their radius
def switch(arm):
    return (('wire', [h(WW, SWL - SWK), h(SWR + SWK, R5)]),
            ('body', [ring(SWL, AXIS, SWK), ring(SWR, AXIS, SWK)] + ([arm] if arm else [])))
a = math.radians(28)
glyph('sw.ho', 0xE104, *switch(path((SWL + SWK * math.cos(a), AXIS + SWK * math.sin(a)),
                                    (SWL + 1600 * math.cos(a), AXIS + 1600 * math.sin(a)))), cells=5, token='─./.─')
glyph('sw.hc', 0xE105, *switch(h(SWL + SWK, SWR - SWK)), cells=5, token='─.-.─')

glyph('gap.h', 0xE116, *switch(None), cells=5, token='─...─')     # open clips: a switch with no arm

def ray(x, y, length=520, angle=50, head=250):
    '''Arrow from (x, y): light, or the knob of the potentiometer.'''
    g = math.radians(angle)
    tip = (x + length * math.cos(g), y + length * math.sin(g))
    back = lambda k: (tip[0] - head * math.cos(g + k), tip[1] - head * math.sin(g + k))
    return [path((x, y), tip), path(back(.7), tip, back(-.7))]

glyph('pot.h', 0xE114, *res, ('fine', ray(CX - 590, AXIS - 640, 1980, 50, 300)), cells=5, token='─[/]─')

LA, LK, LH = 660, 1840, 690             # anode side, cathode bar, half height
led = (('wire', [h(WW, LA), h(LK, R5)]),
       ('body', [path((LA, AXIS - LH), (LK, AXIS), (LA, AXIS + LH), closed=True), v(AXIS - LH, AXIS + LH, LK)]),
       ('fine', ray(960, AXIS + 740) + ray(1420, AXIS + 740)))
glyph('led.r', 0xE108, *led, cells=5, token='─*>|─')
glyph('led.l', 0xE109, *flip(led, C5), cells=5, token='─|<*─')

def battery(width, cells, pitch=760, gap=320):
    '''One long (+) and one short (-) plate per cell, plus on the left.'''
    first = (width - (cells - 1) * pitch - gap) / 2
    plates = [first + i * pitch for i in range(cells)]
    ends = [WW] + [x + e for x in plates for e in (0, gap)] + [width + LAP]
    sx, sy, k = first - 440, AXIS + 440, 160
    return (('wire', [h(ends[i], ends[i + 1]) for i in range(0, len(ends), 2)]),
            ('body', [v(AXIS - 800, AXIS + 800, x) for x in plates]),
            ('plate', [v(AXIS - 400, AXIS + 400, x + gap) for x in plates]),
            ('fine', [h(sx - k, sx + k, sy), v(sy - k, sy + k, sx), h(width - sx - k, width - sx + k, sy)]))
for name, uni, width, cells, token in (('batt', 0xE10C, C5, 1, '─+|-─'), ('pack3', 0xE110, 7 * W, 3, '─+|||-─')):
    tile = battery(width, cells)
    glyph(name + '.hp', uni, *tile, cells=width // W, token=token)
    glyph(name + '.hm', uni + 1, *flip(tile, width), cells=width // W, token=token[::-1])

# Letters: only what the labels of EL1-EL7 need.
L, R = 100, 400
CT, CB = T + OV, B - OV
bowl = lambda x, y0, y1, r: path((L, y1), (x, y1, r), (x, y0, r), (L, y0))
stem = v(B, T, L)
text('A', 'A', path((75, B), (MID, T), (425, B)), h(130, 370, 190))
text('B', 'B', path((L, 292), (L, T), (375, T, 118), (375, 292, 118), (L, 292)),
     path((L, 292), (395, 292, 130), (395, B, 130), (L, B), (L, 292)))
text('C', 'C', path((R, 400), (R, CT, 136), (L, CT, BEND), (L, CB, BEND), (R, CB, 136), (R, 160)))
text('E', 'E', path((380, T), (L, T), (L, B), (380, B)), h(L, 345))
text('K', 'K', stem, path((390, T), (L, 225)), path((200, 329.5), (410, B)))
text('O', 'O', loop(L, CB, R, CT, BEND))
text('P', 'P', stem, bowl(395, 236, T, 146))
text('R', 'R', stem, bowl(395, 236, T, 146), path((250, 236), (405, B)))
text('T', 'T', h(80, 420, T), v(B, T))
text('V', 'V', path((75, T), (MID, B), (425, T)))

for cy, lat, src in (('A-cy', 'А', 'A'), ('Ve-cy', 'В', 'B'), ('Ie-cy', 'Е', 'E'), ('Ka-cy', 'К', 'K'), ('O-cy', 'О', 'O'),
                     ('Er-cy', 'Р', 'P'), ('Es-cy', 'С', 'C'), ('Te-cy', 'Т', 'T')):
    same(cy, lat, src)
text('Be-cy', 'Б', path((375, T), (L, T), (L, B)), bowl(400, B, 320, 144))
text('De-cy', 'Д', path((115, B), (MID, T), (385, B)), path((65, -75), (65, B), (435, B), (435, -75)))     # Bulgarian: triangular
text('Ze-cy', 'З', path((L + 8, 432), (L + 8, CT, 104), (380, CT, 122), (380, 290, 122), (215, 290)),
     path((215, 290), (400, 290, 133), (400, CB, 133), (L, CB, 108), (L, 132)))
text('Ii-cy', 'И', path((L, T), (L, B), (R, T), (R, B)))
text('El-cy', 'Л', path((75, B), (MID, T), (425, B)))     # Bulgarian: triangular
text('Pe-cy', 'П', path((L, B), (L, T), (R, T), (R, B)))
text('U-cy', 'У', path((405, T), (220, B, 70), (115, B)), path((90, T), (278.4, 188.6)))
text('Che-cy', 'Ч', v(B, T, R), path((L, T), (L, 236, BEND), (R, 236)))
text('Sha-cy', 'Ш', path((75, T), (75, B), (425, B), (425, T)), v(B, T))
text('Shcha-cy', 'Щ', path((65, T), (65, B), (450, B), (450, -75)), v(B, T, 225), v(B, T, 385))
text('Iu-cy', 'Ю', v(B, T, 70), h(70, 195), loop(195, CB, 435, CT, 120))
text('Ia-cy', 'Я', v(B, T, R), path((R, T), (105, T, 146), (105, 236, 146), (R, 236)), path((250, 236), (95, B)))

six = [path((390, 432), (390, CT, 104), (L, CT, BEND), (L, 174)), loop(L, CB, R, 320, 148)]
turn = lambda c: dict(c, nodes=[node_turn(s) for s in c['nodes']])
def node_turn(s):
    tail = s[-2:] if s[-2:] in (' s', ' c') else ''
    return '  '.join('{} {}'.format(num(W - float(x)), num(CAP - float(y)))
                     for x, y in (q.split() for q in s[:len(s) - len(tail)].split('  '))) + tail
text('zero', '0', loop(110, CB, 390, CT, 140))
text('one', '1', path((135, 410), (275, T), (275, B)))
text('two', '2', path((105, 415), (105, CT, 121), (392, CT, 140), (392, 320, 90), (L, B), (402, B)))
text('three', '3', path((110, T), (385, T), (230, 322), (400, 322, 148), (400, CB, 148), (L, CB, 108), (L, 132)))
text('four', '4', path((285, T), (85, 160), (415, 160)), v(B, 320, 325))
text('five', '5', path((380, T), (115, T), (115, 330), (400, 330, 148), (400, CB, 148), (L, CB, 108), (L, 132)))
text('six', '6', *six)
text('seven', '7', path((95, T), (405, T), (205, B)))
text('eight', '8', loop(114, 292, 386, CT, 122), loop(L, CB, R, 292, 134))
text('nine', '9', *map(turn, six))

text('ohm', 'Ω', path((80, B), (195, B), (195, 110, 45), (L, 195, 60), (L, CT, BEND), (R, CT, BEND), (R, 195, 60),
                      (305, 110, 45), (305, B), (420, B)))
glyph('period', ord('.'), ('dot', [ring(MID, 46, 46)]))
text('plus', '+', h(110, 390), v(AXIS - 140, AXIS + 140))
text('minus', '−', h(110, 390))
text('hyphen', '-', h(150, 350))
glyph('question', ord('?'), ('text', [path((110, 415), (110, CT, 121), (390, CT, 140), (390, 300, 90), (MID, 250, 60), (MID, 175))]),
      ('dot', [ring(MID, 46, 46)]))
text('equal', '=', h(110, 390, AXIS + 75), h(110, 390, AXIS - 75))
text('slash', '/', path((110, -20), (390, 580)))
text('bar', '|', v(-60, 620))
text('less', '<', path((380, AXIS + 160), (120, AXIS), (380, AXIS - 160)))
text('greater', '>', path((120, AXIS + 160), (380, AXIS), (120, AXIS - 160)))
text('asterisk', '*', v(AXIS - 130, AXIS + 130), path((137, AXIS - 65), (363, AXIS + 65)), path((137, AXIS + 65), (363, AXIS - 65)))
text('parenleft', '(', path((350, 620), (180, AXIS, 740), (350, -60)))
text('parenright', ')', path((150, 620), (320, AXIS, 740), (150, -60)))
text('bracketleft', '[', path((350, 620), (180, 620), (180, -60), (350, -60)))
text('bracketright', ']', path((150, 620), (320, 620), (320, -60), (150, -60)))
glyph('space', 0x20)
glyph('uni00A0', 0xA0)
glyph('half', 0x2009, cells=.5)     # thin space: centres an even-length label under a tile
glyph('.notdef', None, ('text', [path((L, B), (R, B), (R, T), (L, T), closed=True)]))

# - VFJ -----------------------------------------------------------------------
def element(pen, contours):
    out = {'name': pen, 'elementData': {'contours': list(contours)}}
    if pen == 'dot':                                    # plain filled shape
        return out
    width, rounded = PENS[pen]
    cap = 'round' if rounded else 'butt'
    out['pen'] = {'penCapStyle': 32 if rounded else 0, 'penJoinStyle': 128, 'penWidth': width}
    out['brush'] = {'style': 0}
    out['stroke'] = {'cap0': cap, 'cap1': cap, 'join': 'round', 'thickness': width}
    return out

def glyph_dict(name, uni, cells, parts):
    if isinstance(parts, str):
        elements = [{'component': {'glyphName': parts}}]
    else:
        elements = [element(*p) for p in parts]
    out = {'name': name}
    if uni is not None:
        out['unicode'] = '{:04x}'.format(uni)
    out['layers'] = [{'name': MASTER, 'advanceWidth': int(cells * W), 'elements': elements}]
    return out

def new_font():
    master = {'name': MASTER, 'tsn': MASTER, 'sgn': FAMILY, 'ffn': FAMILY + ' ' + MASTER,
              'psn': 'LoopMeUpCircuit-Regular', 'weight_name': MASTER, 'width_name': 'Normal', 'slope_name': 'Plain',
              'ascender': TOP, 'descender': BOT, 'capsHeight': CAP, 'xHeight': 430, 'lineGap': 0,
              'weight': 400, 'width': 5, 'monospaced': True,
              'measurements': {'Ascender': str(TOP), 'Descender': str(BOT), 'CapsHeight': str(CAP), 'XHeight': '430'},
              'guidelines': [{'name': 'axis', 'style': 'custom', 'horizontal': True, 'position': AXIS}]}
    return {'version': 8, 'font': {'glyphsCount': 0, 'upm': 1000, 'glyphs': [], 'defaultMaster': MASTER,
                                   'masters': [{'fontMaster': master}],
                                   'info': {'tfn': FAMILY, 'sgn': FAMILY, 'versionMajor': 0, 'versionMinor': 100,
                                            'version': 'Version 0.100', 'embedding': '0000'}}}

def write_liga(font):
    names = {chr(u): n for n, u, _, _ in GLYPHS if u}
    rules = ['    sub {} by {};'.format(' '.join(names[c] for c in token), name) for token, name in LIGA]
    liga = '\n'.join(['feature liga { # tokens, written by draw.py'] + rules + ['} liga;'])
    old = '\n'.join(f['feature'] for f in font.get('openTypeFeatures', []) if 'feature' in f)
    if not old:
        old = 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nlanguagesystem cyrl dflt;\n'
    new, hits = re.subn(r'feature liga \{.*?\} liga;', lambda m: liga, old, flags=re.S)
    font['openTypeFeatures'] = [{'feature': new if hits else old + '\n' + liga + '\n'}]
    FEA.write_text(liga + '\n', 'utf-8', newline='\n')

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--redraw', nargs='+', default=[], metavar='GLYPH')
    redraw = ap.parse_args().redraw
    unknown = set(redraw) - {g[0] for g in GLYPHS} - {'all'}
    if unknown:
        ap.error('no recipe for: ' + ' '.join(sorted(unknown)))

    doc = json.loads(VFJ.read_text('utf-8')) if VFJ.exists() else new_font()
    glyphs = doc['font']['glyphs']
    if 'all' in redraw:
        doc = new_font()
        doc['font']['glyphs'] = glyphs
    have = {g['name']: i for i, g in enumerate(glyphs)}
    done = []
    for spec in GLYPHS:
        name = spec[0]
        if name not in have:
            glyphs.append(glyph_dict(*spec))
        elif name in redraw or 'all' in redraw:
            glyphs[have[name]] = glyph_dict(*spec)
        else:
            continue
        done.append(name)
    doc['font']['glyphsCount'] = len(glyphs)
    write_liga(doc['font'])
    VFJ.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n', 'utf-8', newline='\n')
    print('{} glyphs in {}, drawn now: {}'.format(len(glyphs), VFJ.name, ' '.join(done) or 'none'))

if __name__ == '__main__':
    main()
