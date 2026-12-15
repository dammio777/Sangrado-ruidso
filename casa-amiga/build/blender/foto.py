# Una imagen suelta:  python3 foto.py salida.png pose yaw w h samples [camY camZ tgtZ]
import sys, time
sys.path.insert(0, '.')
import gordo3d as G
out, nm, yaw, w, h, sm = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
R = G.build(); G.setup_render(R, w, h, sm)
if len(sys.argv) > 7: G.look_at(R, (0, float(sys.argv[7]), float(sys.argv[8])), (0, 0, float(sys.argv[9])))
p = G.pose(nm); p['yaw'] = yaw
G.apply(R, p); t = time.time(); G.render(R, out); print('render', round(time.time() - t, 2))
