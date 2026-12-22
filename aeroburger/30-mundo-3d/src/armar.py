"""Construye todo y guarda TMP/mundo.blend"""
from mundo import *
limpia(); materiales(); c=col('mundo'); luz=[]; isla(c); aviso_y_cerca(c,luz); casa(c,luz); bosque(c,None); prado(c,None); flores(c); fondo(c); gente(c); L,_=luces(luz,c); av=avion(c,[M['fuselaje'],M['ala'],M['motor'],M['oscuro'],M['cola']])
chiva(c,[M['chiva'],M['ch_rojo'],M['ch_techo'],M['metalg'],M['llanta'],M['faro'],M['viga'],M['parabrisas'],M['f_azul'],M['f_rosa'],M['f_lila'],M['f_blanca'],M['girasol'],M['hojaf'],M['centro']])
niebla()
sc=bpy.context.scene; cam=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',cam); sc.collection.objects.link(o); sc.camera=o; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_end=2000; cam.clip_start=.05
bpy.ops.wm.save_as_mainfile(filepath=T('mundo.blend'),compress=False); print('armado en',round(time.time()-t0,1),'s')
