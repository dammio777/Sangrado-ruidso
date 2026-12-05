const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
  const names=['airbus','clasica_cta','sanduche','aerosanduche','torre','gavilan','bebidas'];
  for(const tema of ['claro','oscuro']) for(let i=0;i<7;i++){ await p.goto('file://'+path.resolve(__dirname,'afiche.html')+`?i=${i}&tema=${tema}`); await p.evaluate(()=>window.ready);
    await p.screenshot({path:path.resolve(__dirname,`../out/${tema==='claro'?'blanco':'negro'}_${i+1}_${names[i]}.jpg`),type:'jpeg',quality:93}); }
  await b.close(); })();
