#!/usr/bin/env python3
"""Contact sheets of a spreads PDF, for checking a layout by eye.
  python3 build/contact.py out/book3-spreads.pdf out/cs/book3 [cols rows width]"""
import sys, subprocess, pathlib, tempfile
from PIL import Image, ImageDraw
pdf, prefix = sys.argv[1], sys.argv[2]
cols, rows, width = (int(x) for x in (sys.argv[3:6] + ['4', '6', '440'][len(sys.argv)-3:]))
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['pdftoppm', '-jpeg', '-scale-to-x', str(width), '-scale-to-y', '-1', pdf, f'{d}/p'], check=True)
    files = sorted(pathlib.Path(d).glob('p-*.jpg'))
    per = cols*rows
    for s in range(0, len(files), per):
        ims = [Image.open(f) for f in files[s:s+per]]
        h = max(i.height for i in ims)
        sheet = Image.new('RGB', (cols*(width+6)+6, rows*(h+18)+6), (90, 90, 90)); dr = ImageDraw.Draw(sheet)
        for i, m in enumerate(ims):
            x = 6+(i % cols)*(width+6); y = 6+(i//cols)*(h+18)
            sheet.paste(m, (x, y)); dr.text((x+2, y+h+2), f'pdf {s+i+1} · spread {s+i-1} · pp {2*(s+i-1)}–{2*(s+i-1)+1}', fill=(255, 255, 255))
        out = f'{prefix}_{s//per+1}.jpg'; sheet.save(out, quality=80); print(out, len(ims))
