# encoding: utf-8
"""Collects everything that can be printed into one document, checks it and opens it in the browser.

    python tool/preflight.py             or double-click it
    python tool/preflight.py --no-open   only write print.html and list the problems

It reads the folders each time, so new and corrected cards are always in. A page is any
<article class="sheet"> in an HTML file of the project. cards/<S>/<ID>/card-<ID>.html is a card;
its pages are the card itself, the guide and the story. Every other file with such pages
(contents, parts list) is a document of its own.

The result is print.html in the main folder (not in git). It holds the styles and the circuit font,
so it can be sent as one file. The panel at its top chooses what to print. The browser part
of the check (fonts, pages that are too long) is tool/preflight.js. Needs only Python.
"""
import html
import json
import re
import sys
import webbrowser
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_diagrams
from cards import PAGES, REPO, STRANDS

HERE, OUT = REPO / 'tool', REPO / 'print.html'
SHEET = re.compile(r'<article class="sheet\b.*?</article>', re.S)
ID = re.compile(r'card-([A-Z]{2})(\d+)\.html')
ORDER = [s for page in PAGES for s in page]
FREE = {'MB6'}      # MB5 tells the child to make this card


def read(path):
    return path.read_text('utf-8').replace('\r\n', '\n')


def collect():
    """-> cards {id: text}, other documents {path: text}"""
    cards, others = {}, {}
    for f in sorted(REPO.rglob('*.html')):
        path = f.relative_to(REPO)
        if f == OUT or path.parts[:2] == ('tool', 'out') or any(p.startswith(('.', '_')) or p == 'node_modules' for p in path.parts):
            continue
        text = read(f)
        if SHEET.search(text):
            m = ID.fullmatch(f.name)
            if m:
                cards[m[1] + m[2]] = (path, text)
            else:
                others[path.as_posix()] = (path, text)
    rank = lambda i: (ORDER.index(i[:2]) if i[:2] in ORDER else len(ORDER), i[:2], int(i[2:]))
    return {i: cards[i] for i in sorted(cards, key=rank)}, others


def check(cards, others):
    """-> [(card or document, what is wrong)], in Bulgarian: the panel shows it"""
    bad = []
    for folder in sorted(p for p in (REPO / 'cards').glob('*/*') if p.is_dir() and p.name not in cards):
        bad.append((folder.name, 'папката няма карта'))
    for i, (path, text) in cards.items():
        sheets = SHEET.findall(text)
        kinds = [kind(s) for s in sheets]
        if path.parent.name != i:
            bad.append((i, f'файлът е в чужда папка: {path.parent.as_posix()}'))
        if kinds.count('card') != 2:
            bad.append((i, f'лице и гръб са 2 страници, а тук са {kinds.count("card")}'))
        if 'story' not in kinds:
            bad.append((i, 'няма история'))
        if text.count('<article') != len(sheets):
            bad.append((i, 'има незатворена страница'))
        wrong = {b for s in sheets for b in re.findall(r'<div class="badge">(.*?)</div>', s)} - {i}
        if wrong:
            bad.append((i, f'в заглавието пише {", ".join(sorted(wrong))}'))
        for d in re.findall(r'<div class="diagram"[^>]*>\n<pre>(.*?)</pre>', text, flags=re.S):
            bad += [(i, 'схема: ' + e) for e in check_diagrams.check(d)[0]]
    strands = '|'.join({i[:2] for i in cards} | set(ORDER))
    for name, (path, text) in [*cards.items(), *others.items()]:
        plain = re.sub(r'<[^>]+>', ' ', ' '.join(SHEET.findall(text)))
        for ref in sorted(set(re.findall(rf'\b(?:{strands})[1-9]\d?\b', plain)) - set(cards) - FREE):
            bad.append((name, f'споменава {ref}, а такава карта няма'))
        for src in re.findall(r'<img[^>]* src="([^":]+)"', text):
            if not (REPO / path.parent / src).exists():
                bad.append((name, f'липсва картинка {src}'))
    title = lambda t: re.search('<h1>(.*?)</h1>', t)[1]
    contents = others.get('cards/index.html', ('', ''))[1]
    listed = dict(re.findall(r'<span class="badge">(\w+)</span><b>(.*?)</b>', contents))
    for i, (_, text) in cards.items():
        if contents and listed.get(i) != title(text):
            bad.append((i, 'заглавието в съдържанието е друго' if i in listed else 'няма я в съдържанието'))
    return bad


def kind(sheet):
    classes = re.match(r'<article class="([^"]*)"', sheet)[1].split()
    return next((k for k in ('story', 'guide') if k in classes), 'card')


def pages(name, path, text, cards, document=False):
    """The sheets of one file, marked for the panel. Links and pictures are made to work from print.html."""
    def link(m):
        c = ID.search(m[2])
        return f'{m[1]}="#{c[1]}{c[2]}"' if c else f'{m[1]}="{(REPO / path.parent / m[2]).resolve().relative_to(REPO).as_posix()}"'
    out = ''
    for s in SHEET.findall(text):
        s = re.sub(r'\b(href|src)="([^":#]+)"', link, s)
        out += s.replace('<article ', f'<article data-of="{name}" data-kind="{"document" if document else kind(s)}" ', 1) + '\n'
    return out


def build(cards, others, bad):
    css = read(REPO / 'cards/card.css') + read(REPO / 'cards/circuit-font.css')       # card.css first: it starts with @import
    body, documents = '', []
    for name, (path, text) in others.items():
        own = ''.join(re.findall(r'<style>(.*?)</style>', text, flags=re.S))
        css += f'\n[data-of="{name}"]{{{own}}}\n'        # the styles of one document must not reach the others
        documents.append([name, html.unescape(re.search('<title>(.*?)</title>', text)[1]).split(' · ')[-1]])
        body += pages(name, path, text, cards, True)
    for i, (path, text) in cards.items():
        body += pages(i, path, text, cards)
    data = dict(cards=list(cards), strands=STRANDS, documents=documents, problems=bad, made=f'{datetime.now():%d.%m.%Y, %H:%M}')
    return f'''<!doctype html>
<html lang="bg">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Електроника · За печат</title>
<style>
{css}
{read(HERE / 'preflight.css')}
</style>
</head>
<body>
<form id="panel"></form>
<main id="doc">
{body}</main>
<script>
const DATA = {json.dumps(data, ensure_ascii=False).replace('</', '<\\/')};
{read(HERE / 'preflight.js')}
</script>
</body>
</html>
'''


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    cards, others = collect()
    bad = check(cards, others)
    text = build(cards, others, bad)
    OUT.write_text(text, 'utf-8', newline='\n')
    print(f'{len(cards)} cards, {len(others)} documents, {text.count("<article data-of")} pages -> {OUT}')
    print('\n'.join(f'  {i}: {t}' for i, t in bad) or 'No problems in the files.')
    if '--no-open' in sys.argv:
        sys.exit(bool(bad))
    webbrowser.open(OUT.as_uri())
