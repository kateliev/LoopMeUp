# encoding: utf-8
"""Reads the circuit of every card and checks that each wire meets its neighbour.

    python tool/check_diagrams.py             check all cards
    python tool/check_diagrams.py TI3 TR2     also print who is connected to whom

Parts are numbered as they are read: left to right, top to bottom. W E N S are their sides.
"""
import re
import sys
from pathlib import Path

CARDS = Path(__file__).parent.parent / 'cards'
WIRES = {' ': '', '─': 'EW', '│': 'NS', '┌': 'ES', '┐': 'WS', '└': 'NE', '┘': 'NW', '├': 'NSE', '┤': 'NSW', '┬': 'EWS', '┴': 'EWN', '┼': 'NESW',
         '{chip_tl}': 'es', '{chip_tr}': 'ws', '{chip_bl}': 'ne', '{chip_br}': 'nw', '{chip_h}': 'ew', '{chip_v}': 'ns'}
PARTS = {'npn': 'WNS', 'npn_left': 'ENS', 'switch_two_way': 'WNS', 'switch_two_way_left': 'ENS', 'inputs': 'NSab', 'gate_not': 'WE', 'hop': 'NSEW',
         'magnet_up': 'WE', 'antenna': 'S', 'ground': 'N', 'supply_plus': 'E', 'input_switch': 'E', 'supply_minus': 'W',
         'pin_left': 'nsW', 'pin_right': 'nsE', 'pin_top': 'ewN', 'pin_bottom': 'ewS'}
STEP = {'N': (-1, 0, 'S'), 'S': (1, 0, 'N'), 'E': (0, 1, 'W'), 'W': (0, -1, 'E'),        # wires
        'n': (-1, 0, 's'), 's': (1, 0, 'n'), 'e': (0, 1, 'w'), 'w': (0, -1, 'e'),        # chip body
        'a': (0, 1, 'A'), 'b': (0, 1, 'B'), 'A': (0, -1, 'a'), 'B': (0, -1, 'b')}        # gate inputs


def sides(tile):
    if tile in WIRES:
        return WIRES[tile]
    word = tile.strip('{}')
    if word in PARTS:
        return PARTS[word]
    if word.startswith('gate_'):
        return 'ABE'
    return 'NS' if word.endswith(('_v', '_up', '_down')) else 'EW'


def read(text):
    return {(r, c): t for r, line in enumerate(text.split('\n')) for c, t in enumerate(re.findall(r'\{\w+\}|.', line))}


def check(text):
    """-> (errors, nets)"""
    grid, errors, root = read(text), [], {}

    def find(x):
        while root.setdefault(x, x) != x:
            x = root[x]
        return x
    names, count = {}, {}
    for (r, c), tile in sorted(grid.items()):
        if '{' in tile:
            word = tile.strip('{}')
            count[word] = count.get(word, 0) + 1
            names[r, c] = '{}{}'.format(word, count[word])
        for side in sides(tile):
            dr, dc, back = STEP[side]
            other = grid.get((r + dr, c + dc), ' ')
            if back not in sides(other):
                errors.append('row {} tile {}: {} leads {} to nothing'.format(r + 1, c + 1, tile, side))
            root[find((r, c, side))] = find((r + dr, c + dc, back))
        s = sides(tile)
        groups = [s] if tile in WIRES else ['NS', 'EW'] if tile == '{hop}' else ['Na', 'Sb'] if tile == '{inputs}' else []
        for g in groups:
            for side in g[1:]:
                root[find((r, c, g[0]))] = find((r, c, side))
    nets = {}
    for (r, c), name in names.items():
        if not name.startswith(('hop', 'inputs', 'chip_')):
            for side in sides(grid[r, c]):
                if side in 'NSEWAB':
                    nets.setdefault(find((r, c, side)), []).append(name + '.' + side)
    return errors, sorted(sorted(n) for n in nets.values())


if __name__ == '__main__':
    bad = 0
    for f in sorted(CARDS.glob('*/*/card-*.html')):
        for text in re.findall(r'<div class="diagram"[^>]*>\n<pre>(.*?)</pre>', f.read_text('utf-8'), flags=re.S):
            errors, nets = check(text)
            bad += len(errors)
            print(f.parent.name, 'ok' if not errors else '\n  '.join(['WRONG'] + errors))
            if f.parent.name in sys.argv[1:]:
                print('\n'.join('    ' + '  '.join(n) for n in nets))
    sys.exit(bool(bad))
