// SVG → PNG με Chromium/Playwright (node): node svg2png.js <φάκελος ή αρχεία.svg…>   (δεν υπάρχει rsvg-convert στο cloud)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  let files = [];
  for (const p of process.argv.slice(2)) files = files.concat(fs.statSync(p).isDirectory() ? fs.readdirSync(p).filter(f => f.endsWith('.svg')).map(f => path.join(p, f)) : [p]);
  const b = await chromium.launch(); const ctx = await b.newContext({ deviceScaleFactor: 2.5 }); const pg = await ctx.newPage(); let n = 0;
  for (const f of files) {
    const png = f.replace(/\.svg$/, '.png');
    if (fs.existsSync(png) && fs.statSync(png).mtimeMs >= fs.statSync(f).mtimeMs) continue;
    await pg.goto('file://' + path.resolve(f)); const el = await pg.$('svg'); await el.screenshot({ path: png }); n++;
  }
  await b.close(); console.log('png:', n, 'νέα /', files.length);
})();
