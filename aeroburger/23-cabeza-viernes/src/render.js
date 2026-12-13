// node src/render.js [doble]  → out/MiCabezaLosViernes[_DobleCarne].jpg (1080x1350, renderizado a 2x y reducido con Lanczos)
const { chromium } = require('playwright'); const path = require('path'); const { execFileSync } = require('child_process');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  const v = process.argv[2] === 'doble', tag = v ? '_DobleCarne' : '';
  await p.goto('file://' + path.join(__dirname, 'cabeza.html') + (v ? '?foto=doble' : '')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
  const out = path.join(__dirname, '..', 'out'), big = path.join(out, `MiCabezaLosViernes${tag}_2160x2700.png`);
  await p.screenshot({ path: big }); await b.close();
  execFileSync('python3', ['-c', `from PIL import Image\nim=Image.open(${JSON.stringify(big)}).convert('RGB')\nim.save(${JSON.stringify(path.join(out, `MiCabezaLosViernes${tag}_2160x2700.jpg`))},quality=96)\nim.resize((1080,1350),Image.LANCZOS).save(${JSON.stringify(path.join(out, `MiCabezaLosViernes${tag}.jpg`))},quality=96,subsampling=0)`]);
  require('fs').unlinkSync(big); console.log('ok');
})();
