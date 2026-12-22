// Fotografía los textos de un video casero como PNG transparentes: uno por línea de la frase, uno por nota y el cierre.
// Uso: node capas-texto.js <config.json> <carpeta>
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [cfg, out] = process.argv.slice(2), G = JSON.parse(fs.readFileSync(cfg));
const A = 'file://' + path.resolve(__dirname, '../../assets') + '/';
const css = `@font-face{font-family:'Anton';src:url('${A}Anton-400.woff2')}@font-face{font-family:'Inter';font-weight:600;src:url('${A}Inter-600.woff2')}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
.fr{position:absolute;left:64px;right:64px;text-align:center;font-family:'Anton';text-transform:uppercase;color:#F6EE9B;letter-spacing:.004em;text-shadow:0 2px 4px rgba(30,16,2,.38),0 4px 26px rgba(30,16,2,.42)}
.fr span{display:block}.f1{font-size:${G.tam || 124}px;line-height:1.0}.f2{font-size:${G.tamNota || 68}px;line-height:1.1}
.ar{position:absolute;right:56px;top:226px;font:600 27px 'Inter';color:rgba(255,255,255,.92);text-shadow:0 1px 8px rgba(0,0,0,.4)}
.fin{position:absolute;left:0;right:0;top:690px;text-align:center}.fin img{width:216px;height:216px;border-radius:50%;display:block;margin:0 auto;box-shadow:0 10px 50px rgba(0,0,0,.28)}
.fin .h{font:400 68px 'Anton';color:#F6EE9B;margin-top:40px;letter-spacing:.012em}.fin .s{font:600 33px 'Inter';color:#fff;margin-top:14px}.fin .c{font:600 34px 'Inter';color:#FFF6C2;margin-top:44px;text-shadow:0 1px 10px rgba(0,0,0,.35)}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(__dirname, 'capas-texto.js')); // origen file:// para que carguen fuentes e imágenes
  const foto = async (html, n) => { await p.setContent(`<style>${css}</style>${html}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(60); await p.screenshot({ path: `${out}/${n}.png`, omitBackground: true }); };
  const bl = (ls, k, y, solo) => `<div class="fr ${k}" style="top:${y}px">${ls.map((l, i) => `<span style="visibility:${solo == null || solo === i ? 'visible' : 'hidden'}">${l}</span>`).join('')}</div>`;
  for (let i = 0; i < G.frase.length; i++) await foto(bl(G.frase, 'f1', G.y, i), 'frase' + i);
  for (let i = 0; i < G.notas.length; i++) await foto(bl(G.notas[i].t, 'f2', G.notas[i].y ?? G.yNota ?? G.y), 'nota' + i);
  await foto('<div class="ar">@galeria.casaamiga</div>', 'arroba');
  await foto(`<div class="fin"><img src="${A}logo-circulo.png"><div class="h">@GALERIA.CASAAMIGA</div><div class="s">Vereda El Placer · Santa Elena</div><div class="c">${G.cierre || 'Guárdalo para tu próxima subida'}</div></div>`, 'fin');
  await b.close();
})();
