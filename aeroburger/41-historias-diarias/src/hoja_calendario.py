"""Calendario visual para aprobar: una fila por semana, tres historias por día. Uso: python hoja_calendario.py salida.jpg"""
import sys,os,json,datetime as dt
from PIL import Image,ImageDraw,ImageFont
b=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=json.load(open(b+'/programacion.json')); F=lambda n,z:ImageFont.truetype(f'{b}/assets/f/InterDisplay-{n}.otf',z)
D={}; [D.setdefault(x['fecha'][:10],[]).append(x['imagen']) for x in J]; sem={}
for k in D: sem.setdefault(dt.date.fromisoformat(k).isocalendar()[:2],[]).append(k)
w,h,g=124,220,6; W=3*w+2*g; A=60+5*(W+34)-34; H=150+len(sem)*(h+74); c=Image.new('RGB',(A,H),'#F6F4EF'); d=ImageDraw.Draw(c)
d.text((30,34),'Historias · 25 dic al 28 feb',font=F('ExtraBold',56),fill='#1b1410'); d.text((A-30,58),'11:30 a. m. · 3:30 p. m. · 6:30 p. m.',font=F('SemiBold',30),fill='#6b645c',anchor='ra')
N='Lun Mar Mié Jue Vie Sáb Dom'.split(); M={12:'dic',1:'ene',2:'feb'}
for r,(s,ks) in enumerate(sem.items()):
    y=140+r*(h+74)
    for k in ks:
        x=dt.date.fromisoformat(k); q=len(ks)==5 and ks.index(k) or (0 if len(ks)==5 else x.weekday()-2); X=30+q*(W+34); fe=k=='2027-01-11'
        d.text((X,y),f"{N[x.weekday()]} {x.day} {M[x.month]}"+(' · festivo' if fe else ''),font=F('Bold',28),fill='#D42A1C' if fe else '#1b1410')
        for i,p in enumerate(D[k]): c.paste(Image.open(f'{b}/{p}').resize((w,h),Image.LANCZOS),(X+i*(w+g),y+42))
c.save(sys.argv[1],quality=90); print(c.size)
