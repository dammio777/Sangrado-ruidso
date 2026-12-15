// Exporta las 8 láminas del carrusel a 2160x2700 y luego se reducen a 1080x1350.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  const url = 'file://' + path.resolve(__dirname, '..', 'carrusel-materas.html');
  await p.goto(url); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(800);
  for (let n = 1; n <= 8; n++) {
    await p.evaluate(n => show(n), n); await p.waitForTimeout(300);
    await p.screenshot({ path: path.resolve(__dirname, '..', '..', 'exports', 'carrusel-materas', `hd-0${n}.png`) });
  }
  await b.close();
})();
