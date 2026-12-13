// node src/render.js  → out/MiCabezaLosViernes.jpg (1080x1350)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto('file://' + path.join(__dirname, 'cabeza.html')); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const out = path.join(__dirname, '..', 'out', process.argv[2] || 'MiCabezaLosViernes.jpg');
  await p.screenshot({ path: out, type: 'jpeg', quality: 95 }); await b.close(); console.log(out);
})();
