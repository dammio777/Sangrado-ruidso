// Lista de grabación para el celular. Uso: node build/plan/exportar.js <salida.pdf> <carpeta de vistas previas>
const { chromium } = require('playwright'), path = require('path');
(async () => { const [, , pdf, vis] = process.argv, b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1960 } });
  await p.goto('file://' + path.resolve(__dirname, 'lista.html')); await p.evaluate(() => document.fonts.ready);
  const s = await p.$$('section'); for (let i = 0; i < s.length; i++) { const r = await s[i].evaluate(e => [e.scrollHeight, Math.max(...[...e.children].map(c => c.getBoundingClientRect().bottom - e.getBoundingClientRect().top))]); console.log(i, r.map(Math.round).join(' '), r[1] > 1915 ? 'NO CABE' : 'ok'); await s[i].screenshot({ path: `${vis}/p${i}.png` }); }
  await p.pdf({ path: pdf, width: '1080px', height: '1960px', printBackground: true, preferCSSPageSize: true }); await b.close(); })();
