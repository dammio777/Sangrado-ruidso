// Renderiza una página ilustrada a PNGs por stdout (image2pipe para ffmpeg).
// Uso: node render.js pagina.html fps segundos [textos.js]
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const [pag, fps, dur, textos] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => process.stderr.write('ERROR ' + e.message + '\n'));
  if (textos) await p.addInitScript({ content: fs.readFileSync(textos, 'utf8') });
  await p.goto('file://' + path.resolve(pag)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const N = Math.round(fps * dur);
  for (let i = 0; i < N; i++) {
    await p.evaluate(t => setT(t), i / fps);
    const buf = await p.screenshot({ type: 'png' });
    if (!process.stdout.write(buf)) await new Promise(r => process.stdout.once('drain', r));
    if (i % 60 === 0) process.stderr.write(`${i}/${N}\n`);
  }
  await b.close();
})();
