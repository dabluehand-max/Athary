#!/usr/bin/env python3
"""Page boxes and reading direction for the printer's file.
  python3 build/finish_pdf.py out/book1-pages-raw.pdf out/book1-pages.pdf"""
import pathlib, sys, pypdf
from pypdf.generic import RectangleObject, NameObject, DictionaryObject
MM = 72/25.4
src, dst = sys.argv[1:3]
w = pypdf.PdfWriter(clone_from=src)
for p in w.pages:
    W, H = float(p.mediabox.width), float(p.mediabox.height)
    p.bleedbox = RectangleObject([0, 0, W, H])
    p.trimbox = RectangleObject([3*MM, 3*MM, W-3*MM, H-3*MM])
w._root_object[NameObject('/ViewerPreferences')] = DictionaryObject({NameObject('/Direction'): NameObject('/R2L')})
TITLES = {'book1': 'I Stitch Life with Drawing and Poetry', 'book2': 'How Does the Saudi Move?', 'book3': 'The Third Step'}
w.add_metadata({'/Title': next((t for k, t in TITLES.items() if k in pathlib.Path(dst).name), ''), '/Author': 'Ahmad Haddad'})
w.write(dst)
print(len(w.pages), 'pages', 'multiple of 16' if len(w.pages) % 16 == 0 else 'NOT a multiple of 16')
