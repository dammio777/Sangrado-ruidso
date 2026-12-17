# Renderiza los cuadros de una escena de Gordo 3D como PNG con transparencia.
# Escenas: presentacion · animaciones · voz · regalo · cabana
# Uso: python3 anim.py <escena> <carpeta> [--fps 60] [--de 0] [--a N] [--paso 1] [--mod M --res R] [--w 2160 --h 3840] [--spp 8] [--hilos 1] [--fmt png|webp] [--calidad 100]
#   --fmt webp : guarda WebP con transparencia (ocupa mucho menos disco que PNG; --calidad 100 = sin pérdida).
#   --mod M --res R : solo los cuadros con (cuadro % M == R), para repartir el trabajo en varios procesos.
# Escribe f00000.png ... y meta-<res>.json con la posición en pantalla (en px de 1080x1920) de la cabeza y del piso.
import sys, os, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import gordo3d as G
import escenas as E
import escena_voz          # agrega la escena «voz» a E.ESCENAS
import escena_regalo       # agrega la escena «regalo» a E.ESCENAS
import escena_cabana       # agrega la escena «cabana» a E.ESCENAS

ap = argparse.ArgumentParser()
ap.add_argument('escena'); ap.add_argument('out')
ap.add_argument('--fps', type=float, default=60); ap.add_argument('--de', type=int, default=0); ap.add_argument('--a', type=int, default=-1)
ap.add_argument('--paso', type=int, default=1); ap.add_argument('--mod', type=int, default=1); ap.add_argument('--res', type=int, default=0)
ap.add_argument('--w', type=int, default=2160); ap.add_argument('--h', type=int, default=3840)
ap.add_argument('--spp', type=int, default=8); ap.add_argument('--hilos', type=int, default=1)
ap.add_argument('--fmt', default='png', choices=['png', 'webp']); ap.add_argument('--calidad', type=int, default=100)
a = ap.parse_args()

esc = E.ESCENAS[a.escena]()
R = G.build()
G.setup_render(R, a.w, a.h, a.spp, threads=a.hilos)
R.scene.render.image_settings.compression = 15
if a.fmt == 'webp':
    R.scene.render.image_settings.file_format = 'WEBP'; R.scene.render.image_settings.color_mode = 'RGBA'
    R.scene.render.image_settings.quality = a.calidad
pos, tgt, lens = esc.CAM
G.look_at(R, pos, tgt, lens)
os.makedirs(a.out, exist_ok=True)
n = int(round(esc.DUR * a.fps))
fin = n if a.a < 0 else min(n, a.a)
sc = R.scene
r = sc.render
meta = {}
t0 = time.time(); k = 0
for f in range(a.de, fin, a.paso):
    if f % a.mod != a.res:
        continue
    path = os.path.join(a.out, f'f{f:05d}.{a.fmt}')
    G.apply(R, esc.pose(f / a.fps))
    bpy.context.view_layer.update()
    xs, ys = [], []
    for ob in R.col.objects:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        for c in ob.bound_box:
            v = world_to_camera_view(sc, R.cam, ob.matrix_world @ Vector(c))
            xs.append(v.x); ys.append(v.y)
    m = 0.012
    r.use_border = True; r.use_crop_to_border = False
    r.border_min_x = max(0.0, min(xs) - m); r.border_max_x = min(1.0, max(xs) + m)
    r.border_min_y = max(0.0, min(ys) - m); r.border_max_y = min(1.0, max(ys) + m)

    def px(co):
        v = world_to_camera_view(sc, R.cam, Vector(co))
        return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)]
    meta[f] = dict(cabeza=px(R.head.matrix_world.translation), piso=px(R.root.matrix_world.translation))
    if not (os.path.exists(path) and os.path.getsize(path) > 1000):
        # solo se renderiza si el personaje ocupa al menos unos píxeles (si no, Blender falla con «Image too small»)
        if (r.border_max_x - r.border_min_x) * a.w >= 4 and (r.border_max_y - r.border_min_y) * a.h >= 4:
            G.render(R, path)
        k += 1
        if k % 20 == 0:
            print(f'cuadro {f}/{fin} {time.time() - t0:.0f}s', flush=True)
json.dump(meta, open(os.path.join(a.out, f'meta-{a.res}.json'), 'w'))
print('listo', a.escena, a.res, f'{time.time() - t0:.0f}s', flush=True)
