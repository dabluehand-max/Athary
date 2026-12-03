// HTML -> PDF with the pre-installed Chromium.  usage: node render.cjs <html> <pdf>
const { chromium } = require('playwright');
const { pathToFileURL } = require('url');
const fs = require('fs');
(async () => {
  const [,, html, pdf] = process.argv;
  const browser = await chromium.launch();
  const page = await browser.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  page.on('pageerror', e => console.log('pageerror:', e.message));
  await page.goto(pathToFileURL(html).href, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const info = await page.evaluate(async () => window.paginate ? await window.paginate() : { pages: document.querySelectorAll('.page,.sp').length, warnings: [], stats: [] });
  fs.writeFileSync(pdf.replace(/\.pdf$/, '.json'), JSON.stringify(info, null, 1));
  console.log('pages', info.pages, '| mod 16 =', info.pages % 16);
  for (const w of info.warnings) console.log('WARN', w);
  await page.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true });
  await browser.close();
})();
