#!/usr/bin/env python3
"""Book 2, «كيف يتحرك السعودي؟» / How Does the Saudi Move?: the agal study in full, the
study of the Saudi man's beauty, and the works that came out of both.

  python3 build/prep_study.py       -> data/book2/*.json (once, or when the sources change)
  python3 build/book2.py            -> out/book2-view.html, -print.html, -pages.html, out/book2.json
  node build/render.cjs out/book2-view.html  out/book2-spreads.pdf
  node build/render.cjs out/book2-pages.html out/book2-pages-raw.pdf
  python3 build/finish_pdf.py out/book2-pages-raw.pdf out/book2-pages.pdf
"""
import copy, glob, json, pathlib, re, sys
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build as B
import flow as F
import book3 as B3
from build import add, place, im, stitch, esc, ard, META, WORKS, GAL, S, ROOT, OUT
from book3 import crop, fit, page, journal, lat, size_ar
from PIL import Image

B.EXTRA_CSS = (ROOT/'build/book3.css').read_text() + (ROOT/'build/book2.css').read_text()
TITLE_AR, TITLE_EN = 'كيف يتحرك السعودي؟', 'How Does the Saudi Move?'
SUB_AR, SUB_EN = 'الزي التقليدي وأثره على الحركة والسلوك: «العقال» أنموذجًا', 'Traditional dress and its effect on movement and behaviour: the agal as a case'
D2 = ROOT/'data/book2'
TW, TH = 124, 185            # text block, mm
strip = lambda s: re.sub(r'<[^>]+>', '', s)
nomark = lambda s: re.sub(r'\s*\[\d+\]', '', s)

# ---------------------------------------------------------------- the agal study: Arabic blocks and their English
Q = json.load(open(D2/'iqal.json'))
QD = {b['id']: b for b in Q}
E = {}
for f in sorted(glob.glob(str(D2/'en/iqal_*.tsv'))):
    for l in open(f).read().strip('\n').split('\n'):
        i, e = l.split('\t'); E[i] = e
# one wording for one term across the translated chunks, and one way of writing the part titles
for i, a, b in [('q0205', 'places devoid of decency', 'places empty of honour'),
                ('q0245', 'Hidden Meanings — the Symbolic and Behavioural Axis', 'Hidden meanings — the symbolic and behavioural axis'),
                ('q0274', 'the Head That Was Replaced', 'the head that was replaced'),
                ('q0299', 'The Agal in Culture — Poetry, Media and Cinema', 'The agal in culture — poetry, media and cinema'),
                ('q0564', '<b>Naks al-agal:</b>', '<b>Naks al-agal (lowering the agal):</b>')]:
    assert a in E[i], i; E[i] = E[i].replace(a, b)
# what belongs to the web version only
WEB_AR = 'هذه هي النسخة النصية الكاملة. يرافقها على موقع حداد استديو نسخة غنية بالصور والمقاطع والكتب داخل النص. '
WEB_EN = 'This is the full text version. Alongside it, on the Haddad Studio website, there is a version rich with images, clips and books inside the text. '
assert WEB_AR in QD['q0007']['ar'] and WEB_EN in E['q0007']
QD['q0007']['ar'] = QD['q0007']['ar'].replace(WEB_AR, '').replace('كيف تُقرأ هذه النسخة', 'كيف يُقرأ هذا البحث')
E['q0007'] = E['q0007'].replace(WEB_EN, '').replace('How to read this version', 'How to read this research')
for b in Q:                                              # a reference mark hangs on the word before it
    b['ar'] = re.sub(r'\s+(\[\d+\])', r'\1', b['ar'])
for i in E: E[i] = re.sub(r'\s+(\[\d+\])', r'\1', E[i])

def refmarks(e):
    """[12] -> a small raised number; [4][5] -> 4, 5"""
    e = re.sub(r'\]\[', ', ', e)
    return re.sub(r'\[(\d+(?:[,،–-]\s*\d+)*)\]', r'<sup>\1</sup>', e)
F.WORD = refmarks

def blk(t, h, mk='', cls='', **kw): return {'t': t, 'html': h, 'mk': mk, 'cls': cls, **kw}
def text_blocks(lang, part=None, ids=None):
    """flow blocks of one part (or of the listed ids) in one language"""
    out = []
    for b in Q:
        if (ids is None and b['part'] != part) or (ids is not None and b['id'] not in ids): continue
        if b['t'] in ('h2', 'table', 'fig', 'diagram') or b.get('ref'): continue
        h = b['ar'] if lang == 'ar' else E[b['id']]
        t = b['t']; cls = ''; mk = ''
        if b['id'] == 'q0005': continue                 # the main question stands alone on its own spread
        if b['id'] == 'q0006':                           # the sub-questions, one to a line
            lead, *items = re.split(r'\s+-\s+', h)
            out.append(blk('p', lead, id=b['id']))
            out += [blk('li', x, mk='—') for x in items]
            continue
        if t == 'li': mk = (ard(b['n']) if lang == 'ar' else str(b['n'])) if b.get('n') else '—'
        if t == 'p' and re.match(r'<b>(سؤال مفتوح|Open question)', h): cls = 'oq'
        if b['id'] == 'q0009': cls = 'bism'
        out.append(blk(t, h, mk, cls, id=b['id']))
    if out and out[0]['t'] == 'p' and 'bism' not in out[0]['cls']: out[0]['cls'] += ' first'
    return out

HEAD = None
def fitted(SA, SE, name, lang_ar='ar tx', lang_en='en tx', base=(11.6, 10.0), lead=(6.6, 5.14)):
    """Arabic and English of every section on the same number of pages.  Each section is set as the
    book is set and in a few near settings: the type a tenth of a point or more smaller or larger, or
    the page one line deeper or shallower.  The pair that ends on the same page with the least change
    wins; a last page of two or three lines counts against a pair.
    -> {key: (Arabic pages, English pages, Arabic blocks, Arabic style, English style)}"""
    global HEAD
    HEAD = HEAD or B.head('flow', 'view')
    def run(S, lang, z0, l0):
        n = round(TH/l0); deep, shallow = round(TH/(n+1) - .004, 2), round(TH/(n-1) - .004, 2)
        C = {}                                           # style -> cost
        for d in (0, -.1, -.2, -.3, -.4, .1, .2, .3): C[f'font-size:{z0+d:.1f}pt'] = abs(d)/z0
        for l in (deep, shallow):
            for d in (0, -.2, .2): C[f'font-size:{z0+d:.1f}pt;--lh:{l}mm'] = .02 + abs(d)/z0
        X = {(k, c): copy.deepcopy(v) for k, v in S.items() for c in C}
        P = F.flow(X, lang, HEAD, TW, TH, name, styles={kc: kc[1] for kc in X})
        last = lambda k, c: F.FILL[name, lang.split()[0], str((k, c))][-1]
        return C, X, P, last
    CA, XA, PA, lastA = run(SA, lang_ar, base[0], lead[0]); CE, XE, PE, lastE = run(SE, lang_en, base[1], lead[1])
    out = {}
    for k in SA:
        best = None
        for ca in CA:
            for ce in CE:
                a, e = PA[k, ca], PE[k, ce]
                cost = (CA[ca] + CE[ce] + 1.0*(len(a) != len(e)) + .05*(len(a) > 1 and lastA(k, ca) < 3.5*lead[0]) + .05*(len(e) > 1 and lastE(k, ce) < 3.5*lead[1]))
                if best is None or cost < best[0] - 1e-9: best = (cost, ca, ce)
        _, ca, ce = best
        out[k] = (PA[k, ca], PE[k, ce], XA[k, ca], ca, ce, lastA(k, ca), lastE(k, ce))
    return out

def text_spread(a, e, cls='', za=None, ze=None):
    sa = f' style="{za}"' if za else ''; se = f' style="{ze}"' if ze else ''
    return (f'<div class="pg r"><div class="tb tx ar {cls}"{sa}>{a}</div></div>'
            f'<div class="pg l"><div class="tb tx en {cls}"{se}>{e}</div></div>')
def compose(fit, fo, inserts=(), cls=''):
    """the text spreads of one section; an insert follows the spread on which its anchor starts"""
    PA, PE, blocks_ar, za, ze = fit[:5]
    n = max(len(PA), len(PE)); pg = {b['id']: b['page'] for b in blocks_ar if b.get('id')}
    after = defaultdict(list)
    for anchor, fn in inserts: after[min(pg.get(anchor, n-1), n-1)].append(fn)
    for i in range(n):
        add(text_spread(PA[i] if i < len(PA) else '', PE[i] if i < len(PE) else '', cls, za, ze), fo=fo)
        for fn in after[i]: fn()

# ---------------------------------------------------------------- images
def derived(name, src, box, wp):
    """a drawing photographed in its sketchbook -> the drawing alone on white, as a plate of its own"""
    f = ROOT/'assets/plates'/f'{name}.jpg'
    if not f.exists():
        import prep_images as PI
        g = Image.open(ROOT/'assets/img'/f'{src}.webp').convert('RGB'); w, h = g.size
        PI.paper_white(g.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h))), wp).save(f, quality=92, subsampling=0)
    if name not in META: META.update(B.plate_meta())
    return name
J = lambda n: journal('ya-ibn-ammi-' + n)
FIGCAP = {}                                              # photograph -> (ar, en), as the artist captioned it
for b in Q:
    if b['t'] == 'fig':
        n = b['src'].split('/')[-1].replace('.webp', '').replace('ya-ibn-ammi-', '')
        cut = lambda s: re.sub(r'\s*(من أرشيف الفنان|From the artist[’\']s archive)\.?\s*$', '', s).strip()
        FIGCAP[n] = (cut(b['ar']), cut(E[b['id']]))
def work_cap(wid):
    g = WORKS[wid]; t = g.get('title') or {}; m = g.get('medium') or {}; y = g.get('year'); sz = g.get('size')
    return ('، '.join(x for x in [t.get('ar', ''), ard(y) if y else '', m.get('ar', ''), size_ar(sz) if sz else ''] if x),
            ', '.join(x for x in [t.get('en', ''), str(y) if y else '', m.get('en', ''), sz or ''] if x))

# ---------------------------------------------------------------- the parts
COVER = ('b2-cover', 'identity-010', (.20, .045, .855, .99), .84)
ORD_EN = ['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen']
ART = {1: 'identity-001', 2: 'identity-012', 3: 'identity-006', 4: 'identity-010', 5: 'identity-002', 6: 'identity-011', 7: 'identity-003',
       8: 'identity-004', 9: 'identity-009', 10: 'identity-007', 11: 'identity-005', 12: 'J:detail', 13: 'identity-008'}
# one sentence of each part, set alone: (block, Arabic, English), both exactly as they stand in the text
PQ = {1: ('q0026', 'تعلمنا مبكرًا أن غطاء الرأس مقياس للمسافة بين الناس.', 'We learned early that the head covering is a measure of the distance between people.'),
      2: ('q0043', 'والطفل يتعلم، بضبط عقاله، أن يضبط حركته كلها.', 'And the child learns, by adjusting his agal, to adjust all of his movement.'),
      3: ('q0128', 'الرأس، عبر الثقافات، هو الصفحة التي يُكتب عليها الانتقال من حال إلى حال.', 'The head, across cultures, is the page on which the passage from one state to another is written.'),
      4: ('q0145', 'وأمشي أبطأ قليلًا، بهدف وبرزانة.', 'And I walk a little slower, with purpose and with composure.'),
      5: ('q0206', 'الهالة مقام انضباط، والعقال وصاية انضباط.', 'The halo is a station of discipline, and the agal is a guardianship of discipline.'),
      6: ('q0234', 'الوزن يبدأ من الرقبة قبل اليد.', 'Weight begins from the neck before the hand.'),
      7: ('q0264', 'في الاستراحة، وفي البر، وفي البيت، يُخلع العقال.', 'At the istiraha, out in the desert, and at home, the agal is taken off.'),
      8: ('q0292', 'هذه القطع صعدت اجتماعيًا، والغبانة التي كانت للأعيان نزلت إلى المتحف.', 'These pieces rose socially, and the ghabana, which was for the notables, went down to the museum.'),
      9: ('q0306', 'العقال في الشعر فعلٌ أخلاقي لا شيءٌ جمالي.', 'The agal in poetry is a moral act, not an aesthetic thing.'),
      10: ('q0327', 'السيخي ينسى عمامته، والسعودي لا ينسى عقاله.', 'The Sikh forgets his turban, and the Saudi does not forget his agal.'),
      11: ('q0360', 'الزي الموحد المستمر يصنع جسدًا موحدًا مستمرًا، والجسد يصنع الفكر.', 'Continuous uniform dress makes a continuous uniform body, and the body makes thought.'),
      12: ('q0378', 'الرؤوس في العمل تُقرأ من بعيد كخط واحد، والأقدام تُقرأ من قريب كبصمات مختلفة.', 'The heads in the work read from a distance as a single line, and the feet read from close up as different prints.'),
      13: ('q0437', 'ولهذا لا نتكلم عنه: ما يضبطنا لا نراه.', 'This is why we do not talk about it: what regulates us, we do not see.')}
for p, (i, a, e) in PQ.items(): assert a in strip(nomark(QD[i]['ar'])) and e in strip(nomark(E[i])), (p, i)

def titles(p):
    b = next(x for x in Q if x['t'] == 'h2' and x['part'] == p)
    ar = re.sub(r'^الجزء [^:]+:\s*', '', b['ar']); en = re.sub(r'^Part [^:]+:\s*', '', E[b['id']])
    ta, _, sa = ar.partition(' — '); te, _, se = en.partition(' — ')
    return ta, sa, te, se[:1].upper() + se[1:]
def tsize(t, sizes=(46, 40, 34, 29)):
    n = len(re.sub(r'[ً-ْ\s]', '', t)); return sizes[0] if n <= 10 else sizes[1] if n <= 17 else sizes[2] if n <= 25 else sizes[3]
def opener(p):
    ta, sa, te, se = titles(p); art = ART.get(p); works = []; cap = ''
    if art:
        if art.startswith('J:'): wid = J(art[2:]); ca, ce = FIGCAP[art[2:]]
        else: wid = art; ca, ce = work_cap(wid)
        left = page(wid, 'l'); works = [(wid, 'l')]
        if art == COVER[1]: left = crop(derived(*COVER), (0, 0, 170, 240), ay=.1, bleed=(3, 3, 0, 3))
        cap = f'<div class="p-cap"><span dir="rtl" style="text-align:left">{esc(ca)}</span><span>{esc(ce)}</span></div>'
        en = f'<div class="p-e"><div class="a">{esc(te)}</div>{f"<div class=s>{esc(se)}</div>" if se else ""}</div>'
    else:
        left = f'<div class="pg l blue"><div class="p-e" style="top:86mm"><div class="a" style="font-size:30pt">{esc(te)}</div></div></div>'; en = ''
    add(f'<div class="pg r blue"><div class="p-lab">PART {ORD_EN[p-1].upper()}</div><div class="ch-no">{ard(p)}</div>'
        f'<div class="p-t"><div class="a" style="font-size:{tsize(ta)}pt">{esc(ta)}</div>{f"<div class=s>{esc(sa)}</div>" if sa else ""}</div>'
        f'<div class="thread" style="top:150mm">{stitch(170, "#fff")}</div>{en}{cap}</div>' + left, works, a=f'part:{p}')
def pull(p):
    i, a, e = PQ[p]; n = len(a.split()); sz = 46 if n <= 6 else 40 if n <= 9 else 34
    ta, _, te, _ = titles(p)
    add(f'<div class="pg r blue"></div><div class="pg l blue"></div><div class="pq-ar" style="font-size:{sz}pt">{esc(a)}</div><div class="pq-en">{esc(e)}</div>'
        f'<div class="pq-src ar">{esc(ta)}</div><div class="pq-src en">{esc(te).upper()}</div>')

# ---------------------------------------------------------------- diagrams, redrawn
def cap2(i):
    e = re.sub(r"^Diagram:\s*", "", E[i])
    return f'<div class="dg-c ar">{esc(re.sub(r"^رسم توضيحي:\s*", "", QD[i]["ar"]))}</div><div class="dg-c en">{esc(e[:1].upper() + e[1:])}</div>'
def leader(y, x1, x2): return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/><circle cx="{x2}" cy="{y}" r=".9"/>'
def pieces():
    G = [('القطع الداخلية', 'UNDERGARMENTS', [('فنيلة', 'fanila'), ('سروال داخلي قصير', 'short inner sirwal'), ('سروال طويل', 'long sirwal')]),
         ('القطع الخارجية', 'OUTER PIECES', [('الثوب الأبيض', 'the white thobe', 1), ('الطاقية', 'the taqiyah'), ('الشماغ', 'the shemagh', 1), ('العقال', 'the agal', 1), ('جزمة أو صندل شرقي', 'shoes or sharqi sandals')]),
         ('الإكسسوارات', 'ACCESSORIES', [('ساعة', 'a watch'), ('خاتم', 'a ring'), ('سبحة', 'prayer beads'), ('قلم', 'a pen'), ('الكبك', 'the kabak')]),
         ('إضافات المناسبات', 'ADDITIONS FOR OCCASIONS', [('السديري', 'the sudairi'), ('الدقلة', 'the daqla'), ('البشت', 'the bisht')])]
    col = lambda k: ''.join(f'<div><h4>{g[k]}</h4>' + ''.join(f'<div class="{"k" if len(x) > 2 else ""}">{x[k]}</div>' for x in g[2]) + '</div>' for g in G)
    add(f'<div class="dg-h ar">قطع اللبس الرسمي السعودي</div><div class="pc ar">{col(0)}</div>'
        f'<div class="dg-h en">The pieces of Saudi formal dress</div><div class="pc en">{col(1)}</div>' + cap2('q0031'))
def layers():
    f = lambda x, y: f'{170 + .5*(x-420):.1f} {5 + .5*y:.1f}'
    svg = ('<svg class="abs" style="left:0;top:0;width:340mm;height:240mm" viewBox="0 0 340 240">'
           f'<ellipse cx="170" cy="130" rx="47.5" ry="57.5" fill="#ececec" stroke="#141414" stroke-width=".5"/>'
           f'<path d="M{f(300,205)} Q{f(420,70)} {f(540,205)} L{f(560,400)} L{f(520,400)} L{f(505,245)} Q{f(420,205)} {f(335,245)} L{f(320,400)} L{f(280,400)} Z" fill="#b3261e"/>'
           f'<path d="M{f(325,214)} Q{f(420,124)} {f(515,214)} L{f(515,232)} Q{f(420,204)} {f(325,232)} Z" fill="none" stroke="#fff" stroke-width=".7" stroke-dasharray="2.2 1.6"/>'
           '<ellipse cx="170" cy="89" rx="59" ry="10" fill="none" stroke="#141414" stroke-width="5.5"/><ellipse cx="170" cy="80" rx="57" ry="9.5" fill="none" stroke="#141414" stroke-width="5.5"/>'
           '<g stroke="#141414" stroke-width=".3" fill="#141414">' + leader(84, 254, 230) + leader(84, 86, 110) + leader(116, 254, 222) + leader(116, 86, 118)
           + leader(150, 254, 205) + leader(150, 86, 135) + leader(186, 254, 240) + leader(186, 86, 100) + '</g></svg>')
    L = [(78, '٤ — العقال', 'دائرتان سوداوان، تُوضع ولا تُربط', '4 — The agal', 'Two black circles, placed and not tied'),
         (110, '٢ — الطاقية', 'تمسك الشماغ من الانزلاق', '2 — The taqiyah', 'Keeps the shemagh from slipping'),
         (144, '١ — الرأس', '', '1 — The head', ''),
         (180, '٣ — الشماغ أو الغترة', 'يُشخَّص ويُرخى على الكتفين', '3 — The shemagh or the ghutra', 'Set into shape and let fall over the shoulders')]
    add(svg + '<div class="dg-h ar">طبقات الرأس في اللبس الرسمي السعودي</div><div class="dg-h en">The layers of the head in Saudi formal dress</div>'
        + ''.join(f'<div class="dg-l ar" style="top:{y}mm"><b>{a}</b><span>{s}</span></div><div class="dg-l en" style="top:{y}mm"><b>{e}</b><span>{t}</span></div>' for y, a, s, e, t in L) + cap2('q0034'))
def anatomy():
    svg = ('<svg class="abs" style="left:0;top:0;width:340mm;height:240mm" viewBox="0 0 340 240"><g transform="translate(170 116)">'
           '<path d="M-5 59 L-11 87 M5 59 L11 87" stroke="#141414" stroke-width="2.5"/><circle cx="-11" cy="90" r="4" fill="#b3261e"/><circle cx="11" cy="90" r="4" fill="#b3261e"/>'
           '<circle r="60" fill="none" stroke="#141414" stroke-width="8"/><circle r="48" fill="none" stroke="#141414" stroke-width="8"/>'
           '<circle r="60" fill="none" stroke="#fff" stroke-width=".7" stroke-dasharray="1.5 3.5" opacity=".6"/><circle r="48" fill="none" stroke="#fff" stroke-width=".7" stroke-dasharray="1.5 3.5" opacity=".6"/></g>'
           '<g stroke="#141414" stroke-width=".3" fill="#141414">' + leader(70, 254, 213) + leader(70, 86, 127) + leader(116, 254, 235) + leader(116, 86, 105)
           + leader(160, 254, 219) + leader(160, 86, 121) + leader(206, 254, 186) + leader(206, 86, 154) + '</g></svg>')
    L = [(64, 'البَرمتان', 'دائرتان متطابقتان متلاصقتان', 'The two coils', 'Two identical circles, pressed together'),
         (110, 'سماكة البرمة', '١ سم «السخيف»، ١٫٥ سم الوسط، ٢ سم الكبير', 'Thickness of the coil', '1 cm the “sakhif”, 1.5 cm the medium, 2 cm the large'),
         (154, 'المحيط', 'يقارب ١١٠ سم', 'Circumference', 'About 110 cm'),
         (200, 'التدليات الخلفية', 'السعودية غالبًا بلا تدليات، والإمارات بحبلين، وقطر قد تظهر بأربع مع «الكركوشة»', 'The cords at the back', 'Saudi Arabia mostly without cords, the Emirates with two, and Qatar may appear with four and the “karkousha”')]
    add(svg + '<div class="dg-h ar">تشريح العقال</div><div class="dg-h en">Anatomy of the agal</div>'
        + ''.join(f'<div class="dg-l ar" style="top:{y}mm"><b>{a}</b><span>{s}</span></div><div class="dg-l en" style="top:{y}mm"><b>{e}</b><span>{t}</span></div>' for y, a, s, e, t in L) + cap2('q0214'))
DIAGRAM = {'q0031': pieces, 'q0034': layers, 'q0214': anatomy}

TBL_T = {'qT1': ('أنواع اللباس عبر أربع ثقافات', 'Types of dress across four cultures'), 'qT2': ('أغطية الرأس: ما تقوله المقارنات مجتمعة', 'Head coverings: what the comparisons say together')}
def table(b):
    tid = b['tid']; no = int(tid[2:])
    def tbl(lang):
        rows = []
        for r, row in enumerate(b['rows']):
            tag = 'th' if r == 0 else 'td'
            rows.append('<tr>' + ''.join(f'<{tag}>{esc(nomark(cell if lang == "ar" else E[f"{tid}.{r}.{c}"]))}</{tag}>' for c, cell in enumerate(row)) + '</tr>')
        return f'<table class="tbl {"c2" if no == 1 else "r1"}">{"".join(rows)}</table>'
    add(f'<div class="pg r"><div class="tb-h"><i>جدول {ard(no)}</i>{TBL_T[tid][0]}</div>{tbl("ar")}</div>'
        f'<div class="pg l"><div class="tb-h"><i>TABLE {no}</i>{TBL_T[tid][1]}</div>{tbl("en")}</div>')

def photographs():
    """the installation, as the artist photographed it"""
    a, sf, h, g = J('ahmad'), J('small-figures'), J('heads'), J('studio-grid')
    cp = lambda n: FIGCAP[n]
    add(crop(a, (170, 0, 170, 240), bleed=(0, 3, 3, 3)) + crop(sf, (0, 0, 170, 240), bleed=(3, 3, 0, 3)), [(a, 'r'), (sf, 'l')], a='photos')
    caps_ar = [('الصفحة السابقة، يمينًا', cp('ahmad')[0]), ('الصفحة السابقة، يسارًا', cp('small-figures')[0]), ('أعلى', cp('heads')[0]), ('يسارًا', cp('studio-grid')[0])]
    caps_en = [('Previous spread, right', cp('ahmad')[1]), ('Previous spread, left', cp('small-figures')[1]), ('Above', cp('heads')[1]), ('This page', cp('studio-grid')[1])]
    add(crop(h, (0, 20, 340, 72), bleed=(3, 0, 3, 0)) + crop(g, (0, 104, 100, 136), bleed=(3, 0, 0, 3))
        + '<div class="dg-l ar" style="top:106mm;width:120mm">' + ''.join(f'<span style="margin-bottom:3mm"><i style="font:500 6.4pt IBM Plex Sans Arabic;color:var(--red);font-style:normal;display:block">{k}</i>{lat(esc(v))}</span>' for k, v in caps_ar) + '</div>'
        + '<div class="dg-l en" style="top:106mm;left:110mm;width:52mm">' + ''.join(f'<span style="margin-bottom:3mm"><i style="font:500 6pt IBM Plex Sans;letter-spacing:.14em;color:var(--red);font-style:normal;display:block">{k.upper()}</i>{esc(v)}</span>' for k, v in caps_en) + '</div>',
        [(h, 'x'), (g, 'l')])

def inserts(p):
    out = []; prev = None; figs = False
    for b in Q:
        if b['part'] != p: continue
        if b['t'] == 'diagram': out.append((prev, DIAGRAM[b['id']]))
        elif b['t'] == 'table': out.append((prev, lambda b=b: table(b)))
        elif b['t'] == 'fig' and not figs: figs = True; out.append((prev, photographs))
        elif b['t'] not in ('h2', 'fig'): prev = b['id']
    if p in PQ: out.append((PQ[p][0], lambda: pull(p)))
    return out

# ---------------------------------------------------------------- references and appendices
GROUPS_EN = {'النظرية: الجسد واللباس والإدراك': 'Theory: body, dress and cognition', 'المشي والحركة': 'Walking and movement', 'الرقص والأداء': 'Dance and performance',
             'تاريخ غطاء الرأس وأصول العقال': 'The history of head covering and the origins of the agal', 'السلطة والنظام والدين': 'Authority, order and religion',
             'الحجاز والشماغ الأحمر': 'Hijaz and the red shemagh', 'الثقافة والشعر والإعلام': 'Culture, poetry and media',
             'المقارنات العالمية والزي الموحد': 'World comparisons and uniform dress', 'الأقدام والقيافة': 'Feet and qiyafa'}
NOTE_REF_EN = ('<b>A note on the references:</b> The Arabic press references are cited by title and outlet, because their links change; the academic references are cited by '
               'name, journal and year. What I could not verify (such as [61], [62] and [80]) is marked where it occurs as an account. Sources [31] and [32] still need the '
               'exact titles of the two Qatari papers to be fixed before publication.')
def ref_blocks():
    out = []
    for b in Q:
        if b['part'] != 14 or b['t'] == 'h2' or int(b['id'][1:]) > 553: continue
        a = b['ar']
        if b['t'] == 'h3': out.append(blk('h2' if b['id'] == 'q0441' else 'h3', f'{a} <i>{E[b["id"]]}</i>'))
        elif re.fullmatch(r'<b>[^<]*</b>', a): out.append(blk('h3', f'{strip(a)} <i>{GROUPS_EN[strip(a)]}</i>'))
        elif re.match(r'\[\d+\]', a): m = re.match(r'\[(\d+)\]\s*', a); out.append(blk('li', a[m.end():], mk=m.group(1)))
        elif b['id'] == 'q0552': out += [blk('p', x) for x in a.split(' · ')]
        else: out += [blk('p', a), blk('p', NOTE_REF_EN)]
    return out
def references():
    R = {'refs': ref_blocks()}
    cols = F.flow(R, 'rf', HEAD, 58, TH, 'book2')['refs']
    X = ['right:24mm', 'right:90mm', 'left:90mm', 'left:24mm']
    for i in range(0, len(cols), 4):
        c = cols[i:i+4]
        add('<div class="pg r">' + ''.join(f'<div class="rfc rf" style="{X[k]}">{c[k]}</div>' for k in range(min(2, len(c)))) + '</div>'
            '<div class="pg l">' + ''.join(f'<div class="rfc rf" style="{X[k]}">{c[k]}</div>' for k in range(2, len(c))) + '</div>',
            fo=('المراجع', 'References'), a='refs' if i == 0 else None)

# ---------------------------------------------------------------- the second study: the limits of the Saudi man's beauty
JA = json.load(open(D2/'jamal_ar.json')); JE = json.load(open(D2/'jamal_en.json'))
JAD = {b['id']: b for b in JA}; JED = {b['id']: b for b in JE}
HEAD_AR = {1, 23, 32, 57, 113, 116, 119, 122}
def es_ar(lo, hi):
    out = []
    for b in JA:
        n = int(b['id'][2:]); txt = strip(b['ar']).strip()
        if not lo <= n <= hi or re.fullmatch(r'[ـ_\s]*', txt): continue
        out.append(blk('h3', re.sub(r'\s*:$', '', txt)) if n in HEAD_AR else blk('p', b['ar']))
    return out
def es_en(lo, hi, skip=(28,)):
    out = []
    for b in JE:
        n = int(b['id'][2:])
        if not lo <= n <= hi or n in skip: continue
        if b['t'] == 'h3': out.append(blk('h3', re.sub(r'\s*:$', '', strip(b['ar']))))
        else: out.append(blk(b['t'], b['ar'], mk=(str(b['n']) if b.get('n') else '—') if b['t'] == 'li' else ''))
    return out
GROUPS = [('j1', (1, 30), (1, 13)), ('j2', (32, 60), (14, 27)), ('j3', (76, 111), (49, 68)), ('j4', (113, 141), (69, 83))]
# what the respondents wrote, in the language each wrote it in
V1 = [('e', 'Eccentric with a colorful vibe'), ('e', 'responsible, neat, charismatic'),
      ('e', 'I am a person who wears whatever that makes me feel good about myself, regardless of what others think'),
      ('e', 'Usually I try to wear pieces that sets me apart from my peers. I try to wear clothes that show my identity. I wear a green scarf that express holiness'),
      ('e', 'I like to look like a boss'), ('a', 'اختياري للون الأسود في ملابسي “وهو الغالب” يعطي مكس من الأناقة والهيبة والغموض'),
      ('a', 'انا فنان و غامض شوية واهتم بنفسي بس مو مرة يعني نص اهتمام كدا عشان يبان اني مهتم بزيادة'), ('e', 'The silhouette and color harmony'),
      ('a', 'انا شخص جريء في مظهري ولبسي دائما اقول (dress like you are partying, and party like a rock star)'),
      ('a', 'عندي اكثر من اسلوب في اللبس، في بعض اللبس (اسلوب الروك، و بوهيمي، وكاجول وبعض الاحيان سمارت كاجوال) اسلوبي في اللبس لفت الانتباه، ابحث عن النتاسق بين الوان واسلوب اللبس مع تطعيمات من اجزاء من شخصيتي، يعني ممكن اكون لابس لبس بوهيمي يوحي الى شخص هادئ (حق يوجا وميديتيشن) لكن اكون لابس خاتم او سلسلة جماجم، يعكس لبس دائما الفنان اللي بداخلي (زي ما انقالت لي هذي الجملة قبل كدا “شكلك فنان”)'),
      ('a', 'مميز مختلف بشخصية واثقة'), ('a', 'سر'), ('a', 'انا لا يمكن وسفي'), ('e', 'Old school'), ('a', 'كول ونظيف'),
      ('a', 'اختياري للالوان والأكسسوارات واهتمامي بجسمي يخليني مره جذاب')]
V2 = [('e', 'Confident, not caring how people think of you'), ('a', 'ما اركز والله'), ('a', 'ياخي ايش تاكل لان مو طبيعي قد ايش انت جميل'), ('e', 'You are handsome'),
      ('a', 'وسيم'), ('a', 'ابتسامتك حلوة'), ('e', 'I love the shape of your head, being bald suits you'), ('a', 'قاللي ممكن اخذ صورتك؟'),
      ('e', 'Beautiful smile, dressing nicely, nice eyes, etc..'), ('a', 'لا'), ('e', 'That I have such pretty eyes'), ('e', 'Damn man.. You look so great bro'),
      ('a', 'ابتسامتي حلوة و دقني حلوة'), ('a', 'كان التعبير غالبا عن اسلوب اللبس، ما قد احد عبر لي عن وسامة شكلي'), ('a', 'انت خطير'), ('a', 'شخصيتك جذابة'), ('a', 'مره شكلك نظيف')]
for V, src in ((V1, 'ja0073'), (V2, 'ja0075')):
    for _, v in V: assert v in JAD[src]['ar'], v
V1_EN = [strip(JED[f'je{n:04d}']['ar']).strip('“”"').replace(' 😎🔥', '') for n in range(32, 48)]
V2_EN = [x.strip() for x in re.findall(r'“([^”]+)”', JED['je0048']['ar'].split('</b>')[1].replace('The compliments were often about my style; no one has ever commented on my physical handsomeness.', '“The compliments were often about my style; no one has ever commented on my physical handsomeness.”'))]
def lat2(t):
    """Latin inside an Arabic answer: a word stays in the line, a whole sentence takes a line of its own"""
    f = lambda m: f'<bdi dir="ltr"{" class=own" if len(m.group(0)) > 30 else ""}>{m.group(0)}</bdi>'
    return re.sub(r"\(?[A-Za-z][A-Za-z0-9 ,.'’&:;!?-]*[A-Za-z0-9]\)?", f, t)
def vsize(v): n = len(v); return 22 if n <= 22 else 17 if n <= 48 else 13 if n <= 95 else 10.5 if n <= 170 else 8.4
def voices(V, VEN, q_ar, q_en):
    def one(k, v):
        if k == 'e': return f'<div class="v e" style="font-size:{vsize(v)*.86:.1f}pt;line-height:1.5">{esc(v)}</div>'
        if len(v) <= 60: return f'<div class="v a" style="font-size:{vsize(v):.1f}pt;line-height:1.5">{lat2(esc(v))}</div>'
        return f'<div class="v a long" style="font-size:{13 if len(v) <= 110 else 11.4 if len(v) <= 200 else 9.8}pt">{lat2(esc(v))}</div>'
    orig = ''.join(one(k, v) for k, v in V)
    en = ''.join(f'<div class="v e" style="font-size:{vsize(v)*.86:.1f}pt;line-height:1.5">{esc(v)}</div>' for v in VEN)
    add(f'<div class="pg r blue"></div><div class="pg l blue"></div><div class="vx ar"><div class="q">{esc(q_ar)}</div>{orig}</div><div class="vx en"><div class="q">{esc(q_en)}</div>{en}</div>')
def survey():
    L = ['img_2810', 'img_2811-1'] + [f'img_28{n}' for n in range(12, 20)] + ['img_2820-1-1']
    cell = lambda x, wide=False: f'<img{" class=w" if wide else ""} src="{im(journal(x))}">'
    add(f'<div class="pg r"><div class="tb-h"><i>الاستبيان</i>النتائج كما خرجت من النموذج</div><div class="sv">{"".join(cell(x) for x in L[:6])}</div></div>'
        f'<div class="pg l"><div class="tb-h"><i>THE SURVEY</i>The results as the form gave them</div><div class="sv">{"".join(cell(x) for x in L[6:10])}{cell(L[10], True)}</div></div>')
KB = [l.split('\t') for l in open(D2/'chunks/kabirt.tsv').read().strip('\n').split('\n')]
KBE = dict(l.split('\t') for l in open(D2/'en/kabirt.tsv').read().strip('\n').split('\n'))
THANKS_EN = ['Thanks and appreciation to the management of Intermix, to the Visual Arts Commission and to Dr Noura Al-Shuqair for their help and their continued support.',
             'I would also like to thank the Fashion Commission and everyone who took part in the survey and in the private and group interviews.',
             'And first and last I thank my mother, may God keep her, for the love of beauty, joy and life that she sowed in me, even if it was in a slightly harsh way.']
def second_study():
    add('<div class="pg r blue"><div class="p-lab">THE SECOND STUDY</div><div class="p-t" style="top:70mm"><div class="a" style="font-size:44pt">حدود جمال<br>الرجل السعودي</div>'
        '<div class="s">بحث أُنجز في إقامة <bdi dir="ltr">Intermix</bdi>، ٢٠٢٤</div></div>'
        f'<div class="thread" style="top:150mm">{stitch(170, "#fff")}</div><div class="p-e ar"><div class="a">بس مين حدد ألوان وملابس الشارع؟!</div></div></div>'
        '<div class="pg l"><div class="ch-en" style="top:74mm;font-size:30pt">The Boundaries of Beauty<br>for the Saudi Man</div>'
        '<div class="ch-yr en3" style="top:108mm">A STUDY MADE AT THE INTERMIX RESIDENCY, 2024</div>'
        '<div class="p-e" style="color:var(--ink)"><div class="a">But who decided what colors and clothing were appropriate for the street?</div></div></div>', a='jamal')
    SA = {k: es_ar(*a) for k, a, e in GROUPS}; SE = {k: es_en(*e) for k, a, e in GROUPS}
    FIT = fitted(SA, SE, 'book2j', 'ar tx es', 'en tx es', base=(11.6, 10.8), lead=(6.6, 5.7))
    report(FIT)
    fo = ('حدود جمال الرجل السعودي', 'The Boundaries of Beauty for the Saudi Man')
    for k, a, e in GROUPS:
        compose(FIT[k], fo, cls='es')
        if k == 'j2':
            survey()
            q = JAD['ja0073']['ar']; q = q[:q.index('Eccentric')]
            voices(V1, V1_EN, q, strip(JED['je0030']['ar']) + ' ' + strip(JED['je0031']['ar']))
            q = JAD['ja0075']['ar']; q = q[:q.index('“Confident')]
            voices(V2, V2_EN, q, strip(JED['je0048']['ar'].split('</b>')[0]))
    # the work that came out of it: its name and the two sentences it starts from, then its statement and the thanks that close the study
    said = ['كل فلفل عشان تصير رجال', 'هذه الألوان مايلبسها الرجال']; said_en = ['Eat the chilli so you’ll be a man.', 'Men don’t wear colours like these.']
    k6 = next(x[2] for x in KB if x[0] == 'k0006'); assert all(x in k6 for x in said) and all(x.replace('’', "'") in KBE['k0006'] for x in said_en)
    add('<div class="pg r blue"></div><div class="pg l blue"></div><div class="mq-l ar">البيان الفني</div><div class="mq-l en">THE WORK</div>'
        + ''.join(f'<div class="kf-s ar" style="top:{44+n*22}mm"><i>«</i>{x}<i>»</i></div>' for n, x in enumerate(said))
        + ''.join(f'<div class="kf-s en" style="top:{46+n*13}mm">“{x}”</div>' for n, x in enumerate(said_en))
        + '<div class="kf-t ar">كبرت</div><div class="kf-t en">I Grew Up</div>', a='kabirt')
    body = [x for x in KB if int(x[0][1:]) >= 6 and int(x[0][1:]) <= 15]
    add('<div class="pg r blue"><div class="kb-t">كبرت</div><div class="kb-m">٢٠٢٤ · أقمشة، ألوان أكريلك، عرض أدائي، تركيب · ٢٫٣٠ × ٣ × ٢ م</div>'
        '<div class="kb-x">' + ''.join(f'<p>{esc(x[2])}</p>' for x in body) + '</div>'
        '<div class="kb-th">' + ' '.join(esc(strip(JAD[f"ja{n:04d}"]["ar"])) for n in (159, 160, 161)) + '</div></div>'
        '<div class="pg l"><div class="kb-te">I Grew Up</div><div class="kb-me">2024 · FABRICS, ACRYLIC PAINT, PERFORMANCE, INSTALLATION · 2.30 × 3 × 2 M</div>'
        '<div class="kb-xe">' + ''.join(f'<p>{esc(KBE[x[0]])}</p>' for x in body) + '</div>'
        '<div class="kb-th en">' + ' '.join(THANKS_EN) + '</div></div>')

# ---------------------------------------------------------------- front and back
RIGHTS_AR = '© أحمد حداد. جميع الحقوق محفوظة.<br>النصوص والأعمال للفنان.<br>الترجمة الإنجليزية مسودة أولى بانتظار مراجعته.<br>حداد استديو، حي جاكس، الرياض.<br>نسخة مراجعة.'
RIGHTS_EN = '© Ahmad Haddad. All rights reserved.<br>Texts and works by the artist.<br>The English translation is a first draft awaiting his review.<br>Haddad Studio, JAX District, Riyadh.<br>Review copy.'
def cover():
    c = derived(*COVER)
    return ('<div class="pg r blue"><div class="bk-ar">العقال لا يُغطي ولا يُدفئ ولا يُزيّن؛<br>يُثبّت.</div><div class="bk-en">The agal does not cover, does not warm<br>and does not adorn; it holds in place.</div>'
            '<div class="bk-pub">حداد استديو · HADDAD STUDIO</div></div>'
            f'<div class="pg l"><img class="abs fade" style="width:150mm;left:10mm;top:50mm" src="{im(c)}"><div class="cv-ar c2">{TITLE_AR}</div><div class="cv-en c2">{TITLE_EN}</div>'
            f'<div class="cv-au c2">أحمد حداد <span>AHMAD HADDAD</span></div><div class="spine">{"".join("<i></i>" for _ in range(13))}</div></div>')
def front():
    add(f'<div class="pg r blue"></div><div class="pg l"><div class="ht-ar">{TITLE_AR}</div><div class="ht-en" style="top:164mm">{TITLE_EN}</div></div>')
    w = J('installation'); ca, ce = FIGCAP['installation']
    add(crop(w, (170, 0, 170, 240), bleed=(0, 3, 3, 3)) +
        f'<div class="pg l"><div class="tp-au">أحمد حداد<span>AHMAD HADDAD</span></div><div class="tp-ar" style="top:74mm;font-size:40pt">{TITLE_AR}</div>'
        f'<div class="tp-en" style="top:118mm">{TITLE_EN}</div><div class="tp-sub2" style="top:136mm">{SUB_AR}<span>{SUB_EN}</span></div>'
        f'<div class="tp-sub2" style="top:166mm;font-size:9.6pt">ومعه: حدود جمال الرجل السعودي<span>with The Boundaries of Beauty for the Saudi Man</span></div>'
        f'<div class="capb l" style="right:17mm"><span class="a" style="text-align:left">{lat(esc(ca))}</span><span>{esc(ce)}</span></div></div>', [(w, 'r')])
    def toc(ctx):
        A = ctx['anchor']; ar = [('ملخص البحث', A['sum'])]; en = [('Research summary', A['sum'])]
        for p in range(1, 15):
            ta, sa, te, se = titles(p)
            ar.append((f'<b>{ard(p)}</b>{esc(ta)}', A[f'part:{p}'])); en.append((f'<b>{p}</b>{esc(te)}', A[f'part:{p}']))
        ar += [('حدود جمال الرجل السعودي<i>٢٠٢٤</i>', A['jamal']), ('كبرت: بيان العمل<i>٢٠٢٤</i>', A['kabirt']), ('الأعمال في هذا الكتاب', A['works']), ('عن الفنان', A['about']), ('عن هذه النسخة', A['note'])]
        en += [('The Boundaries of Beauty for the Saudi Man<i>2024</i>', A['jamal']), ('I Grew Up: statement of the work<i>2024</i>', A['kabirt']), ('Works in This Book', A['works']), ('About the Artist', A['about']), ('A Note on This Copy', A['note'])]
        return ('<div class="pg r"><div class="mp ar"><h2>المحتويات</h2><div class="toc t2">' + ''.join(f'<div><span>{t}</span><u>{ard(p)}</u></div>' for t, p in ar) + '</div></div></div>'
                '<div class="pg l"><div class="mp en"><h2>Contents</h2><div class="toc t2">' + ''.join(f'<div><span>{t}</span><u>{p}</u></div>' for t, p in en) + '</div></div></div>'
                f'<div class="rights ar r3">{RIGHTS_AR}</div><div class="rights en">{RIGHTS_EN}</div>')
    add(toc)

NOTE_AR = ['كُتب بحث العقال بالعربية، وترجمته الإنجليزية هنا مسودة أولى بانتظار مراجعة الفنان. دراسة «حدود جمال الرجل السعودي» كتبها بالعربية المحكية وله ترجمتها الإنجليزية المنشورة، وهي هنا كما نشرها، عدا بيان «كبرت» فترجمته الإنجليزية مسودة جديدة.',
           'يُطبع البحث كاملًا. تُركت خارج الكتاب الصور المنقولة عن مصادر أخرى في النسخة المنشورة على موقع حداد استديو، وبقيت صور الفنان ورسومه. الرسوم التوضيحية الثلاثة أُعيد رسمها بألوان الكتاب، وتسمياتها الإنجليزية مسودة.',
           'المراجع كما وردت في البحث وبلغاتها. أرقام الجدول الأول في الجزء الثالث كانت تحيل في الأصل إلى مراجع غير مدرجة في القائمة، فحُذفت الأرقام من الجدول وبقي نصه.',
           'إجابات المشاركين في الاستبيان منشورة بلغتها وبإملائها كما كُتبت، ونتائج الاستبيان صور من النموذج الأصلي. إجابات سؤال «ممكن تذكره؟» وصلت في المصدر ملتصقة بلا فواصل، فتُركت خارج هذه النسخة إلى أن تُفصل.',
           'أعمال مجموعة «الهوية» التي تفتتح الأجزاء وُزّعت عليها باجتهاد من المصمم، والجملة المفردة على الصفحة السوداء في كل جزء منقولة من نصه بحروفها.',
           'صور الأعمال في هذه النسخة بدقة الموقع، وتُستبدل بها الأصول عالية الدقة قبل الطباعة.']
NOTE_EN = ['The agal study was written in Arabic; its English version here is a first draft awaiting the artist’s review. He wrote “The Boundaries of Beauty for the Saudi Man” in spoken Arabic and published his own English version, which stands here as he published it, except for the statement of “I Grew Up”, whose English is a new draft.',
           'The study is printed in full. The pictures taken from other sources in the version published on the Haddad Studio website are left out; the artist’s own photographs and drawings stay. The three diagrams are redrawn in the colours of the book, and their English labels are drafts.',
           'The references stand as they are in the study, in their own languages. The numbers in the first table of Part Three pointed to references that are not in the list, so the numbers were taken out of the table and its text stays.',
           'The answers of the survey’s participants are printed in the language and spelling in which they were written, and the survey results are pictures of the original form. The answers to the question “Can you name it?” reached the source run together without breaks; they are left out of this copy until they are separated.',
           'The works from the “Identity” collection that open the parts were placed there by the designer, and the single sentence on the black page in each part is taken word for word from its text.',
           'The images in this copy are at website resolution and will be replaced by the high-resolution originals before printing.']
def works_list():
    def fn(ctx):
        A = ctx['anchor']; ph = A['photos']
        ia, ie = FIGCAP['installation']
        items = [(J('installation'), ia, ie, [2, A['part:12']+1, ph, ph+1, ph+2, ph+3])]
        for p, art in ART.items():
            if not art.startswith('J:'): items.append((art, *work_cap(art), [A[f'part:{p}']+1]))
        items.sort(key=lambda x: x[3][0])
        def cell(wid, ca, ce, pp):
            m = META[wid]; r = m['w']/m['h']; w = min(30, 38*r); return (f'<div><span class="th"><img style="width:{w:.1f}mm" src="{im(wid)}"></span>'
                    f'<u>{"، ".join(ard(x) for x in pp)}</u><span class="a">{lat(esc(ca))}</span><span class="e">{esc(ce)}</span></div>')
        g = lambda L: '<div class="wl">' + ''.join(cell(*x) for x in L) + '</div>'
        return (f'<div class="pg r"><div class="mp ar"><h2>الأعمال في هذا الكتاب</h2></div>{g(items[:8])}</div>'
                f'<div class="pg l"><div class="mp en"><h2>Works in This Book</h2></div>{g(items[8:])}</div>')
    add(fn, a='works')
def back():
    works_list()
    about = GAL['texts']['about']; paras = lambda s: [x.replace('\n', ' ').strip() for x in s.split('\n\n') if x.strip()]
    add('<div class="pg r"><div class="mp ar"><h2>عن الفنان</h2>' + ''.join(f'<p>{lat(esc(t))}</p>' for t in B3.BIO_AR) + '</div></div>'
        '<div class="pg l"><div class="mp en"><h2>About the Artist</h2>' + ''.join(f'<p>{esc(t)}</p>' for t in paras(about['bio_en'][0])) + '</div></div>', a='about')
    add('<div class="pg r"><div class="mp ar"><h2>عن هذه النسخة</h2>' + ''.join(f'<p>{t}</p>' for t in NOTE_AR) + '</div></div>'
        '<div class="pg l"><div class="mp en"><h2>A Note on This Copy</h2>' + ''.join(f'<p>{t}</p>' for t in NOTE_EN) + '</div></div>', a='note')
    add('<div class="pg r"><div class="colo"><div class="ar">صُفّ هذا الكتاب بخط أميري للعربية وكريمسون برو للإنجليزية. قطعه ١٧ × ٢٤ سم، وهو الثاني في سلسلة من ثلاثة كتب عن أعمال أحمد حداد ونصوصه.</div>'
        '<div class="en">Set in Amiri and Crimson Pro. 17 × 24 cm. The second in a series of three books on the works and texts of Ahmad Haddad.</div>'
        f'<div class="ed">نسخة ــــــ من ــــــ<span>COPY ____ OF ____</span></div>{stitch(26)}</div></div><div class="pg l blue"></div>')

def report(FIT):
    print('  section: pages ar/en, last page mm, settings where they differ from the book')
    for k, (a, e, _, za, ze, la, le) in FIT.items():
        print(f'  {k}: {len(a)}/{len(e)}  {la:.0f}/{le:.0f}  {za} | {ze}')
def build():
    front()
    parts = list(range(0, 14))
    SA = {p: text_blocks('ar', p) for p in parts}; SE = {p: text_blocks('en', p) for p in parts}
    SA[0].insert(0, blk('h3', 'ملخص البحث')); SE[0].insert(0, blk('h3', 'Research summary'))
    APP = [b['id'] for b in Q if b['part'] == 14 and int(b['id'][1:]) >= 554]
    SA['app'] = text_blocks('ar', ids=APP); SE['app'] = text_blocks('en', ids=APP)
    FIT = fitted(SA, SE, 'book2')
    report(FIT)
    n0 = len(S)
    compose(FIT[0], ('ملخص البحث', 'Research summary')); S[n0]['a'] = 'sum'
    add('<div class="pg r blue"></div><div class="pg l blue"></div><div class="mq-l ar">السؤال الرئيسي</div><div class="mq-l en">THE MAIN QUESTION</div>'
        f'<div class="mq-ar">{esc(strip(QD["q0005"]["ar"]).replace("السؤال الرئيسي:", "").strip())}</div><div class="mq-en">{esc(strip(E["q0005"]).replace("The main question:", "").strip())}</div>')
    for p in range(1, 14):
        ta, sa, te, se = titles(p)
        opener(p)
        compose(FIT[p], (esc(ta), esc(te)), inserts(p))
    opener(14)
    references()
    compose(FIT['app'], ('الملاحق', 'Appendices'))
    second_study()
    back()
    B.write('book2', TITLE_AR, cover())

if __name__ == '__main__':
    build()
