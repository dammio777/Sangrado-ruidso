// Fotografía ca-silletero-pro.html cuadro a cuadro (fondo transparente) y manda cada PNG por stdout:
// 4 bytes (longitud, big-endian) + PNG. Si el cuadro no cambió, reenvía el anterior sin fotografiar.
// Uso: node silletero_pro_capas.js <fps> <segundos> <escala: 2 = 4K, 0.5 = borrador>
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [fps, dur, dsf] = process.argv.slice(2).map(Number);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: dsf });
  await p.goto('file://' + path.join(__dirname, 'ca-silletero-pro.html'));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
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
