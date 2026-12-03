#!/usr/bin/env python3
"""Direction sample: a handful of spreads (340x240 mm, one PDF page per spread)
showing the art-book treatment before the whole book is laid out."""
import json, html, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
P = {p['id']: p for p in json.load(open(ROOT/'data/poems.json'))}
NM = ROOT/'build/node_modules/@fontsource'
esc = html.escape
TITLEFONT = sys.argv[1] if len(sys.argv) > 1 else 'Aref Ruqaa'
def css(*names): return '\n'.join(f'<link rel="stylesheet" href="{(NM/n).as_uri()}">' for n in names)
def im(w): return (ROOT/'assets/plates'/f'{w}.jpg').as_uri()
def stitch(w, color='var(--blue)', sw=.38, dash='3.4 2.4'):
    return f'<svg class="stitch" width="{w}mm" height="1.4mm" viewBox="0 0 {w} 1.4"><line x1="0" y1=".7" x2="{w}" y2=".7" style="stroke:{color};stroke-width:{sw};stroke-dasharray:{dash};stroke-linecap:round"/></svg>'
def rows(pid, a, b):
    """flat list of ('line'|'gap', ar, en) for poem pid, rows a..b"""
    out = []
    for bi, bl in enumerate(P[pid]['blocks']):
        if bi: out.append(('gap', '', ''))
        if bl['type'] == 'sep': out.append(('gap', '', '')); continue
        for ar, en in zip(bl['ar'], bl['en']): out.append(('line', ar, en))
    return out[a:b]
def grid(rs, cls=''):
    h = ''
    for t, ar, en in rs:
        h += '<div class="g"></div>' if t == 'gap' else f'<div class="ln"><div class="en">{esc(en)}</div><div class="ar">{esc(ar)}</div></div>'
    return f'<div class="grid {cls}">{h}</div>'
def folio(n_r, n_l, run_ar='', run_en=''):
    AR = '٠١٢٣٤٥٦٧٨٩'; ar = ''.join(AR[int(c)] for c in str(n_r))
    return f'<div class="fo r"><b>{ar}</b> {run_ar}</div><div class="fo l"><b>{n_l}</b> {run_en}</div>'

S = []
# 1 — cover (front on the left, back on the right: the book opens from the right)
S.append(f'''<section class="sp cover">
 <div class="pg r blue"><div class="bk-ar">فأنا يا صديقتي أخيط الحياة<br>بالرسم والشعر</div><div class="bk-en">for I, my friend, stitch life<br>with drawing and poetry</div><div class="bk-pub">حداد استديو · HADDAD STUDIO</div></div>
 <div class="pg l"><img class="hand" src="{im('pens-051')}"><div class="cv-ar">أخيط الحياة<br>بالرسم والشعر</div><div class="cv-en">I Stitch Life with Drawing and Poetry</div><div class="cv-au">أحمد حداد <span>AHMAD HADDAD</span></div>
 <div class="spine">{''.join('<i></i>' for _ in range(13))}</div></div>
 <div class="tag">الغلاف · cover</div></section>''')
# 2 — epigraph over a full-spread drawing
S.append(f'''<section class="sp"><img class="abs" style="width:330mm;left:92mm;top:-42mm" src="{im('pens-054')}">
 <div class="epi"><div class="e-ar">فأنا يا صديقتي<br>أخيط الحياة<br>بالرسم والشعر</div><div class="e-en">for I, my friend,<br>stitch life<br>with drawing and poetry</div></div>
 <div class="capt l">ليل أزرق، ٢٠١٩ · Blue Night, 2019</div></section>''')
# 3 — chapter opener
S.append(f'''<section class="sp"><div class="pg r blue"><div class="ch-no">١</div><div class="ch-ar">هناك فراشة<br>في فمي</div><div class="ch-yr">٢٠١٧ — ٢٠١٩</div></div>
 <div class="pg l"><img class="abs" style="width:235mm;left:-62mm;top:52mm" src="{im('pens-052')}"><div class="ch-en">There Is a Butterfly<br>in My Mouth</div><div class="ch-yr en">2017 — 2019</div></div>
 <div class="thread" style="top:150mm">{stitch(340,'#fff')}</div><div class="thread" style="top:150mm;clip-path:inset(0 170mm 0 0)">{stitch(340)}</div></section>''')
# 4 — poem title spread
S.append(f'''<section class="sp"><div class="pg r"><img class="abs" style="height:262mm;left:-14mm;top:-10mm" src="{im('pens-034')}"></div>
 <div class="pg l"><div class="pt-ar" style="font-family:'{TITLEFONT}'">ضلوع</div><div class="pt-en">Ribs</div><div class="pt-st">{stitch(26)}</div><div class="pt-dt">أكتوبر ٢٠١٨ · OCTOBER 2018</div></div></section>''')
# 5, 6 — poem text
r = rows('55', 0, 999); cut = 28
S.append(f'''<section class="sp">{grid(r[:cut])}{folio(44, 45, 'ضلوع', 'Ribs')}</section>''')
S.append(f'''<section class="sp">{grid(r[cut:])}{folio(46, 47, 'ضلوع', 'Ribs')}</section>''')
S.append(f'''<section class="sp"><div class="pg r"><img class="abs" style="height:262mm;left:-10mm;top:-11mm" src="{im('pens-016')}"></div><div class="pg l"><img class="abs" style="height:250mm;left:-5mm;top:-5mm" src="{im('baseera-001')}"></div><div class="capt" style="left:176mm">هيكل، ٢٠١٩ · Skeleton, 2019</div><div class="capt" style="left:8mm;bottom:8mm">ريدباي، ٢٠١٩ · Redbuy, 2019</div></section>''')
# 7 — short poem reversed on blue
p = rows('680', 0, 99)
S.append(f'''<section class="sp"><div class="pg r blue"><div class="bl-t">الفنان يتسائل منزعجاً</div><div class="bl-ar">{''.join('<div class="g"></div>' if t=='gap' else f'<div>{esc(a)}</div>' for t,a,e in p)}</div>
 <div class="bl-en"><div class="bl-te">The Artist Wonders, Annoyed</div>{''.join('<div class="g"></div>' if t=='gap' else f'<div>{esc(e)}</div>' for t,a,e in p)}</div></div>
 <div class="pg l"><img class="abs" style="height:258mm;left:-48mm;top:-8mm" src="{im('pens-039')}"></div></section>''')
# 8 — one drawing across the whole opened book
S.append(f'''<section class="sp"><img class="abs" style="width:348mm;left:-4mm;top:-3mm" src="{im('pens-027')}"><div class="capt l" style="left:10mm;bottom:8mm">حلم، ٢٠١٩ · Dream, 2019</div></section>''')
# 9 — one line as an image
S.append(f'''<section class="sp"><img class="abs" style="width:356mm;left:-8mm;top:12mm" src="{im('pens-030')}">
 <div class="big r">في هذا الكوكب</div><div class="big l">مكان للدوائر</div><div class="big-en">on this planet there is room for circles</div></section>''')

CSS = '''
@page{ size:340mm 240mm; margin:0 }
:root{ --blue:#2733a6; --ink:#141414; --grey:#7c7c80; --lh:7mm }
*{ box-sizing:border-box } html,body{ margin:0; background:#fff }
body{ -webkit-print-color-adjust:exact; print-color-adjust:exact; color:var(--ink) }
.sp{ width:340mm; height:240mm; position:relative; overflow:hidden; break-after:page; background:#fff }
.sp::after{ content:''; position:absolute; left:170mm; top:0; bottom:0; border-left:.25mm solid rgba(0,0,0,.07) }
.pg{ position:absolute; top:0; width:170mm; height:240mm; overflow:hidden } .pg.r{ left:170mm } .pg.l{ left:0 }
.blue{ background:var(--blue); color:#fff }
.abs{ position:absolute; display:block; max-width:none }
.stitch{ display:block }
.thread{ position:absolute; left:0 }
.capt{ position:absolute; font:400 6.6pt 'IBM Plex Sans Arabic','IBM Plex Sans'; color:var(--grey); letter-spacing:.04em; left:17mm; bottom:11mm }
.tag{ position:absolute; display:none }
.fo{ position:absolute; bottom:11mm; font:400 7pt 'IBM Plex Sans Arabic','IBM Plex Sans'; color:var(--grey) } .fo b{ color:var(--ink); font-weight:500; margin:0 2mm }
.fo.r{ right:17mm; direction:rtl } .fo.l{ left:17mm }
/* cover */
.cover .hand{ position:absolute; width:118mm; left:26mm; top:-3mm }
.cv-ar{ position:absolute; right:22mm; left:14mm; bottom:48mm; font:700 36pt/1.4 'Aref Ruqaa'; color:var(--blue); direction:rtl; text-align:right }
.cv-en{ position:absolute; right:22mm; left:14mm; bottom:38mm; font:italic 400 12pt 'Crimson Pro'; color:var(--ink); text-align:right }
.cv-au{ position:absolute; right:22mm; bottom:17mm; font:400 12pt 'Amiri'; direction:rtl } .cv-au span{ font:400 6.6pt 'IBM Plex Sans'; letter-spacing:.24em; margin-inline-start:3mm; color:#444 }
.spine{ position:absolute; right:0; top:14mm; bottom:14mm; width:7mm; display:flex; flex-direction:column; justify-content:space-between }
.spine i{ display:block; height:.55mm; width:7mm; background:var(--blue); border-radius:1mm }
.bk-ar{ position:absolute; left:22mm; right:22mm; top:92mm; font:400 17pt/1.9 'Amiri'; direction:rtl; text-align:center }
.bk-en{ position:absolute; left:22mm; right:22mm; top:122mm; font:italic 400 11pt/1.6 'Crimson Pro'; text-align:center; opacity:.8 }
.bk-pub{ position:absolute; left:0; right:0; bottom:17mm; text-align:center; font:400 6.6pt 'IBM Plex Sans Arabic','IBM Plex Sans'; letter-spacing:.2em; opacity:.85 }
/* epigraph */
.epi{ position:absolute; left:17mm; top:132mm; width:120mm }
.e-ar{ font:700 27pt/1.55 'Aref Ruqaa'; direction:rtl; text-align:left }
.e-en{ font:italic 400 12pt/1.5 'Crimson Pro'; color:var(--blue); margin-top:6mm }
/* chapter */
.ch-no{ position:absolute; right:14mm; top:-6mm; font:700 190pt/1 'Amiri'; direction:rtl }
.ch-ar{ position:absolute; right:17mm; top:84mm; font:700 42pt/1.4 'Aref Ruqaa'; direction:rtl; text-align:right }
.ch-yr{ position:absolute; right:17mm; top:160mm; font:400 9pt 'IBM Plex Sans Arabic'; letter-spacing:.1em; direction:rtl }
.ch-yr.en{ right:auto; left:17mm; top:160mm; direction:ltr; font-family:'IBM Plex Sans'; color:var(--blue); font-size:7.6pt; letter-spacing:.2em }
.ch-en{ position:absolute; left:17mm; top:22mm; font:italic 400 25pt/1.2 'Crimson Pro'; color:var(--blue) }
/* poem title */
.pt-ar{ position:absolute; left:0; right:0; top:44mm; text-align:center; font-size:128pt; line-height:1.25; direction:rtl; color:var(--blue) }
.pt-en{ position:absolute; left:0; right:0; top:128mm; text-align:center; font:italic 400 19pt 'Crimson Pro' }
.pt-st{ position:absolute; left:72mm; top:146mm }
.pt-dt{ position:absolute; left:0; right:0; bottom:26mm; text-align:center; font:400 6.8pt 'IBM Plex Sans Arabic','IBM Plex Sans'; letter-spacing:.14em; color:var(--grey) }
/* poem text: every Arabic line faces its English line */
.grid{ position:absolute; top:21mm; left:17mm; width:306mm }
.ln{ display:grid; grid-template-columns:132mm 42mm 132mm; min-height:var(--lh) }
.ln .en{ grid-column:1; font:400 10.9pt/var(--lh) 'Crimson Pro'; color:var(--blue) }
.ln .ar{ grid-column:3; font:400 12.9pt/var(--lh) 'Amiri'; direction:rtl; text-align:right }
.g{ height:5.5mm }
/* blue poem */
.bl-t{ position:absolute; right:17mm; top:18mm; font:700 24pt/1.4 'Aref Ruqaa'; direction:rtl }
.bl-ar{ position:absolute; right:17mm; top:42mm; font:400 15pt/8.6mm 'Amiri'; direction:rtl; text-align:right }
.bl-en{ position:absolute; left:21mm; bottom:20mm; font:400 9.8pt/5.3mm 'Crimson Pro'; opacity:.82 } .bl-en .g{ height:3mm }
.bl-te{ font:italic 400 11pt 'Crimson Pro'; margin-bottom:3mm; opacity:1 }
/* big line */
.big{ position:absolute; top:16mm; font:700 62pt/1.3 'Aref Ruqaa'; direction:rtl; white-space:nowrap; color:var(--ink) }
.big.r{ right:17mm } .big.l{ left:17mm; top:46mm }
.big-en{ position:absolute; left:17mm; top:84mm; font:italic 400 13pt 'Crimson Pro'; color:var(--blue) }
'''
doc = f'''<!doctype html><html lang="ar"><head><meta charset="utf-8"><title>sample</title>
{css('amiri/400.css','amiri/700.css','crimson-pro/400.css','crimson-pro/400-italic.css','ibm-plex-sans/400.css','ibm-plex-sans/500.css','ibm-plex-sans-arabic/400.css','ibm-plex-sans-arabic/500.css','aref-ruqaa/400.css','aref-ruqaa/700.css','reem-kufi/700.css')}
<style>{CSS}</style></head><body><div id="book">{''.join(S)}</div></body></html>'''
(ROOT/'out/sample.html').write_text(doc)
print('spreads', len(S))
