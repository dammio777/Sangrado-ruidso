// 2x1 de la semana del 7 al 13 de diciembre: el miércoles 9 no abren, así que aplica jueves y viernes.
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch();
  for(const f of ['story','feed']){ const p=await b.newPage({viewport:{width:1080,height:f==='feed'?1350:1920}});
    for(const [tema,n] of [['claro','blanco'],['oscuro','negro']]){ await p.goto('file://'+path.resolve(__dirname,'promo.html')+`?tema=${tema}&f=${f}&dias=`+encodeURIComponent('Jueves 10 · Viernes 11')); await p.evaluate(()=>window.ready);
      await p.screenshot({path:path.resolve(__dirname,`../out/${n}_promo2x1_juevesviernes_${f}.jpg`),type:'jpeg',quality:93}); } }
  await b.close(); })();
