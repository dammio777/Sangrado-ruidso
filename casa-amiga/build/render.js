// Uso: node render.js preview t1,t2,...  -> PNGs en scratch/preview
//      node render.js video salida.mp4 [fps]  -> renderiza el video completo (sin audio)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

(async () => {
  const mode = process.argv[2];
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: Number(process.env.DSF || 1) });  // DSF=1.3333333 -> 1440x2560
  await page.goto('file://' + path.join(__dirname, process.env.PAGE || 'video.html'));
  await page.evaluate(async () => {
    for (const f of ['400 20px Inter', '600 20px Inter', '800 20px Inter', '400 20px Anton', '400 20px "Space Mono"', '700 20px "Space Mono"', '400 20px "Great Vibes"', '400 20px "Alfa Slab One"', '400 20px "Special Elite"', '400 20px "Libre Baskerville"', 'italic 400 20px "Libre Baskerville"', '700 20px "Libre Baskerville"', '500 20px Cinzel', '700 20px Cinzel', '500 20px "Cormorant Garamond"', 'italic 500 20px "Cormorant Garamond"', '400 20px "Bree Serif"', '500 20px Caveat', '700 20px Caveat', '400 20px "Kaushan Script"', '400 20px "Permanent Marker"']) await document.fonts.load(f);
    await document.fonts.ready;
  });
  await page.waitForTimeout(500);
  // FAST=1: sin grano ni desenfoque de fondo en vivo (el grano se agrega luego con ffmpeg); captura rápida por CDP
  const FAST = process.env.FAST === '1';
  if (FAST) await page.addStyleTag({ content: '#grain{display:none!important}*{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}' });
  const cdp = FAST ? await page.context().newCDPSession(page) : null;
  if (mode === 'preview') {
    const out = process.env.PREVIEW_DIR;
    fs.mkdirSync(out, { recursive: true });
    for (const t of process.argv[3].split(',').map(Number)) {
      await page.evaluate(t => window.render(t), t);
      await page.screenshot({ path: `${out}/t${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 85 });
    }
  } else {
    const outFile = process.argv[3];
    const fps = Number(process.argv[4] || 30);
    const dur = await page.evaluate(() => window.DUR);
    const st = Number(process.env.START || 0);
    const en = Number(process.env.END || dur);
    const n = Math.round((en - st) * fps);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', process.env.PNG ? 'png' : 'mjpeg', '-i', '-',
      ...(process.env.FINAL ? ['-vf', 'unsharp=3:3:0.25:3:3:0,format=yuv420p', '-c:v', 'libx264', '-preset', process.env.PRESET || 'medium', '-crf', '16', '-maxrate', process.env.MAXRATE || '16M', '-bufsize', process.env.BUFSIZE || '32M', '-profile:v', 'high', '-level', process.env.LEVEL || '4.2', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-g', '60', outFile] : ['-c:v', 'libx264', '-preset', process.env.PRESET || 'slow', '-crf', process.env.CRF || '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', outFile])], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      await page.evaluate(t => window.render(t), st + i / fps);
      const buf = FAST
        ? Buffer.from((await cdp.send('Page.captureScreenshot', { ...(process.env.PNG ? { format: 'png' } : { format: 'jpeg', quality: Number(process.env.JPGQ || 95) }), optimizeForSpeed: true, ...(process.env.DSF ? { clip: { x: 0, y: 0, width: 1080, height: 1920, scale: Number(process.env.DSF) } } : {}) })).data, 'base64')
        : await page.screenshot({ type: 'jpeg', quality: Number(process.env.JPGQ || 95) });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 60 === 0) console.log(`frame ${i}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
