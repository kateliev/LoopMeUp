# encoding: utf-8
"""Prints cards to PDF with headless Edge and checks them: one page for each sheet, all ink inside the margins.

    python tool/print_check.py EL1 TI3        or no names = all cards, the contents and the parts list

PDFs and PNGs (all pages side by side) go to tool/out/ (not in git). Look at the PNGs:
the check does not see a label that sits on a wire. Needs pypdfium2 and Pillow, and internet for the fonts.
"""
import subprocess
import sys
from pathlib import Path

import pypdfium2
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
CARDS, OUT = HERE.parent / 'cards', HERE / 'out'
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

OUT.mkdir(exist_ok=True)
names = sys.argv[1:] or [p.parent.name for p in sorted(CARDS.glob('*/*/card-*.html'))] + ['index', 'parts']
bad = 0
for name in names:
    page = CARDS / 'index.html' if name == 'index' else HERE.parent / 'kit/parts.html' if name == 'parts' else CARDS / name[:2] / name / f'card-{name}.html'
    pdf = OUT / f'{name}.pdf'
    pdf.unlink(missing_ok=True)
    for attempt in range(3):            # Edge sometimes exits without writing the file
        subprocess.run([EDGE, '--headless=new', '--disable-gpu', f'--user-data-dir={OUT / "edge"}', '--virtual-time-budget=8000',
                        '--no-pdf-header-footer', f'--print-to-pdf={pdf}', page.as_uri()], capture_output=True, timeout=90)
        if pdf.exists():
            break
    doc = pypdfium2.PdfDocument(pdf)
    sheets = page.read_text('utf-8').count('<article class="sheet')
    notes = [] if len(doc) == sheets else [f'{len(doc)} pages, not {sheets}']
    images = []
    for k, sheet in enumerate(doc, 1):
        image = sheet.render(scale=1.5).to_pil().convert('RGB')
        images.append(image)
        box = ImageOps.invert(image.convert('L')).getbbox()
        if box:
            left, top, right, bottom = (round(v / 1.5 * .3528) for v in box)
            if left < 9 or top < 8 or right > 201 or bottom > 288:      # ink at the top = the page before is too long
                notes.append(f'side {k}: ink from {left} to {right} mm across, {top} to {bottom} mm down')
    both = Image.new('RGB', (sum(i.width + 12 for i in images), images[0].height), '#888')
    x = 0
    for image in images:
        both.paste(image, (x, 0))
        x += image.width + 12
    both.save(OUT / f'{name}.png')
    bad += bool(notes)
    print(name, '; '.join(notes) or 'ok')
sys.exit(bool(bad))
