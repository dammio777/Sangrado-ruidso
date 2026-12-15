// Exporta láminas de un carrusel a 2160x2700 (PNG «hd-XX.png»); luego se reducen a 1080x1350.
// Uso: node tools/carrusel.js [pagina=carrusel-materas.html] [carpeta=../exports/carrusel-materas] [ids...=1..8]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const page = process.argv[2] || 'carrusel-materas.html';
  const out = path.resolve(process.argv[3] || path.join(__dirname, '..', '..', 'exports', 'carrusel-materas'));
  const ids = process.argv.length > 4 ? process.argv.slice(4) : ['1', '2', '3', '4', '5', '6', '7', '8'];
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(__dirname, '..', page)); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(800);
  for (const n of ids) {
    await p.evaluate(n => show(n), n); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(350);
    await p.screenshot({ path: path.join(out, `hd-${String(n).padStart(2, '0')}.png`) });
  }
  await b.close();
})();
