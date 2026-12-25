// Uso: node render.js <carpeta de dibujos> <salida> <fps> [desde:hasta:paso | t1,t2,…]  → PNG numerados (1080x1920)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const [d, o, fps, r] = process.argv.slice(2), b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 720, height: 1280 } }); p.on('pageerror', e => { console.error(String(e)); process.exit(1); });
  fs.mkdirSync(o, { recursive: true }); await p.goto('file://' + path.resolve(__dirname, 'subida.html') + '?d=' + encodeURIComponent('file://' + path.resolve(d) + '/')); await p.waitForFunction('window.LISTO||window.FALLO'); const f = await p.evaluate('window.FALLO||""'); if (f) throw f;
  const L = r.includes(':') ? (([a, z, q]) => { const l = []; for (let i = a; i < z; i += q) l.push(i); return l; })(r.split(':').map(Number)) : r.split(',').map(x => Math.round(x * fps));
  for (const n of L) { const u = await p.evaluate(([t, prueba]) => { dibuja(t); return document.getElementById('c').toDataURL(prueba ? 'image/jpeg' : 'image/png', .93); }, [n / fps, !r.includes(':')]); fs.writeFileSync(`${o}/${String(n).padStart(4, '0')}.${r.includes(':') ? 'png' : 'jpg'}`, Buffer.from(u.split(',')[1], 'base64')); }
  await b.close(); })();
