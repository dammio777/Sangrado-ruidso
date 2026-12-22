"""Pone la chiva sobre la carretera: s = metros desde la entrada"""
import numpy as np,math; from terreno import carretera,en,TMP
P,S_=carretera(); H=np.load(TMP+'/terreno.npz')['h']
def en_via(o,s,lado=1.15):
    f=lambda q:np.array([np.interp(q,S_,P[:,0]),np.interp(q,S_,P[:,1])]); a,b=f(s-2.2),f(s+2.6); t=(b-a)/np.linalg.norm(b-a); n=np.array([t[1],-t[0]]); m=f(s)+n*lado; za,zb=en(H,*(a+n*lado)),en(H,*(b+n*lado)); o.location=(m[0],m[1],(za*2.6+zb*2.2)/4.8+.02); o.rotation_euler=(0,math.atan2(zb-za,4.8),math.atan2(t[1],t[0])+math.pi)
