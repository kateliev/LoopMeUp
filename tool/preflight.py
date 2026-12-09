# encoding: utf-8
"""Collects everything that can be printed into one document, checks it and opens it in the browser.

    python tool/preflight.py             or double-click it
    python tool/preflight.py --no-open   only write print.html and list the problems
    python tool/preflight.py --lang en   the pages of a translation (i18n/en/), into print-en.html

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
from i18n import SOURCE, page_id, texts, tool_strings, translator
from i18n import pages as source_pages

LANG = sys.argv[sys.argv.index('--lang') + 1] if '--lang' in sys.argv else SOURCE
ROOT = REPO if LANG == SOURCE else REPO / 'i18n' / LANG          # where the pages of the language are
HERE, OUT = REPO / 'tool', REPO / ('print.html' if LANG == SOURCE else f'print-{LANG}.html')
T = translator(LANG)
SHEET = re.compile(r'<article class="sheet\b.*?</article>', re.S)
ID = re.compile(r'card-([A-Z]{2})(\d+)\.html')
ORDER = [s for page in PAGES for s in page]
FREE = {'MB6'}      # MB5 tells the child to make this card


def read(path):
    return path.read_text('utf-8').replace('\r\n', '\n')


def collect():
    """-> cards {id: text}, other documents {path: text}"""
    cards, others = {}, {}
    for f in sorted(ROOT.rglob('*.html')):
        path, name = f.relative_to(REPO), f.relative_to(ROOT)
        if f.name.startswith('print') and f.parent == REPO or name.parts[:2] == ('tool', 'out') or name.parts[0] == 'i18n' \
                or any(p.startswith(('.', '_')) or p == 'node_modules' for p in name.parts):
            continue
        text = read(f)
        if SHEET.search(text):
            m = ID.fullmatch(f.name)
            if m:
                cards[m[1] + m[2]] = (path, text)
            else:
                others[name.as_posix()] = (path, text)
    rank = lambda i: (ORDER.index(i[:2]) if i[:2] in ORDER else len(ORDER), i[:2], int(i[2:]))
    return {i: cards[i] for i in sorted(cards, key=rank)}, others


def check(cards, others):
    """-> [(card or document, what is wrong)], in the language of the pages: the panel shows it"""
    bad = []
    for folder in sorted(p for p in (ROOT / 'cards').glob('*/*') if p.is_dir() and p.name not in cards):
        bad.append((folder.name, T('папката няма карта')))
    known = set(cards) | {f.parent.name for f in (REPO / 'cards').glob('*/*/card-*.html')}     # a translation may not have all cards yet
    missing = set() if LANG == SOURCE else {page_id(p) for p in source_pages() if any(      # the catalog knows what is not translated
        T(m, page_id(p)) == m for w, a, b, m in texts(p) if not w.endswith('@href'))}
    for i, (path, text) in cards.items():
        sheets = SHEET.findall(text)
        kinds = [kind(s) for s in sheets]
        if path.parent.name != i:
            bad.append((i, T('файлът е в чужда папка: {0}').format(path.parent.as_posix())))
        if kinds.count('card') != 2:
            bad.append((i, T('лице и гръб са 2 страници, а тук са {0}').format(kinds.count("card"))))
        if 'story' not in kinds:
            bad.append((i, T('няма история')))
        if text.count('<article') != len(sheets):
            bad.append((i, T('има незатворена страница')))
        wrong = {b for s in sheets for b in re.findall(r'<div class="badge">(.*?)</div>', s)} - {i}
        if wrong:
            bad.append((i, T('в заглавието пише {0}').format(", ".join(sorted(wrong)))))
        for d in re.findall(r'<div class="diagram"[^>]*>\n<pre>(.*?)</pre>', text, flags=re.S):
            bad += [(i, T('схема') + ': ' + e) for e in check_diagrams.check(d)[0]]
        if i in missing:
            bad.append((i, T('има непреведен текст: python tool/i18n.py status {0}').format(LANG)))
    strands = '|'.join({i[:2] for i in cards} | set(ORDER))
    for name, (path, text) in [*cards.items(), *others.items()]:
        plain = re.sub(r'<[^>]+>', ' ', ' '.join(SHEET.findall(text)))
        for ref in sorted(set(re.findall(rf'\b(?:{strands})[1-9]\d?\b', plain)) - known - FREE):
            bad.append((name, T('споменава {0}, а такава карта няма').format(ref)))
        for src in re.findall(r'<img[^>]* src="([^":]+)"', text):
            if not (REPO / path.parent / src).exists():
                bad.append((name, T('липсва картинка {0}').format(src)))
    title = lambda t: re.search('<h1>(.*?)</h1>', t)[1]
    contents = others.get('cards/index.html', ('', ''))[1]
    listed = dict(re.findall(r'<span class="badge">(\w+)</span><b>(.*?)</b>', contents))
    for i, (_, text) in cards.items():
        if contents and listed.get(i) != title(text):
            bad.append((i, T('заглавието в съдържанието е друго') if i in listed else T('няма я в съдържанието')))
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
    strands = {s: T(f'{s} · {name}') for s, name in STRANDS.items()}
    words = {s: T(s) for s in tool_strings()}
    data = dict(cards=list(cards), strands=strands, documents=documents, problems=bad, made=f'{datetime.now():%d.%m.%Y, %H:%M}', t=words)
    return f'''<!doctype html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>{T('Електроника · За печат')}</title>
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
