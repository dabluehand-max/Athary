#!/usr/bin/env python3
"""Prose that runs over many pages.  The browser sets each section in columns one page
wide; python reads the column every word landed in and writes the pages, splitting a
paragraph where the column broke.  Arabic and English are flowed separately and meet
again at the start of every section."""
import html, json, pathlib, re, subprocess
from collections import defaultdict
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT/'out'
GAP = 30  # mm between measuring columns
WORD = lambda e: e   # hook: what a book does to one escaped word (reference marks, for instance)
FILL = {}             # (name, lang, section) -> height in mm of every page, from the last run

def toks(h):
    """inline html with <b>/<i> -> [(word, bold, italic, glued to the word before)]"""
    out = []; b = i = 0; glue = False
    for part in re.split(r'(</?[bi]>)', h or ''):
        if not part: continue
        if part in ('<b>', '</b>', '<i>', '</i>'):
            if part == '<b>': b += 1
            elif part == '</b>': b = max(0, b-1)
            elif part == '<i>': i += 1
            else: i = max(0, i-1)
            continue
        lead = part[0].isspace(); trail = part[-1].isspace()
        for n, w in enumerate(part.split()):
            out.append((w, bool(b), bool(i), glue and not lead if n == 0 else False))
        glue = not trail if part.split() else (glue and not lead)
    if out: out[0] = (*out[0][:3], False)
    return out

def render(T, spans=False):
    out = []; cur = (False, False)
    def tags(st, close): return (('</i>' if st[1] else '') + ('</b>' if st[0] else '')) if close else (('<b>' if st[0] else '') + ('<i>' if st[1] else ''))
    for k, (w, b, i, glue) in enumerate(T):
        sp = '' if (glue or k == 0) else ' '
        if (b, i) != cur: out.append(tags(cur, True) + sp + tags((b, i), False)); cur = (b, i)
        else: out.append(sp)
        e = WORD(html.escape(w, quote=False))
        out.append(f'<span class="w">{e}</span>' if spans else e)
    out.append(tags(cur, True))
    return ''.join(out)

def block_html(b, spans=False, part=None, cont=False, split=False):
    """one block, whole (for measuring) or one of its pieces (for a page)"""
    if b['t'] == 'raw': return f'<div class="b raw {b.get("cls", "")}">{b["html"]}</div>'
    T = b['T'] if part is None else b['T'][part[0]:part[1]]
    cls = f'b {b["t"]} {b.get("cls", "")}' + (' cont' if cont else '') + (' split' if split else '')
    mk = f'<span class="mk">{b["mk"]}</span>' if b.get('mk') and not cont else ''
    return f'<div class="{cls}"{b.get("attr", "")}>{mk}{render(T, spans)}</div>'

def _run(doc_path, js):
    code = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
            f"await p.goto('{doc_path.as_uri()}');await p.evaluate(()=>document.fonts.ready);"
            f"const r=await p.evaluate({js});console.log(JSON.stringify(r));await b.close()}})()")
    res = subprocess.run(['node', '-e', code], capture_output=True, text=True, cwd=ROOT/'build')
    if res.returncode: raise SystemExit(res.stderr)
    return json.loads(res.stdout)

def flow(sections, lang, head, W, H, name='flow', styles=None):
    """sections: {key: [block]} with block = {'t': 'p'|'h3'|'li'|'bq'|'raw', 'html': ..., 'mk': marker, 'cls': ...}
    -> {key: [page html]}; every block gets b['page'] = index of the page it starts on (within its section).
    styles: {key: css} set on that section alone (a type size, for copyfitting)"""
    styles = styles or {}
    for blocks in sections.values():
        for b in blocks:
            if b['t'] != 'raw': b['T'] = toks(b['html'])
    for key in sections: sections[key] = [b for b in sections[key] if b['t'] == 'raw' or b['T']]
    doc = head + ''.join(
        f'<div class="flow {lang}" data-s="{html.escape(str(key))}" style="width:{W}mm;height:{H}mm;column-width:{W}mm;column-gap:{GAP}mm;column-fill:auto;margin-bottom:12mm;{styles.get(key, "")}">'
        + ''.join(block_html(b, spans=True) for b in blocks) + '</div>' for key, blocks in sections.items()) + '</body></html>'
    f = OUT/f'{name}-{lang}-measure.html'; f.write_text(doc)
    js = ("()=>[...document.querySelectorAll('.flow')].map(f=>{const R=f.getBoundingClientRect();const rtl=getComputedStyle(f).direction==='rtl';"
          f"const step={W+GAP}*96/25.4;const col=r=>Math.floor(((rtl?R.right-r.right:r.left-R.left)+3)/step);"
          "return [...f.querySelectorAll(':scope>.b')].map(b=>{const ws=b.querySelectorAll('span.w');"
          "return ws.length?[...ws].map(s=>col(s.getClientRects()[0])):col(b.getBoundingClientRect())})})")
    cols = _run(f, js)
    res = {}
    for (key, blocks), C in zip(sections.items(), cols):
        pages = defaultdict(list)
        for b, c in zip(blocks, C):
            if b['t'] == 'raw': b['page'] = c; pages[c].append(block_html(b)); continue
            runs = []
            for k, col in enumerate(c):
                if runs and runs[-1][0] == col: runs[-1][2] = k+1
                else: runs.append([col, k, k+1])
            b['page'] = runs[0][0]
            for n, (col, a, z) in enumerate(runs):
                pages[col].append(block_html(b, part=(a, z), cont=n > 0, split=n < len(runs)-1))
        n = max(pages)+1 if pages else 0
        res[key] = [''.join(pages.get(i, [])) for i in range(n)]
    # check: no rebuilt page may be taller than the text block
    doc = head + ''.join(f'<div class="pgflow {lang}" data-s="{html.escape(str(key))}:{i}" style="width:{W}mm;margin-bottom:8mm;{styles.get(key, "")}">{p}</div>'
                         for key, pp in res.items() for i, p in enumerate(pp)) + '</body></html>'
    f = OUT/f'{name}-{lang}-check.html'; f.write_text(doc)
    hs = _run(f, "()=>[...document.querySelectorAll('.pgflow')].map(e=>[e.dataset.s,e.getBoundingClientRect().height*25.4/96])")
    for key in res: FILL[name, lang.split()[0], str(key)] = []
    for k, h in hs: FILL[name, lang.split()[0], k.rsplit(':', 1)[0]].append(round(h, 1))
    over = [(k, round(h, 1)) for k, h in hs if h > H + .8]
    if over: print(f'  {lang}: pages taller than {H} mm:', over)
    return res
