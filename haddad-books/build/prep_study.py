#!/usr/bin/env python3
"""Book 2 sources -> ordered blocks (data/book2/<key>.json) and plain chunk files for translation.
Third-party figures are left out: only the artist's own images and diagrams stay."""
import json, re, pathlib
from bs4 import BeautifulSoup, NavigableString
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT/'data/book2'; (OUT/'chunks').mkdir(parents=True, exist_ok=True)
L = json.load(open(ROOT/'data/src/pieces.json')); L = L if isinstance(L, list) else L['pieces']
P = {p['slug']: p for p in L}

def _inline(el):
    out = ''
    for c in el.children:
        if isinstance(c, NavigableString): out += str(c)
        elif c.name in ('strong', 'b', 'em', 'i'):
            t = 'b' if c.name in ('strong', 'b') else 'i'
            inner = _inline(c); core = inner.strip()
            if not core: out += ' ' if inner else ''; continue       # an empty tag only keeps its space
            out += (' ' if inner[0].isspace() else '') + f'<{t}>{core}</{t}>' + (' ' if inner[-1].isspace() else '')
        elif c.name == 'br': out += ' '
        elif c.name in ('figure', 'img', 'svg', 'figcaption'): continue
        else: out += _inline(c)
    return out
def inline(el):
    """text with only <b>/<i> kept; spaces at the edge of a tag are moved outside it"""
    return re.sub(r'\s+', ' ', _inline(el)).strip()

def blocks(html, prefix):
    body = BeautifulSoup(html, 'lxml').body
    B, part, skipped, n = [], -1, 0, [0]
    def add(t, ar, **kw):
        if t == 'table': B.append({'id': kw['tid'], 'part': part, 't': t, 'ar': '', **kw}); return   # no running number: ids of the text stay as they were
        if t != 'fig' and t != 'diagram' and not ar: return
        n[0] += 1; B.append({'id': f'{prefix}{n[0]:04d}', 'part': part, 't': t, 'ar': ar, **kw})
    def figure(f):
        nonlocal skipped
        cap = f.find('figcaption'); cap = inline(cap) if cap else ''
        if f.find('svg'): add('diagram', cap, svg=str(f.find('svg')))
        elif f.find('img') and f.find('img').get('src', '').startswith('/'): add('fig', cap, src=f.find('img')['src'])
        else: skipped += 1
    def walk(el):
        nonlocal part
        for k in el.children:
            name = getattr(k, 'name', None)
            if not name or name == 'nav': continue
            if name == 'h2': part += 1; add('h2', inline(k))
            elif name in ('h3', 'h4'): add('h3', inline(k))
            elif name == 'p':
                for f in k.find_all('figure'): figure(f)
                add('p', inline(k))
            elif name in ('ul', 'ol'):
                for i, li in enumerate(k.find_all('li', recursive=False), 1): add('li', inline(li), n=i if name == 'ol' else 0)
            elif name == 'blockquote': add('bq', inline(k))
            elif name == 'figure': figure(k)
            elif name == 'table':
                rows = [[inline(c) for c in tr.find_all(['th', 'td'])] for tr in k.find_all('tr')]
                tid = f'{prefix}T{len([b for b in B if b["t"] == "table"])+1}'
                add('table', '', rows=rows, tid=tid)
            elif name == 'div':
                if 'image-credits' in (k.get('class') or []): continue
                walk(k)
    walk(body)
    return B, skipped

def units(B, tables=False):
    """translation units: (id, type, arabic); the cells of the tables go to a file of their own"""
    U = []
    for b in B:
        if b['t'] == 'table':
            if not tables: continue
            for r, row in enumerate(b['rows']):
                for c, cell in enumerate(row):
                    if cell: U.append((f'{b["tid"]}.{r}.{c}', 'cell', cell))
        elif b['ar'] and not tables: U.append((b['id'], b['t'], b['ar']))
    return U

def keep(path, U):
    """write a chunk file for translation; one that exists with the same ids is left as it is"""
    if path.exists() and [l.split('\t')[0] for l in path.read_text().strip('\n').split('\n')] == [u[0] for u in U]: return
    path.write_text('\n'.join('\t'.join(u) for u in U) + '\n')

if __name__ == '__main__':
    # 1. the agal study (Arabic only): parts 0-13 are translated; in part 14 the numbered references stay as they are
    B, sk = blocks(P['العقال-أنموذجا']['body']['ar'], 'q')
    refs = False
    for b in B:
        if b['part'] == 14:
            if b['t'] == 'h3': refs = not b['ar'].startswith('ملحق')
            if b['t'] == 'h2': refs = False
            b['ref'] = refs and b['t'] != 'h3'
    B = [b for b in B if not (b['part'] == 14 and b['t'] == 'h3' and b['ar'].startswith('مصادر الصور'))]
    json.dump(B, open(OUT/'iqal.json', 'w'), ensure_ascii=False, indent=0)
    groups = [(0, 1, 2), (3,), (4,), (5, 6), (7, 8, 9), (10, 11, 12, 13, 14)]
    for gi, g in enumerate(groups, 1):
        U = units([b for b in B if b['part'] in g and not b.get('ref')])
        keep(OUT/'chunks'/f'iqal_{gi}.tsv', U)
        print(f'iqal_{gi}', len(U), 'units', sum(len(u[2].split()) for u in U), 'words')
    keep(OUT/'chunks'/'iqal_tables.tsv', units(B, tables=True) + [(b['id'], b['t'], b['ar']) for b in B if b['part'] == -1])
    print('third-party figures left out:', sk, '| own figures:', sum(b['t'] == 'fig' for b in B), '| diagrams:', sum(b['t'] == 'diagram' for b in B))
    # 2. two artist statements (Arabic only) for Book 3
    for key, slug in (('asl', 'أصل-origin-765'), ('kabirt', 'كبرت-ـ-البيان-الفني-٢٠٢٤-1135')):
        B, sk = blocks(P[slug]['body']['ar'], key[0])
        json.dump(B, open(OUT/f'{key}.json', 'w'), ensure_ascii=False, indent=0)
        U = units(B); keep(OUT/'chunks'/f'{key}.tsv', U)
        print(key, len(U), 'units', sum(len(u[2].split()) for u in U), 'words')
    # 3. the beauty study has the artist's own English; both sides are kept as separate flows
    for lang in ('ar', 'en'):
        B, sk = blocks(P['حدود-جمال-الرجل-السعودي-1117']['body'][lang], 'j' + lang[0])
        json.dump(B, open(OUT/f'jamal_{lang}.json', 'w'), ensure_ascii=False, indent=0)
        print('jamal', lang, len(B), 'blocks', {t: sum(b['t'] == t for b in B) for t in ('h2', 'h3', 'p', 'li', 'fig')})
