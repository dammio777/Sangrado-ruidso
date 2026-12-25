// Fotografía una página de textos animados cuadro a cuadro (fondo transparente) y manda cada PNG por stdout:
// 4 bytes (longitud, big-endian) + PNG. Si el cuadro no cambió, reenvía el anterior sin fotografiar.
// La página debe tener setT(t) y un #st cuyo innerHTML cambie cuando cambia el dibujo.
// Uso: node capas.js <página.html> <fps> <segundos> <escala: 1 = 1080x1920, 0.5 = borrador>
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const pagina = path.resolve(process.argv[2]);
  const [fps, dur, dsf] = process.argv.slice(3).map(Number);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: dsf });
  await p.goto('file://' + pagina);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const N = Math.round(fps * dur);
  let prevSig = null, prev = null;
  const write = buf => new Promise(r => { const h = Buffer.alloc(4); h.writeUInt32BE(buf.length); process.stdout.write(h); process.stdout.write(buf) ? r() : process.stdout.once('drain', r); });
  for (let i = 0; i < N; i++) {
    const sig = await p.evaluate(t => { setT(t); return document.getElementById('st').innerHTML; }, i / fps);
    if (sig !== prevSig) { prev = await p.screenshot({ omitBackground: true }); prevSig = sig; }
    await write(prev);
  }
  await b.close();
})();
