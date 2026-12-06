#!/usr/bin/env python3
"""The engine of the books, and the whole layout of Book 1.
One <section> per opened spread: 340 x 240 mm trim, 3 mm bleed.
The book opens from the right: the right-hand page of a spread is read first and carries
the even number; Arabic sits on it, English faces it on the left.

  python3 build/build.py            -> out/book1-view.html, -print.html, -pages.html, out/book1.json
  node build/render.cjs out/book1-view.html  out/book1-spreads.pdf
  node build/render.cjs out/book1-pages.html out/book1-pages-raw.pdf
  python3 build/finish_pdf.py out/book1-pages-raw.pdf out/book1-pages.pdf
Books 2 and 3 (book2.py, book3.py) import this module for its builders and its writer.
"""
import json, html, pathlib, re, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matter as M

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT/'out'; OUT.mkdir(exist_ok=True)
POEMS = {p['id']: p for p in json.load(open(ROOT/'data/poems.json'))}
GAL = json.load(open(ROOT/'data/src/gallery.json'))
WORKS = {w['id']: w for w in GAL['works']}
NM = ROOT/'build/node_modules/@fontsource'
SCREEN = '--screen' in sys.argv          # lighter images, for a PDF that travels by phone
PLATES = ROOT/'assets'/('plates_screen' if SCREEN else 'plates')
if SCREEN:
    PLATES.mkdir(exist_ok=True)
    for f in sorted((ROOT/'assets/plates').glob('*.jpg')):
        g = PLATES/f.name
        if not g.exists() or g.stat().st_mtime < f.stat().st_mtime:
            t = Image.open(f); t.thumbnail((1000, 1000), Image.LANCZOS); t.save(g, quality=80, optimize=True)
esc = html.escape
ARD = '٠١٢٣٤٥٦٧٨٩'
def ard(n): return ''.join(ARD[int(c)] if c.isdigit() else c for c in str(n))
MONTHS_AR = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
MONTHS_EN = ['January','February','March','April','May','June','July','August','September','October','November','December']
def en_fmt(s): return re.sub(r'_(.+?)_', r'<i>\1</i>', esc(s))
def im(w): return (PLATES/f'{w}.jpg').as_uri()
def stitch(w, color='var(--blue)', sw=.38, dash='3.4 2.4'):
    return (f'<svg class="stitch" width="{w}mm" height="1.4mm" viewBox="0 0 {w} 1.4"><line x1="0" y1=".7" x2="{w}" y2=".7" '
            f'style="stroke:{color};stroke-width:{sw};stroke-dasharray:{dash};stroke-linecap:round"/></svg>')

# ---------------------------------------------------------------- plates: where the ink sits
def plate_meta():
    cache = OUT/('plates_screen.json' if SCREEN else 'plates.json')
    meta = json.load(open(cache)) if cache.exists() else {}
    changed = False
    for f in sorted(PLATES.glob('*.jpg')):
        key = f.stem; stamp = f.stat().st_mtime_ns
        if meta.get(key, {}).get('stamp') == stamp: continue
        img = Image.open(f); w, h = img.size
        a = np.asarray(img.convert('L').resize((max(1, w//4), max(1, h//4))), dtype=float)
        edge = np.concatenate([a[:6].ravel(), a[-6:].ravel(), a[:, :6].ravel(), a[:, -6:].ravel()])
        white = float((edge > 240).mean()) > .8
        box = [0, 0, 1, 1]
        if white:
            m = a < 222
            cols = np.where(m.mean(axis=0) > .006)[0]; rws = np.where(m.mean(axis=1) > .006)[0]
            if len(cols) and len(rws):
                box = [cols[0]/a.shape[1], rws[0]/a.shape[0], (cols[-1]+1)/a.shape[1], (rws[-1]+1)/a.shape[0]]
        meta[key] = {'w': w, 'h': h, 'white': white, 'box': [round(float(v), 4) for v in box], 'stamp': stamp}
        changed = True
    if changed: json.dump(meta, open(cache, 'w'))
    return meta
META = plate_meta()

PAGE = (0, 0, 170, 240); SPREAD = (0, 0, 340, 240)
def place(wid, box=PAGE, mode=None, k=1.06, ax=.5, ay=.5, cls=''):
    """<img> sized and positioned (mm) so the drawing fills `box`.
    mode 'ink': the inked area just overflows the box (k > 1 pushes it past the edges);
    mode 'cover': the whole sheet covers the box plus bleed."""
    m = META[wid]; o = FIT.get(wid, {})
    if 'style' in o and box == PAGE: return f'<img class="abs {cls}" style="{o["style"]}" src="{im(wid)}">'
    mode = o.get('mode', mode) or ('ink' if m['white'] else 'cover')
    k = o.get('k', k); ax = o.get('ax', ax); ay = o.get('ay', ay)
    ratio = m['w']/m['h']; bx, by, bw, bh = box
    if mode == 'cover':
        bx, by, bw, bh = bx-3, by-3, bw+6, bh+6; x0, y0, x1, y1 = 0, 0, 1, 1
        W = max(bw, bh*ratio)*max(k, 1) if k != 1.06 else max(bw, bh*ratio)
    else:
        x0, y0, x1, y1 = m['box']
        W = min(bw/(x1-x0), bh/(y1-y0)*ratio)*k
    H = W/ratio
    left = bx + (bw-(x1-x0)*W)*ax - x0*W
    top = by + (bh-(y1-y0)*H)*ay - y0*H
    return f'<img class="abs {cls}" style="width:{W:.1f}mm;left:{left:.1f}mm;top:{top:.1f}mm" src="{im(wid)}">'

# per-work adjustments after looking at the proofs (k = size, ax/ay = where the ink is anchored 0..1)
FIT = {
    'pens-034': {'style': 'height:262mm;left:-14mm;top:-10mm'},
    'pens-016': {'style': 'height:262mm;left:-10mm;top:-11mm'},
    'baseera-001': {'style': 'height:250mm;left:-5mm;top:-5mm'},
    'pens-039': {'style': 'height:258mm;left:-48mm;top:-8mm'},
}
FIT.update(M.FIT)

# ---------------------------------------------------------------- text rows and their measured heights
LH, GAP, SEP = 7.0, 5.5, 14.0
def poem_rows(pid):
    p = POEMS[pid]; rows = []
    for bi, b in enumerate(p['blocks']):
        t = b['type']
        if t == 'sep': rows.append({'t': 'sep'}); continue
        if bi and rows and rows[-1]['t'] != 'sep': rows.append({'t': 'gap'})
        cls = {'lines': 'line', 'para': 'para', 'note': 'note', 'date': 'date'}[t]
        for ar, en in zip(b['ar'], b['en']):
            rows.append({'t': cls, 'ar': esc(ar), 'en': en_fmt(en)})
            if t == 'para': rows.append({'t': 'gap'})
    while rows and rows[-1]['t'] == 'gap': rows.pop()
    for i, r in enumerate(rows): r['k'] = f'{pid}:{i}'
    return rows
def essay_rows(key, ar, en):
    rows = []
    for a, e in zip(ar, en): rows += [{'t': 'para', 'ar': esc(a), 'en': esc(e)}, {'t': 'gap'}]
    rows.pop()
    for i, r in enumerate(rows): r['k'] = f'{key}:{i}'
    return rows
def row_html(r):
    if r['t'] == 'gap': return '<div class="g"></div>'
    if r['t'] == 'sep': return f'<div class="sepr"><span>{stitch(11)}</span><span></span><span>{stitch(11, "var(--ink)")}</span></div>'
    return f'<div class="ln {r["t"]}" data-k="{r["k"]}"><div class="en" lang="en">{r["en"]}</div><div class="ar">{r["ar"]}</div></div>'
SHIFT = {}      # text key -> how far (mm) its Arabic and English blocks move in from the outer margin
def set_shift(key, rows):
    def one(ws):
        ws = sorted(ws)
        if not ws or ws[-1] > 128: return 0                       # a text with lines that wrap keeps the full measure
        typical = ws[int(len(ws)*.8)]
        return round(max(0, min((170-typical)/2 - 17, 131 - ws[-1], 42)), 1)
    SHIFT[key] = (one([r['wa'] for r in rows if r['t'] == 'line']), one([r['we'] for r in rows if r['t'] == 'line']))
def grid(rows, key=None):
    sa, se = SHIFT.get(key, (0, 0))
    return f'<div class="grid" style="--sa:{sa}mm;--se:{se}mm">' + ''.join(row_html(r) for r in rows) + '</div>'

def measure(R):
    """heights (and natural widths) of every row, taken in the browser with the real fonts"""
    doc = head('measure', 'view') + ''.join(grid(rows, key).replace('class="grid"', 'class="grid" data-m="1"') for key, rows in R.items()) + '</body></html>'
    (OUT/'measure.html').write_text(doc)
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
          f"await p.goto('{(OUT/'measure.html').as_uri()}');await p.evaluate(()=>document.fonts.ready);"
          "const r=await p.evaluate(()=>Object.fromEntries([...document.querySelectorAll('[data-k]')].map(e=>{const w=c=>{const r=document.createRange();r.selectNodeContents(e.querySelector(c));return r.getBoundingClientRect().width*25.4/96};return [e.dataset.k,[e.getBoundingClientRect().height*25.4/96,w('.ar'),w('.en')]]})));"
          "console.log(JSON.stringify(r));await b.close()})()")
    res = subprocess.run(['node', '-e', js], capture_output=True, text=True, cwd=ROOT/'build')
    if res.returncode: sys.exit(res.stderr)
    hs = json.loads(res.stdout)
    for rows in R.values():
        for r in rows:
            if r['t'] in ('gap', 'sep'): r['h'] = GAP if r['t'] == 'gap' else SEP
            else: r['h'], r['wa'], r['we'] = (round(v, 2) for v in hs[r['k']])

CAP, CAPMAX = 189.0, 197.5
def adjust(rows, i, j):
    n = len(rows)
    if rows[j]['t'] in ('gap', 'sep') or rows[j-1]['t'] in ('gap', 'sep'): return j
    if rows[j]['t'] != 'line': return j
    s = j
    while s > i and rows[s-1]['t'] == 'line': s -= 1
    e = j
    while e < n and rows[e]['t'] == 'line': e += 1
    k, r, total = j-s, e-j, e-s
    if s > i:
        if total <= 4: return s
        if k <= 3 and total <= 9: return s
        if k == 1: return s
    if r == 1 and k >= 3: return j-1
    return j
def break_rows(rows, cap):
    pages, i, n = [], 0, len(rows)
    while i < n:
        while i < n and rows[i]['t'] == 'gap': i += 1
        if i >= n: break
        used, j = 0, i
        while j < n and used + rows[j]['h'] <= cap + .2: used += rows[j]['h']; j += 1
        if j == i: j = i+1
        rest = sum(r['h'] for r in rows[j:])
        if j < n and used + rest <= CAPMAX and all(r['t'] in ('gap', 'date', 'line') for r in rows[j:]) and len(rows)-j <= 3: j = n
        if j < n: j = adjust(rows, i, j)
        end = j
        while end > i and rows[end-1]['t'] in ('gap', 'sep'): end -= 1
        pages.append(rows[i:end]); i = j
    return pages
def paginate(rows):
    pages = break_rows(rows, CAP)
    if len(pages) > 1:
        c = CAP - LH/2
        while c > CAP*.45:
            p = break_rows(rows, c)
            if len(p) != len(pages): break
            pages = p; c -= LH/2
    return pages

# ---------------------------------------------------------------- spread builders
ROWSPREAD = {}  # row key -> (spread index, 'l' | 'r' page of its English)
S = []          # {'h': html or fn(ctx), 'works': [(id, 'r'|'l'|'x')], 'a': anchor, 'fo': (ar, en) running feet or None}
def add(h, works=(), a=None, fo=None): S.append({'h': h, 'works': list(works), 'a': a, 'fo': fo})
def capt(wid, side):
    w = WORKS[wid]; t = w.get('title') or {}
    if not t.get('ar'): return ''
    y = w.get('year')
    return f'<div class="capt {side}">{esc(t["ar"])}{"، "+ard(y) if y else ""} · {esc(t["en"])}{", "+str(y) if y else ""}</div>'
def tsize(t, big=(128, 96, 72, 54, 42)):
    n = len(re.sub(r'[ً-ْ\s]', '', t))
    return big[0] if n <= 4 else big[1] if n <= 7 else big[2] if n <= 12 else big[3] if n <= 18 else big[4]
def datestr(p):
    y, m = int(p['date'][:4]), int(p['date'][5:7])
    return f'{MONTHS_AR[m-1]} {ard(y)} · {MONTHS_EN[m-1].upper()} {y}'
def title_block(ar, en, date, side, blue=False):
    return (f'<div class="pg {side} {"blue" if blue else ""}"><div class="tt"><div class="tt-ar" style="font-size:{tsize(ar)}pt">{esc(ar)}</div>'
            f'<div class="tt-en">{esc(en)}</div>{stitch(26, "#fff" if blue else "var(--blue)")}</div><div class="pt-dt">{date}</div></div>')

def unit(key, title_ar, title_en, date, rows, cfg):
    """title spread, text spreads, then the extra spreads of one text"""
    w = cfg.get('w'); mode = cfg.get('mode'); a = 'text:'+key
    if mode is None and w: mode = 'TS' if META[w]['w']/META[w]['h'] > 1.18 else 'T'
    fo = (esc(title_ar), esc(title_en))
    if mode == 'blue':                                   # short poem, reversed on blue, facing its drawing
        ar = ''.join('<div class="g"></div>' if r['t'] != 'line' else f'<div>{r["ar"]}</div>' for r in rows)
        en = ''.join('<div class="g"></div>' if r['t'] != 'line' else f'<div>{r["en"]}</div>' for r in rows)
        add(f'<div class="pg r blue"><div class="bl-t">{esc(title_ar)}</div><div class="bl-ar">{ar}</div>'
            f'<div class="bl-en"><div class="bl-te">{esc(title_en)}</div>{en}</div><div class="bl-dt">{date}</div></div>'
            f'<div class="pg l">{place(w)}</div>{capt(w, "l")}', [(w, 'l')], a)
        for r in rows:
            if 'k' in r: ROWSPREAD[r['k']] = (len(S)-1, 'r')
    else:
        if mode == 'T':
            side = cfg.get('side', 'r'); other = 'l' if side == 'r' else 'r'
            add(f'<div class="pg {side}">{place(w)}</div>{title_block(title_ar, title_en, date, other, cfg.get("blue", False))}{"" if cfg.get("nocap") else capt(w, side)}', [(w, side)], a)
        elif mode == 'TS':
            sz = tsize(title_ar, (84, 70, 58, 46, 38))
            add(f'{place(w, (0, 52, 340, 188), ay=1)}<div class="ts-ar" style="font-size:{sz}pt">{esc(title_ar)}</div>'
                f'<div class="ts-en">{esc(title_en)}<span>{date}</span></div>{capt(w, "l")}', [(w, 'x')], a)
        elif mode == 'small':
            add(f'{title_block(title_ar, title_en, date, "r")}<div class="pg l"><img class="abs" style="{cfg["style"]}" src="{im(w)}"></div>', [(w, 'l')], a)
        for pg in paginate(rows):
            for r in pg:
                if 'k' in r: ROWSPREAD[r['k']] = (len(S), 'l')
            add(grid(pg, key), fo=fo)
    for ex in cfg.get('extras', []): extra(ex)

def extra(ex):
    kind = ex[0]
    if kind == 'img2':                                   # two drawings, one per page
        _, r, l = ex
        add(f'<div class="pg r">{place(r)}</div><div class="pg l">{place(l)}</div>{capt(r, "r")}{capt(l, "l")}', [(r, 'r'), (l, 'l')])
    elif kind == 'spread':                               # one drawing across the opened book
        _, w = ex[:2]; o = ex[2] if len(ex) > 2 else {}
        add(f'{place(w, SPREAD, **o)}{capt(w, "l")}', [(w, 'x')])
    elif kind == 'line':                                 # a line set large on blue, facing a drawing
        _, w, ar, en = ex
        add(f'<div class="pg r blue"><div class="bq-ar">{ar}</div><div class="bq-en">{en}</div></div><div class="pg l">{place(w)}</div>{capt(w, "l")}', [(w, 'l')])
    elif kind == 'flood':                                # a line alone on a spread of blue
        _, ar, en = ex
        add(f'<div class="pg r blue"></div><div class="pg l blue"></div><div class="fl-ar">{ar}</div><div class="fl-en">{en}</div>')
    elif kind == 'over':                                 # a line set large over a drawing that crosses the spread
        _, w, style, ar_r, ar_l, en = ex
        add(f'<img class="abs" style="{style}" src="{im(w)}"><div class="big r">{ar_r}</div><div class="big l">{ar_l}</div><div class="big-en">{en}</div>', [(w, 'x')])

def chapter(no, c):
    lat = lambda t: re.sub(r"[A-Za-z][A-Za-z0-9:.'’ é-]*[A-Za-z]", lambda m: f'<bdi dir="ltr">{m.group(0)}</bdi>', t)
    notes_ar = ''.join(f'<div><b>{y}</b><span>{lat(t)}</span></div>' for y, t in c['notes_ar'])
    notes_en = ''.join(f'<div><b>{y}</b><span>{t}</span></div>' for y, t in c['notes_en'])
    add(f'<div class="pg r blue"><div class="ch-no">{ard(no)}</div><div class="ch-ar">{c["ar"]}</div><div class="ch-yr">{c["yr_ar"]}</div><div class="ch-nt">{notes_ar}</div></div>'
        f'<div class="pg l">{place(c["w"]) if "style" in FIT.get(c["w"], {}) else place(c["w"], (0, 92, 170, 151), k=1.0, ay=1)}<div class="ch-en">{c["en"]}</div><div class="ch-yr en">{c["yr_en"]}</div><div class="ch-nt en">{notes_en}</div></div>'
        f'<div class="thread" style="top:150mm">{stitch(340, "#fff")}</div><div class="thread" style="top:150mm;clip-path:inset(0 170mm 0 0)">{stitch(340)}</div>',
        [(c['w'], 'l')], f'ch:{no}')

# ---------------------------------------------------------------- document
EXTRA_CSS = ''   # a later book adds its own rules on top of the shared sheet
def css_links(*names): return '\n'.join(f'<link rel="stylesheet" href="{(NM/n).as_uri()}">' for n in names)
def head(title, mode):
    b = '0mm' if mode == 'view' else '3mm'
    size = {'view': '340mm 240mm', 'print': '346mm 246mm', 'pages': '176mm 246mm'}[mode]
    gut = ".sp::after{content:'';position:absolute;left:170mm;top:0;bottom:0;border-left:.25mm solid rgba(0,0,0,.07)}" if mode == 'view' else ''
    return (f'<!doctype html><html lang="ar"><head><meta charset="utf-8"><title>{title}</title>'
            + css_links('amiri/400.css', 'amiri/700.css', 'amiri/400-italic.css', 'crimson-pro/400.css', 'crimson-pro/400-italic.css', 'crimson-pro/600.css',
                        'ibm-plex-sans/400.css', 'ibm-plex-sans/500.css', 'ibm-plex-sans-arabic/400.css', 'ibm-plex-sans-arabic/500.css',
                        'aref-ruqaa/400.css', 'aref-ruqaa/700.css')
            + f'<style>@page{{size:{size};margin:0}}\n:root{{--b:{b}}}\n{(ROOT/"build/book1.css").read_text()}\n{EXTRA_CSS}\n{gut}</style></head><body class="{mode}">')

def build():
    # rows for every text, measured once in the browser
    essays = M.essays(GAL)
    R = {pid: poem_rows(pid) for pid in POEMS}
    for key, e in essays.items(): R[key] = essay_rows(key, e['ar'], e['en'])
    measure(R)                                           # natural widths
    for key, rows in R.items(): set_shift(key, rows)
    measure(R)                                           # heights once each text has its measure

    M.front(add, place, im, stitch, capt)
    for key in ('1175', 'pen'):
        if key == '1175':
            p = POEMS[key]; unit(key, p['title_ar'], p['title_en'], datestr(p), R[key], M.TEXT[key])
        else:
            e = essays[key]; unit(key, e['title_ar'], e['title_en'], e['date'], R[key], M.TEXT[key])
    for no, c in enumerate(M.CHAPTERS, 1):
        chapter(no, c)
        for pid in c['poems']:
            p = POEMS[pid]; unit(pid, p['title_ar'], p['title_en'], datestr(p), R[pid], M.TEXT[pid])
    n_body = len(S)
    M.back(add, place, im, stitch, capt, POEMS, WORKS, META, GAL, ard, esc, datestr)

    order = ['1175', 'pen'] + [p for c in M.CHAPTERS for p in c['poems']]
    def find(rx):
        rx = re.compile(rx)
        for key in order:
            for r in R[key]:
                if 'en' in r and rx.search(re.sub(r'<[^>]+>', '', html.unescape(r['en']))) and r['k'] in ROWSPREAD:
                    i, side = ROWSPREAD[r['k']]; return 2*i + (1 if side == 'l' else 0)
        return None
    ctx = write('book1', 'أخيط الحياة بالرسم والشعر', M.cover(im), {'find': find})
    if ctx:
        info = json.load(open(OUT/'book1.json'))
        info['text_spreads'] = {pid: sum(1 for s in S if s['fo'] and s['fo'][0] == esc(POEMS[pid]['title_ar'])) for pid in POEMS}
        json.dump(info, open(OUT/'book1.json', 'w'), ensure_ascii=False, indent=1)
        print('pen drawings not placed:', ' '.join(sorted(k for k in META if k.startswith('pens-') and k not in ctx['work'])))

def write(name, title, cover_html, extra=None):
    """number the pages, resolve the spreads that need page numbers, and write the reading copy,
    the printer's spreads and the printer's single pages.
    Spread i carries pages 2i (right) and 2i+1 (left); the first right page is the inside cover."""
    ctx = {'anchor': {}, 'work': {}, 'S': S, 'ard': ard, **(extra or {})}
    for i, s in enumerate(S):
        if s['a']: ctx['anchor'][s['a']] = 2*i
        for wid, side in s['works']:
            ctx['work'].setdefault(wid, []).append({'r': str(2*i), 'l': str(2*i+1), 'x': f'{2*i}–{2*i+1}'}[side])
    body = []
    for i, s in enumerate(S):
        h = s['h'](ctx) if callable(s['h']) else s['h']
        if s['fo']:
            h += (f'<div class="fo r"><b>{ard(2*i)}</b> {s["fo"][0]}</div><div class="fo l"><b>{2*i+1}</b> {s["fo"][1]}</div>')
        body.append(f'<section class="sheet" data-i="{i}"><div class="sp">{h}</div></section>')
    cover = f'<section class="sheet cover"><div class="sp">{cover_html}</div></section>'
    if SCREEN:
        (OUT/f'{name}-screen.html').write_text(head(title, 'view') + cover + ''.join(body) + '</body></html>')
        print('screen copy written'); return None
    for mode in ('view', 'print'):
        doc = head(title, mode) + (cover if mode == 'view' else '') + ''.join(body) + '</body></html>'
        (OUT/f'{name}-{mode}.html').write_text(doc)
    # single pages for the printer, in reading order: right page of each spread, then left; inside covers left out
    singles = []
    for i, b in enumerate(body):
        for side in ('r', 'l'):
            if (i == 0 and side == 'r') or (i == len(body)-1 and side == 'l'): continue
            singles.append(b.replace('class="sheet"', f'class="sheet half {side}"', 1))
    (OUT/f'{name}-pages.html').write_text(head(title, 'pages') + ''.join(singles) + '</body></html>')
    pages = 2*(len(S)-1)
    json.dump({'spreads': len(S), 'pages': pages, 'signatures_of_16': pages/16, 'anchors': ctx['anchor'], 'works': ctx['work']},
              open(OUT/f'{name}.json', 'w'), ensure_ascii=False, indent=1)
    print(f'spreads {len(S)}  pages {pages}  ({pages/16:.2f} signatures of 16)')
    return ctx

if __name__ == '__main__':
    build()
