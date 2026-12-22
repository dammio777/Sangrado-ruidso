// Vista rápida de una capa de textos: fotografía la página en varios tiempos sobre un fondo de prueba.
// Uso: node vista.js <página.html> <salida.png> t1,t2,... [fondo.jpg]
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const [pag, out, ts, fondo] = process.argv.slice(2);
  const tiempos = ts.split(',').map(Number);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: .25 });
  await p.goto('file://' + path.resolve(pag));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
  if (fondo) await p.evaluate(src => { document.body.style.background = `url(${src}) center/cover`; }, 'file://' + path.resolve(fondo));
  else await p.evaluate(() => { document.body.style.background = 'linear-gradient(#8a7a66,#5d6b4a)'; });
  const shots = [];
  for (const t of tiempos) { await p.evaluate(t => setT(t), t); shots.push((await p.screenshot()).toString('base64')); }
  // mosaico en otra página
  const html = `<body style="margin:0;display:flex;flex-wrap:wrap;width:${270 * Math.min(8, shots.length)}px;background:#222">` +
    shots.map((s, i) => `<div style="position:relative"><img src="data:image/png;base64,${s}" style="width:270px;height:480px;display:block"><b style="position:absolute;left:4px;top:2px;color:#ff0;font:14px monospace">${tiempos[i]}</b></div>`).join('') + '</body>';
  const q = await b.newPage({ viewport: { width: 270 * Math.min(8, shots.length), height: 480 * Math.ceil(shots.length / 8) } });
  await q.setContent(html); await q.screenshot({ path: out, fullPage: true });
  await b.close();
})();
