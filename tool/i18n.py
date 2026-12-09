# encoding: utf-8
"""Translations. The Bulgarian pages are the source; each other language is a catalog of texts
(gettext .po files in i18n/<lang>/) and the pages built from it (i18n/<lang>/cards/..., i18n/<lang>/kit/...).

    python tool/i18n.py update en          read the Bulgarian pages, add new texts to the catalog of en
    python tool/i18n.py build en           write the pages of en from the catalog
    python tool/i18n.py status en          how much of each page is translated
    python tool/i18n.py sheet en EL3 > w   the texts of EL3 not yet translated, numbered (--all: every text)
    python tool/i18n.py fill en w          put the translations written in that sheet into the catalog
    python tool/i18n.py export en t.csv EL3   a table of the texts of EL3: Bulgarian and en side by side
                                           (EL: a whole strand, all: every page, tool: the print panel)
    python tool/i18n.py import en t.csv    put the corrections made in that table into the catalog
    python tool/i18n.py learn en EL3 F     take the texts of F, a page translated by hand (same tags as the source)
    python tool/i18n.py new de             start a language: an empty catalog

A text is one piece of a page: a paragraph, a list item, a label, a table cell, a title.
It is cut where the tags change from text (b, i, small, br...) to blocks (div, p, li, a positioned label).
Only pieces with Cyrillic letters are texts, so the diagrams and the formulas without words stay as they are.
The same Bulgarian text is the same entry everywhere: "Внимавай" is translated once for all cards.
An entry with msgctxt <ID> (a card or a document) is used only there, before the general one.

When a Bulgarian text changes, update moves its old translation to the new text and marks it fuzzy.
build does not use fuzzy entries: the page shows the Bulgarian text until somebody checks it and
removes the fuzzy mark. A page is built when its <title> is translated.

The catalog is the source of the translated pages: correct the text there, then run build.
The strings of the tools (msgctxt "tool") come from T('...') in tool/preflight.py and tool/preflight.js.
"""
import csv
import hashlib
import html
import re
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
I18N = REPO / 'i18n'
SOURCE = 'bg'
CYR = re.compile('[\u0400-\u04FF]')
VOID = {'br', 'wbr', 'meta', 'link', 'img', 'input', 'hr', 'col', 'source'}
INLINE = {'b', 'i', 'em', 'strong', 'small', 'sub', 'sup', 'br', 'wbr', 'code', 'u', 's', 'mark', 'abbr', 'q', 'span'}
ATTRS = ('title', 'alt', 'aria-label', 'placeholder')
TOOL_FILES = ('tool/preflight.py', 'tool/preflight.js')
TOOL_STRING = re.compile(r'''\bT\((['"])((?:\\.|(?!\1).)*)\1''')


# ---------------------------------------------------------------- pages

def pages():
    """The source pages: cards, contents, parts list. -> [Path relative to REPO]"""
    out = []
    for f in sorted([*(REPO / 'cards').rglob('*.html'), *(REPO / 'kit').glob('*.html')]):
        if '<article class="sheet' in f.read_text('utf-8'):
            out.append(f.relative_to(REPO))
    return out


def page_id(path):
    """card-EL3.html -> EL3; cards/index.html -> index; kit/parts.html -> parts"""
    m = re.fullmatch(r'card-(\w+)\.html', path.name)
    return m[1] if m else path.stem


def group(i):
    """The catalog file a text goes to when it is used in one page only: EL3 -> EL, index -> documents."""
    return i[:2] if re.fullmatch(r'[A-Z]{2}\d+', i) else 'documents'


def read(path):
    return (REPO / path).read_bytes().decode('utf-8').replace('\r\n', '\n')


# ---------------------------------------------------------------- cutting a page into texts

class Node:
    def __init__(self, tag, attrs, start, inner):
        self.tag, self.attrs, self.start, self.inner = tag, dict(attrs), start, inner
        self.children, self.close, self.end = [], inner, inner     # close: where the end tag starts

    def block(self):
        """True if the node ends a run of text: any element that is not inline, or a span with a class or style."""
        if self.tag is None:
            return False
        if self.tag not in INLINE or (self.tag == 'span' and ('class' in self.attrs or 'style' in self.attrs)):
            return True
        return any(c.block() for c in self.children)


class Tree(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.lines = [0] + [m.end() for m in re.finditer('\n', text)]
        self.root = Node('#root', {}, 0, 0)
        self.stack = [self.root]
        self.feed(text)
        self.close()
        self.root.end = self.root.close = len(text)

    def at(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        start = self.at()
        node = Node(tag, attrs, start, start + len(self.get_starttag_text()))
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        start = self.at()
        node = Node(tag, attrs, start, start + len(self.get_starttag_text()))
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        start = self.at()
        end = self.text.index('>', start) + 1
        for k in range(len(self.stack) - 1, 0, -1):
            if self.stack[k].tag == tag:
                for n in self.stack[k:]:
                    n.close, n.end = start, end
                del self.stack[k:]
                return

    def text_node(self, data_len):
        start = self.at()
        node = Node(None, {}, start, start)
        node.end = node.close = start + data_len
        self.stack[-1].children.append(node)

    def handle_data(self, data):
        self.text_node(len(data))

    def handle_entityref(self, name):
        self.text_node(len(name) + 2)

    def handle_charref(self, name):
        self.text_node(len(name) + 3)


def short(path):
    return re.sub(r'^/html\[1\]/(body|head)\[1\]|/~0$', '', path)


def own(piece, i):
    """The text as the catalog keeps it: the ID of its own page becomes {ID}, so that
    "карта EL3" and "карта EL4" are one entry."""
    return re.sub(rf'(?<![A-Za-z0-9]){re.escape(i)}(?![0-9])', '{ID}', piece)


def texts(path, text=None, every=False):
    """-> [(where, start, end, msgid)] the texts of a source page"""
    text = read(path) if text is None else text
    return [(w, a, b, own(text[a:b], page_id(path))) for w, a, b in cut(text, every)]


def cut(text, every=False):
    """-> [(path, start, end)] the texts of a page. every=True also keeps the pieces without Cyrillic
    (to pair a translated page with its source). A piece of an attribute has a path ending in @name."""
    out = []

    def name(n, k):
        cls = '.'.join(n.attrs.get('class', '').split())
        return f'{n.tag}{"." + cls if cls else ""}[{k}]'

    def attrs(n, path):
        for a in ATTRS:
            if a in n.attrs:
                m = re.search(rf'\s{a}="([^"]*)"', text[n.start:n.inner])
                if m and (every or CYR.search(m[1])):
                    out.append((short(f'{path}@{a}'), n.start + m.start(1), n.start + m.end(1)))
        if n.tag == 'a' and 'wikipedia.org' in n.attrs.get('href', ''):      # the link of "read more": each language has its own
            m = re.search(r'\shref="([^"]*)"', text[n.start:n.inner])
            out.append((short(f'{path}@href'), n.start + m.start(1), n.start + m.end(1)))

    def run(nodes, path):
        while nodes and nodes[0].tag is None and not text[nodes[0].start:nodes[0].end].strip():
            nodes = nodes[1:]
        while nodes and nodes[-1].tag is None and not text[nodes[-1].start:nodes[-1].end].strip():
            nodes = nodes[:-1]
        if not nodes:
            return
        if len(nodes) == 1 and nodes[0].tag and nodes[0].children:      # <b>text</b> alone: the text without the tag
            return run(nodes[0].children, path)
        if len(nodes) > 1 and all(c.tag or not text[c.start:c.end].strip() for c in nodes):
            for k, c in enumerate(c for c in nodes if c.tag):       # tags side by side, no loose text: one text each
                run([c], f'{path}/{c.tag}[{k + 1}]')
            return
        start, end = nodes[0].start, nodes[-1].end
        start += len(text[start:end]) - len(text[start:end].lstrip())
        end -= len(text[start:end]) - len(text[start:end].rstrip())
        piece = text[start:end]
        if every or CYR.search(re.sub(r'<[^>]*>', '', piece)):
            out.append((short(path), start, end))

    def walk(n, path):
        if n.tag in ('script', 'style'):
            return
        attrs(n, path)
        if n.tag == 'svg':                       # inside a picture only <text> holds words
            stack = list(n.children)
            k = 0
            while stack:
                c = stack.pop(0)
                if c.tag in ('text', 'title'):
                    k += 1
                    run(c.children, f'{path}/{c.tag}[{k}]')
                elif c.tag:
                    stack[:0] = c.children
            return
        texts, counts = [], {}
        for c in n.children:
            if c.tag is not None and c.block():
                run(texts, f'{path}/~{len(counts)}')
                texts = []
                counts[c.tag] = counts.get(c.tag, 0) + 1
                walk(c, f'{path}/{name(c, counts[c.tag])}')
            elif c.tag is not None:
                texts.append(c)
                attrs(c, path)
            else:
                texts.append(c)
        run(texts, f'{path}/~{len(counts)}')

    walk(Tree(text).root, '')
    return out


# ---------------------------------------------------------------- the catalog (gettext .po)

class Entry:
    def __init__(self, msgid, msgstr='', ctxt=None, where=(), fuzzy=False, previous=None, note=''):
        self.msgid, self.msgstr, self.ctxt, self.where = msgid, msgstr, ctxt, list(where)
        self.fuzzy, self.previous, self.note = fuzzy, previous, note

    @property
    def key(self):
        return self.ctxt, self.msgid


def po_quote(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t') + '"'


def po_unquote(s):
    s = s.strip()
    assert s[0] == s[-1] == '"', s
    return re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m[1], m[1]), s[1:-1])


def read_po(f):
    """-> [Entry] of one file. Obsolete entries (#~) are not read."""
    entries, e, field = [], None, None
    for line in f.read_text('utf-8').splitlines() + ['']:
        if not line.strip():
            if e is not None and e.msgid:
                entries.append(e)
            e, field = None, None
            continue
        if e is None:
            e = Entry('')
        if line.startswith('#~'):
            continue
        if line.startswith('#:'):
            e.where += line[2:].split()
        elif line.startswith('#,'):
            e.fuzzy = 'fuzzy' in line
        elif line.startswith('#| msgid '):
            e.previous = po_unquote(line[9:])
        elif line.startswith('#.'):
            e.note += line[2:].strip()
        elif line.startswith('#'):
            pass
        elif line.startswith(('msgctxt ', 'msgid ', 'msgstr ')):
            field, value = line.split(' ', 1)
            setattr(e, 'ctxt' if field == 'msgctxt' else field, po_unquote(value))
        elif line.startswith('"'):
            setattr(e, 'ctxt' if field == 'msgctxt' else field, getattr(e, 'ctxt' if field == 'msgctxt' else field) + po_unquote(line))
    return entries


def write_po(f, entries, lang, about):
    out = [f'# LoopMeUp, {about}. Language: {lang}. Source: Bulgarian (bg).',
           '# Written by tool/i18n.py update. Edit the msgstr lines; keep the HTML tags of msgid.',
           '# Copyright 2026 Vassil Kateliev. CC BY-NC-SA 4.0.',
           'msgid ""', 'msgstr ""', '"Content-Type: text/plain; charset=UTF-8\\n"', f'"Language: {lang}\\n"', '']
    for e in entries:
        if e.note:
            out.append(f'#. {e.note}')
        for w in sorted(set(e.where)):
            out.append(f'#: {w}')
        if e.fuzzy:
            out.append('#, fuzzy')
            if e.previous:
                out.append('#| msgid ' + po_quote(e.previous))
        if e.ctxt is not None:
            out.append('msgctxt ' + po_quote(e.ctxt))
        out += ['msgid ' + po_quote(e.msgid), 'msgstr ' + po_quote(e.msgstr), '']
    f.write_text('\n'.join(out), 'utf-8', newline='\n')


def catalog(lang):
    """-> {(ctxt, msgid): Entry, ...}, {key: file stem}: all files of a language together."""
    entries, home = {}, {}
    for f in sorted((I18N / lang).glob('*.po')):
        for e in read_po(f):
            entries[e.key], home[e.key] = e, f.stem
    return entries, home


def translator(lang):
    """-> T(text, ctxt=None): the checked translation, or the text itself."""
    entries = catalog(lang)[0] if lang != SOURCE else {}

    def T(text, ctxt=None):
        for key in ((ctxt, text), (None, text), ('tool', text)):
            e = entries.get(key)
            if e and e.msgstr and not e.fuzzy:
                return e.msgstr
        return text
    return T


def tool_strings():
    out = []
    for f in TOOL_FILES:
        for q, s in TOOL_STRING.findall(read(Path(f))):
            s = re.sub(r'\\(.)', r'\1', s)
            if s not in out:
                out.append(s)
    return out


def update(lang):
    """Reads the source pages and rewrites the catalog of lang: new texts in, translations kept."""
    old, home = catalog(lang)
    found = {}              # msgid -> [where]
    for path in pages():
        for where, a, b, msgid in texts(path):
            found.setdefault(msgid, []).append(f'{page_id(path)}:{where}')
    used_in = lambda ws: {w.split(':')[0] for w in ws}
    by_place = {w: e for e in old.values() for w in e.where}
    files = {}
    seen = set()
    for msgid, ws in found.items():
        e = old.get((None, msgid))
        if e is None:
            e = Entry(msgid)
            for w in ws:                         # the text changed: keep the old translation, but fuzzy
                prev = by_place.get(w)
                if prev and prev.msgstr and prev.ctxt is None and prev.msgid not in found:
                    e.msgstr, e.fuzzy, e.previous = prev.msgstr, True, prev.msgid
                    break
        e.where = ws
        seen.add(e.key)
        pages_of = used_in(ws)
        stem = 'common' if len(pages_of) > 1 else group(next(iter(pages_of)))
        files.setdefault(stem, []).append(e)
    for e in old.values():                       # texts for one page only (msgctxt): keep them where they were
        if e.ctxt not in (None, 'tool') and e.key not in seen:
            files.setdefault(home[e.key], []).append(e)
            seen.add(e.key)
    for s in tool_strings():
        e = old.get(('tool', s)) or Entry(s, ctxt='tool')
        e.where = []
        seen.add(e.key)
        files.setdefault('tool', []).append(e)
    gone = [e for k, e in old.items() if k not in seen and e.msgstr]
    if gone:                                     # nothing is thrown away: unused translations wait here
        files.setdefault('unused', []).extend(gone)
    (I18N / lang).mkdir(parents=True, exist_ok=True)
    for f in (I18N / lang).glob('*.po'):
        if f.stem not in files:
            f.unlink()
    about = {'common': 'texts used on more than one page', 'tool': 'the strings of the print tool', 'documents': 'contents and parts list',
             'unused': 'translations whose Bulgarian text is gone (kept for reference)'}
    for stem, entries in files.items():
        write_po(I18N / lang / f'{stem}.po', entries, lang, about.get(stem, f'strand {stem}'))
    own = {(e.ctxt, e.msgid) for es in files.values() for e in es if e.ctxt not in (None, 'tool') and e.msgstr}

    def open_(e):                                # still to do: no translation, or fuzzy
        if e.msgstr and not e.fuzzy:
            return False
        if e.msgid.startswith('http') and f'{SOURCE}.wikipedia' not in e.msgid:
            return False                         # a link that is already in another language
        pages_of = {w.split(':')[0] for w in e.where}
        return not pages_of or not all((i, e.msgid) in own for i in pages_of)    # every page has its own translation
    todo = sum(1 for es in files.values() for e in es if open_(e))
    print(f'{lang}: {sum(map(len, files.values()))} texts in {len(files)} files, {todo} to translate or check')


# ---------------------------------------------------------------- building the pages of a language

def target(lang, path):
    return Path('i18n') / lang / path


def qr_html(url):
    sys.path.insert(0, str(REPO / 'tool'))
    from stories import qr
    return qr(url)


def started(lang, T):
    """-> the source pages that the language has: those whose <title> is translated"""
    return [p for p in pages() if T(own(re.search(r'<title>(.*?)</title>', read(p), re.S)[1], page_id(p)), page_id(p)) != own(
        re.search(r'<title>(.*?)</title>', read(p), re.S)[1], page_id(p))]


def build_page(lang, path, T, have=None):
    """-> (html of the translated page, number of texts, number still in Bulgarian)"""
    text = read(path)
    pieces = texts(path, text)
    i = page_id(path)
    missing = 0
    for where, a, b, msgid in reversed(pieces):
        new = T(msgid, i)
        if new == msgid and not where.endswith('@href'):
            missing += 1
        text = text[:a] + new.replace('{ID}', i) + text[b:]
    text = text.replace(f'<html lang="{SOURCE}">', f'<html lang="{lang}">', 1)

    def fit(m):                                  # a story's letter size follows its length (stories.py): keep the fit
        size = float(m[2])
        source = re.search(r'<article class="sheet story"[^>]*>.*?</article>', read(path), re.S)
        new = len(re.sub(r'<svg.*?</svg>|<[^>]+>', '', m[0], flags=re.S))
        old = len(re.sub(r'<svg.*?</svg>|<[^>]+>', '', source[0], flags=re.S)) if source else new
        return m[0].replace(m[1], f'--s:{max(11, min(14, size * (old / new) ** .5)):.1f}pt', 1)
    text = re.sub(r'<article class="sheet story" style="(--s:([\d.]+)pt)">.*?</article>', fit, text, flags=re.S)

    def relink(m):                               # links to shared files (styles, pictures) go back to the main folder
        attr, url = m[1], m[2]
        if re.match(r'[a-z]+:|#|/', url):
            return m[0]
        dest = (REPO / path.parent / url).resolve()
        if dest.suffix == '.html' and (have is None or dest.relative_to(REPO) in have):
            return m[0]                          # another page of the same language: same place in its folder
        rel = Path(*['..'] * (len(target(lang, path).parts) - 1)) / dest.relative_to(REPO)
        return f'{attr}="{rel.as_posix()}"'
    text = re.sub(r'\b(href|src)="([^"]*)"', relink, text)

    def link(m):                                 # the QR code and the address follow the link of the language
        url = html.unescape(m[1])
        short = urllib.parse.unquote(re.sub('^https?://', '', url))        # Z%C3%A9nobe is printed as Zénobe
        return f'<a href="{m[1]}">{qr_html(url)}{m[2]}<span class="url">{html.escape(short).replace("/", "/<wbr>")}</span></a>'
    text = re.sub(r'<a href="([^"]*)"><svg class="qr".*?</svg>(.*?)<span class="url">.*?</span></a>', link, text, flags=re.S)
    text = text.replace('aria-label="QR код"', f'aria-label="{T("QR код")}"')        # the label of the QR code (stories.qr)
    note = (f'<!-- Built by tool/i18n.py from i18n/{lang}/*.po and {path.as_posix()} '
            f'(sha1 {hashlib.sha1(read(path).encode()).hexdigest()[:12]}). Correct the text in the catalog, not here. -->\n')
    text = text.replace('<head>\n', '<head>\n' + note, 1)
    return text, len([p for p in pieces if not p[0].endswith('@href')]), missing


def build(lang, quiet=False):
    T = translator(lang)
    made, left = [], []
    have = started(lang, T)
    for path in pages():
        f = REPO / target(lang, path)
        if path not in have:                     # not started: no page
            if f.exists():
                f.unlink()
            continue
        out, total, missing = build_page(lang, path, T, set(have))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(out, 'utf-8', newline='\n')
        made.append(page_id(path))
        if missing:
            left.append(f'{page_id(path)} ({missing} of {total})')
    if not quiet:
        print(f'{lang}: {len(made)} pages built in i18n/{lang}/: {" ".join(made) or "none"}')
        if left:
            print('Still with Bulgarian texts: ' + ', '.join(left))


def status(lang):
    entries = catalog(lang)[0]
    T = translator(lang)
    rows = []
    for path in pages():
        pieces = [m for w, a, b, m in texts(path) if not w.endswith('@href')]
        done = sum(T(p, page_id(path)) != p for p in pieces)
        fuzzy = sum(1 for p in pieces if (entries.get((page_id(path), p)) or entries.get((None, p)) or Entry('')).fuzzy)
        built = (REPO / target(lang, path)).exists()
        rows.append((page_id(path), done, len(pieces), fuzzy, built))
    full = sum(d == n for _, d, n, _, _ in rows)
    print(f'{lang}: {full} of {len(rows)} pages fully translated')
    for i, d, n, fz, built in rows:
        if d:
            print(f'  {i:6} {d:3}/{n:<3} {"built" if built else "     "}{f"  {fz} fuzzy" if fz else ""}')
    tools = [e for e in entries.values() if e.ctxt == 'tool']
    print(f'  tool   {sum(1 for e in tools if e.msgstr and not e.fuzzy)}/{len(tools)}')


def learn(lang, i, file):
    """Pairs the texts of a page translated by hand with its source and puts them in the catalog."""
    path = next(p for p in pages() if page_id(p) == i)
    src, dst = read(path), Path(file).read_bytes().decode('utf-8').replace('\r\n', '\n')
    a, b = cut(src, every=True), cut(dst, every=True)
    pa, pb = [w for w, *_ in a], [w for w, *_ in b]
    if pa != pb:
        for k, (x, y) in enumerate(zip(pa + ['(end)'] * len(pb), pb + ['(end)'] * len(pa))):
            if x != y:
                sys.exit(f'{file}: the tags differ from {path.as_posix()} at text {k + 1}: {x} / {y}\n'
                         f'  source: {src[a[k][1]:a[k][2]][:80] if k < len(a) else ""}\n  yours:  {dst[b[k][1]:b[k][2]][:80] if k < len(b) else ""}')
    entries, home = catalog(lang)
    new = 0
    for (w, s0, s1), (_, d0, d1) in zip(a, b):
        msgid, msgstr = own(src[s0:s1], i), own(dst[d0:d1], i)
        if not (CYR.search(re.sub(r'<[^>]*>', '', msgid)) or w.endswith('@href')) or msgstr == msgid:
            continue
        e = entries.get((None, msgid))
        if e and e.msgstr and e.msgstr != msgstr and not e.fuzzy:
            entries[(i, msgid)] = Entry(msgid, msgstr, ctxt=i)       # another translation here: for this page only
            home[(i, msgid)] = group(i)
            print(f'  {i}: own translation for {msgid[:50]!r}')
            continue
        e = e or Entry(msgid)
        e.msgstr, e.fuzzy = msgstr, False
        entries[(None, msgid)] = e
        home.setdefault((None, msgid), group(i))
        new += 1
    files = {}
    for k, e in entries.items():
        files.setdefault(home.get(k, group(i)), []).append(e)
    for stem, es in files.items():
        write_po(I18N / lang / f'{stem}.po', es, lang, stem)
    update(lang)                                 # puts each text in its right file again
    print(f'{lang}: {new} texts learnt from {file}')


def mark(msgid):
    return hashlib.sha1(msgid.encode()).hexdigest()[:8]


def sheet(lang, ids, everything=False):
    """-> a work sheet: the texts of the pages that are not translated (or all), each under a line
    '=== <page> <n> <mark> ==='. Write the translation in place of the text and give the sheet to fill()."""
    T = translator(lang)
    out, seen = [], set()
    for path in pages():
        i = page_id(path)
        if i not in ids:
            continue
        n = 0
        for w, a, b, msgid in texts(path):
            if msgid in seen or (T(msgid, i) != msgid and not everything):
                continue
            if w.endswith('@href') and f'{SOURCE}.wikipedia' not in msgid and not everything:
                continue                         # a link that is already not Bulgarian
            seen.add(msgid)
            n += 1
            out.append(f'=== {i} {n} {mark(msgid)} ===\n{T(msgid, i) if everything else msgid}')
    if 'tool' in ids:                            # the strings of the print tool
        for n, msgid in enumerate(tool_strings(), 1):
            if everything or T(msgid, 'tool') == msgid:
                out.append(f'=== tool {n} {mark(msgid)} ===\n{T(msgid, "tool") if everything else msgid}')
    return '\n'.join(out) + '\n'


def fill(lang, file):
    """Reads a work sheet (see sheet) and puts its translations in the catalog. A line '=== EL3 4 1a2b3c4d own ==='
    keeps the translation for that page only (msgctxt)."""
    work = Path(file).read_text('utf-8').replace('\r\n', '\n')
    entries, home = catalog(lang)
    known = {}
    for path in pages():
        for w, a, b, msgid in texts(path):
            known.setdefault((page_id(path), mark(msgid)), msgid)
    known.update({('tool', mark(m)): m for m in tool_strings()})
    n = 0
    for i, _, m, flag, text in re.findall(r'^=== (\S+) (\d+) ([0-9a-f]{8})( own)? ===\n(.*?)(?=^=== |\Z)', work, re.S | re.M):
        msgid, text = known.get((i, m)), text.strip('\n')
        if msgid is None:
            print(f'  {i} {m}: no such text (the Bulgarian changed?)')
            continue
        if not text.strip() or text == msgid:
            continue
        ctxt = 'tool' if i == 'tool' else i if flag else None
        e = entries.get((ctxt, msgid)) or Entry(msgid, ctxt=ctxt)
        e.msgstr, e.fuzzy, e.previous = text, False, None
        entries[e.key] = e
        home.setdefault(e.key, 'common' if ctxt is None else 'tool' if ctxt == 'tool' else group(i))
        n += 1
    save(lang, entries, home)
    print(f'{lang}: {n} translations from {file}')


def save(lang, entries, home):
    """Writes the catalog back to its files, then update puts the files in order."""
    files = {}
    for k, e in entries.items():
        files.setdefault(home[k], []).append(e)
    for stem, es in files.items():
        write_po(I18N / lang / f'{stem}.po', es, lang, stem)
    update(lang)


# ---------------------------------------------------------------- tables

COLUMNS = ('page', 'n', 'id', 'scope', 'status')
SCOPES = {'all': 'the same text on every page', 'page': 'this page only', 'tool': 'the print panel'}
STATES = {'ok': 'checked', 'check': 'the Bulgarian changed: check it', 'new': 'not translated'}


def chosen(ids):
    """EL3 -> that page; EL -> the strand; all -> every page."""
    out = []
    for path in pages():
        i = page_id(path)
        if 'all' in ids or i in ids or (re.fullmatch(r'[A-Z]{2}\d+', i) and i[:2] in ids):
            out.append((i, path))
    return out


def export(lang, file, ids):
    """Writes a table (CSV, UTF-8) of the texts of the pages, in page order: the Bulgarian and the translation
    side by side, each text once. Open it in a spreadsheet, correct the last column, give it to import_."""
    entries = catalog(lang)[0]
    rows, seen = [], set()

    def row(i, n, msgid, ctxt):
        e = entries.get((ctxt, msgid)) if ctxt else None
        scope = 'tool' if ctxt == 'tool' else 'page' if e and e.msgstr else 'all'
        if scope == 'all':
            e = entries.get((None, msgid))
        status = 'new' if not (e and e.msgstr) else 'check' if e.fuzzy else 'ok'
        rows.append([i, n, mark(msgid), scope, status, msgid, e.msgstr if e else ''])

    for i, path in chosen(ids):
        n = 0
        for w, a, b, msgid in texts(path):
            if msgid in seen or (w.endswith('@href') and f'{SOURCE}.wikipedia' not in msgid):
                continue                         # once per table; a link that is not Bulgarian stays
            seen.add(msgid)
            n += 1
            row(i, n, msgid, i)
    if 'tool' in ids or 'all' in ids:
        for n, msgid in enumerate(tool_strings(), 1):
            row('tool', n, msgid, 'tool')
    with open(file, 'w', encoding='utf-8-sig', newline='') as f:     # the BOM tells Excel it is UTF-8
        w = csv.writer(f)
        w.writerow([*COLUMNS, SOURCE, lang])
        w.writerows(rows)
    n = len({r[0] for r in rows})
    print(f'{lang}: {len(rows)} texts of {n} page{"s" * (n != 1)} in {file}, '
          f'{sum(r[4] != "ok" for r in rows)} not checked')


def import_(lang, file):
    """Reads a table made by export and puts into the catalog each translation that is new or changed,
    or whose status was set to ok. scope: all = the text on every page, page = this page only."""
    entries, home = catalog(lang)
    known = {}
    for path in pages():
        for w, a, b, msgid in texts(path):
            known.setdefault((page_id(path), mark(msgid)), msgid)
    known.update({('tool', mark(m)): m for m in tool_strings()})
    text = Path(file).read_text('utf-8-sig')
    dialect = csv.Sniffer().sniff(text.split('\n', 1)[0], ',;\t')   # a spreadsheet may save with ; or tabs
    changed = 0
    for r in csv.DictReader(text.splitlines(keepends=True), dialect=dialect):
        i, m, new = (r.get('page') or '').strip(), (r.get('id') or '').strip(), (r.get(lang) or '').replace('\r\n', '\n')
        scope, status = (r.get('scope') or 'all').strip().lower(), (r.get('status') or '').strip().lower()
        msgid = known.get((i, m))
        if msgid is None and known.get((i, mark(r.get(SOURCE) or ''))):
            msgid = r[SOURCE]                    # a spreadsheet changed the id (1234e567 -> a number)
        if msgid is None:
            if i or m:
                print(f'  {i} {m}: no such text (the Bulgarian changed? export the page again)')
            continue
        if not new.strip():
            continue
        if scope not in SCOPES:
            print(f'  {i} {m}: scope must be one of {", ".join(SCOPES)}, not "{scope}"')
            continue
        ctxt = 'tool' if i == 'tool' else i if scope == 'page' else None
        e = entries.get((ctxt, msgid))
        if e and e.msgstr == new and not (e.fuzzy and status == 'ok'):
            continue                             # nothing changed
        if e is None:
            e = entries[(ctxt, msgid)] = Entry(msgid, ctxt=ctxt)
            home[e.key] = 'common' if ctxt is None else 'tool' if ctxt == 'tool' else group(i)
        e.msgstr, e.fuzzy, e.previous = new, False, None
        changed += 1
    save(lang, entries, home)
    print(f'{lang}: {changed} translations from {file}')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    cmd, *args = sys.argv[1:] or ['help']
    if cmd == 'update':
        update(args[0])
    elif cmd == 'build':
        build(args[0])
    elif cmd == 'status':
        status(args[0])
    elif cmd == 'learn':
        learn(*args)
        build(args[0])
    elif cmd == 'sheet':                         # sheet en EL3 EL4 [--all] > work.txt
        print(sheet(args[0], [a for a in args[1:] if a != '--all'], '--all' in args), end='')
    elif cmd == 'fill':
        fill(*args)
        build(args[0])
    elif cmd == 'export':                        # export en table.csv EL3 EL4 | EL | all | tool
        export(args[0], args[1], args[2:] or ['all'])
    elif cmd == 'import':
        import_(*args)
        build(args[0])
    elif cmd == 'new':
        update(args[0])
    else:
        print(__doc__)
