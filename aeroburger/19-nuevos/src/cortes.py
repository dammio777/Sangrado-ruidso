"""Cortes de los 3 Reels. Extrae los cuadros (30 fps, ya acelerados) de cada segmento a SCR/<reel>/<seg>/lo para súper-resolución.
Fuentes: raw/v/105xx.mp4 (WhatsApp). Uso: python cortes.py SCR"""
import sys, os, subprocess
SCR=sys.argv[1]
V='raw/v/'
REELS={
 'fuego':[('a_cruda','10529',0.5,2.5,1),('b_plancha','10531',0.5,8.5,2),('c_chisporrotea','10532',0.0,1.6,1),('d_queso','10534',1.5,7.5,2),
          ('f_ventanilla','10536',0.6,6.4,1.3)],
 'llegas':[('a_carretera','10528',0.0,23.0,4),('b_llegada','10528',33.5,44.0,1.5),('c_local','10533',0.0,11.8,1.2)],
 'platos':[('a_plancha','10526',0.0,3.45,1),('b_ensalada','10525',0.0,11.0,2),('c_mesa','10524',0.0,6.4,1),('d_patacones','10527',0.0,2.09,0.75)],
}
for r,segs in REELS.items():
    for name,src,a,b,sp in segs:
        d=f'{SCR}/{r}/{name}/lo'; os.makedirs(d,exist_ok=True); os.makedirs(d[:-2]+'hi',exist_ok=True)
        if os.listdir(d): continue
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',V+src+'.mp4','-vf',f'setpts=(PTS-STARTPTS)/{sp},fps=30,scale=478:850:flags=lanczos,setsar=1',f'{d}/%04d.png'],check=True)
        print(r,name,len(os.listdir(d)))
