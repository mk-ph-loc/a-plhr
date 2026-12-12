// node svg2png.js in.svg out.png [scale]
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [inp, out, sc] = process.argv.slice(2); const svg = fs.readFileSync(inp, 'utf8');
  const m = svg.match(/viewBox="0 0 (\d+) (\d+)"/); const w = +m[1], h = +m[2];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: +(sc || 2.5) });
  await p.setContent('<html><body style="margin:0;background:#fff">' + svg + '</body></html>');
  await p.screenshot({ path: out, clip: { x: 0, y: 0, width: w, height: h } }); await b.close();
})();
