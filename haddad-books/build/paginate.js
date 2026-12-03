/* In-page paginator.  Runs inside Chromium before printing.
   - fixed pages (<section class="page">) pass through
   - flows (<div class="flow">) hold rows; every row has an Arabic and an English
     part; both get the same height so each line faces its translation across
     the gutter, and both pages break at the same place. */
window.paginate = async function () {
  await document.fonts.ready;
  await Promise.all(Array.from(document.images).map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; })));
  const PX = 96 / 25.4, mm = v => v * PX;
  const book = document.getElementById('book');
  const cs = getComputedStyle(document.documentElement);
  const num = n => parseFloat(cs.getPropertyValue(n));
  const CAP = mm(num('--tbh')), GAP = mm(num('--gap'));
  const warnings = [], out = [];
  const AR = '٠١٢٣٤٥٦٧٨٩', toAr = s => String(s).replace(/\d/g, d => AR[d]);

  // measuring boxes with the real text-block width
  const meas = {};
  for (const side of ['R', 'L']) {
    const p = document.createElement('section'); p.className = 'page meas ' + side;
    const tb = document.createElement('div'); tb.className = 'tb'; p.appendChild(tb);
    document.body.appendChild(p); meas[side] = tb;
  }
  const hOf = (tb, el, cls) => { tb.className = 'tb ' + cls; tb.appendChild(el); const h = el.getBoundingClientRect().height; tb.removeChild(el); return h; };

  function breakRows(rows, cap) {
    const pages = []; let i = 0;
    while (i < rows.length) {
      while (i < rows.length && rows[i].type === 'gap') i++;
      if (i >= rows.length) break;
      let used = 0, j = i;
      while (j < rows.length && used + rows[j].h <= cap + 0.5) { used += rows[j].h; j++; }
      if (j === i) j = i + 1;                       // a row taller than the page
      if (j < rows.length) j = adjust(rows, i, j);
      let end = j; while (end > i && rows[end - 1].type === 'gap') end--;
      pages.push(rows.slice(i, end)); i = j;
    }
    return pages;
  }
  function adjust(rows, i, j) {
    if (rows[j].type === 'gap' || rows[j - 1].type === 'gap') return j;
    if (rows[j].type !== 'line') {                 // sep / note / date / para
      if (rows[j].type === 'para') return j;
      // keep an ornament or closing note with at least the line before it
      return j;
    }
    let s = j; while (s > i && rows[s - 1].type === 'line') s--;
    let e = j; while (e < rows.length && rows[e].type === 'line') e++;
    const k = j - s, r = e - j, total = e - s;
    if (s > i) {
      if (total <= 4) return s;                    // short stanza moves whole
      if (k <= 3 && total <= 9) return s;          // boundary is close: keep stanza together
      if (k === 1) return s;
    }
    if (r === 1 && k >= 3) return j - 1;           // no single line on the next page
    return j;
  }
  const usedOf = rows => rows.reduce((a, r) => a + r.h, 0);

  function layoutFlow(flow) {
    if (out.length % 2 === 0) { warnings.push('flow ' + flow.id + ' would start on a left page; blank inserted'); out.push(blank()); }
    const cls = flow.dataset.cls || '';
    const rows = Array.from(flow.children).map(el => {
      const type = ['gap', 'sep', 'note', 'date', 'para', 'line'].find(t => el.classList.contains(t));
      const ar = el.querySelector(':scope > .ar'), en = el.querySelector(':scope > .en');
      let h;
      if (type === 'gap') h = GAP;
      else if (type === 'sep') h = mm(num('--lh')) * 2;
      else h = Math.max(hOf(meas.R, ar, cls), hOf(meas.L, en, cls));
      return { type, ar, en, h, el };
    });
    const cap = flow.dataset.capMm ? mm(parseFloat(flow.dataset.capMm)) : CAP;
    const LH = mm(num('--lh'));
    let pages = breakRows(rows, cap);
    const tail = flow.dataset.tail ? { src: flow.dataset.tail, w: mm(+flow.dataset.tailW), h: mm(+flow.dataset.tailH), side: flow.dataset.tailSide || 'L' } : null;
    const need = tail ? tail.h + mm(9) : 0;
    const n = pages.length;
    if (tail) {
      if (cap - usedOf(pages[n - 1]) < need && n > 1) {       // try to make room by filling earlier pages differently
        let found = null;
        for (let c = cap; c >= cap * 0.6 && !found; c -= LH / 2) {
          const p = breakRows(rows, c); if (p.length !== n) break;
          if (cap - usedOf(p[n - 1]) >= need) found = p;
        }
        if (found) pages = found;
      }
      if (cap - usedOf(pages[pages.length - 1]) < need) { warnings.push('tail dropped for ' + flow.id + ' (free ' + ((cap - usedOf(pages[pages.length - 1])) / PX).toFixed(0) + 'mm, need ' + (need / PX).toFixed(0) + ')'); }
    } else if (n > 1 && !flow.dataset.nobalance) {              // even out the pages
      let best = pages;
      for (let c = cap - LH / 2; c >= cap * 0.5; c -= LH / 2) {
        const p = breakRows(rows, c); if (p.length !== n) break; best = p;
      }
      pages = best;
    }
    pages.forEach((pg, pi) => {
      for (const side of ['R', 'L']) {
        const s = document.createElement('section'); s.className = 'page text';
        s.dataset.runAr = flow.dataset.runAr || ''; s.dataset.runEn = flow.dataset.runEn || '';
        const tb = document.createElement('div'); tb.className = 'tb ' + cls; s.appendChild(tb);
        for (const r of pg) {
          const d = document.createElement('div'); d.className = 'row ' + r.type; d.style.height = r.h + 'px';
          if (r.type === 'sep') d.innerHTML = flow.dataset.sep || '';
          else if (r.type !== 'gap') d.appendChild(side === 'R' ? r.ar : r.en);
          tb.appendChild(d);
        }
        if (tail && pi === pages.length - 1 && (tail.side === side || tail.side === 'both') && cap - usedOf(pg) >= need) {
          const f = document.createElement('figure'); f.className = 'tail';
          const im = document.createElement('img'); im.src = tail.src; im.style.width = tail.w + 'px'; im.style.height = tail.h + 'px';
          f.appendChild(im); tb.appendChild(f); s.dataset.work = flow.dataset.tailWork || '';
        }
        out.push(s);
      }
    });
    flow.remove();
    return pages.length;
  }
  function blank() { const s = document.createElement('section'); s.className = 'page blank'; s.dataset.nofolio = '1'; return s; }

  const stats = [];
  for (const el of Array.from(book.children)) {
    if (el.classList.contains('flow')) { const n = layoutFlow(el); stats.push([el.id, n]); }
    else if (el.classList.contains('page')) out.push(el);
  }
  book.innerHTML = '';
  out.forEach((p, i) => {
    const n = i + 1, side = n % 2 === 0 ? 'R' : 'L';
    p.classList.add(side); p.dataset.n = n; book.appendChild(p);
  });
  // check declared sides
  out.forEach(p => { if (p.dataset.side && !p.classList.contains(p.dataset.side)) warnings.push('page ' + p.dataset.n + ' expected side ' + p.dataset.side); });
  // folios + running feet
  out.forEach(p => {
    if (p.dataset.nofolio) return;
    const f = document.createElement('div'); f.className = 'folio';
    const R = p.classList.contains('R'), n = p.dataset.n;
    const run = R ? p.dataset.runAr : p.dataset.runEn;
    f.innerHTML = '<b>' + (R ? toAr(n) : n) + '</b>' + (run ? '<span class="rt">' + run + '</span>' : '');
    p.appendChild(f);
  });
  // page references
  const find = sel => { const p = book.querySelector(sel); return p ? +p.dataset.n : null; };
  document.querySelectorAll('.pgref').forEach(el => {
    const n = el.dataset.work ? find('.page[data-work="' + el.dataset.work + '"], .page[data-work2="' + el.dataset.work + '"]') : find('.page[data-anchor="' + el.dataset.ref + '"]');
    if (n == null) { warnings.push('unresolved ref ' + (el.dataset.ref || el.dataset.work)); el.textContent = '—'; return; }
    el.textContent = el.dataset.lang === 'ar' ? toAr(n) : n;
  });
  document.querySelectorAll('.meas').forEach(m => m.remove());
  return { pages: out.length, warnings, stats };
};
