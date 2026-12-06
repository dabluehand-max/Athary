#!/usr/bin/env python3
"""Normalise the literary texts (Arabic source + English draft translations)
into data/poems.json.  Arabic structure is authoritative; English lines are
mapped onto it line by line."""
import json, re, html, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
pieces = json.load(open(ROOT/'data/src/pieces.json'))['pieces']
lit = sorted([p for p in pieces if p['section']=='literary'], key=lambda p:p['date'])

SEP = re.compile(r'^[\sـ_\-–—\.]+$')
def num(slug): return slug.rsplit('-',1)[-1]

# unambiguous typo fixes, logged in data/textlog.md  (id, old, new)
FIXES = [
 ('706','أريذ أن أقبض','أريد أن أقبض'),
 ('1058','ولم يشهق y','ولم يشهق'),
 ('6','جرجتني','جرحتني'),
 ('719','جداََ','جداً'),
 ('699','لا ماكان الان','لا مكان الان'),
 ('637','لكن أسعد','لكان أسعد'),
]
TITLE_AR = {'714':'تعلم انك ستحيا','729':'٣','637':'٣.','627':'١.',
 '1173':'خطوة في عشب أخضر بارد','1174':'كنتي بين يدي عيسى',
 '680':'الفنان يتسائل منزعجاً','1175':'أستحي من لغتي العربية'}
FIRSTLINE = {'729','637','627'}            # numbered, untitled: show first line in lists
PROSE = {'1175'}
NOTE_FROM = {'733':'من رسائل الإيميل:'}
DROP_FIRST = {'729':'٣'}

FIXSEEN=set(); CURPID=['']; LOG=[]
def clean(s):
    s = html.unescape(s).replace('\xa0',' ')
    s = re.sub(r'<[^>]+>','',s)
    s = re.sub(r'[ \t]+',' ',s).strip()
    if s=='\\': return ''
    for fid,old,new in FIXES:
        if fid==CURPID[0] and old in s:
            s=s.replace(old,new,1)
            if (fid,old) not in FIXSEEN:
                FIXSEEN.add((fid,old)); LOG.append((fid,old,new))
    return s

def paragraphs(body):
    body = re.sub(r'<figure.*?</figure>','',body,flags=re.S)
    body = re.sub(r'<img[^>]*>','',body)
    body = re.sub(r'<br\s*/?>','\n',body)
    if '<p' not in body:
        parts=[body]
    else:
        # text outside <p> is kept as its own paragraph
        parts = re.split(r'</p>|<p[^>]*>', body)
    out=[]
    for part in parts:
        raw = re.sub(r'<[^>]+>','',part)
        if not raw.strip():
            out.append(None); continue
        out.append(raw)
    return out

def structure(pid, body):
    paras = paragraphs(body)
    real = [p for p in paras if p]
    single = sum(1 for p in real if len([l for l in p.split('\n') if l.strip()])==1)
    airy = len(real)>6 and single/len(real) > .6
    stanzas=[]; cur=[]
    def flush():
        nonlocal cur
        if cur: stanzas.append(cur); cur=[]
    for p in paras:
        if p is None:
            if not airy: flush()
            continue
        lines = p.split('\n')
        trailing_break = False   # trailing <br> in the source proved to be editor noise
        if airy:
            for l in lines:
                l=clean(l)
                if l: cur.append(l)
            if trailing_break: flush()
        else:
            for l in lines:
                c=clean(l)
                if c: cur.append(c)
                else: flush()
            flush()
    flush()
    return stanzas, airy

# print spelling of transliterations: long vowels keep their macron, dotted letters lose the dot
PLAIN = str.maketrans({'ḥ':'h','ṣ':'s','ṭ':'t','ḍ':'d','ẓ':'z','Ḥ':'H','Ṣ':'S','Ṭ':'T','Ḍ':'D','Ẓ':'Z','ʿ':'‘','ʾ':'’'})
def en_blocks():
    d={}
    for f in sorted((ROOT/'data').glob('poems_en_*.txt')):
        cur=None
        for line in f.read_text().translate(PLAIN).split('\n'):
            if line.startswith('### '):
                parts=[x.strip() for x in line[4:].split('|')]
                cur=parts[0]; d[cur]={'title':parts[1],'lines':[], 'paras':[[]]}
            elif cur:
                if line.strip():
                    d[cur]['lines'].append(line.strip()); d[cur]['paras'][-1].append(line.strip())
                elif d[cur]['paras'][-1]:
                    d[cur]['paras'].append([])
    return d

EN = en_blocks()
out=[]; log=[]; bad=0
for p in lit:
    pid=num(p['slug']); body=p['body']['ar']
    FIXSEEN.clear(); CURPID[0]=pid
    en=EN[pid]
    item={'id':pid,'slug':p['slug'],'date':p['date'],
          'title_ar':TITLE_AR.get(pid,p['title']['ar']).strip(' .') if pid not in ('637','627') else TITLE_AR[pid],
          'title_en':en['title'],'firstline':pid in FIRSTLINE}
    if pid in PROSE:
        paras=[]
        for par in paragraphs(body):
            if par is None: continue
            for sub in re.split(r'\n\s*\n', par):
                ls=[clean(l) for l in sub.split('\n') if clean(l)]
                if ls: paras.append(ls)
        enp=[q for q in en['paras'] if q]
        item['kind']='prose'
        if len(paras)!=len(enp):
            print('PROSE MISMATCH',pid,len(paras),len(enp)); bad+=1
        item['blocks']=[{'type':'para','ar':a,'en':e} for a,e in zip(paras,enp)]
        out.append(item); continue
    stanzas,airy=structure(pid,body)
    if pid in DROP_FIRST:
        assert stanzas[0][0]==DROP_FIRST[pid]; stanzas[0]=stanzas[0][1:]
    # separators / notes
    blocks=[]; note=False
    for st in stanzas:
        cur=[]
        for l in st:
            if pid in NOTE_FROM and l.startswith(NOTE_FROM[pid]): 
                if cur: blocks.append({'type':'note' if note else 'lines','ar':cur}); cur=[]
                note=True
            if SEP.match(l):
                if cur: blocks.append({'type':'note' if note else 'lines','ar':cur}); cur=[]
                if not blocks or blocks[-1]['type']!='sep': blocks.append({'type':'sep'})
            else: cur.append(l)
        if cur: blocks.append({'type':'note' if note else 'lines','ar':cur})
    while blocks and blocks[-1]['type']=='sep': blocks.pop()
    # a closing date line becomes its own block
    if blocks and blocks[-1]['type']=='lines' and len(blocks[-1]['ar'])>1 and re.match(r'^[\d٠-٩/\.\-\s]+$', blocks[-1]['ar'][-1]):
        d8=blocks[-1]['ar'].pop(); blocks.append({'type':'date','ar':[d8]})
    # 733: the separator before the note is not an ornament
    if pid in NOTE_FROM:
        blocks=[b for i,b in enumerate(blocks) if not (b['type']=='sep' and i+1<len(blocks) and blocks[i+1]['type']=='note')]
    # map english
    enl=[l for l in en['lines']]
    if pid in DROP_FIRST: enl=enl[1:]
    enl=[l for l in enl if l!='*']
    enl=[l[2:] if l.startswith('~ ') else l for l in enl]
    n_ar=sum(len(b['ar']) for b in blocks if b['type']!='sep')
    if n_ar!=len(enl):
        bad+=1; print(f'LINE MISMATCH {pid} {p["title"]["ar"]}: ar={n_ar} en={len(enl)}')
        # show alignment help
        arl=[l for b in blocks if b['type']!='sep' for l in b['ar']]
        for i in range(max(len(arl),len(enl))):
            print('   ',i+1,'|',arl[i] if i<len(arl) else '—','|',enl[i] if i<len(enl) else '—')
    i=0
    for b in blocks:
        if b['type']=='sep': continue
        b['en']=enl[i:i+len(b['ar'])]; i+=len(b['ar'])
    item.update(kind='poem',airy=airy,blocks=blocks)
    out.append(item)
json.dump(out,open(ROOT/'data/poems.json','w'),ensure_ascii=False,indent=1)
(ROOT/'data/textlog.md').write_text('# تصحيحات طباعية أُجريت على النص العربي\n\n'+'\n'.join(f"- ({a}) «{b}» ← «{c}»" for a,b,c in LOG)+'\n')
missing=[(a,b) for a,b,c in FIXES if (a,b) not in {(x,y) for x,y,z in LOG}]
print('fixes not applied:',missing)
for it in out:
    nl=sum(len(b.get('ar',[])) for b in it['blocks'])
    print(it['id'].rjust(5), it['date'], it['kind'], 'airy' if it.get('airy') else '    ', f"{len(it['blocks'])}bl {nl}ln", it['title_ar'],'|',it['title_en'])
print('bad',bad)
