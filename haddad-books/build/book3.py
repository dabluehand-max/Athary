#!/usr/bin/env python3
"""Book 3, «الخطوة الثالثة» / The Third Step: paintings, pastels, collage, digital work,
figure drawing and one installation, with the artist's statements and his biography.

  python3 build/book3.py            -> out/book3-view.html, -print.html, -pages.html, out/book3.json
  node build/render.cjs out/book3-view.html  out/book3-spreads.pdf
  node build/render.cjs out/book3-pages.html out/book3-pages-raw.pdf
  python3 build/finish_pdf.py out/book3-pages-raw.pdf out/book3-pages.pdf
"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build as B
from build import add, place, im, stitch, esc, ard, META, WORKS, GAL, S, ROOT, OUT
from matter import norm_ar
from PIL import Image

B.EXTRA_CSS = (ROOT/'build/book3.css').read_text()
TITLE_AR, TITLE_EN = 'الخطوة الثالثة', 'The Third Step'
PRE = {'P': 'painting', 'D': 'digital', 'B': 'before-48', 'PC': 'painting-collage', 'ID': 'identity', 'UR': 'ultra-reality',
       'F': 'the-feminine', 'C': 'communication', 'K': 'kinda-self-portraits', 'BA': 'baseera', 'FG': 'figure-drawing'}
def W(code):
    k, n = code.split('-'); return f'{PRE[k]}-{int(n):03d}'
def lat(t): return re.sub(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9:.&'’ -]*[A-Za-zÀ-ÿ0-9]", lambda m: f'<bdi dir="ltr">{m.group(0)}</bdi>', t)

# ---------------------------------------------------------------- photographs of the installation
JOUR = ROOT/'assets/journal'; JP = ROOT/'assets/plates'
def journal(name):
    """journal photograph -> jpeg beside the plates, with its size recorded like a plate"""
    wid = 'j-' + name; f = JP/f'{wid}.jpg'
    if not f.exists(): Image.open(JOUR/f'{name}.webp').convert('RGB').save(f, quality=92, subsampling=0)
    if wid not in META:
        META.update(B.plate_meta())
    return wid

# ---------------------------------------------------------------- image placement
def crop(wid, box, ax=.5, ay=.5, bleed=(3, 3, 3, 3)):
    """the work fills `box` (mm on the spread) and is cut at its edges; bleed = (left, top, right, bottom)"""
    m = META[wid]; ratio = m['w']/m['h']
    x, y, w, h = box[0]-bleed[0], box[1]-bleed[1], box[2]+bleed[0]+bleed[2], box[3]+bleed[1]+bleed[3]
    Wd = max(w, h*ratio); Hd = Wd/ratio
    return (f'<div class="clipbox" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm">'
            f'<img style="width:{Wd:.1f}mm;left:{(w-Wd)*ax:.1f}mm;top:{(h-Hd)*ay:.1f}mm" src="{im(wid)}"></div>')
def fit(wid, box):
    """the whole work, inside `box`, centred"""
    m = META[wid]; ratio = m['w']/m['h']; x, y, w, h = box
    Wd = min(w, h*ratio); Hd = Wd/ratio
    return f'<img class="fit" style="width:{Wd:.1f}mm;left:{x+(w-Wd)/2:.1f}mm;top:{y+(h-Hd)/2:.1f}mm" src="{im(wid)}">'
def page(wid, side, **o):
    """one full page: a drawing on white keeps its ink placement, anything else is cut to the page"""
    if META[wid]['white'] and not o.pop('cover', False): return f'<div class="pg {side}">{place(wid, **o)}</div>'
    o.pop('k', None)
    return crop(wid, (170, 0, 170, 240) if side == 'r' else (0, 0, 170, 240), bleed=(0, 3, 3, 3) if side == 'r' else (3, 3, 0, 3), **o)
def size_ar(s): return ard(s).replace('cm', 'سم').replace(' m', ' م')
def caption(wid, cls):
    g = WORKS.get(wid)
    if not g: return ''
    t = g.get('title') or {}; m = g.get('medium') or {}; y = g.get('year'); sz = g.get('size')
    a = '، '.join(x for x in [t.get('ar', ''), ard(y) if y else '', m.get('ar', ''), size_ar(sz) if sz else ''] if x)
    e = ', '.join(x for x in [t.get('en', ''), str(y) if y else '', m.get('en', ''), sz or ''] if x)
    return f'<div class="capb {cls}"><span class="a">{esc(a)}</span><span>{esc(e)}</span></div>'

def seq(items):
    for it in items:
        k = it[0]
        if k == '2':                                     # two works, one per page
            r, l = W(it[1]), W(it[2]); o = it[3] if len(it) > 3 else {}
            add(page(r, 'r', **o.get('r', {})) + page(l, 'l', **o.get('l', {})), [(r, 'r'), (l, 'l')])
        elif k == 's':                                   # one work across the opened book
            w = W(it[1]); o = it[2] if len(it) > 2 else {}
            add(place(w, B.SPREAD, **o) if META[w]['white'] else crop(w, (0, 0, 340, 240), **o), [(w, 'x')])
        elif k == 'q':                                   # a work over a page and a half; the caption stands on the paper left over
            w = W(it[1]); side = it[2]; o = it[3] if len(it) > 3 else {}
            if side == 'r': add(crop(w, (94, 0, 246, 240), bleed=(0, 3, 3, 3), **o) + caption(w, 'l'), [(w, 'x')])
            else: add(crop(w, (0, 0, 246, 240), bleed=(3, 3, 0, 3), **o) + caption(w, 'r'), [(w, 'x')])
        elif k == '1':                                   # one work on a page, the facing page left white for its caption
            w = W(it[1]); side = it[2]; o = it[3] if len(it) > 3 else {}
            add(page(w, side, **o) + caption(w, 'l' if side == 'r' else 'r'), [(w, side)])
        elif k == 'g':                                   # a sheet of studies: three by four on each page
            ws = [W(x) for x in it[1]]; h = ''
            cw, ch, gx, gy = 44.0, 47.0, 5.0, 5.0; x0, y0 = 14.0, 17.0
            for n, w in enumerate(ws):
                pg, i = divmod(n, 12); col, row = i % 3, i // 3
                px = (170 if pg == 0 else 0) + x0 + col*(cw+gx)
                r = META[w]['w']/META[w]['h']; iw = min(cw, ch*r)
                h += f'<div class="cell" style="left:{px}mm;top:{y0+row*(ch+gy)}mm;width:{cw}mm;height:{ch}mm"><img style="width:{iw:.1f}mm" src="{im(w)}"></div>'
            add(h, [(w, 'r' if n < 12 else 'l') for n, w in enumerate(ws)])
        elif k == 'x': it[1]()

def opener(no, c):
    cls = 'ch-st v' if c.get('verse') else 'ch-st'
    sa = ''.join(f'<p>{x}</p>' for x in c.get('st_ar', [])); se = ''.join(f'<p>{x}</p>' for x in c.get('st_en', []))
    extra = c.get('img', '')
    add(f'<div class="pg r blue"><div class="ch-no">{ard(no)}</div><div class="ch-ar">{c["ar"]}</div><div class="ch-yr">{c.get("yr_ar", "")}</div><div class="{cls}">{sa}</div></div>'
        f'<div class="pg l"><div class="ch-en">{c["en"]}</div><div class="ch-yr en3">{c.get("yr_en", "")}</div><div class="{cls} en">{se}</div>{extra}</div>'
        f'<div class="thread" style="top:150mm">{stitch(340, "#fff")}</div><div class="thread" style="top:150mm;clip-path:inset(0 170mm 0 0)">{stitch(340)}</div>',
        c.get('works', []), f'ch:{no}')

# ---------------------------------------------------------------- the chapters
# Arabic statements marked * are draft translations of what the artist wrote in English
CH = [
 dict(ar='الهوية', en='Identity', yr_ar='٢٠٢٥', yr_en='2025',
  st_ar=['منذ انفصلت الهوية عن مسمّاها في وعيي بدأت رحلة طويلة نحو معنى الانتماء. ما إن أجده حتى أركله بعيدًا ثم أعود فأطارده. وفي لحظات اللقاء القليلة تلك يحدّق فيّ أحمد ابن الخامسة عشرة، ويتجلى في صور شتى ليأخذ نصيبًا واسعًا من جواب السؤال: من أنا؟'],
  st_en=['Since identity became detached from its label in my consciousness, a long journey toward the meaning of belonging began. As soon as I find it, I kick it away only to chase after it again. In those few moments of encounter, the fifteen-year-old Ahmad gazes back at me, manifesting in various forms to claim a vast portion of the answer to: “Who am I?”'],
  seq=[('2', 'ID-5', 'ID-3'), ('2', 'ID-4', 'ID-7'), ('2', 'ID-9', 'ID-8'), ('2', 'ID-6', 'ID-10'), ('2', 'ID-1', 'ID-2'), ('1', 'ID-12', 'r')]),
 dict(ar='شبه بورتريهات<br>ذاتية', en='Kinda Self-Portraits', yr_ar='٢٠٢٢ — ٢٠٢٤', yr_en='2022 — 2024',
  seq=[('2', 'K-14', 'K-16'), ('2', 'K-1', 'K-5'), ('2', 'K-13', 'K-12'), ('s', 'K-9'), ('2', 'K-4', 'K-18'), ('2', 'K-17', 'K-11'), ('2', 'K-15', 'K-7'), ('s', 'K-3')]),
 dict(ar='ما وراء الواقع', en='Ultra Reality', yr_ar='٢٠٢٥ — ٢٠٢٦', yr_en='2025 — 2026',
  st_ar=['في المرحلة الانتقالية بين الثانوية والجامعة تأثرت كثيرًا بالفكر الوجودي، الغربي منه والشرقي، وتتبّعته بالدراسة المنهجية وبالتأمل الشخصي. تجاوزت تلك المرحلة لاحقًا، لكنها تركت أثرًا باقيًا في نظرتي إلى العالم والفرد والجماعة.',
         'كشفت لي هشاشة الحدود: الخطوط الفاصلة بين الفرد والذات والجماعة، وحتى النوع. والفن يتيح لي أن أجسّد هذا التقاطع العضوي بين الإنسان وحواسّه وأفكاره ومحيطه والآخر.'],
  st_en=['During the transition between high school and university, I was deeply influenced by both Western and Eastern existentialist thought, pursuing it through formal study and personal contemplation. While I have since moved beyond that phase, it left a lasting imprint on my perception of the world, the individual, and the collective.',
         'It revealed to me the profound fragility of boundaries: the lines between the individual, the subjective, the group, and even the species. Art allows me to embody this organic intersection between the human being and their senses, their thoughts, their environment, and the Other.'],
  seq=[('2', 'UR-3', 'UR-2')]),
 dict(ar='الأنثوي', en='The Feminine', yr_ar='٢٠٢٠ — ٢٠٢٦', yr_en='2020 — 2026',
  st_ar=['في حركتها نجد إيقاع الحياة. للجسد الأنثوي قدرة فعلية على إذابة الزمن، فتظهر التفاصيل الدقيقة التي يكتمل بها عالمنا. أرسم لأنني أؤمن أن الإنسانية تتكلم من خلالها، وتهمس بأسرار وجود أجمل.'],
  st_en=['In her movement, we find the rhythm of life. The feminine form has the literal power to dissolve time, revealing the fine details that make our world whole. I create because I believe humanity speaks through her, whispering the secrets to a more beautiful existence.'],
  seq=[('s', 'F-4'), ('2', 'F-12', 'F-18'), ('2', 'F-5', 'F-15'), ('2', 'F-16', 'F-9'), ('2', 'F-7', 'F-14'), ('2', 'F-2', 'F-1'), ('s', 'F-6'),
       ('2', 'F-22', 'F-23'), ('2', 'F-8', 'F-10'), ('2', 'F-19', 'F-21')]),
 dict(ar='التواصل', en='Communication', yr_ar='٢٠٢٣ — ٢٠٢٦', yr_en='2023 — 2026',
  st_ar=['الآخر هو عالم الممكن القائم خارج الذات. أعمالي تبحث في الصلة الحيّة بين الأنثوي والذكوري، حيث تذوب حدود الفرد ليتكوّن شيء أكبر. في هذا الاتحاد تجد الحياة إيقاعها ويبدأ الزمن بالتلاشي. وأؤمن أننا في هذه الحركة المشتركة نكتشف الطريق إلى عالم أجمل وأكثر انسجامًا.'],
  st_en=['The Other is the world of possibility that exists beyond the self. My work explores the vital connection between the feminine and the masculine, where individual boundaries dissolve to create something greater. Through this union, life finds its rhythm, and time begins to fade. I believe that in this shared movement, we discover the true path to a more beautiful and harmonious world.'],
  seq=[('2', 'C-3', 'C-4'), ('s', 'C-5'), ('2', 'C-6', 'C-2')]),
 dict(ar='بصيرة', en='Baseera', yr_ar='٢٠١٩ — ٢٠٢٠', yr_en='2019 — 2020', verse=True,
  st_ar=['أحيانًا لا ندرك أن على أعيننا عصابة، فنتبع ما نراه.', 'وأحيانًا لا نرى بأعيننا؛ قد نرى بأحشائنا ومشاعرنا وذكرياتنا وبالرائحة:', 'شيئًا جميلًا أو قبيحًا أو مؤلمًا.', 'ولا ندرك أن البصر لا يغيب إلا حين تكتمل البصيرة، أو حين تغيب تمامًا.'],
  st_en=['Sometimes, we don’t realize we’re blindfolded, and we follow what we see.', 'Sometimes we don’t see through our eyes, we could see through our guts, feelings, memories, scent;', 'something beautiful, ugly or painful.', 'We don’t realize that vision disappears only when prevision is complete, or completely gone.'],
  seq=[('2', 'BA-3', 'BA-1'), ('s', 'BA-2')]),
 dict(ar='لوحات', en='Painting',
  st_ar=['كل اللوحات على الأرض مرسومة سلفًا.. غيمة تسكن السماء وتكتب لنفسها الأحداث اللازمة لخلقها.. تنظر إليك وأنت تؤدي غايتها حتى ترضى عنك فتُخلق من خلالك، ثم بعد أيام، أو ربما ثوانٍ، تبدأ رحلتها الخاصة التي لا تشملك في الغالب.'],
  st_en=['All the paintings on the earth are pre-drawn.. A cloud resides in the sky and writes for itself the necessary events to create it.. It looks at you as you fulfill its purpose until it is satisfied with you and is created through you, and then after days, or maybe seconds, it begins its own journey, which often does not include you.'],
  seq=[('s', 'P-10'), ('2', 'P-37', 'P-12'), ('2', 'P-8', 'P-6'), ('s', 'P-17'), ('2', 'P-15', 'P-13'), ('2', 'P-16', 'P-19'), ('2', 'P-20', 'P-23'),
       ('s', 'P-38'), ('2', 'P-29', 'P-30'), ('2', 'P-32', 'P-33'), ('s', 'P-56'), ('s', 'P-77'), ('2', 'P-34', 'P-31'), ('2', 'P-41', 'P-42'), ('s', 'P-39'),
       ('2', 'P-44', 'P-50'), ('s', 'P-45'), ('2', 'P-47', 'P-49'), ('2', 'P-61', 'P-59'), ('s', 'P-58'), ('2', 'P-54', 'P-63'), ('2', 'P-64', 'P-66'),
       ('s', 'P-68'), ('2', 'P-67', 'P-72'), ('2', 'P-73', 'P-69'), ('s', 'P-11'), ('2', 'P-70', 'P-78'), ('s', 'P-51'), ('2', 'P-53', 'P-75'),
       ('2', 'P-1', 'P-5'), ('s', 'P-43'), ('s', 'P-24')]),
 dict(ar='رسم وكولاج<br>وتوضيح', en='Painting, Collage<br>&amp; Illustration',
  seq=[('2', 'PC-4', 'PC-2'), ('2', 'PC-1', 'PC-6'), ('1', 'PC-3', 'l')]),
 dict(ar='أعمال رقمية<br>وكولاج', en='Digital Artworks<br>&amp; Collage',
  seq=[('q', 'D-7', 'r'), ('2', 'D-18', 'D-19'), ('q', 'D-8', 'l'), ('2', 'D-16', 'D-10'), ('s', 'D-17'), ('q', 'D-15', 'r'), ('2', 'D-1', 'D-4'),
       ('s', 'D-12'), ('2', 'D-2', 'D-3'), ('q', 'D-11', 'l'), ('s', 'D-20'), ('q', 'D-5', 'r'), ('q', 'D-9', 'l'), ('s', 'D-14')]),
 dict(ar='قبل ٤٨', en='Before 48', yr_ar='٢٠٢٣', yr_en='2023',
  seq=[('q', 'B-1', 'r'), ('2', 'B-2', 'B-4'), ('q', 'B-3', 'l'), ('2', 'B-5', 'B-7'), ('x', lambda: origin())]),
 dict(ar='رسم الجسد<br>واسكتشات', en='Figure Drawing<br>&amp; Sketches', st_ar=['أبقِ يدك دافئة.'], st_en=['Keep your hand warm.'],
  seq=[('s', 'FG-35'), ('2', 'FG-57', 'FG-80'), ('2', 'FG-20', 'FG-23'), ('s', 'FG-44'), ('2', 'FG-21', 'FG-22'),
       ('g', ['FG-1', 'FG-4', 'FG-5', 'FG-11', 'FG-13', 'FG-16', 'FG-17', 'FG-18', 'FG-12', 'FG-14', 'FG-19', 'FG-15',
              'FG-68', 'FG-69', 'FG-70', 'FG-81', 'FG-82', 'FG-84', 'FG-86', 'FG-87', 'FG-88', 'FG-89', 'FG-29', 'FG-28']),
       ('2', 'FG-77', 'FG-59'), ('2', 'FG-67', 'FG-43'), ('s', 'FG-45'), ('2', 'FG-24', 'FG-25'), ('2', 'FG-74', 'FG-76'),
       ('g', ['FG-7', 'FG-30', 'FG-90', 'FG-26', 'FG-91', 'FG-60', 'FG-63', 'FG-62', 'FG-52', 'FG-53', 'FG-55', 'FG-56',
              'FG-37', 'FG-39', 'FG-40', 'FG-42', 'FG-48', 'FG-66', 'FG-71', 'FG-78', 'FG-79', 'FG-27', 'FG-92', 'FG-64']),
       ('s', 'FG-33')]),
]

# ---------------------------------------------------------------- «أصل»: the artist's own lines, the borrowed passages left out
KEEP = [3, 6, 7, 8, 0] + list(range(16, 48)) + [0, 71, 0, 86, 88, 89, 90, 91, 0, 94, 95, 96, 0, 99, 100, 101]
def origin_rows():
    src = {b['id']: b['ar'] for b in json.load(open(ROOT/'data/book2/asl.json'))}
    f = ROOT/'data/book2/en/asl.tsv'
    en = dict(l.split('\t', 1) for l in f.read_text().strip('\n').split('\n')) if f.exists() else {}
    safe = lambda s: re.sub(r'&lt;(/?[bi])&gt;', r'<\1>', esc(s))
    clean = lambda s: re.sub(r'\s+([،.,])', r'\1', re.sub(r'\s+', ' ', s)).strip()
    rows = []
    for n in KEEP:
        if n == 0:
            while rows and rows[-1]['t'] == 'gap': rows.pop()
            rows.append({'t': 'sep'}); continue
        k = f'a{n:04d}'; a = src[k]; e = en.get(k, '')
        if n == 3:                                       # the unit runs on into a quotation from a historian: stop before it
            a = a.split('”')[0]; e = e.split('“')[0].rstrip()
            a = re.sub(r'^<b>مبدأ</b>\s*', '', a); e = re.sub(r'^<b>[^<]*</b>:?\s*', '', e)
        a, e = clean(a), clean(e)
        words = len(re.sub(r'<[^>]+>', '', a).split())
        t = 'line' if words <= 13 else 'para'
        if t == 'para' and rows and rows[-1]['t'] not in ('gap', 'sep'): rows.append({'t': 'gap'})
        rows.append({'t': t, 'ar': safe(a), 'en': safe(e)})
        if t == 'para': rows.append({'t': 'gap'})
    while rows and rows[-1]['t'] in ('gap', 'sep'): rows.pop()
    for i, r in enumerate(rows): r['k'] = f'asl:{i}'
    return rows
ORIGIN = {}
def origin():
    B.unit('asl', 'أصل', 'Origin', 'بيان العمل، ٢٠٢٣ · STATEMENT OF THE WORK, 2023', ORIGIN['rows'], {'w': W('B-6'), 'mode': 'T', 'side': 'r', 'nocap': True})

# ---------------------------------------------------------------- front matter
ST_AR = ['الحدود ليست مجرد خط، هي مدى إشعاعي يتكثف في خط، لذا تتمحور أعمالي حول <b>الخطوة الثالثة</b> خلف الحدود بجميع أشكالها الملموسة وغير الملموسة، إيمانًا مني بأن الخطوة الأولى تحمل أثر المجتمع والخطوة الثانية نكران لهذا المعتقد.',
         'أما الخطوة الثالثة فهي صادقة وحرة وعفوية تمامًا، وفي هذه الخطوة تتجلى الروحانية، الفردية، والسعادة الغامرة .. وفيها نقطة الاتصال بالطبيعة داخلنا التي تقودنا للمطلق خارجنا، مزينة بلمحات من إرثنا المعرفي.']
ST_EN = ['A border is not merely a line; it is a field of radiance that condenses into a line. So my work turns around the third step beyond borders, in all their tangible and intangible forms, in the belief that the first step carries the trace of society and the second is a denial of that belief.',
         'The third step is honest, free and entirely spontaneous. In it spirituality, individuality and overwhelming joy show themselves .. and in it lies the point of contact with the nature inside us that leads us to the absolute outside us, adorned with glimpses of what we have inherited of knowledge.']
RIGHTS_AR = '© أحمد حداد. جميع الحقوق محفوظة.<br>الأعمال والنصوص للفنان.<br>الترجمات مسودة أولى بانتظار مراجعته.<br>حداد استديو، حي جاكس، الرياض.<br>نسخة مراجعة.'
RIGHTS_EN = '© Ahmad Haddad. All rights reserved.<br>Works and texts by the artist.<br>The translations are first drafts awaiting his review.<br>Haddad Studio, JAX District, Riyadh.<br>Review copy.'
COVER_W = 'painting-080'
def cover():
    return (f'<div class="pg r blue"><div class="bk-ar">أما الخطوة الثالثة<br>فهي صادقة وحرة وعفوية تمامًا</div><div class="bk-en">The third step is honest, free<br>and entirely spontaneous.</div>'
            f'<div class="bk-pub">حداد استديو · HADDAD STUDIO</div></div>'
            f'<div class="pg l"><img class="abs" style="width:392mm;left:-17mm;top:-22mm" src="{im(COVER_W)}"><div class="cv-ar c3">{TITLE_AR}</div><div class="cv-en c3">{TITLE_EN}</div>'
            f'<div class="cv-au c3">أحمد حداد <span>AHMAD HADDAD</span></div><div class="spine">{"".join("<i></i>" for _ in range(13))}</div></div>')
def front():
    add(f'<div class="pg r blue"></div><div class="pg l"><div class="ht-ar">{TITLE_AR}</div><div class="ht-en" style="top:164mm">{TITLE_EN}</div></div>')
    add(page('painting-012', 'r') +
        f'<div class="pg l"><div class="tp-au">أحمد حداد<span>AHMAD HADDAD</span></div><div class="tp-ar" style="top:84mm">{TITLE_AR}</div>'
        f'<div class="tp-en" style="top:118mm">{TITLE_EN}</div><div class="tp-sub" style="top:134mm">لوحات وكولاج وأعمال رقمية ورسوم<span>PAINTINGS, COLLAGE, DIGITAL WORKS AND DRAWINGS</span></div>'
        '<div class="tp-pub">حداد استديو · HADDAD STUDIO</div></div>', [('painting-012', 'r')])
    add(f'<img class="abs fade" style="width:348mm;left:-4mm;top:33mm" src="{im(COVER_W)}">'
        f'<div class="st3-src ar">بيان الفنان</div><div class="st3-ar">{"".join(f"<p>{p}</p>" for p in ST_AR)}</div>'
        f'<div class="st3-src">ARTIST’S STATEMENT</div><div class="st3-en">{"".join(f"<p>{p}</p>" for p in ST_EN)}</div>'
        , [(COVER_W, 'x')])
    def toc(ctx):
        A = ctx['anchor']; ar = []; en = []
        for i, c in enumerate(CH):
            yr = lambda k: f'<i>{c[k].replace(" — ", "–")}</i>' if c.get(k) else ''
            ar.append((f'<b>{ard(i+1)}</b>{c["ar"].replace("<br>", " ")}{yr("yr_ar")}', A[f'ch:{i+1}']))
            en.append((f'<b>{i+1}</b>{c["en"].replace("<br>", " ")}{yr("yr_en")}', A[f'ch:{i+1}']))
            if c['en'] == 'Before 48':
                ar.append(('<b></b>أصل: بيان العمل', A['text:asl'])); en.append(('<b></b>Origin: statement of the work', A['text:asl']))
        ar += [(f'<b>{ard(len(CH)+1)}</b>يا ابن عمي<i>٢٠٢٥</i>', A['inst']), ('عن الفنان', A['about']), ('السيرة', A['cv']), ('ثبت الأعمال', A['works']), ('عن هذه النسخة', A['note'])]
        en += [(f'<b>{len(CH)+1}</b>Ya Ibn Ammi<i>2025</i>', A['inst']), ('About the Artist', A['about']), ('Curriculum Vitae', A['cv']), ('List of Works', A['works']), ('A Note on This Copy', A['note'])]
        return ('<div class="pg r"><div class="mp ar"><h2>المحتويات</h2><div class="toc">' + ''.join(f'<div><span>{t}</span><u>{ard(p)}</u></div>' for t, p in ar) + '</div></div></div>'
                '<div class="pg l"><div class="mp en"><h2>Contents</h2><div class="toc">' + ''.join(f'<div><span>{t}</span><u>{p}</u></div>' for t, p in en) + '</div></div></div>'
                f'<div class="rights ar r3">{RIGHTS_AR}</div><div class="rights en">{RIGHTS_EN}</div>')
    add(toc)

# ---------------------------------------------------------------- the installation
def installation(no):
    a, b, c, d, e = (journal(n) for n in ('ya-ibn-ammi-installation', 'ya-ibn-ammi-detail', 'ya-ibn-ammi-heads', 'ya-ibn-ammi-small-figures', 'ya-ibn-ammi-studio-grid'))
    add(f'<div class="pg r blue"><div class="ch-no">{ard(no)}</div><div class="ch-ar">يا ابن عمي</div><div class="ch-yr">٢٠٢٥</div>'
        '<div class="ch-st"><p>تركيب من خشب وكرتون وأكريلك وإضاءة دائرية، ٢٫٨ × ٣ × ١٫٦ م. خرج من بحث الفنان في اللباس التقليدي وأثره على حركة الجسد، والبحث وصور العمل كاملة في كتاب «كيف يتحرك السعودي؟» من هذه السلسلة.</p></div></div>'
        f'<div class="pg l"><div class="ch-en">Ya Ibn Ammi</div><div class="ch-yr en3">2025</div><div class="ch-st en"><p>Installation of wood, cardboard, acrylic and a ring light, 2.8 × 3 × 1.6 m. It came out of the artist’s research on traditional dress and what it does to the way a body moves. The research and the full record of the work are in “How Does the Saudi Move?”, another book in this series.</p></div></div>'
        f'<div class="thread" style="top:150mm">{stitch(340, "#fff")}</div><div class="thread" style="top:150mm;clip-path:inset(0 170mm 0 0)">{stitch(340)}</div>', a='inst')
    add(crop(a, (170, 0, 170, 240), bleed=(0, 3, 3, 3)) + crop(b, (0, 0, 170, 240), bleed=(3, 3, 0, 3)))
    add(crop(d, (170, 0, 170, 240), bleed=(0, 3, 3, 3)) + crop(e, (0, 0, 170, 240), bleed=(3, 3, 0, 3)))
    add(crop(c, (0, 84, 340, 72), bleed=(3, 0, 3, 0)))

# ---------------------------------------------------------------- back matter
BIO_AR = ['أحمد حداد (مواليد المدينة المنورة، 1995) فنان بصري وكاتب سعودي ومدرّب معتمد في الفنون البصرية، يقيم في الرياض. القلم وسيطه الأول، يبني به حوارات بصرية عن الجسد والهوية والحدود الثقافية. تمتد ممارسته إلى الرسم والكولاج الرقمي والوسائط المتعددة والأداء، وتستند إلى دراسته علم النفس وعمارة البيئة والتسويق.',
          'شارك في أكثر من 25 معرضًا داخل المملكة وخارجها، منها The Lost Other في باريس (2025)، و Delicacy of Dualities في الرياض (2024)، و Sindbad: I See the Land في جدة (2023)، و Madinah Arts Symposium في المدينة المنورة (2023)، ومعرضه الفردي Reflection في جدة (2020).',
          'تعاون مع معهد مسك للفنون ومنتدى مسك العالمي والرياض آرت وهيئة الفنون البصرية. وشارك مرتين في إقامة Intermix: الأولى في الدرعية (2024) حيث أنجز مشروعًا بحثيًا عن حدود الجمال في الذكورة الشرقية، والثانية في باريس (2025) عن أثر اللباس التقليدي في حركة الجسد والحركة الداخلية.',
          'أسس حداد استديو في حي جاكس بالرياض، وقدّم أكثر من 120 ورشة وبرنامجًا فنيًا في 16 مدينة سعودية.']
STMT_AR = ['أعمل بالكولاج الرقمي والرسم بالقلم والوسائط المتعددة والأداء الحي، لأُظهر ما لا يُرى وأعيد تخيّل الأشكال المألوفة. تقوم ممارستي على الخط الحركي والأثر الحدسي لليد، وعلى البحث عن الشكل الخفي قبل أن يظهر.',
           'أجمع الجسد والنص والرموز القرآنية والبُنى الهندسية وإيماءات اللاوعي لأبني سرديات مكانية يشكّلها التأمل والثقافة السعودية والذاكرة الحجازية. ودراستي للتشريح ونظرية اللون، مع ممارسة اليوغا، جعلتني أفهم الجسد أرشيفًا حيًّا يحمل أثر العاطفة والحركة.',
           'يمتد عملي كثيرًا إلى الفن التشاركي، حيث يولّد التفاعل السنوي مع الجمهور مادة لرسم خرائط شعورية للناس والأمكنة. ومن هذا المنهج يتغذى بحث طويل في الحركة واللباس التقليدي والهوية، نما في إقامتَي Intermix (الدرعية وباريس) وفي معهد مسك للفنون.',
           'أبحث عبر ذلك كله في الطريقة التي تشكّل بها الذاكرة الشخصية والجمعية المكان، وكيف تتحرك المدن في أجساد ساكنيها.']
CV = [  # (heading ar, heading en, [(years, ar, en)])
 [('المعارض الفردية', 'SOLO EXHIBITIONS', [('2018', 'Azraq، Ash Café، جدة', 'Azraq, Ash Café, Jeddah, Saudi Arabia'), ('2020', 'Reflection، Azur Gallery، جدة', 'Reflection, Azur Gallery, Jeddah, Saudi Arabia')]),
  ('معارض جماعية مختارة', 'SELECTED GROUP EXHIBITIONS', [('2023', 'Sindbad: I See the Land، جدة', 'Sindbad: I See the Land, Jeddah, Saudi Arabia'), ('2024', 'Delicacy of Dualities، الرياض', 'Delicacy of Dualities, Riyadh, Saudi Arabia'),
     ('2025', 'The Nest، Al Riwaq Art Space، المنامة، البحرين', 'The Nest, Al Riwaq Art Space, Manama, Bahrain'), ('2025', 'The Lost Other، باريس، فرنسا', 'The Lost Other, Paris, France')]),
  ('الإقامات الفنية', 'RESIDENCIES', [('2024', 'إقامة Intermix، الدرعية – جاكس', 'Intermix Residency, Diriyah – JAX, Saudi Arabia'), ('2025', 'Misk Art Residency، الدورة العاشرة، الرياض', 'Misk Art Residency — Cycle 10, Riyadh, Saudi Arabia'),
     ('2025', 'إقامة Intermix، POUSH، باريس، فرنسا', 'Intermix Residency, POUSH, Paris, France')]),
  ('الملتقيات', 'SYMPOSIUM', [('2023', 'Madinah Arts Symposium، المدينة المنورة (فنان ومدير فني)', 'Madinah Arts Symposium, Madinah, Saudi Arabia (Artist and Art Director)')]),
  ('التعاون المؤسسي والمهني', 'INSTITUTIONAL & PROFESSIONAL COLLABORATIONS', [
     ('2018–2020', 'مدير فني ومعلّم فنون، متحف عبدالرؤوف خليل، جدة', 'Art Director & Art Teacher, Abdulraouf Khalil Museum, Jeddah'),
     ('2022–2023', 'مرشد فني، معرض Fame: Andy Warhol، العلا', 'Art Guide, Fame: Andy Warhol Exhibition, AlUla'),
     ('2022–2023', 'مدرّب فنون متعاقد، الرياض آرت / نور الرياض / حي جميل، الرياض', 'Contracted Art Educator, Riyadh Art / Noor Riyadh / Hayy Jameel, Riyadh'),
     ('2023', 'مدرّب متعاقد، SYNC School، مصر', 'Contracted Instructor, SYNC School, Egypt'),
     ('2023–2024', 'عضو لجنة تحكيم وقائد مسار الفنون البصرية، مسابقة المهارات الثقافية، وزارة التعليم', 'Jury Member & Visual Arts Track Leader, Cultural Skills Competition, Ministry of Education'),
     ('2025', 'مدرّب فنون، منتدى مسك العالمي، الرياض', 'Art Instructor, Misk Global Forum, Riyadh'),
     ('2026', 'مدرّب ورشة الكولاج المعماري، متحف البحر الأحمر', 'Architectural Collage Workshop Instructor, Red Sea Museum'),
     ('2026', 'مدرّب ورشة البورتريه بالرسم والكولاج، ATHR Foundation', 'Painting Collage Portrait Instructor, ATHR Foundation')]),
  ('المبادرات الفنية والمجتمعية', 'COMMUNITY & ARTISTIC INITIATIVES', [
     ('2019–2022', 'مؤسس مجموعة DaBlueHands (من فعالياتها: Yalla Narsom، Critical Reflection Circle، Surreal Portraiture Workshop)', 'Founder of DaBlueHands Collective (Notable events: Yalla Narsom, Critical Reflection Circle, Surreal Portraiture Workshop)'),
     ('2023–', 'مؤسس حداد استديو، حي جاكس، الرياض', 'Founder of Haddad Studio, JAX District, Riyadh')]),
  ('مشاريع طويلة المدى', 'LONG-TERM PROJECTS', [('2020–2023', 'Your Artistic Reflection', 'Your Artistic Reflection'), ('2024–', 'اللباس التقليدي والحركة: العقال رمزًا', 'Traditional Dress and Movement: exploring the agal as a symbol')])],
 [('المقتنيات الخاصة والعامة', 'PRIVATE AND PUBLIC COLLECTIONS', [('', 'Azar Art Center، جدة', 'Azar Art Center, Jeddah'), ('', 'Madinah Art Center، المدينة المنورة', 'Madinah Art Center, Madinah'), ('', 'مقتنون أفراد في جدة والرياض والولايات المتحدة', 'Individual collectors in Jeddah, Riyadh and the USA')]),
  ('ورش ودورات مختارة', 'SELECTED WORKSHOPS & COURSES DELIVERED', [('', 'أكثر من 2400 ساعة تدريبية منذ 2019 في 16 مدينة سعودية', 'Over 2,400 training hours since 2019 across 16 Saudi cities'),
     ('', 'TaJassid: التشافي بالفن عبر أدوات الخط التعبيري', 'TaJassid: Art healing through expressive line tools'), ('', 'ورشة البورتريه السريالي', 'Surreal Portraiture Workshop'),
     ('', 'ورشة الكولاج الرقمي', 'Digital Collage Workshop'), ('', 'دورة التشريح في الفن', 'Anatomy in Art Course')]),
  ('محاضرات ولقاءات مختارة', 'SELECTED TALKS & PUBLIC ENGAGEMENTS', [('2021', 'How to Market Yourself as an Artist، جامعة الأميرة نورة، الرياض', 'How to Market Yourself as an Artist, Princess Nourah University, Riyadh'),
     ('2022', 'Artist Study: Rembrandt، Art Edge Training Center، جدة', 'Artist Study: Rembrandt, Art Edge Training Center, Jeddah'), ('2024', 'Your Future Features، منتدى مسك العالمي، الرياض', 'Your Future Features, Misk Global Forum, Riyadh')]),
  ('مشاريع فنية مشتركة', 'COLLABORATIVE ART PROJECTS', [('2022', 'Playback 80s، مع الفنان Nashmi والدي جي Raag، جدة', 'Playback 80s, in direct collaboration with artist Nashmi and DJ Raag, Jeddah')]),
  ('التعليم والشهادات (مختارات)', 'SELECTED EDUCATION & CERTIFICATIONS', [
     ('2008–2014', 'دراسة علم الفراسة وممارسته', 'Studied and practiced Physiognomy'), ('2013', 'مدرّب معتمد من Canadian Board ومركز Noble، جدة', 'Certified Trainer by the Canadian Board and Noble Center, Jeddah'),
     ('2013–2020', 'جامعة الملك عبدالعزيز، جدة: درس عمارة البيئة وعلم النفس، وتخصص في التسويق', 'King Abdulaziz University, Jeddah, Saudi Arabia: studied Landscape Architecture and Psychology, majored in Marketing'),
     ('2022–2023', 'شراكة مع الرياض آرت', 'Partnership with Riyadh Art'), ('2022', 'Artist Statement Masterclass، بينالي الدرعية للفن المعاصر', 'Artist Statement Masterclass, Diriyah Contemporary Art Biennale, Saudi Arabia'),
     ('2023', 'برنامج الإرشاد، هيئة الفنون البصرية، الرياض', 'Mentorship Program, Visual Arts Commission, Riyadh'), ('2023', 'Mixed Media Masterclass، معهد مسك للفنون، الرياض', 'Mixed Media Masterclass, Misk Art Institute, Riyadh'),
     ('2024', 'Color Theory & Pigment Mixing Masterclass، معهد مسك للفنون، الرياض', 'Color Theory & Pigment Mixing Masterclass, Misk Art Institute, Riyadh'), ('2025', 'Art Economy، Heartline، POUSH، باريس', 'Art Economy, Heartline, POUSH, Paris'),
     ('', 'أتمّ أكثر من 12 دورة على Udemy، منها The Art & Science of Figure Drawing و Dynamic Gesture و Shading', 'Completed over 12 courses on Udemy, including The Art & Science of Figure Drawing, Dynamic Gesture, and Shading')]),
  ('منشورات ولقاءات', 'PUBLICATIONS', [('2020', 'بودكاست Rwahil', 'Rwahil Podcast'), ('2021', 'لقاء تلفزيوني، SBC – Sa’at Shabab', 'TV Interview, SBC – Sa’at Shabab'), ('2022', 'مقال عن Emotional Art، Arab News', 'Article: Emotional Art feature, Arab News'),
     ('2024', 'نص أدبي عن عمل «كبرت»، كتبه الفنان والممثل Ahmad Salam', 'Literary piece about the artwork Kobart, written by artist and actor Ahmad Salam')])],
]
NOTE_AR = ['كتب الفنان بيانات المجموعات بالإنجليزية لموقعه، وترجمتها العربية هنا مسودة أولى بانتظار مراجعته. بيان «الخطوة الثالثة» ونص «أصل» كُتبا بالعربية، وترجمتهما الإنجليزية مسودة كذلك. والسيرة العربية مترجمة عن سيرته الإنجليزية، وأسماء المعارض والبرامج فيها باقية بحروفها اللاتينية إلى أن يثبّت الفنان صيغها العربية.',
           'نُشر «أصل» هنا مختصرًا: حُذفت الفقرات المنقولة عن مراجع في تاريخ التصوير وجبل الزيتون وباب العامود، وبقي كلام الفنان كما كتبه. موضع كل حذف عليه فاصل مخيوط.',
           'الأعمال التي لا يحمل سجلّها تاريخًا أو مقاسًا أو خامة تُركت بلا ذلك. الصور تملأ الصفحات وتُقصّ عند حوافها، وثبت الأعمال في آخر الكتاب يعرض كل عمل كاملًا مع رقم صفحته.',
           'صور الأعمال في هذه النسخة بدقة الموقع، وتُستبدل بها الأصول عالية الدقة قبل الطباعة.']
NOTE_EN = ['The artist wrote the statements for his collections in English, for his website; their Arabic versions here are first drafts awaiting his review. The statement “The Third Step” and the text “Origin” were written in Arabic, and their English versions are drafts as well. The Arabic curriculum vitae is translated from his English one; the names of exhibitions and programmes stay in Latin letters until the artist settles their Arabic forms.',
           '“Origin” is printed here abridged. The passages copied from reference works on the history of photography, the Mount of Olives and Damascus Gate are left out, and the artist’s own words stand as he wrote them. A stitched rule marks each omission.',
           'Works whose record gives no date, size or medium are left without them. The images fill the pages and are cut at their edges; the list of works at the end shows every work whole, with its page number.',
           'The images in this copy are at website resolution and will be replaced by the high-resolution originals before printing.']
def back():
    about = GAL['texts']['about']; paras = lambda s: [x.replace('\n', ' ').strip() for x in s.split('\n\n') if x.strip()]
    add('<div class="pg r"><div class="mp ar"><h2>عن الفنان</h2>' + ''.join(f'<p>{lat(esc(t))}</p>' for t in BIO_AR)
        + '<h3>بيان الفنان</h3>' + ''.join(f'<p>{lat(esc(t))}</p>' for t in STMT_AR) + '</div></div>'
        '<div class="pg l"><div class="mp en"><h2>About the Artist</h2>' + ''.join(f'<p>{esc(t)}</p>' for t in paras(about['bio_en'][0]))
        + '<h3>ARTIST’S STATEMENT</h3>' + ''.join(f'<p>{esc(t)}</p>' for t in paras(about['statement_en'][0])) + '</div></div>', a='about')
    for n, part in enumerate(CV):
        ar = ''.join(f'<section><h3>{ha}</h3>' + ''.join(f'<div><b>{ard(y).replace("–", "–")}</b><span>{lat(esc(a))}</span></div>' for y, a, e in rows) + '</section>' for ha, he, rows in part)
        en = ''.join(f'<section><h3>{esc(he)}</h3>' + ''.join(f'<div><b>{y}</b><span>{esc(e)}</span></div>' for y, a, e in rows) + '</section>' for ha, he, rows in part)
        add(f'<div class="pg r"><div class="cv ar">{"<h2>السيرة</h2>" if n == 0 else ""}{ar}</div></div><div class="pg l"><div class="cv en">{"<h2>Curriculum Vitae</h2>" if n == 0 else ""}{en}</div></div>', a='cv' if n == 0 else None)
    def works(first):
        def fn(ctx):
            seen = [w for w in ctx['work'] if w in WORKS]
            per = 36; chunk = seen[first*per:(first+2)*per]
            def cell(w):
                g = WORKS[w]; t = g.get('title') or {}; pages = ' · '.join(dict.fromkeys(ctx['work'][w]))
                l2 = f'{esc(t["ar"])} · {esc(t["en"])}' if t.get('ar') else ''
                bits = [str(g['year'])] if g.get('year') else []
                if (g.get('medium') or {}).get('en'): bits.append(esc(g['medium']['en']))
                if g.get('size'): bits.append(esc(g['size']))
                return f'<figure><div class="th"><img src="{im(w)}"></div><figcaption><b>{pages}</b>{"<br>"+l2 if l2 else ""}{"<br>"+", ".join(bits) if bits else ""}</figcaption></figure>'
            ha = '<div class="wk-h ar">ثبت الأعمال<span>الأرقام أرقام الصفحات. الأعمال كلها لأحمد حداد.</span></div>' if first == 0 else ''
            he = '<div class="wk-h en">List of Works<span>Numbers are page numbers. All works are by Ahmad Haddad.</span></div>' if first == 0 else ''
            return (f'<div class="pg r">{ha}<div class="wk">{"".join(cell(w) for w in chunk[:per])}</div></div>'
                    f'<div class="pg l">{he}<div class="wk">{"".join(cell(w) for w in chunk[per:])}</div></div>')
        return fn
    n_works = len({w for s in S for w, _ in s['works'] if w in WORKS})
    for i in range(0, (n_works + 71)//72): add(works(i*2), a='works' if i == 0 else None)
    add('<div class="pg r"><div class="mp ar"><h2>عن هذه النسخة</h2>' + ''.join(f'<p>{t}</p>' for t in NOTE_AR) + '</div></div>'
        '<div class="pg l"><div class="mp en"><h2>A Note on This Copy</h2>' + ''.join(f'<p>{t}</p>' for t in NOTE_EN) + '</div></div>', a='note')
    add('<div class="pg r"><div class="colo"><div class="ar">صُفّ هذا الكتاب بخط أميري للعربية وكريمسون برو للإنجليزية. قطعه ١٧ × ٢٤ سم، وهو الثالث في سلسلة من ثلاثة كتب عن أعمال أحمد حداد ونصوصه.</div>'
        '<div class="en">Set in Amiri and Crimson Pro. 17 × 24 cm. The third in a series of three books on the works and texts of Ahmad Haddad.</div>'
        f'<div class="ed">نسخة ــــــ من ــــــ<span>COPY ____ OF ____</span></div>{stitch(26)}</div></div><div class="pg l blue"></div>')

def build():
    ORIGIN['rows'] = rows = origin_rows()
    R = {'asl': rows}
    B.measure(R); B.set_shift('asl', rows); B.measure(R)
    front()
    for no, c in enumerate(CH, 1):
        opener(no, c); seq(c['seq'])
    installation(len(CH)+1)
    back()
    ctx = B.write('book3', TITLE_AR, cover())
    if ctx:
        shown = {w for w in ctx['work'] if w in WORKS}
        print('works shown:', len(shown), '| of', sum(1 for w in WORKS if not w.startswith('pens-')), 'outside the pen drawings')

if __name__ == '__main__':
    build()
