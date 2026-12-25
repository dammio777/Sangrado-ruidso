// Fotografía cada capa de ca-silletero-capas.html a 2160x3840 con fondo transparente.
// Uso: node silletero_capas.js <carpeta de salida>
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const out = process.argv[2];
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  for (const n of [0, 1, 2, 3, 4]) {
    await p.goto('file://' + path.join(__dirname, 'ca-silletero-capas.html') + '?capa=' + n);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(out, `capa${n}.png`), omitBackground: true });
  }
  await b.close();
})();
