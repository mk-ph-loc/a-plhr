// SVG → PNG (2.5×) με Chromium/Playwright (node). Χρήση: node svg2png.js a.svg [b.svg …]  → δίπλα .png
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ deviceScaleFactor: 2.5 });
  for (const f of process.argv.slice(2)) {
    const svg = fs.readFileSync(f, 'utf8'); const m = svg.match(/width="(\d+)" height="(\d+)"/);
    await pg.setViewportSize({ width: +m[1], height: +m[2] }); await pg.setContent('<body style="margin:0">' + svg + '</body>');
    await pg.locator('svg').screenshot({ path: f.replace(/\.svg$/, '.png') }); console.log('✓', f);
  }
  await b.close();
})();
