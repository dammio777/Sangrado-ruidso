// Renderiza el carrusel «Pase de abordar» (7 láminas) y el post de feed. Uso: node src/pase_render.js
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1350}});
  const keys=[...Array(7).keys()].map(String).concat(['feed']);
  for(const k of keys){ await p.goto('file://'+path.resolve(__dirname,'pase.html')+'?s='+k); await p.evaluate(()=>window.ready);
    const name=k==='feed'?'Feed_PaseDeAbordar.jpg':`Carrusel_Pase_${+k+1}.jpg`;
    await p.screenshot({path:path.resolve(__dirname,'../out/'+name),type:'jpeg',quality:93}); }
  await b.close(); })();
