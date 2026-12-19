// Captura una página estática: node tools/shot.js pagina.html salida.png ancho alto [escala]
const { chromium } = require('playwright'); const path = require('path');
(async () => { const [pg, out, w, h, sc] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +(sc || 1) });
  await p.goto('file://' + path.resolve(pg)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  await p.screenshot({ path: out }); await b.close(); })();
