#!/usr/bin/env python3
"""Download the web-resolution artwork files (max ~1400 px) from the studio
site into assets/img/.  These are placeholders: print needs the originals."""
import json, pathlib, urllib.request, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DST = ROOT/'assets/img'; DST.mkdir(parents=True, exist_ok=True)
BASE = 'https://www.haddadstudio.com'
works = json.load(open(ROOT/'data/src/gallery.json'))['works']
got = 0
for w in works:
    out = DST/f"{w['id']}.webp"
    if out.exists(): continue
    url = w['image']['large']
    if url.startswith('/'): url = BASE + url
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        out.write_bytes(urllib.request.urlopen(req, timeout=60).read()); got += 1
    except Exception as e:
        print('FAILED', w['id'], url, e, file=sys.stderr)
print('downloaded', got, 'of', len(works), '| present', len(list(DST.glob('*.webp'))))
