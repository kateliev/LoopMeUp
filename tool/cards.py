# encoding: utf-8
"""Writes card pages. Make a script in tool/ or a scratch folder with `from cards import *`, call card(...)
once per card, then finish(). See HANDOUT.md for an example.

card() OVERWRITES cards/<S>/<ID>/card-<ID>.html. The HTML is the source after that: never run it
again for a card that was corrected by hand.
finish() adds the cards to cards/<S>/exercises-<S>.md and rebuilds the rows of cards/index.html.
"""
import html, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
R = REPO / 'cards'
sys.path.insert(0, str(REPO / 'tool'))
import check_diagrams
BASE = (R / 'EL/EL1/card-EL1.html').read_bytes().decode('utf-8').replace('\r\n', '\n')
BASE = re.sub(r'<!-- (STORY|GUIDE) -->.*?<!-- /\1 -->\n\n', '', BASE, flags=re.S)      # a new card starts without a history page
STRANDS = {'ST': 'Първи стъпки', 'EL': 'Електричество', 'MO': 'Движение и магнетизъм', 'TI': 'Време и заряд', 'SO': 'Звук', 'SE': 'Сетива', 'TR': 'Транзистор', 'RA': 'Радио', 'LO': 'Логика', 'BI': 'Двоично броене',
           'MB': 'micro:bit'}
PAGES = [['ST', 'EL', 'MO', 'TI', 'SO'], ['TR', 'RA', 'SE', 'LO', 'BI', 'MB']]      # the two contents pages
# One character per tile in the rows of card(); anything else (wires, space) is used as it is.
SHORT = dict(L='lamp', R='resistor', P='potentiometer', s='switch_open', S='switch_closed', c='clips', b='battery_plus_left', M='motor', e='reed_open',
             K='coil', u='button', C='capacitor', E='electrolytic_plus_left', D='diode_right', Z='speaker', z='piezo', Q='npn', N='npn_left', O='light_sensor',
             T='heat_sensor', r='resistor_v', v='led_down', k='coil_v', U='button_v', x='capacitor_v', y='electrolytic_plus_up', m='motor_v', n='diode_up',
             o='light_sensor_v', p='potentiometer_v', l='lamp_v', t='heat_sensor_v', w='switch_open_v', q='speaker_v', j='piezo_v', g='battery_plus_up', a='clips_v')
SHORT.update({'>': 'led_right', '<': 'led_left', '╫': 'hop', '{': 'inputs', '&': 'gate_and', '%': 'gate_nand', '+': 'gate_or', '-': 'gate_nor', '#': 'gate_xor',
              '!': 'gate_not', '1': 'chip_tl', '2': 'chip_tr', '3': 'chip_bl', '4': 'chip_br', '=': 'chip_h', 'I': 'chip_v', '(': 'pin_left', ')': 'pin_right',
              "'": 'pin_top', ',': 'pin_bottom', 'F': 'strip', 'H': 'magnet_up', 'Y': 'antenna', 'G': 'ground', 'V': 'capacitor_variable_v',
              'f': 'earphone_v', 'B': 'battery_plus_right', 'i': 'input_switch',
              'X': 'switch_two_way', 'J': 'switch_two_way_left', 'W': 'voltmeter', 'A': 'ammeter', '0': 'ohmmeter', '9': 'buzzer_plus_left',
              'h': 'solar_plus_left', 'd': 'compass', '5': 'cell_plus_left'})
PREV, NEXT, LATER = 'преди&nbsp;◂', 'следва&nbsp;▸', 'по-късно&nbsp;▸'
T1, T2, T3 = 'Ниво 1 — само с кабелчета, без макетна платка.', 'Ниво 2 — на макетна платка.', 'Ниво 3 — micro:bit и кабелчета.'
BOX, BAT = 'Кутийка 3×AA (4.5&nbsp;V) + батерии', 'БАТЕРИЯ 4.5&nbsp;V'
DONE = []


def ring(top, width=9, rows=2):
    side = '─' * ((width - 3) // 2)
    return [top] + ['│' + ' ' * (width - 2) + '│'] * rows + ['└' + side + 'b' + side + '┘']


def items(tag, rows, pad):
    out = ''
    for t in rows:
        if tag == 'p' and t[0] == '=':
            t = f'<span class="eq">{t[1:]}</span>'
        elif tag == 'p' and t[0] == '`':
            t = f'<pre class="code">{html.escape(t[1:], quote=False)}</pre>'
        else:
            t = f'<{tag}>{t}</{tag}>'
        out += ' ' * pad + t + '\n'
    return out


def card(id, title, sub, rows, labels, net, words, maths, parts, task, care, more, tree, gloss, tile=54, pins=(), tier=T1, opt=False, art='', extra=''):
    """art: HTML (a picture) under the diagram; with rows=[] it replaces the diagram. extra: HTML after the steps of Задача."""
    s = BASE
    width = max(map(len, rows), default=0)
    assert all(len(r.rstrip()) <= width for r in rows)
    diagram = '\n'.join(''.join('{' + SHORT[ch] + '}' if ch in SHORT else ch for ch in r.rstrip()) for r in rows)
    errors, _ = check_diagrams.check(diagram)
    assert not errors, (id, errors)
    labels = [(*l, '')[:4] for l in labels]
    spots = [(y, x, ch) for y, r in enumerate(rows, 1) for x, ch in enumerate(r, 1) if ch in "()',"]
    assert len(spots) >= len(pins) and (not pins or len(spots) == len(pins)), (id, len(spots), len(pins))
    for (y, x, ch), t in zip(spots, pins):
        labels.append((y + {"'": .42, ',': -.42}.get(ch, 0), x + {'(': .42, ')': -.42}.get(ch, 0), t, 'pin'))
    num = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')

    def put(pattern, new):
        nonlocal s
        s, k = re.subn(pattern, lambda m: m[1] + new + m[2], s, flags=re.S)
        assert k == 1, (id, pattern, k)
    put(r'(<div class="diagram)">.*?(</div>\n    <div class="netlist">)', '"' + ('' if tile == 54 else f' style="--tile:{tile}pt"') + f'>\n<pre>{diagram}</pre>\n' + ''.join(
        '<span{} style="--r:{};--c:{}">{}</span>\n'.format(f' class="{k}"' if k else '', num(r), num(c), t) for r, c, t, k in labels))
    if art:
        if not rows:
            s = re.sub(r'<div class="diagram".*?</div>\n', '', s, flags=re.S).replace('>СХЕМА<', '>КАРТИНКА<')
        s = s.replace('    <div class="netlist">', f'<div class="art">\n{art.strip()}\n</div>\n    <div class="netlist">')
    put(r'(<div class="netlist">).*?(</div>)', net)
    put(r'(с думи</small></div>\n).*?(    </div>)', items('p', words, 6))
    put(r'(с математика</small></div>\n).*?(    </div>)', items('p', maths, 6))
    put(r'(<ul class="parts">\n).*?(      </ul>)', items('li', parts, 8))
    put(r'(<div class="tier1">).*?(</div>)', tier)
    put(r'(Задача</div>\n    <ol>\n).*?(    </ol>)', items('li', task, 6))
    if extra:
        s = s.replace('    </ol>\n', f'    </ol>\n{extra.strip()}\n', 1)
    put(r'(Внимавай</div>\n    <ul>\n).*?(    </ul>)', items('li', care, 6))
    put(r'(Опитай още</span></div>\n    <ul>\n).*?(    </ul>)', items('li', more, 6))
    put(r'(<div class="treelinks">\n).*?(\n    </div>)', '      ' + '<br>\n      '.join(f'<span class="k">{k}</span>&nbsp; {t}' for k, t in tree))
    put(r'(Речник</div>\n    <div>\n).*?(\n    </div>)', '      ' + '<br>\n      '.join(f'<b>{a}</b> — {b}' for a, b in gloss))
    S = id[:2]
    s = s.replace('<title>EL1 · Първа светлина', f'<title>{id} · {title}').replace('<h1>Първа светлина', '<h1>' + title)
    s = s.replace('<div class="sub">батерия + крушка', '<div class="sub">' + sub)
    s = s.replace('<b>EL · Електричество</b>&nbsp;/&nbsp;<b>EL1</b>', f'<b>{S} · {STRANDS[S]}</b>&nbsp;/&nbsp;<b>{id}</b>')
    s = s.replace('<div class="badge">EL1', '<div class="badge">' + id).replace('направление EL · карта EL1', f'направление {S} · карта {id}')
    if S == 'MB':
        s = s.replace('14+<small>с математика', '14+<small>с код').replace('<section class="cols">', '<section class="cols code-wide">')
    f = R / S / id / f'card-{id}.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(s, 'utf-8', newline='\n')
    plain = lambda t: html.unescape(re.sub(r'<br>', ' ', re.sub(r'</?b>', '**', re.sub(r'<(?!/?b>|br>)[^>]+>', '', t)))).replace('\xa0', ' ')
    md = lambda rows: '\n'.join('- ' + (f'`{plain(t[1:])}`' if t[0] == '=' else '\n```\n' + t[1:] + '\n```' if t[0] == '`' else plain(t)) for t in rows)
    DONE.append((id, f'''## {id} · {title}{' (по избор)' if opt else ''}

```
{diagram or '(картинка, виж картата)'}
```

**Свързване:** `{plain(net)}`

**С думи (8–14)**
{md(words)}

**14+**
{md(maths)}

**Части:** {'; '.join(map(plain, parts))}.

**Задача**
{md(task)}

**Внимавай**
{md(care)}

**Опитай още**
{md(more)}

**Речник:** {'; '.join(f'{plain(a)} — {plain(b)}' for a, b in gloss)}.
'''))


def finish():
    for S in dict.fromkeys(i[:2] for i, _ in DONE):
        f = R / S / f'exercises-{S}.md'
        old = f.read_bytes().decode('utf-8').replace('\r\n', '\n').rstrip('\n') if f.exists() else (
            f'# Exercises — Strand {S} · {STRANDS[S]}\n\n> Written together with the cards. **Not tested on the table yet.**\n> Rules: `/CONVENTIONS.md`. Diagram words: `font/encoding.md`.')
        new = [t for i, t in DONE if i[:2] == S and f'\n## {i} · ' not in old]
        if new:
            f.write_text(old + '\n\n---\n\n' + '\n---\n\n'.join(new), 'utf-8', newline='\n')
    DONE.clear()
    # contents page: rows come from the cards themselves
    f = R / 'index.html'
    s = f.read_bytes().decode('utf-8').replace('\r\n', '\n')
    navs = ['' for _ in PAGES]
    for page, S in [(i, S) for i, page in enumerate(PAGES) for S in page]:
        rows = ''
        for c in sorted(R.glob(f'{S}/{S}*/card-*.html'), key=lambda c: int(c.parent.name[2:])):
            t = c.read_text('utf-8')
            rows += '      <li><a href="{}"><span class="badge">{}</span><b>{}</b><span class="sub">{}</span></a></li>\n'.format(
                c.relative_to(R).as_posix(), c.parent.name, re.search('<h1>(.*?)</h1>', t)[1], re.search('<div class="sub">(.*?)</div>', t)[1])
        if rows:
            navs[page] += f'  <section>\n    <div class="strand">{S} · {STRANDS[S]}</div>\n    <ol class="toc">\n{rows}    </ol>\n  </section>\n'
    todo = iter(navs)
    s, k = re.subn(r'  <nav>.*?</nav>', lambda m: '  <nav>\n' + next(todo) + '  </nav>', s, flags=re.S)
    assert k == len(PAGES), 'index.html needs one <nav> per contents page'
    f.write_text(s, 'utf-8', newline='\n')
