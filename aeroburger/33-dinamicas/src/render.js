// node src/render.js [ids…] → out/*.jpg (1080x1350) y out/HD/*.jpg (2160x2700)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),{execFileSync}=require('child_process');
const N={a1:'1_NoLeas_1',a2:'1_NoLeas_2',b1:'2_MiFruta_1',b2:'2_MiFruta_2',c1:'3_Propositos_1',c2:'3_Propositos_2',c3:'3_Propositos_3',c4:'3_Propositos_4',c5:'3_Propositos_5',c6:'3_Propositos_6',c7:'3_Propositos_7'};
(async()=>{const ids=process.argv.slice(2).length?process.argv.slice(2):Object.keys(N),out=path.join(__dirname,'../out');fs.mkdirSync(out+'/HD',{recursive:true});
const b=await chromium.launch();await Promise.all(ids.map(async i=>{const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await p.goto('file://'+path.join(__dirname,'dinamicas.html')+'?s='+i);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const f=`${out}/HD/${N[i]}.jpg`;await p.screenshot({path:f,type:'jpeg',quality:96});execFileSync('convert',[f,'-filter','Lanczos','-resize','1080x1350','-quality','95',`${out}/${N[i]}.jpg`]);await p.close()}));await b.close();console.log('ok',ids.length)})();
