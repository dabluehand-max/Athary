#!/usr/bin/env python3
"""webp -> print-friendly JPEG.  Pen drawings get their paper pushed to pure
white so the drawing sits directly on the book page."""
import sys, pathlib, numpy as np
from PIL import Image, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DST = ROOT/'assets/img', ROOT/'assets/plates'
DST.mkdir(exist_ok=True)
# white point per work (fraction of paper brightness that becomes pure white)
WP = {'default':0.93, **{f'pens-{n:03d}':0.87 for n in (8,9,49,50,52,53,54,55,56)}, 'pens-042':0.86,'pens-047':0.84,'pens-043':0.86,'pens-051':0.76,'pens-007':0.95}
WP.update({'pens-047':0.90,'kinda-self-portraits-008':0.88,'kinda-self-portraits-007':0.90,'kinda-self-portraits-006':0.92,
           'identity-011':0.86,'identity-012':0.88,'communication-003':0.94,'the-feminine-005':0.90,
           'baseera-001':0.93,'baseera-002':0.93,'baseera-004':0.93})
RAW = {'baseera-003'}   # ids kept as photographed (no paper removal)
def is_line_work(wid):
    """paper removal is for pen drawings and the few sketchbook pages listed in WP; paintings and collages stay as shot"""
    return wid not in RAW and (wid.startswith('pens-') or wid in WP)
# crops for sketchbook photographs: fractions (left, top, right, bottom)
CROP = {'identity-011':(0.03,0.03,0.90,0.93), 'identity-012':(0.13,0.03,0.86,0.97),
        'kinda-self-portraits-008':(0.05,0.02,0.97,0.86), 'communication-003':(0.03,0.02,0.98,0.95)}

def paper_white(im, wp):
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    lum = a.mean(axis=2)
    thr = np.percentile(lum, 55)
    bg = np.median(a[lum>=max(thr,150)], axis=0)          # paper colour
    # low-frequency illumination map (handles uneven scans / photos)
    small = im.convert('RGB').resize((max(8,im.width//16), max(8,im.height//16)), Image.LANCZOS)
    s = np.asarray(small).astype(np.float32)
    sl = s.mean(axis=2)
    s[sl < bg.mean()*0.82] = bg                          # ignore drawn areas
    illum = Image.fromarray(np.clip(s,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BICUBIC)
    il = np.asarray(illum).astype(np.float32)
    out = a / np.maximum(il,1) / wp
    out = np.clip(out,0,1)
    # gentle shoulder so faint pen pressure survives
    out = out ** 1.06
    # snap the last traces of paper tone to pure white (no visible image edge on the page)
    out = np.clip((out - 0.0) / 0.955, 0, 1)
    m = out.min(axis=2, keepdims=True)
    out = np.where(m > 0.90, 1 - (1-out) * np.clip((0.985 - m) / 0.085, 0, 1), out)
    return Image.fromarray((out*255+0.5).astype(np.uint8))

def run(ids=None, dst=DST):
    for f in sorted(SRC.glob('*.webp')):
        wid = f.stem
        if ids and wid not in ids: continue
        im = Image.open(f).convert('RGB')
        if wid in CROP:
            l,t,r,b = CROP[wid]; im = im.crop((int(l*im.width),int(t*im.height),int(r*im.width),int(b*im.height)))
        if is_line_work(wid):
            im = paper_white(im, WP.get(wid, WP['default']))
        im.save(dst/f'{wid}.jpg', quality=92, subsampling=0, optimize=True)
if __name__=='__main__':
    run(set(sys.argv[1:]) or None)
    print('ok', len(list(DST.glob('*.jpg'))))
