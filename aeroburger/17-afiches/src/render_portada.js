const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
  for(const [tema,n] of [['claro','blanco'],['oscuro','negro']]){ await p.goto('file://'+path.resolve(__dirname,'portada.html')+'?tema='+tema); await p.evaluate(()=>window.ready);
    await p.screenshot({path:path.resolve(__dirname,`../out/${n}_0_portada.jpg`),type:'jpeg',quality:93}); }
  await b.close(); })();
