"""3 · Tablero de salidas con las hamburguesas de la carta y su precio. Al final todo el tablero voltea y arma la foto."""
from base import *
import random
DUR=16.5; N=12; MUEVE=[]; AJ=dict(um=.05)
C,F=11,10; PX,PZ=1.,1.2; W2,H2=.465,.565; Lt=" ABCDEFGHIJKLMNÑOPQRSTUVWXYZ0123456789!¡:.ÁÉÓ$¿?"; D=3/24
rg=random.Random(5)
P1=[('ATR 45','$27.000'),('LEARJET 45','$28.000'),('F 16','$32.000'),('CTA','$32.000'),('DROMADER','$32.000')]
P2=[('PILATUS','$34.000'),('BOEING 737','$35.000'),('LEGACY','$42.000'),('AIRBUS 380','$45.000')]
def horario():
    """para cada casilla: lista de (instante, letra, color); cada paso es una vuelta de 3 cuadros"""
    H=[[[(-1.,' ',0)] for _ in range(C)] for _ in range(F)]
    def pon(f,txt,col,t0,k,esc=.045):
        for c in range(C):
            b=txt[c] if c<len(txt) else ' '; q=H[f][c]; a=round((t0+c*esc)*24)/24+rg.randint(0,1)/24
            if b==' ' and q[-1][1]==' ' and t0>0: continue
            n=k+rg.randint(0,2)
            for i in range(n): q.append((a+i*D,rg.choice(Lt[1:28]) if i<n-1 else b,col))
    for v,(n,p) in enumerate(P1):
        for c in range(C):                                   # arranca ya girando
            H[v*2][c][0]=(-1.,rg.choice(Lt[1:28]),0); H[v*2+1][c][0]=(-1.,rg.choice(Lt[1:28]),2)
        pon(v*2,n,0,-.10+v*.02,4+v*3,.02); pon(v*2+1,p,2,-.05+v*.02,5+v*3,.02)
    for v,(n,p) in enumerate(P2): pon(v*2,n,0,4.9+v*.42,5); pon(v*2+1,p,2,5.05+v*.42,5)
    pon(8,'¿CUÁL',3,8.55,6); pon(9,'PIDES?',3,8.75,6)
    for f in range(F):
        for c in range(C):
            a=round((12.15+.055*hypot(c-5,(f-4.5)*1.2)*1.5)*24)/24+rg.randint(0,1)/24; n=3
            for i in range(n): H[f][c].append((a+i*D,rg.choice(Lt[1:28]) if i<n-1 else ('P',f,c),rg.randint(0,3)))
    return H
def arma():
    global H,CEL,MT,MF
    ml=mat((1,1,1),.42,n='letras'); w=Nodo(ml); i=w.img(AS+'t/letras.png'); w.l(i.outputs[0],w.p.inputs['Base Color']); w.l(i.outputs[0],w.p.inputs['Emission Color']); w.p.inputs['Emission Strength'].default_value=.45; mf=mat_foto(AS+'t/avion.jpg',.97,False,'EXTEND')
    MT={}; ne=mat((.012,.012,.014),.5); ca=mat((.055,.058,.066),.32,Coat_Weight=.4); me=metal((.55,.55,.58),.3,.2)
    def malla(k,pos):
        """pos: arriba, abajo, dorso (el dorso trae la mitad de abajo de la letra nueva)"""
        ch,col=k; foto_=isinstance(ch,tuple)
        if foto_: _,f,c=ch; u0,u1=(c+.5-W2)/C,(c+.5+W2)/C; vm=1-(f+.5)/F; hv=H2/PZ/F
        else: i=Lt.index(ch); u0,u1=((i%16)+.5-.47)/16,((i%16)+.5+.47)/16; vm=1-(col*3+i//16+.5)/12; hv=.46/12
        g=.012; z0,z1=(g,H2) if pos!='abajo' else (-H2,-g); v=lambda z:vm+(z if pos!='dorso' else -z)/H2*hv
        P=[(-W2,0,z0),(W2,0,z0),(W2,0,z1),(-W2,0,z1)]; UV=[(u0,v(z0)),(u1,v(z0)),(u1,v(z1)),(u0,v(z1))]; o=(0,1,2,3) if pos!='dorso' else (3,2,1,0); m=bpy.data.meshes.new('l'); m.from_pydata(P,[],[o]); u=m.uv_layers.new(); [setattr(u.data[a],'uv',UV[b]) for a,b in enumerate(o)]; m.materials.append(mf if foto_ else ml); return m
    global mala; mala=lambda k,pos:MT.setdefault((k,pos),None) or MT.__setitem__((k,pos),malla(k,pos)) or MT[(k,pos)]
    H=horario(); CEL=[]; v0=bpy.data.meshes.new('v')
    for f in range(F):
        for c in range(C):
            x,z=(c-(C-1)/2)*PX,((F-1)/2-f)*PZ; pv=vacio((x,-.035,z)); A,B,E,G=(obj(v0.copy(),None,(x,0,z)) for _ in range(4))
            for o,y in ((E,-.006),(G,.006)): o.parent=pv; o.location=(0,y,0)
            CEL.append((A,B,E,G,pv))
            for s in (-1,1): cil((x+s*(W2+.012)-.02,-.03,z),(x+s*(W2+.012)+.02,-.03,z),.05,me,12,bis=0)
    WB,HB=C*PX+.7,F*PZ+.7; plano(WB,HB,ne,(0,.16,0),(pi/2,0,0))
    for s in (-1,1): caja((s*(WB/2+.12),-.12,.75),(.36,.8,HB+2.2),ca,.08); 
    caja((0,-.12,-HB/2-.1),(WB+.6,.8,.36),ca,.08); caja((0,-.12,HB/2+.92),(WB+.6,.8,1.72),ca,.08); plano(C*PX,C*PX*300/2200,mat_foto(AS+'t/salidas.png',.95,False,'EXTEND'),(0,-.53,HB/2+.92),(pi/2,0,0))
    pl=mat((.10,.115,.14),.75,ruido=1.4,var=.15); plano(80,80,pl,(0,3.5,0),(pi/2,0,0))
    luz((-5,-9,13),6,900,(0,0,1),(1,.96,.90)); luz((9,-10,-2),5,260,(0,0,-1),(.62,.76,1)); luz((0,2.6,12),9,520,(0,3.4,6),(.62,.74,1),1.0); luz((0,2.6,-12),9,300,(0,3.4,-6),(1,.62,.35),1.0); mundo((.45,.52,.62),.35)
    camara((-3.4,-31.6,-1.7),(.05,0,.62),49.5)
def estado_(t):
    r=[]
    for f in range(F):
        for c in range(C):
            q=H[f][c]; i=max(k for k in range(len(q)) if q[k][0]<=t+1e-6); a=(t-q[i][0])/D; r.append((q[i-1][1:] if i else q[0][1:],q[i][1:],1. if (a>=1-1e-6 or i==0) else q01(a)))
    return r
def estado(t): return [x for a,b,u in estado_(t) for x in (hash((a,b))%99991,u)]
def cuadro(t):
    for (A,B,E,G,pv),(a,b,u) in zip(CEL,estado_(t)):
        A.data=mala(b,'arriba')
        if u>=1: B.data=mala(b,'abajo'); E.hide_render=G.hide_render=True; continue
        B.data=mala(a,'abajo'); E.data=mala(a,'arriba'); G.data=mala(b,'dorso'); E.hide_render=G.hide_render=False; pv.rotation_euler=(pi*(.06+.94*(u+.12)**1.25 if u>0 else .10),0,0)
