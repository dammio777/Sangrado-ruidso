/* Historias diarias de Aero Burger. ?i=<id>. Precios e ingredientes: 38-carta-digital/src/datos.json. Emojis: solo los de Apple. Sin patacones ni chuzos. */
const H=[], E=c=>`../assets/e/${c}.png`, F=c=>`../assets/p/${c}.webp`;
const e=(c,x,y,w,r=0,st='')=>`<img class="e" src="${E(c)}" style="left:${x}px;top:${y}px;width:${w}px;--r:${r}deg;${st}">`;
const p=(c,x,y,w,r=0,st='filter:drop-shadow(0 26px 30px rgba(0,0,0,.35))')=>`<img class="p" src="${F(c)}" style="left:${x}px;top:${y}px;width:${w}px;--r:${r}deg;${st}">`;
const ie=(c,st='')=>`<img class="ie" src="${E(c)}" style="${st}">`, t=(txt,st,c='')=>`<div class="a ${c}" style="${st}">${txt}</div>`;
const pie=(col='#fff',st='',tx='Santa Elena · @aero.burger')=>`<div class="pie" style="color:${col};${st}">${ie('1f4cd','vertical-align:0')}<span>${tx}</span></div>`;
const $=n=>'$'+String(n).replace(/\B(?=(\d{3})+$)/g,'.'), h=(id,html)=>H.push({id,html});
/* data-fit="ancho,alto": el texto crece hasta llenar esa caja */
function ajusta(){ document.querySelectorAll('[data-fit]').forEach(n=>{ const [w,a]=n.dataset.fit.split(',').map(Number); n.style.fontSize='200px'; n.style.width='max-content'; const r=n.scrollWidth, k=n.offsetHeight; n.style.fontSize=200*Math.min(w/r,a/k)+'px'; if(n.dataset.c) n.style.left=(1080-n.offsetWidth)/2+'px' }) }
function arranca(){ const i=new URLSearchParams(location.search).get('i'), d=H.find(x=>x.id===i)||H[+i||0]; document.querySelector('#s').innerHTML=d.html;
  window.ready=(async()=>{ await Promise.all(['500','600','700','800'].map(w=>document.fonts.load(w+' 40px ID')).concat(['400','700'].map(w=>document.fonts.load(w+' 40px Mono')),document.fonts.load('850 40px Archivo'))); ajusta(); await Promise.all([...document.images].map(x=>x.decode().catch(()=>{window.falta=(window.falta||'')+x.src+' '}))); return window.falta||'ok' })(); }
