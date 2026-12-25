// Exporta una tira de carrusel en láminas de 1080x1350 (se dibuja al doble y se reduce). Uso: node carruseles/exportar.js <pagina> <láminas> <carpeta>
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), { execFileSync } = require('child_process');
(async () => {
  const [pg, n, out] = process.argv.slice(2), N = +n; fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 1080 * N, height: 1350 }, deviceScaleFactor: 2 });
  p.on('pageerror', e => console.log('ERROR', e.message)); p.on('requestfailed', r => console.log('falta', r.url()));
  await p.goto('file://' + path.resolve(__dirname, pg + '.html')); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => { })))); await p.waitForTimeout(400);
  for (let i = 0; i < N; i++) { const f = path.join(out, `hd-${i + 1}.png`); await p.screenshot({ path: f, clip: { x: i * 1080, y: 0, width: 1080, height: 1350 } });
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', f, '-vf', 'scale=1080:1350:flags=lanczos', '-q:v', '1', path.join(out, String(i + 1).padStart(2, '0') + '.jpg')]); fs.unlinkSync(f); }
  await b.close(); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(out, '%02d.jpg'), '-vf', `scale=540:-1,tile=4x${Math.ceil(N / 4)}:padding=10:color=white`, '-frames:v', '1', path.join(out, 'hoja.jpg')]);
})();
