// Fotografía cada texto como PNG transparente de 1080x1920. Uso: node textos.js <textos.json> <carpeta>
// Cada texto: { l: [líneas], y: alto en px, t: tamaño, x: 'center' | 'left', s: [líneas pequeñas debajo] }
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [cfg, out] = process.argv.slice(2), T = JSON.parse(fs.readFileSync(cfg)), A = 'file://' + path.resolve(__dirname, '../../assets') + '/';
const css = `@font-face{font-family:'Inter';font-weight:600;src:url('${A}Inter-600.woff2')}@font-face{font-family:'Inter';font-weight:800;src:url('${A}Inter-800.woff2')}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:'Inter'}
div{position:absolute;left:70px;right:70px;color:#F4EFA2;text-shadow:0 2px 5px rgba(40,22,6,.45),0 3px 28px rgba(40,22,6,.5)}
b{display:block;font-weight:800;letter-spacing:-.022em;line-height:1.1}i{display:block;font-style:normal;font-weight:600;font-size:42px;line-height:1.36;color:#FFF3E0;letter-spacing:-.005em}i:first-of-type{margin-top:22px}i.c{margin-top:22px;color:#F4EFA2}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto('file://' + path.resolve(__dirname, 'textos.js'));
  for (const [k, t] of T.entries()) {
    await p.setContent(`<style>${css}</style><div style="top:${t.y}px;text-align:${t.x || 'center'}">${t.l.map(x => `<b style="font-size:${t.t || 84}px">${x}</b>`).join('')}${(t.s || []).map((x, i, a) => `<i${t.pide && i === a.length - 1 ? ' class="c"' : ''}>${x}</i>`).join('')}</div>`, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(80); await p.screenshot({ path: `${out}/t${k}.png`, omitBackground: true });
  }
  await b.close();
})();
