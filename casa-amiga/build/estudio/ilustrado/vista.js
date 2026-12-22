// Hoja rápida de la ilustración en varios tiempos. Uso: node vista.js pagina.html salida.png t1,t2,...
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [pag, out, ts] = process.argv.slice(2), T = ts.split(',').map(Number);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: .3 });
  p.on('pageerror', e => console.error('ERROR', e.message));
  await p.goto('file://' + path.resolve(pag)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
  const s = [];
  for (const t of T) { await p.evaluate(t => setT(t), t); s.push((await p.screenshot()).toString('base64')); }
  const q = await b.newPage({ viewport: { width: 324 * Math.min(6, s.length), height: 576 * Math.ceil(s.length / 6) } });
  await q.setContent('<body style="margin:0;display:flex;flex-wrap:wrap">' + s.map((x, i) => `<div style="position:relative"><img src="data:image/png;base64,${x}" style="width:324px;height:576px;display:block"><b style="position:absolute;left:4px;top:2px;color:#ff0;font:14px monospace">${T[i]}</b></div>`).join(''));
  await q.screenshot({ path: out }); await b.close();
})();
