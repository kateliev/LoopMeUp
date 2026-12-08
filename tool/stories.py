# encoding: utf-8
"""Adds the history page (and an optional guide page) to a card, after its front and back.

    from stories import *
    story('EL9', 'Заглавие', 'подзаглавие', 'lead', ['paragraph', ...],
          [('1844', 'Вашингтон', 'what happened'), ...],             # the dates column
          ('Морзова азбука', 'bg', 108421), box=('Думата', 'text'))  # link: Wikipedia title, language, page id
    guide('ST3', 'Заглавие', 'подзаглавие', '<html of the boxes>')      # one more argument = one more page

The pages stand between the marks <!-- STORY --> and <!-- /STORY --> (GUIDE the same) in card-<ID>.html.
Each call OVERWRITES what is between its marks. The HTML is the source after that, as with cards.py.
Needs reportlab for the QR code.
"""
import re
from pathlib import Path

from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel

from cards import R, STRANDS


def qr(url):
    q = QRCode(None, QRErrorCorrectLevel.M)       # None = the smallest version that fits
    q.addData(url)
    q.make()
    n = q.getModuleCount()
    path = ''.join(f'M{x} {y}h1v1h-1z' for y in range(n) for x in range(n) if q.isDark(y, x))
    return f'<svg class="qr" viewBox="0 0 {n} {n}" shape-rendering="crispEdges" role="img" aria-label="QR код"><path d="{path}"/></svg>'


def put(id, mark, kind, title, sub, bodies, style=''):
    S = id[:2]
    f = R / S / id / f'card-{id}.html'
    s = f.read_bytes().decode('utf-8').replace('\r\n', '\n')
    page = ''.join(f'''<article class="sheet {mark.lower()}"{style}>
  <header>
    <div class="badge">{id}</div>
    <div class="title">
      <div class="crumb">Електроника&nbsp;/&nbsp;<b>{S} · {STRANDS[S]}</b>&nbsp;/&nbsp;<b>{id}</b>&nbsp;/&nbsp;{kind}</div>
      <h1>{title}</h1>
      <div class="sub">{sub}</div>
    </div>
  </header>

{body}
  <footer>
    <span>Електроника · карта {id} · {kind}</span>
    <span>v0.1 · Vassil Kateliev · CC&nbsp;BY-NC-SA&nbsp;4.0</span>
  </footer>
</article>
''' for body in bodies)
    page = f'<!-- {mark} -->\n{page}<!-- /{mark} -->\n\n'
    s = re.sub(rf'<!-- {mark} -->.*?<!-- /{mark} -->\n\n', '', s, flags=re.S)
    at = s.index('<!-- STORY -->') if mark == 'GUIDE' and '<!-- STORY -->' in s else s.rindex('</body>')
    f.write_text(s[:at] + page + s[at:], 'utf-8', newline='\n')


def story(id, title, sub, lead, text, dates, link, box=None, wide='', fit=1):
    """wide: HTML under the text, inside its box (a small table). fit: below 1 = smaller letters."""
    name, lang, page = link
    url = f'{lang}.wikipedia.org/?curid={page}'
    chars = len(re.sub('<[^>]+>', '', lead * 2 + ''.join(text) + wide)) + 60 * len(text)
    size = max(11, min(14, 12.5 * (1830 / chars) ** .5 * fit))      # fill the page: short texts get larger letters
    body = '  <section class="tale">\n    <div class="side">\n      <div class="box">\n        <div class="bar black">Кога и къде</div>\n        <dl>\n'
    for when, where, what in dates:
        body += f'          <dt>{when}<small>{where}</small></dt><dd>{what}</dd>\n'
    body += '        </dl>\n      </div>\n'
    if box:
        body += f'      <div class="box aside">\n        <div class="bar rules"><span>{box[0]}</span></div>\n        <p>{box[1]}</p>\n      </div>\n'
    body += f'''      <div class="box read">
        <div class="bar">Прочети още</div>
        <a href="https://{url}">{qr('https://' + url)}<b>{name}</b>Уикипедия{'' if lang == 'bg' else ', на английски'}<span class="url">{url.replace("/", "/<wbr>")}</span></a>
      </div>
    </div>
    <div class="box text">
      <div class="bar hatch"><span>Историята</span></div>
      <p class="lead">{lead}</p>
'''
    body += ''.join(f'      <p>{p}</p>\n' for p in text) + wide + '    </div>\n  </section>\n'
    put(id, 'STORY', 'история', title, sub, [body], f' style="--s:{size:.1f}pt"')


def guide(id, title, sub, *bodies):
    put(id, 'GUIDE', 'гид', title, sub, bodies)
