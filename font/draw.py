# encoding: utf-8
"""LoopMeUp Circuit: draws the glyph set as live strokes into a FontLab VFJ.

    python font/draw.py                 add the glyphs that the VFJ does not have yet
    python font/draw.py --redraw lamp.h res.h    redraw these glyphs (hand edits to them are lost)
    python font/draw.py --redraw all        redraw everything, font info included

The VFJ is the source: edit it in FontLab freely. This script never touches a glyph
that already exists unless it is named in --redraw. The rlig feature is always rewritten
(in the VFJ, with a readable copy in src/rlig.fea). Close the VFJ in FontLab first.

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
VFJ = HERE / 'src' / 'LoopMeUp-Circuit-Tile.vfj'
FEA = HERE / 'src' / 'rlig.fea'
FAMILY, MASTER = 'LoopMeUp Circuit Tile', 'Regular'

# - Tile ----------------------------------------------------------------------
W = H = 1000                # every glyph is one square tile: advance = line height
AXIS = 280                  # wires run here = middle of the tile
TOP, BOT = AXIS + H // 2, AXIS - H // 2     # 780, -220 = ascender, descender
MID = W // 2
LAP = 5                     # wires pass the tile edge by this much: no hairline gaps on screen
BEND = 160                  # bend of the wire corners

# - Pens ----------------------------------------------------------------------
# name: (thickness, round caps?)
PENS = {'wire': (36, False),    # wires and component leads
        'body': (46, True),     # component bodies
        'plate': (84, False),   # short (minus) battery plate
        'pack': (66, False),    # the same in the 3xAA pack, where it is tighter
        'text': (60, True),     # letters and figures
        'chip': (60, False),    # chip body
        'fine': (36, True)}     # light rays, polarity signs, unfinished words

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
GLYPHS = []                 # (name, unicode or None, [(pen, [contours])] or component name)
WORDS = []                   # (word, glyph): {word} becomes the glyph

def glyph(name, uni, *parts, word=None):
    GLYPHS.append((name, uni, parts))
    if word:
        WORDS.append((word, name))

def same(name, uni, source):
    """A second way to type a tile."""
    GLYPHS.append((name, ord(uni), source))

def flip(parts):
    """Mirror a tile left-right."""
    def node(s):
        tail = s[-2:] if s[-2:] in (' s', ' c') else ''
        pairs = [q.split() for q in s[:len(s) - len(tail)].split('  ')]
        return '  '.join('{} {}'.format(num(W - float(x)), y) for x, y in pairs) + tail
    return [(pen, [dict(c, nodes=[node(s) for s in c['nodes']]) for c in cs]) for pen, cs in parts]

# Topology. Tees and the cross carry the dot: a dot always means "joined".
N, S, E, WW = TOP + LAP, BOT - LAP, W + LAP, -LAP
DOT = ('dot', [ring(MID, AXIS, 60)])
glyph('wire.h', 0x2500, ('wire', [h(WW, E)]))
glyph('wire.v', 0x2502, ('wire', [v(S, N)]))
glyph('cnr.tl', 0x250C, ('wire', [path((E, AXIS), (MID, AXIS, BEND), (MID, S))]))
glyph('cnr.tr', 0x2510, ('wire', [path((WW, AXIS), (MID, AXIS, BEND), (MID, S))]))
glyph('cnr.bl', 0x2514, ('wire', [path((E, AXIS), (MID, AXIS, BEND), (MID, N))]))
glyph('cnr.br', 0x2518, ('wire', [path((WW, AXIS), (MID, AXIS, BEND), (MID, N))]))
glyph('tee.l', 0x251C, ('wire', [v(S, N), h(MID, E)]), DOT)
glyph('tee.r', 0x2524, ('wire', [v(S, N), h(WW, MID)]), DOT)
glyph('tee.t', 0x252C, ('wire', [h(WW, E), v(S, AXIS)]), DOT)
glyph('tee.b', 0x2534, ('wire', [h(WW, E), v(AXIS, N)]), DOT)
glyph('cross', 0x253C, ('wire', [h(WW, E), v(S, N)]), DOT)

# The same wires from the keyboard. Only signs: letters and figures show what is being typed.
for name, char, source in (('hyphen', '-', 'wire.h'), ('bar', '|', 'wire.v'), ('bracketleft', '[', 'cnr.tl'), ('bracketright', ']', 'cnr.tr'),
                           ('parenleft', '(', 'cnr.bl'), ('parenright', ')', 'cnr.br'), ('greater', '>', 'tee.l'), ('less', '<', 'tee.r'),
                           ('asciitilde', '~', 'tee.t'), ('asciicircum', '^', 'tee.b'), ('plus', '+', 'cross')):
    same(name, char, source)

# Components: one tile each, leads to the left and right edge. Type {word} to get one.
r, d = 370, 370 * math.sqrt(.5)
glyph('lamp.h', 0xE100, ('wire', [h(WW, MID - r), h(MID + r, E)]),
      ('body', [ring(MID, AXIS, r), path((MID - d, AXIS - d), (MID + d, AXIS + d)),
                path((MID - d, AXIS + d), (MID + d, AXIS - d))]), word='lamp')

RX, RY = 130, 160                       # resistor: side margin, half height
res = (('wire', [h(WW, RX), h(W - RX, E)]),
       ('body', [path((RX, AXIS - RY), (W - RX, AXIS - RY), (W - RX, AXIS + RY), (RX, AXIS + RY), closed=True)]))
glyph('res.h', 0xE102, *res, word='resistor')

SWL, SWR, SWK = 190, W - 190, 56        # contacts and their radius
def switch(arm):
    return (('wire', [h(WW, SWL - SWK), h(SWR + SWK, E)]),
            ('body', [ring(SWL, AXIS, SWK), ring(SWR, AXIS, SWK)] + ([arm] if arm else [])))
a = math.radians(28)
glyph('sw.ho', 0xE104, *switch(path((SWL + SWK * math.cos(a), AXIS + SWK * math.sin(a)),
                                    (SWL + 650 * math.cos(a), AXIS + 650 * math.sin(a)))), word='switch_open')
glyph('sw.hc', 0xE105, *switch(h(SWL + SWK, SWR - SWK)), word='switch_closed')
glyph('gap.h', 0xE116, *switch(None), word='clips')     # open clips: a switch with no arm

def ray(x, y, length=210, angle=50, head=100):
    '''Arrow from (x, y): light, or the knob of the potentiometer.'''
    g = math.radians(angle)
    tip = (x + length * math.cos(g), y + length * math.sin(g))
    back = lambda k: (tip[0] - head * math.cos(g + k), tip[1] - head * math.sin(g + k))
    return [path((x, y), tip), path(back(.7), tip, back(-.7))]

glyph('pot.h', 0xE114, *res, ('fine', ray(MID - 236, AXIS - 256, 792, 50, 125)), word='potentiometer')

LA, LK, LH = 264, 736, 276              # anode side, cathode bar, half height
led = (('wire', [h(WW, LA), h(LK, E)]),
       ('body', [path((LA, AXIS - LH), (LK, AXIS), (LA, AXIS + LH), closed=True), v(AXIS - LH, AXIS + LH, LK)]),
       ('fine', ray(384, AXIS + 296) + ray(568, AXIS + 296)))
glyph('led.r', 0xE108, *led, word='led_right')
glyph('led.l', 0xE109, *flip(led), word='led_left')

def battery(cells, pitch, gap, plate, sx):
    '''One long (+) and one short (-) plate per cell, plus on the left; the signs stand at sx.'''
    first = (W - (cells - 1) * pitch - gap) / 2
    plates = [first + i * pitch for i in range(cells)]
    ends = [WW] + [x + e for x in plates for e in (0, gap)] + [E]
    sy, k = AXIS + 235, 62
    return (('wire', [h(ends[i], ends[i + 1]) for i in range(0, len(ends), 2)]),
            ('body', [v(AXIS - 320, AXIS + 320, x) for x in plates]),
            (plate, [v(AXIS - 160, AXIS + 160, x + gap) for x in plates]),
            ('fine', [h(sx - k, sx + k, sy), v(sy - k, sy + k, sx), h(W - sx - k, W - sx + k, sy)]))
for name, uni, tile, word in (('batt', 0xE10C, battery(1, 0, 140, 'plate', 250), 'cell'),
                               ('pack3', 0xE110, battery(3, 238, 100, 'pack', 100), 'battery')):
    glyph(name + '.hp', uni, *tile, word=word + '_plus_left')
    glyph(name + '.hm', uni + 1, *flip(tile), word=word + '_plus_right')

glyph('motor.h', 0xE118, ('wire', [h(WW, MID - r), h(MID + r, E)]),
      ('body', [ring(MID, AXIS, r), path((MID - 155, AXIS - 165), (MID - 155, AXIS + 165), (MID, AXIS - 40),
                                         (MID + 155, AXIS + 165), (MID + 155, AXIS - 165))]), word='motor')

# Reed switch: two springy blades that nearly touch, in a glass tube.
glyph('reed.h', 0xE11A, ('wire', [h(WW, 250), h(750, E)]),
      ('body', [path((250, AXIS), (330, AXIS + 88), (570, AXIS + 88)), path((750, AXIS), (670, AXIS - 88), (430, AXIS - 88))]),
      ('fine', [loop(110, AXIS - 220, 890, AXIS + 220, 219)]), word='reed_open')

# - The second set: coils, timing, sound, sensors, transistor, gates, chips -----
def turn(parts):
    """Turn a tile a quarter clockwise: left becomes top."""
    def node(s):
        tail = s[-2:] if s[-2:] in (' s', ' c') else ''
        pairs = [q.split() for q in s[:len(s) - len(tail)].split('  ')]
        return '  '.join('{} {}'.format(num(MID + float(y) - AXIS), num(AXIS - float(x) + MID)) for x, y in pairs) + tail
    return [(pen, [dict(c, nodes=[node(s) for s in c['nodes']]) for c in cs]) for pen, cs in parts]

CODE = iter(range(0xE120, 0xE200))
def part(word, parts, vertical=None):
    """A new tile, and its vertical version."""
    glyph(word, next(CODE), *parts, word=word)
    if vertical:
        glyph(vertical, next(CODE), *turn(parts), word=vertical)
def standing(word, parts):
    glyph(word, next(CODE), *parts, word=word)
def signs(x, y, k=62):
    """Upright + and - beside a standing part."""
    return ('fine', [h(x - k, x + k, AXIS + y), v(AXIS + y - k, AXIS + y + k, x), h(x - k, x + k, AXIS - y)])

standing('lamp_v', turn([('wire', [h(WW, MID - r), h(MID + r, E)]), ('body', [ring(MID, AXIS, r), path((MID - d, AXIS - d), (MID + d, AXIS + d)),
                                                                        path((MID - d, AXIS + d), (MID + d, AXIS - d))])]))
standing('motor_v', [('wire', [v(AXIS + r, N), v(S, AXIS - r)]),
                     ('body', [ring(MID, AXIS, r), path((MID - 155, AXIS - 165), (MID - 155, AXIS + 165), (MID, AXIS - 40),
                                                        (MID + 155, AXIS + 165), (MID + 155, AXIS - 165))])])
standing('resistor_v', turn(res))
standing('potentiometer_v', turn(res) + [('fine', ray(MID - 256, AXIS - 236, 792, 40, 125))])
standing('switch_open_v', turn(switch(path((SWL + SWK * math.cos(a), AXIS + SWK * math.sin(a)), (SWL + 650 * math.cos(a), AXIS + 650 * math.sin(a))))))
standing('clips_v', turn(switch(None)))
standing('led_down', turn(led))
standing('battery_plus_up', turn(battery(3, 238, 100, 'pack', 100)[:3]) + [signs(MID + 235, 400)])

hump = [(140, AXIS)]
for i in range(4):
    hump += [(140 + 180 * i, AXIS + 190, 89), (320 + 180 * i, AXIS + 190, 89), (320 + 180 * i, AXIS)]
part('coil', [('wire', [h(WW, 140), h(860, E)]), ('body', [path(*hump)])], 'coil_v')
part('button', [*switch(None), ('body', [h(170, 830, AXIS + 140), v(AXIS + 140, AXIS + 330), h(400, 600, AXIS + 330)])], 'button_v')
part('capacitor', [('wire', [h(WW, 435), h(565, E)]), ('body', [v(AXIS - 270, AXIS + 270, 435), v(AXIS - 270, AXIS + 270, 565)])], 'capacitor_v')
electro = [('wire', [h(WW, 370), h(600, E)]), ('plate', [v(AXIS - 270, AXIS + 270, 600)]),
           ('fine', [path((370, AXIS - 252), (450, AXIS - 252), (450, AXIS + 252), (370, AXIS + 252), closed=True)])]
plus = lambda x, y: ('fine', [h(x - 62, x + 62, y), v(y - 62, y + 62, x)])
part('electrolytic_plus_left', [*electro, plus(230, AXIS + 190)])
standing('electrolytic_plus_up', turn(electro) + [plus(MID + 190, AXIS + 270)])
diode = [('wire', [h(WW, LA), h(LK, E)]), ('body', [path((LA, AXIS - LH), (LK, AXIS), (LA, AXIS + LH), closed=True), v(AXIS - LH, AXIS + LH, LK)])]
part('diode_right', diode)
standing('diode_up', turn(flip(diode)))
part('speaker', [('wire', [h(WW, 350), h(650, E)]),
                 ('body', [path((350, AXIS - 140), (650, AXIS - 140), (650, AXIS + 140), (350, AXIS + 140), closed=True),
                           path((350, AXIS + 140), (190, AXIS + 390), (810, AXIS + 390), (650, AXIS + 140))])], 'speaker_v')
part('piezo', [('wire', [h(WW, 310), h(690, E)]),
               ('body', [v(AXIS - 200, AXIS + 200, 310), v(AXIS - 200, AXIS + 200, 690),
                         path((410, AXIS - 280), (590, AXIS - 280), (590, AXIS + 280), (410, AXIS + 280), closed=True)])], 'piezo_v')
part('light_sensor', [*res, ('fine', ray(290, AXIS + 400, 230, -50) + ray(480, AXIS + 400, 230, -50))], 'light_sensor_v')
part('heat_sensor', [*res, ('fine', [path((170, AXIS - 290), (320, AXIS - 290), (740, AXIS + 300))])], 'heat_sensor_v')

npn = [('wire', [h(WW, 340), path((340, AXIS + 80), (MID, AXIS + 230), (MID, N)), path((340, AXIS - 80), (MID, AXIS - 230), (MID, S))]),
       ('body', [ring(MID, AXIS, 370), v(AXIS - 200, AXIS + 200, 340)]),
       ('fine', [path((392, AXIS - 205), (482, AXIS - 214), (462, AXIS - 126))])]
standing('npn', npn)
standing('npn_left', flip(npn))

# Gates: two inputs at +-150 on the left edge. The tile before them, {inputs}, brings the wires from above and below.
standing('inputs', [('wire', [path((MID, N), (MID, AXIS + 150, 100), (E, AXIS + 150)), path((MID, S), (MID, AXIS - 150, 100), (E, AXIS - 150))])])
def gate(word, back, shape, bubble=None, tip=750):
    out = tip
    body = [shape]
    if bubble:
        body.append(ring(tip + 55, AXIS, 55))
        out = tip + 110
    standing(word, [('wire', [h(WW, back, AXIS + 150), h(WW, back, AXIS - 150), h(out, E)]), ('body', body)])
def and_(tip):
    return path((220, AXIS - 270), (tip, AXIS - 270, 269), (tip, AXIS + 270, 269), (220, AXIS + 270), closed=True)
def or_(tip):
    return path((200, AXIS + 270), (tip - 270, AXIS + 270, 420), (tip, AXIS), (tip - 270, AXIS - 270, 420), (200, AXIS - 270), (300, AXIS, 500), closed=True)
gate('gate_and', 220, and_(740), tip=740)
gate('gate_nand', 220, and_(720), True, 720)
gate('gate_or', 262, or_(770), tip=770)
gate('gate_nor', 262, or_(730), True, 730)
xor = or_(780)
standing('gate_xor', [('wire', [h(WW, 162, AXIS + 150), h(WW, 162, AXIS - 150), h(780, E)]),
                      ('body', [xor, path((100, AXIS + 270), (200, AXIS, 500), (100, AXIS - 270))])])
standing('gate_not', [('wire', [h(WW, 250), h(790, E)]), ('body', [path((250, AXIS - 270), (680, AXIS), (250, AXIS + 270), closed=True), ring(735, AXIS, 55)])])

# Wires that cross without touching.
standing('hop', [('wire', [v(S, N), path((WW, AXIS), (350, AXIS), (350, AXIS + 150, 149), (650, AXIS + 150, 149), (650, AXIS), (E, AXIS))])])

# Chip body: four corners, two edges, four edges with a pin.
for word, x, y in (('chip_tl', E, S), ('chip_tr', WW, S), ('chip_bl', E, N), ('chip_br', WW, N)):
    standing(word, [('chip', [path((x, AXIS), (MID, AXIS), (MID, y))])])
standing('chip_h', [('chip', [h(WW, E)])])
standing('chip_v', [('chip', [v(S, N)])])
standing('pin_left', [('chip', [v(S, N)]), ('wire', [h(WW, MID)])])
standing('pin_right', [('chip', [v(S, N)]), ('wire', [h(MID, E)])])
standing('pin_top', [('chip', [h(WW, E)]), ('wire', [v(AXIS, N)])])
standing('pin_bottom', [('chip', [h(WW, E)]), ('wire', [v(S, AXIS)])])

# Buzzer: {strip} stands right above {magnet_up}. The nail pulls the strip down, away from the screw.
standing('strip', [('wire', [h(WW, 120), path((E, AXIS), (900, AXIS), (900, AXIS + 330), (700, AXIS + 330), (700, AXIS + 60))]),
                   ('body', [path((120, AXIS), (800, AXIS)), v(AXIS - 110, AXIS + 110, 120), path((650, AXIS + 130), (700, AXIS + 55), (750, AXIS + 130))]),
                   ('plate', [h(390, 610, AXIS - 62)])])
standing('magnet_up', [('wire', [path((WW, AXIS), (330, AXIS), (330, AXIS - 250)), path((E, AXIS), (670, AXIS), (670, AXIS + 200))]),
                       ('body', [path((430, AXIS - 420), (430, AXIS + 400), (340, AXIS + 400), (340, AXIS + 460), (660, AXIS + 460), (660, AXIS + 400), (570, AXIS + 400),
                                      (570, AXIS - 420), closed=True)] + [path((330, AXIS - 250 + 90 * i), (670, AXIS - 250 + 90 * i + 90)) for i in range(5)])])
# Radio
standing('antenna', [('wire', [v(S, AXIS + 330)]), ('body', [path((230, AXIS + 400), (MID, AXIS + 60), (770, AXIS + 400), closed=True)])])
standing('ground', [('wire', [v(AXIS, N)]), ('body', [h(230, 770), h(330, 670, AXIS - 120), h(430, 570, AXIS - 240)])])
standing('capacitor_variable_v', turn([('wire', [h(WW, 435), h(565, E)]), ('body', [v(AXIS - 270, AXIS + 270, 435), v(AXIS - 270, AXIS + 270, 565)])])
         + [('fine', ray(MID - 270, AXIS - 270, 780, 45, 125))])
standing('earphone_v', [('wire', [v(AXIS + 250, N), v(S, AXIS - 250)]), ('body', [ring(MID, AXIS, 250), v(AXIS - 270, AXIS + 270, 790)])])
# Ends of a drawing where + and - are understood
standing('supply_plus', [('wire', [h(640, E)]), ('body', [ring(400, AXIS, 240)]), ('fine', [h(290, 510), v(AXIS - 110, AXIS + 110, 400)])])
standing('supply_minus', [('wire', [h(WW, 360)]), ('body', [ring(600, AXIS, 240)]), ('fine', [h(490, 710)])])

# Two-way input switch for the calculator: up = plus = 1, down = minus = 0.
standing('input_switch', [('wire', [h(780, E)]),
                          ('body', [ring(724, AXIS, 56), ring(330, AXIS + 230, 56), ring(330, AXIS - 230, 56), path((676, AXIS + 28), (385, AXIS + 198))]),
                          ('fine', [h(80, 200, AXIS + 230), v(AXIS + 170, AXIS + 290, 140), h(80, 200, AXIS - 230)])])

# Two-way switch (3 terminals): common on the left, contacts above and below. `_left` is mirrored.
two_way = [('wire', [h(WW, 164), v(AXIS + 286, N), v(S, AXIS - 286)]),
           ('body', [ring(220, AXIS, 56), ring(MID, AXIS + 230, 56), ring(MID, AXIS - 230, 56), path((263, AXIS + 36), (457, AXIS + 194))])]
standing('switch_two_way', two_way)
standing('switch_two_way_left', flip(two_way))
# Meters: a letter in a circle.
def meter(word, *letter):
    standing(word, [('wire', [h(WW, 130), h(870, E)]), ('body', [ring(MID, AXIS, 370), *letter])])
meter('voltmeter', path((350, AXIS + 180), (MID, AXIS - 180), (650, AXIS + 180)))
meter('ammeter', path((350, AXIS - 180), (MID, AXIS + 180), (650, AXIS - 180)), h(400, 600, AXIS - 60))
meter('ohmmeter', path((320, AXIS - 170), (430, AXIS - 170), (430, AXIS - 80), (330, AXIS - 20, 40), (330, AXIS + 190, 165),
                       (670, AXIS + 190, 165), (670, AXIS - 20, 40), (570, AXIS - 80), (570, AXIS - 170), (680, AXIS - 170)))
# Ready-made buzzer, solar cell, compass under a wire.
standing('buzzer_plus_left', [('wire', [h(WW, 220), h(780, E)]),
                              ('body', [path((220, AXIS - 150), (220, AXIS + 330, 279), (780, AXIS + 330, 279), (780, AXIS - 150), closed=True)]),
                              ('fine', [h(50, 150, AXIS + 180), v(AXIS + 130, AXIS + 230, 100)])])
standing('solar_plus_left', [('wire', [h(WW, 430), h(570, E)]), ('body', [ring(MID, AXIS, 300), v(AXIS - 180, AXIS + 180, 430)]),
                             ('plate', [v(AXIS - 90, AXIS + 90, 570)]),
                             ('fine', ray(90, AXIS + 440, 200, -50) + ray(270, AXIS + 470, 200, -50)
                              + [h(68, 192, AXIS - 190), v(AXIS - 252, AXIS - 128, 130), h(808, 932, AXIS - 190)])])
c_, s_ = math.cos(math.radians(60)), math.sin(math.radians(60))
at_ = lambda a, b: (MID + a * c_ - b * s_, AXIS + a * s_ + b * c_)      # along and across the needle
standing('compass', [('wire', [h(WW, E)]), ('body', [ring(MID, AXIS, 370), path(at_(270, 0), at_(0, 80), at_(-270, 0), at_(0, -80), closed=True)]),
                     ('plate', [path(at_(0, 0), at_(170, 0))])])

# Letters and figures: they show the word while it is being typed. Capitals only: one glyph
# answers to both the capital and the small letter. Labels on the cards are not set in this
# font: they are a layer of normal text over the diagram (encoding.md).
X0, X1, CT, CB, CM = 350, 650, 528, 32, 280        # left and right stem, top, bottom, middle
B_ = 150                                           # bend of the round letters
def text(name, code, *contours):
    glyph(name, code, ('text', contours))
stem = v(CB, CT, X0)
bowl = lambda x, y0, y1, r: path((X0, y1), (x, y1, r), (x, y0, r), (X0, y0))
LETTERS = {
    'A': [path((325, CB), (MID, CT), (675, CB)), h(380, 620, 190)],
    'B': [stem, bowl(625, 292, CT, 117), bowl(645, CB, 292, 129)],
    'C': [path((X1, 400), (X1, CT, 127), (X0, CT, B_), (X0, CB, B_), (X1, CB, 127), (X1, 160))],
    'D': [stem, bowl(X1, CB, CT, 180)],
    'E': [path((630, CT), (X0, CT), (X0, CB), (630, CB)), h(X0, 595)],
    'F': [path((630, CT), (X0, CT), (X0, CB)), h(X0, 595)],
    'G': [path((X1, 420), (X1, CT, 107), (X0, CT, B_), (X0, CB, B_), (X1, CB, B_), (X1, 260), (520, 260))],
    'H': [stem, v(CB, CT, X1), h(X0, X1)],
    'I': [v(CB, CT), h(400, 600, CT), h(400, 600, CB)],
    'J': [path((420, CT), (630, CT), (630, CB, 130), (360, CB, 130), (360, 180))],
    'K': [stem, path((640, CT), (X0, 225)), path((450, 329), (660, CB))],
    'L': [path((X0, CT), (X0, CB), (640, CB))],
    'M': [path((320, CB), (320, CT), (MID, 230), (680, CT), (680, CB))],
    'N': [path((X0, CB), (X0, CT), (X1, CB), (X1, CT))],
    'O': [loop(X0, CB, X1, CT, 149)],
    'P': [stem, bowl(645, 236, CT, 145)],
    'Q': [loop(X0, CB, X1, CT, 149), path((540, 150), (680, -10))],
    'R': [stem, bowl(645, 236, CT, 145), path((500, 236), (655, CB))],
    'S': [path((640, 440), (640, CT, 87), (360, CT, 123), (360, 285, 119), (645, 285, 125), (645, CB, 125), (355, CB, 95), (355, 128))],
    'T': [h(330, 670, CT), v(CB, CT)],
    'U': [path((X0, CT), (X0, CB, 149), (X1, CB, 149), (X1, CT))],
    'V': [path((325, CT), (MID, CB), (675, CT))],
    'W': [path((300, CT), (395, CB), (MID, 380), (605, CB), (700, CT))],
    'X': [path((340, CB), (660, CT)), path((340, CT), (660, CB))],
    'Y': [path((330, CT), (MID, 270), (670, CT)), v(CB, 270)],
    'Z': [path((350, CT), (650, CT), (345, CB), (655, CB))]}
for char, contours in LETTERS.items():
    text(char, (ord(char), ord(char.lower())), *contours)
for name, char, contours in (
        ('zero', '0', [loop(360, CB, 640, CT, 139), path((440, 200), (560, 360))]),
        ('one', '1', [path((385, 410), (525, CT), (525, CB))]),
        ('two', '2', [path((355, 415), (355, CT, 112), (642, CT, 140), (642, 320, 65), (X0, CB), (652, CB))]),
        ('three', '3', [path((360, CT), (635, CT), (480, 322), (650, 322, 144), (650, CB, 144), (X0, CB, 99), (X0, 132))]),
        ('four', '4', [path((535, CT), (335, 160), (665, 160)), v(CB, 320, 575)]),
        ('five', '5', [path((630, CT), (365, CT), (365, 330), (650, 330, 148), (650, CB, 148), (X0, CB, 99), (X0, 132))]),
        ('six', '6', [path((640, 432), (640, CT, 95), (X0, CT, B_), (X0, 174)), loop(X0, CB, X1, 320, 143)]),
        ('seven', '7', [path((345, CT), (655, CT), (455, CB))]),
        ('eight', '8', [loop(364, 292, 636, CT, 117), loop(X0, CB, X1, 292, 129)]),
        ('nine', '9', [path((360, 128), (360, CB, 95), (X1, CB, B_), (X1, 386)), loop(X0, 240, X1, CT, 143)])):
    text(name, ord(char), *contours)
text('underscore', ord('_'), h(330, 670, -40))
glyph('braceleft', ord('{'), ('fine', [path((590, AXIS + 220), (500, AXIS + 220, 60), (500, AXIS, 60), (430, AXIS)),
                                       path((430, AXIS), (500, AXIS, 60), (500, AXIS - 220, 60), (590, AXIS - 220))]))
glyph('braceright', ord('}'), ('fine', [path((410, AXIS + 220), (500, AXIS + 220, 60), (500, AXIS, 60), (570, AXIS)),
                                        path((570, AXIS), (500, AXIS, 60), (500, AXIS - 220, 60), (410, AXIS - 220))]))
glyph('space', 0x20)
glyph('uni00A0', 0xA0)
glyph('.notdef', None, ('fine', [path((200, AXIS - 300), (800, AXIS - 300), (800, AXIS + 300), (200, AXIS + 300), closed=True)]))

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

def glyph_dict(name, uni, parts):
    if isinstance(parts, str):
        elements = [{'component': {'glyphName': parts}}]
    else:
        elements = [element(*p) for p in parts]
    out = {'name': name}
    if isinstance(uni, tuple):
        out['unicodes'] = list(uni)
    elif uni is not None:
        out['unicode'] = '{:04x}'.format(uni)
    out['layers'] = [{'name': MASTER, 'advanceWidth': W, 'elements': elements}]
    return out

def new_font():
    master = {'name': MASTER, 'tsn': MASTER, 'sgn': FAMILY, 'ffn': FAMILY + ' ' + MASTER,
              'psn': 'LoopMeUpCircuitTile-Regular', 'weight_name': MASTER, 'width_name': 'Normal', 'slope_name': 'Plain',
              'ascender': TOP, 'descender': BOT, 'capsHeight': TOP, 'xHeight': AXIS, 'lineGap': 0,
              'weight': 400, 'width': 5, 'monospaced': True,
              'measurements': {'Ascender': str(TOP), 'Descender': str(BOT), 'CapsHeight': str(TOP), 'XHeight': str(AXIS)},
              'guidelines': [{'name': 'axis', 'style': 'custom', 'horizontal': True, 'position': AXIS}]}
    return {'version': 8, 'font': {'glyphsCount': 0, 'upm': 1000, 'glyphs': [], 'defaultMaster': MASTER,
                                   'masters': [{'fontMaster': master}],
                                   'info': {'tfn': FAMILY, 'sgn': FAMILY, 'versionMajor': 0, 'versionMinor': 100,
                                            'version': 'Version 0.100', 'embedding': '0000'}}}

def write_rlig(font):
    names = {chr(c): n for n, u, _ in GLYPHS if u for c in (u if isinstance(u, tuple) else (u,))}
    rules = ['    sub {} by {};'.format(' '.join(names[c] for c in '{' + word + '}'), name) for word, name in WORDS]
    rlig = '\n'.join(['feature rlig { # words, written by draw.py'] + rules + ['} rlig;'])
    old = '\n'.join(f['feature'] for f in font.get('openTypeFeatures', []) if 'feature' in f)
    if not old:
        old = 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n'
    new, hits = re.subn(r'feature rlig \{.*?\} rlig;', lambda m: rlig, old, flags=re.S)
    font['openTypeFeatures'] = [{'feature': new if hits else old + '\n' + rlig + '\n'}]
    FEA.write_text(rlig + '\n', 'utf-8', newline='\n')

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
    write_rlig(doc['font'])
    VFJ.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n', 'utf-8', newline='\n')
    print('{} glyphs in {}, drawn now: {}'.format(len(glyphs), VFJ.name, ' '.join(done) or 'none'))

if __name__ == '__main__':
    main()
