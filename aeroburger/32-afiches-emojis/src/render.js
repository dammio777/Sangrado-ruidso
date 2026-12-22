// node render.js [escala=2]  ->  ../out/historia_N_plato.jpg
const {chromium}=require('playwright'), path=require('path'), K=+process.argv[2]||2, DIR=process.argv[3]||path.resolve(__dirname,'../out');
const N=['airbus','clasica_cta','sanduche','aerosanduche','torre','gavilan','bebidas','patacones','chuzo'];
(async()=>{ const b=await chromium.launch(); await Promise.all(N.map(async(n,i)=>{ const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:K});
  await p.goto('file://'+path.resolve(__dirname,'afiche.html')+'?i='+i); await p.evaluate(()=>window.ready); await p.screenshot({path:`${DIR}/historia_${i+1}_${n}.jpg`,type:'jpeg',quality:92}); await p.close(); })); await b.close(); })();
