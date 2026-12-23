"""Cartel de mesa con el QR de la carta.
Uso: python src/cartel.py https://enlace-de-la-carta   → CARTEL_MESA_QR.pdf (A6 + 3 mm de sangrado) y .jpg
Sin enlace sale una muestra marcada como MUESTRA, que no sirve para imprimir. El QR se lee de nuevo desde la imagen final: si no abre el enlace, el script falla."""
import sys,os,io,subprocess,cv2,segno
A=os.path.dirname(os.path.abspath(__file__))+'/'; u=sys.argv[1] if len(sys.argv)>1 else ''; assert not u or u.startswith('https://'),'El enlace debe empezar por https://'
d=u or 'MUESTRA: falta el enlace de la carta'; b=io.BytesIO(); segno.make(d,error='q',micro=False).save(b,kind='svg',border=0,xmldecl=False,svgns=True,omitsize=True,dark='#17110D')
t=open(A+'cartel.html').read().replace('<!--QR-->',b.getvalue().decode())
if not u: t=t.replace('<!--MUESTRA-->','<div id="muestra">MUESTRA</div>')
h=A+'_cartel.html'; open(h,'w').write(t); n=A+'../'+('CARTEL_MESA_QR' if u else 'MUESTRA_cartel_mesa')
js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1110,height:1540},deviceScaleFactor:2});await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);await p.screenshot({path:process.argv[2],type:'jpeg',quality:95});await b.close()})()"
try: subprocess.run(['node','-e',js,h,n+'.jpg'],check=True)
finally: os.remove(h)
i=cv2.imread(n+'.jpg'); r=cv2.QRCodeDetector().detectAndDecode(cv2.resize(i,(555,770),interpolation=cv2.INTER_AREA))[0]; assert r==d,('El QR no se lee',r)
if u: subprocess.run(['convert',n+'.jpg','-density','508','-units','PixelsPerInch',n+'.pdf'],check=True)
print('QR leído:',r)
