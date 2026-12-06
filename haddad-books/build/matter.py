"""Book 1: what goes where.  Sequence, pairings of texts and drawings, front and back matter.
Everything editorial lives here; build.py is the engine."""
import re

# ---------------------------------------------------------------- placement of single drawings (see build.place)
FIT = {
    'pens-052': {'style': 'width:235mm;left:-62mm;top:52mm'},
}

# ---------------------------------------------------------------- texts: drawing, treatment, extra spreads
# mode: T = drawing on one page, title on the other (side = page of the drawing) · TS = drawing across the spread,
# title above it · blue = short poem reversed on blue · small = a small file kept small
TEXT = {
    '1175': {'w': 'identity-011'},
    'pen':  {'w': 'pens-051', 'side': 'l'},
    # 1 — 2017–2019
    '706': {'w': 'pens-037', 'mode': 'small', 'style': 'width:80mm;left:45mm;top:92mm'},
    '714': {'w': 'pens-046'},
    '12':  {'w': 'pens-006', 'blue': True},
    '695': {'w': 'pens-023', 'side': 'l'},
    '55':  {'w': 'pens-034', 'extras': [('img2', 'pens-016', 'baseera-001')]},
    '26':  {'w': 'pens-041', 'extras': [('img2', 'pens-004', 'pens-020'), ('flood', 'الفراشات لا ترف<br>الا في وحدتك', 'butterflies flutter only in your loneliness')]},
    '686': {'w': 'pens-015', 'side': 'l'},
    '690': {'w': 'pens-018', 'blue': True},
    '670': {'w': 'pens-003', 'side': 'l'},
    '666': {'w': 'pens-054'},
    '662': {'w': 'baseera-002', 'extras': [('spread', 'pens-011'), ('spread', 'pens-056')]},
    '675': {'w': 'pens-012'},
    '729': {'w': 'pens-033', 'extras': [('spread', 'pens-027', {'mode': 'cover'}), ('spread', 'pens-036')]},
    # 2 — 2020
    '726': {'w': 'pens-042', 'side': 'l'},
    '719': {'w': 'pens-024', 'blue': True, 'extras': [('spread', 'pens-017')]},
    '680': {'w': 'pens-039', 'mode': 'blue'},
    '699': {'w': 'pens-019', 'extras': [('flood', 'وأنك حوت', 'and that you are a whale')]},
    # 3 — 2022–2023
    '632': {'w': 'baseera-004', 'extras': [('line', 'pens-035', 'أرى ريش جناحك<br>في كل مكان', 'I see the feathers of your wing everywhere')]},
    '1057': {'w': 'pens-049', 'side': 'l'},
    '653': {'w': 'pens-053', 'blue': True},
    '637': {'w': 'pens-047', 'extras': [('line', 'pens-008', 'أنا معك', 'I am with you'), ('spread', 'communication-001')]},
    '627': {'w': 'pens-040', 'side': 'l', 'extras': [('flood', 'وأعلم أننا<br>نسير على الماء', 'and I know we are walking on water')]},
    '733': {'w': 'pens-001'},
    '642': {'w': 'pens-028', 'mode': 'blue'},
    '6':   {'w': 'pens-032', 'side': 'l'},
    '750': {'w': 'communication-003'},
    '752': {'w': 'pens-029', 'extras': [('over', 'pens-030', 'width:356mm;left:-8mm;top:12mm', 'في هذا الكوكب', 'مكان للدوائر', 'on this planet there is room for circles'),
                                        ('spread', 'pens-045'), ('spread', 'pens-055')]},
    '763': {'w': 'kinda-self-portraits-008', 'side': 'l', 'extras': [('line', 'kinda-self-portraits-006', 'أنت في عالم المكعبات<br>مكعبٌ مفرد', 'You, in the world of cubes, are a single cube')]},
    '760': {'w': 'pens-026'},
    '1056': {'w': 'pens-044', 'blue': True},
    '1058': {'w': 'pens-005', 'side': 'l'},
    # 4 — 2025–2026
    '1173': {'w': 'pens-022'},
    '1174': {'w': 'pens-038', 'side': 'l', 'extras': [('line', 'pens-025', 'كمفردة تزن قصيدة', 'like a single word that weighs a poem')]},
    '1171': {'w': 'pens-048', 'blue': True},
}

# life notes come from the artist's own CV; names he has not given in Arabic stay in Latin letters
CHAPTERS = [
    {'ar': 'هناك فراشة<br>في فمي', 'en': 'There Is a Butterfly<br>in My Mouth', 'yr_ar': '٢٠١٧ — ٢٠١٩', 'yr_en': '2017 — 2019', 'w': 'pens-052',
     'poems': ['706', '714', '12', '695', '55', '26', '686', '690', '670', '666', '662', '675', '729'],
     'notes_ar': [('٢٠١٨', '«أزرق»، معرض فردي، Ash Café، جدة'), ('٢٠١٨–٢٠٢٠', 'مدير فني ومعلّم فنون، متحف عبدالرؤوف خليل، جدة'), ('٢٠١٩', 'تأسيس مجموعة DaBlueHands')],
     'notes_en': [('2018', 'Azraq, solo exhibition, Ash Café, Jeddah'), ('2018–2020', 'Art director and art teacher, Abdulraouf Khalil Museum, Jeddah'), ('2019', 'Founds DaBlueHands Collective')]},
    {'ar': 'لم ارسم نفسي<br>ولا لمره بجناح', 'en': 'I Never Drew Myself,<br>Not Even Once, with a Wing', 'yr_ar': '٢٠٢٠', 'yr_en': '2020', 'w': 'pens-031',
     'poems': ['726', '719', '680', '699'],
     'notes_ar': [('٢٠٢٠', 'Reflection، معرض فردي، Azur Gallery، جدة'), ('٢٠٢٠–٢٠٢٣', 'مشروع Your Artistic Reflection')],
     'notes_en': [('2020', 'Reflection, solo exhibition, Azur Gallery, Jeddah'), ('2020–2023', 'Your Artistic Reflection, long-term project')]},
    {'ar': 'في هذا الكوكب<br>مكان للدوائر', 'en': 'On This Planet There Is<br>Room for Circles', 'yr_ar': '٢٠٢٢ — ٢٠٢٣', 'yr_en': '2022 — 2023', 'w': 'pens-021',
     'poems': ['632', '1057', '653', '637', '627', '733', '642', '6', '750', '752', '763', '760', '1056', '1058'],
     'notes_ar': [('٢٠٢٢–٢٠٢٣', 'معلّم فنون مع الرياض آرت ونور الرياض وحي جميل'), ('٢٠٢٣', 'Sindbad: I See the Land، معرض جماعي، جدة'),
                  ('٢٠٢٣', 'Madinah Arts Symposium، فنانًا ومديرًا فنيًا'), ('٢٠٢٣', 'تأسيس حداد استديو، حي جاكس، الرياض')],
     'notes_en': [('2022–2023', 'Art educator with Riyadh Art, Noor Riyadh and Hayy Jameel'), ('2023', 'Sindbad: I See the Land, group exhibition, Jeddah'),
                  ('2023', 'Madinah Arts Symposium, artist and art director'), ('2023', 'Founds Haddad Studio, JAX District, Riyadh')]},
    {'ar': 'نحن نلهث<br>يا ورد', 'en': 'We Are Panting,<br>O Roses', 'yr_ar': '٢٠٢٥ — ٢٠٢٦', 'yr_en': '2025 — 2026', 'w': 'pens-002',
     'poems': ['1173', '1174', '1171'],
     'notes_ar': [('٢٠٢٤', 'إقامة Intermix، الدرعية – جاكس'), ('٢٠٢٤', 'Delicacy of Dualities، معرض جماعي، الرياض'), ('٢٠٢٥', 'إقامة مسك الفنية، الدورة العاشرة، الرياض'),
                  ('٢٠٢٥', 'إقامة Intermix، POUSH، باريس'), ('٢٠٢٥', 'The Lost Other، معرض جماعي، باريس'), ('٢٠٢٥', 'The Nest، Al Riwaq Art Space، المنامة')],
     'notes_en': [('2024', 'Intermix Residency, Diriyah – JAX'), ('2024', 'Delicacy of Dualities, group exhibition, Riyadh'), ('2025', 'Misk Art Residency, Cycle 10, Riyadh'),
                  ('2025', 'Intermix Residency, POUSH, Paris'), ('2025', 'The Lost Other, group exhibition, Paris'), ('2025', 'The Nest, Al Riwaq Art Space, Manama')]},
]
CH_AR = ['هناك فراشة في فمي', 'لم ارسم نفسي ولا لمره بجناح', 'في هذا الكوكب مكان للدوائر', 'نحن نلهث يا ورد']
CH_EN = ['There Is a Butterfly in My Mouth', 'I Never Drew Myself, Not Even Once, with a Wing', 'On This Planet There Is Room for Circles', 'We Are Panting, O Roses']

def essays(GAL):
    pen = GAL['texts']['collections']['pens']
    return {'pen': {'title_ar': 'وكان القلم أولًا', 'title_en': 'And the Pen Came First', 'date': 'يونيو ٢٠٢٤ · JUNE 2024', 'ar': pen['ar'], 'en': pen['en']}}

# ---------------------------------------------------------------- cover (front on the left: the book opens from the right)
def cover(im):
    return (f'<div class="pg r blue"><div class="bk-ar">فأنا يا صديقتي أخيط الحياة<br>بالرسم والشعر</div><div class="bk-en">for I, my friend, stitch life<br>with drawing and poetry</div>'
            f'<div class="bk-pub">حداد استديو · HADDAD STUDIO</div></div>'
            f'<div class="pg l"><img class="hand" src="{im("pens-051")}"><div class="cv-ar">أخيط الحياة<br>بالرسم والشعر</div><div class="cv-en">I Stitch Life with Drawing and Poetry</div>'
            f'<div class="cv-au">أحمد حداد <span>AHMAD HADDAD</span></div><div class="spine">{"".join("<i></i>" for _ in range(13))}</div></div>')

# ---------------------------------------------------------------- front matter
RIGHTS_AR = '© أحمد حداد. جميع الحقوق محفوظة.<br>النصوص والرسوم للفنان.<br>الترجمة الإنجليزية مسودة أولى بانتظار مراجعته.<br>حداد استديو، حي جاكس، الرياض.<br>نسخة مراجعة.'
RIGHTS_EN = '© Ahmad Haddad. All rights reserved.<br>Texts and drawings by the artist.<br>The English translation is a first draft awaiting his review.<br>Haddad Studio, JAX District, Riyadh.<br>Review copy.'

def front(add, place, im, stitch, capt):
    # inside cover | half-title
    add('<div class="pg r blue"></div><div class="pg l"><div class="ht-ar">أخيط الحياة<br>بالرسم والشعر</div><div class="ht-en">I Stitch Life with Drawing and Poetry</div></div>')
    # frontispiece | title page
    add(f'<div class="pg r">{place("pens-050")}</div>'
        '<div class="pg l"><div class="tp-au">أحمد حداد<span>AHMAD HADDAD</span></div><div class="tp-ar">أخيط الحياة<br>بالرسم والشعر</div>'
        '<div class="tp-en">I Stitch Life with Drawing and Poetry</div><div class="tp-sub">نصوص ورسوم، ٢٠١٧–٢٠٢٦<span>TEXTS AND DRAWINGS, 2017–2026</span></div>'
        '<div class="tp-pub">حداد استديو · HADDAD STUDIO</div></div>', [('pens-050', 'r')])
    # epigraph: the thread crosses the opened book
    add(f'<img class="abs" style="width:360mm;left:64mm;top:-33mm" src="{im("pens-014")}">'
        '<div class="epi"><div class="e-ar">فأنا يا صديقتي<br>أخيط الحياة<br>بالرسم والشعر</div><div class="e-en">for I, my friend,<br>stitch life<br>with drawing and poetry</div>'
        '<div class="e-src">من «فالتتركيني أحبك»، ٢٠١٨ · from “Let Me Love You”, 2018</div></div>'
        f'<div class="rights ar">{RIGHTS_AR}</div><div class="rights en">{RIGHTS_EN}</div>', [('pens-014', 'x')])
    # contents
    def toc(ctx):
        A, ard = ctx['anchor'], ctx['ard']
        ar = [('أستحي من لغتي العربية', A['text:1175']), ('وكان القلم أولًا', A['text:pen'])]
        en = [('I Am Embarrassed by My Arabic', A['text:1175']), ('And the Pen Came First', A['text:pen'])]
        for i, c in enumerate(CHAPTERS):
            ar.append((f'<b>{ard(i+1)}</b>{CH_AR[i]}<i>{c["yr_ar"].replace(" — ", "–")}</i>', A[f'ch:{i+1}']))
            en.append((f'<b>{i+1}</b>{CH_EN[i]}<i>{c["yr_en"].replace(" — ", "–")}</i>', A[f'ch:{i+1}']))
        ar += [('فهرس النصوص', A['idx']), ('ثبت الأعمال', A['works']), ('عن النص والترجمة', A['note']), ('عن الفنان', A['about'])]
        en += [('Index of Texts', A['idx']), ('List of Works', A['works']), ('A Note on the Text and the Translation', A['note']), ('About the Artist', A['about']), ('Notes', A['notes']+1)]
        return ('<div class="pg r"><div class="mp ar"><h2>المحتويات</h2><div class="toc">' + ''.join(f'<div><span>{t}</span><u>{ard(p)}</u></div>' for t, p in ar) + '</div></div></div>'
                '<div class="pg l"><div class="mp en"><h2>Contents</h2><div class="toc">' + ''.join(f'<div><span>{t}</span><u>{p}</u></div>' for t, p in en) + '</div></div></div>')
    add(toc)

# ---------------------------------------------------------------- back matter
NOTE_AR = ['كُتبت هذه النصوص بين عامي ٢٠١٧ و٢٠٢٦، ونُشرت في مدونة الفنان وفي مجلة الاستديو. التواريخ المثبتة تواريخ النشر الأول.',
           'حافظت هذه الطبعة على إملاء الكاتب كما هو: «كنتي» و«انتي» و«فالتتركيني»، والهمزات التي يسقطها، والفواصل التي يتجنبها. هذا الإملاء جزء من صوته، وقد كتب عنه بنفسه في النص الذي يفتتح الكتاب. اقتصر التصحيح على أخطاء الطباعة الواضحة.',
           'النصوص التي لا عنوان لها عُنونت بسطرها الأول، وبقيت الأرقام التي عنون بها الكاتب بعض نصوصه كما وضعها.',
           'الرسوم كلها للفنان. اختير لكل نص رسم يقاربه في الصورة أو في السؤال، وهذا الاقتران اجتهاد من التحرير يراجعه الفنان.',
           'الترجمة الإنجليزية مسودة أولى تتبع الأصل سطرًا بسطر، وتنتظر مراجعة الكاتب قبل أي طباعة.']
NOTE_EN = ['These texts were written between 2017 and 2026 and appeared on the artist’s blog and in the studio’s journal. The dates given are those of first publication.',
           'This edition keeps the writer’s spelling as it is: the hamzas he drops, the commas he avoids, the feminine endings written as they are spoken. That spelling is part of his voice, and he writes about it himself in the text that opens the book. Corrections are limited to evident typing slips.',
           'Untitled texts take their first line as a title. The numerals the writer used as titles stand as he set them.',
           'All drawings are by the artist. Each text is paired with a drawing that meets it in image or in question; the pairing is an editorial proposal for the artist to review.',
           'The English translation is a first draft. It follows the Arabic line by line, so that each line faces its original across the gutter, and it awaits the writer’s review before any printing. Words that were English in the original are set in italics.']
# short notes for the English reader; each is tied to the page where its word first appears
NOTES = [
    (r'Mohammed Abdu', 'Mohammed Abdu', 'Saudi singer, known as “the Artist of the Arabs”.'),
    (r'Talal', 'Talal', 'Talal Maddah, the Saudi singer and composer who died on stage in Abha in 2000.'),
    (r'nah[aā]wand', 'Nahawand', 'a melodic mode (maqam) of Arabic music, close to the Western minor scale.'),
    (r'bar[hḥ]a', 'Barha', 'the open yard between the houses of an old Hijazi quarter.'),
    (r'\bn[uū]n\b', '“Be”', '<i>kun</i>, the command of creation in the Quran, written with two letters, kāf and nūn.'),
    (r'no resolve|found in him no', '“We found in him no resolve”', 'Quran 20:115, on Adam, who forgot.'),
    (r'[Ss]trike with your foot', '“Strike with your foot”', 'Quran 38:42, said to Job; a spring rises where he strikes.'),
    (r'Mu.?[aā]wiya', 'Mu‘āwiya’s hair', 'the proverbial thread of the first Umayyad caliph, which never snaps: when people pull he slackens, when they slacken he pulls.'),
    (r'Spacetoon', 'Spacetoon', 'an Arabic television channel for children.'),
    (r'Layla', 'Layla', 'the beloved of the poet Qays, who became “Majnun Layla”, the one mad for Layla.'),
    (r'Jal[iī]la', 'al-Jalīla', 'al-Jalīla bint Murra, of the pre-Islamic War of Basus; her brother killed her husband.'),
    (r'ghab[aā]na|ghubna', 'Ghabāna', 'the embroidered cloth wound as a turban in the Hijaz. <i>Ghubn</i>, a word one vowel away, is the feeling of being wronged.'),
    (r'd[iī]w[aā]n', 'Dīwān', 'a poet’s collected poems.'),
    (r'maww[aā]l', 'Mawwāl', 'a sung improvisation that opens or interrupts a song.'),
    (r'U[hḥ]ud', 'Aḥad, Uḥud, Aḥmad'.replace('ḥ', 'h'), '“the One”, a name of God; the mountain north of Madinah; and the poet’s own name.'),
    (r'\b[Dd]ome\b', 'The Dome', 'the Green Dome over the Prophet’s Mosque in Madinah, the city where the artist was born.'),
    (r'.iq[aā]l', '‘Iqāl', 'the black cord that holds the head-cloth in place.'),
    (r'ghunna|idgh[aā]m|tanw[iī]n', 'Ghunna, idghām, tanwīn', 'terms from the rules of reciting the Quran: a nasal hum, the merging of one letter into the next, the n-sound that ends an indefinite noun.'),
    (r'ta[hḥ]iyy[aā]t', 'Tahiyyāt', 'the words said while seated in prayer.'),
    (r'\bcloak\b', 'The cloak', 'an echo of the saying attributed to the mystic al-Hallaj (d. 922): “There is nothing in the cloak but God.”'),
    (r'Hussein|[HḤ]usayn', 'Hussein', 'grandson of the Prophet, killed at Karbala in 680.'),
]

def norm_ar(s):
    s = re.sub(r'\s+([،.])', r'\1', s)
    s = re.sub(r'([،])(?=\S)', r'\1 ', s)
    s = re.sub(r'\.(?=[ء-ي])', '. ', s)
    s = re.sub(r'\s{2,}', ' ', s).strip()
    return s.translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def back(add, place, im, stitch, capt, POEMS, WORKS, META, GAL, ard, esc, datestr):
    about = GAL['texts']['about']
    # index of texts
    def idx(ctx):
        A = ctx['anchor']; order = ['1175', 'pen'] + [p for c in CHAPTERS for p in c['poems']]
        ar = en = ''
        for k in order:
            if k == 'pen': ta, te, da, de = 'وكان القلم أولًا', 'And the Pen Came First', 'يونيو ٢٠٢٤', 'June 2024'
            else:
                p = POEMS[k]; d = datestr(p).split(' · '); ta, te, da, de = p['title_ar'], p['title_en'], d[0], d[1].title()
            ar += f'<div><u>{ard(A["text:"+k])}</u><span>{esc(ta)}</span><i>{da}</i></div>'
            en += f'<div><u>{A["text:"+k]}</u><span>{esc(te)}</span><i>{de}</i></div>'
        return (f'<div class="pg r"><div class="mp ar"><h2>فهرس النصوص</h2><div class="idx">{ar}</div></div></div>'
                f'<div class="pg l"><div class="mp en"><h2>Index of Texts</h2><div class="idx">{en}</div></div></div>')
    add(idx, a='idx')
    # list of works
    def works(ctx):
        seen = [w for w in ctx['work']]
        def cell(w):
            g = WORKS[w]; t = g.get('title') or {}; pg = ctx['work'][w]
            pages = ' · '.join(dict.fromkeys(pg))
            l2 = f'{esc(t["ar"])} · {esc(t["en"])}' if t.get('ar') else ''
            bits = [str(g['year'])] if g.get('year') else []
            if (g.get('medium') or {}).get('en'): bits.append(esc(g['medium']['en']))
            if g.get('size'): bits.append(esc(g['size']))
            return (f'<figure><div class="th"><img src="{im(w)}"></div><figcaption><b>{pages}</b>{"<br>"+l2 if l2 else ""}{"<br>"+", ".join(bits) if bits else ""}</figcaption></figure>')
        half = (len(seen)+1)//2
        return (f'<div class="pg r"><div class="wk-h ar">ثبت الأعمال<span>الأرقام أرقام الصفحات. الأعمال كلها لأحمد حداد.</span></div><div class="wk">{"".join(cell(w) for w in seen[:half])}</div></div>'
                f'<div class="pg l"><div class="wk-h en">List of Works<span>Numbers are page numbers. All works are by Ahmad Haddad.</span></div><div class="wk">{"".join(cell(w) for w in seen[half:])}</div></div>')
    add(works, a='works')
    # note on the text
    add('<div class="pg r"><div class="mp ar"><h2>عن النص والترجمة</h2>' + ''.join(f'<p>{t}</p>' for t in NOTE_AR) + '</div></div>'
        '<div class="pg l"><div class="mp en"><h2>A Note on the Text and the Translation</h2>' + ''.join(f'<p>{t}</p>' for t in NOTE_EN) + '</div></div>', a='note')
    # about the artist: his own bio and statement
    st_ar = [about['statement_ar'][0], about['statement_ar'][1].split('المعرفي.')[0] + 'المعرفي.']
    paras = lambda s: [x.replace('\n', ' ').strip() for x in s.split('\n\n') if x.strip()]
    add('<div class="pg r"><div class="mp ar"><h2>عن الفنان</h2>' + ''.join(f'<p>{esc(norm_ar(t))}</p>' for t in about['bio_ar'])
        + '<h3>بيان الفنان</h3>' + ''.join(f'<p>{esc(norm_ar(t))}</p>' for t in st_ar) + '</div></div>'
        '<div class="pg l"><div class="mp en"><h2>About the Artist</h2>' + ''.join(f'<p>{esc(t)}</p>' for t in paras(about['bio_en'][0]))
        + '<h3>ARTIST’S STATEMENT</h3>' + ''.join(f'<p>{esc(t)}</p>' for t in paras(about['statement_en'][0])) + '</div></div>', a='about')
    # notes for the English reader, facing a drawing
    def notes(ctx):
        out = ''
        for rx, head, body in NOTES:
            pg = ctx['find'](rx)
            if pg is None: print('  note without a match, left out:', head); continue
            out += f'<p><b>{head}</b> <u>{pg}</u> {body}</p>'
        return f'<div class="pg r">{place("pens-007")}</div><div class="pg l"><div class="mp en nt"><h2>Notes</h2>{out}</div></div>'
    add(notes, [('pens-007', 'r')], a='notes')
    # a page of blue | the page left for the pen
    add('<div class="pg r blue"></div><div class="pg l"><div class="pen">تُركت هذه الصفحة للقلم · THIS PAGE IS LEFT FOR THE PEN</div></div>')
    # colophon | inside back cover
    add('<div class="pg r"><div class="colo"><div class="ar">صُفّ هذا الكتاب بخط أميري للعربية وكريمسون برو للإنجليزية. قطعه ١٧ × ٢٤ سم. يُجلَّد بكعب مكشوف مخيوط بخيط أزرق بلون الحبر الجاف. في كل نسخة من الطبعة المحدودة صفحة تُركت للقلم، يرسم عليها الفنان بيده.</div>'
        '<div class="en">Set in Amiri and Crimson Pro. 17 × 24 cm. Bound with an exposed spine, sewn in thread the blue of a ballpoint pen. In every copy of the limited edition one page is left for the pen, and the artist draws on it by hand.</div>'
        f'<div class="ed">نسخة ــــــ من ــــــ<span>COPY ____ OF ____</span></div>{stitch(26)}</div></div><div class="pg l blue"></div>')
