"""Tarjetas de mesa con el QR de la carta (cinco diseños en src/carteles.html).
Uso: python src/cartel.py https://enlace-de-la-carta   → qr/QR_1_…jpg y .pdf (A6 + 3 mm de sangrado)
Cada QR se lee de nuevo desde la imagen final y desde una versión chica y borrosa, como la ve un celular: si no abre el enlace, el script falla."""
import sys,os,io,subprocess,cv2,segno
from concurrent.futures import ThreadPoolExecutor
A=os.path.dirname(os.path.abspath(__file__))+'/'; u=sys.argv[1]; assert u.startswith('https://'),'El enlace debe empezar por https://'
N=['gabinete','estampillas','pase_de_abordar','foto_de_noche','ventanilla']; Q=A+'../qr/'; os.makedirs(Q,exist_ok=True); b=io.BytesIO()
segno.make(u,error='q',micro=False).save(b,kind='svg',border=0,xmldecl=False,svgns=True,omitsize=True,dark='#17110D')
h=A+'_carteles.html'; open(h,'w').write(open(A+'carteles.html').read().replace('<!--QR-->',b.getvalue().decode()))
js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1110,height:1540},deviceScaleFactor:2});await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);const n=process.argv.slice(3);for(let i=0;i<n.length;i++)await p.locator('#c'+(i+1)).screenshot({path:process.argv[2]+'QR_'+(i+1)+'_'+n[i]+'.jpg',type:'jpeg',quality:95});await b.close()})()"
try: subprocess.run(['node','-e',js,h,Q]+N,check=True)
finally: os.remove(h)
def f(k):
    n=f'{Q}QR_{k+1}_{N[k]}'; i=cv2.imread(n+'.jpg'); assert i.shape[:2]==(3080,2220),i.shape
    for w in (1110,555,420):
        r=cv2.QRCodeDetector().detectAndDecode(cv2.GaussianBlur(cv2.resize(i,(w,round(w*1540/1110)),interpolation=cv2.INTER_AREA),(0,0),.6))[0]; assert r==u,(N[k],w,r)
    subprocess.run(['convert',n+'.jpg','-density','508','-units','PixelsPerInch',n+'.pdf'],check=True); return N[k]+' leído: '+r
for r in ThreadPoolExecutor(4).map(f,range(len(N))): print(r)
