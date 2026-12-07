const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch();
  const names=['patacones','chuzo'];
  for(const f of ['story','feed']){ const p=await b.newPage({viewport:{width:1080,height:f==='feed'?1350:1920}});
  for(const tema of ['claro','oscuro']) for(let i=0;i<2;i++){ await p.goto('file://'+path.resolve(__dirname,'afiche.html')+`?i=${i}&tema=${tema}&f=${f}`); await p.evaluate(()=>window.ready);
    await p.screenshot({path:path.resolve(__dirname,`../out/${tema==='claro'?'blanco':'negro'}_${names[i]}_${f}.jpg`),type:'jpeg',quality:93}); } await p.close(); }
  await b.close(); })();
