"""Reels con video real a velocidad normal (sin speed up), sin cocina ni plancha y sin música:
la canción la pone el dueño en Instagram. Basados en el plan «Análisis y plan Aero Burger».

  despegue  «Despegue autorizado»: la hamburguesa sale de la ventanilla hacia la cámara y aterriza en la mesa.
  ruta      «Ruta de vuelo»: la carretera, la llegada con el avión del mural y la terraza.

Cuadros: scratchpad/real/<toma>/hi (súper-resolución x4 de los clips 10536, 10537, 10528 y 10533 a 30 fps).
    cd aeroburger/22-reels-reales && python3 src/reels_reales.py despegue out/DespegueAutorizado.mp4
    python3 src/reels_reales.py ruta stills 1 5       # cuadros de revisión
"""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); AB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(AB, '19-nuevos', 'src'))
from fx import font, text  # noqa: E402

SCR = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad'; RL = f'{SCR}/real'
W, H, FPS = 1080, 1920, 30
INK = (247, 240, 230, 255); SOFT = (247, 240, 230, 185); AMB = (233, 161, 59, 255); BG = (14, 11, 9, 255)
fH = font('disp', 92); fM = font('disp', 64); fS = font('med', 38); fSm = font('semi', 30)

# toma: (carpeta, [(texto, posición, t0, t1)] [, primer cuadro, último cuadro])
SPEC = {
    # entrega = 10536 10,2–13,3 s (la toma corregida: hamburguesa hacia la cámara y luego en la barra);
    # mesa desde el cuadro 28 de 10537, cuando entra el plato
    'despegue': [('entrega', [('Tu Airbus:', 'low1', 0.15, 2.6), ('despegue autorizado', 'low2', 0.35, 2.6)], 12, 94),
                 ('mesa', [('Aterrizaje en tu mesa', 'bot', 0.6, 4.0), ('Terraza al aire libre · Santa Elena', 'bot2', 0.9, 4.0)], 28, 150)],
    'ruta': [('carretera', [('Ruta de vuelo:', 'top1', 0.15, 3.0), ('rumbo a Santa Elena', 'top2', 0.35, 3.0)]),
             ('llegada', [('Ya casi…', 'bot', 0.2, 1.7), ('¿Ves el avión?', 'bot', 1.9, 3.95)]),
             ('mural', [('Llegaste a Aero Burger', 'bot', 0.2, 3.5)]),
             ('terraza', [('Terraza al aire libre', 'bot', 0.15, 2.3), ('Petfriendly', 'bot2', 0.4, 2.3)])],
}
END = {'despegue': ('¿Con quién vuelas?', 'Etiquétalo', 'Santa Elena · Petfriendly · @aero.burger', 3.0),
       'ruta': ('Guárdalo para', 'tu próximo plan', 'Santa Elena · @aero.burger', 2.7)}

REEL = sys.argv[1]; SEGS = SPEC[REEL]; PREVIEW = sys.argv[2] == 'stills'
RANGE = [(g[2], g[3]) if len(g) > 2 else (1, len(os.listdir(f'{RL}/{g[0]}/lo'))) for g in SEGS]
counts = [b - a + 1 for a, b in RANGE]
lens = [c / FPS for c in counts]; starts = np.cumsum([0] + lens); TV = starts[-1]; TEND = END[REEL][3]; DUR = TV + TEND

logo = Image.open(os.path.join(AB, '06-nuevo/assets/logo_crop.png')).convert('RGBA'); logo.thumbnail((240, 240), Image.LANCZOS)
_m = Image.new('L', logo.size, 0); ImageDraw.Draw(_m).ellipse((4, 4, logo.width - 5, logo.height - 5), 255)
logo.putalpha(Image.fromarray(np.minimum(np.asarray(logo.getchannel('A')), np.asarray(_m))))
gy = np.linspace(0, 1, H)[:, None]


def grad(top, amt, span):
    a = np.clip(1 - gy / span, 0, 1) ** 1.6 if top else np.clip((gy - (1 - span)) / span, 0, 1) ** 1.6
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = (a * 255 * amt).astype(np.uint8).repeat(W, 1); return Image.fromarray(g)


GT = grad(True, .55, .3); GB = grad(False, .6, .3)
def fade(t, a, b, fi=.25, fo=.25): return min(1, max(0, (t - a) / fi)) * min(1, max(0, (b - t) / fo))
POS = {'low1': (1600, fH, INK, -2), 'low2': (1705, fH, AMB, -2), 'top1': (300, fH, INK, -2), 'top2': (405, fH, AMB, -2), 'bot': (1650, fM, INK, -1), 'bot2': (1725, fS, INK, 0)}


def st(im, s, f, y, col, al, tr=0):
    if al <= 0: return
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); text(L, s, f, 540, y, (0, 0, 0, 150), al, tr)
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); text(im, s, f, 540, y, col, al, tr)


def getframe(d, i):
    p = f'{RL}/{d}/hi/{i:04d}.png'
    if not os.path.exists(p):
        if not PREVIEW: raise SystemExit('falta ' + p)
        p = f'{RL}/{d}/lo/{i:04d}.png'
    im = Image.open(p).convert('RGBA'); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)


def vid(t):
    k = min(len(SEGS) - 1, int(np.searchsorted(starts, t, side='right') - 1)); d, caps = SEGS[k][:2]; u = t - starts[k]
    im = getframe(d, RANGE[k][0] + min(counts[k] - 1, int(u * FPS))); im.alpha_composite(GT); im.alpha_composite(GB)
    for s, pos, t0, t1 in caps:
        y, f, c, tr = POS[pos]; st(im, s, f, y, c, fade(u, t0, t1), tr)
    return im


def end(u):
    t1, t2, sub, _ = END[REEL]
    im = Image.new('RGBA', (W, H), BG)
    L = logo.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * fade(u, 0.1, 99)))); im.alpha_composite(L, (540 - L.width // 2, 560))
    text(im, t1, font('disp', 88), 540, 1010, INK, fade(u, 0.3, 99), -2)
    text(im, t2, font('disp', 88), 540, 1110, AMB, fade(u, 0.45, 99), -2)
    text(im, sub, fSm, 540, 1230, SOFT, fade(u, 0.7, 99), 1)
    return im


def frame(t):
    if t < TV: return vid(t).convert('RGB')
    im = end(t - TV); x = 1 - min(1, (t - TV) / 0.3)
    if x > 0: im = Image.blend(im, vid(TV - 1 / FPS), x)
    return im.convert('RGB')


if __name__ == '__main__':
    if PREVIEW:
        for t in map(float, sys.argv[3:]): frame(t).save(f'{SCR}/r_{REEL}_{t}.jpg', quality=85)
        raise SystemExit
    out = os.path.abspath(sys.argv[2]); os.makedirs(os.path.dirname(out), exist_ok=True)
    # pista de audio en silencio: la canción se agrega en Instagram
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-t', f'{DUR}', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(REEL, 'dur', round(DUR, 2))
