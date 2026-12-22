// Convierte los SVG de una carpeta a PNG con transparencia (3 veces el tamaño de 720x1280). Uso: node pinta.js <carpeta>
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const d = path.resolve(process.argv[2]), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 720, height: 1280 }, deviceScaleFactor: 3 });
  for (const f of fs.readdirSync(d).filter(f => f.endsWith('.svg'))) { await p.setContent('<style>*{margin:0}body{background:transparent}</style>' + fs.readFileSync(path.join(d, f), 'utf8')); await (await p.$('svg')).screenshot({ path: path.join(d, f.replace('.svg', '.png')), omitBackground: true }); }
  await b.close(); })();
