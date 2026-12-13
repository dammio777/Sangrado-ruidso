"""Reel «Vuelo AB-001: destino tu mesa» (sin promociones).

Video real de la cocina (cuadros con súper-resolución, ver 19-nuevos/src/cortes.py) con un tablero
de vuelos de aeropuerto arriba. Sus letras giran como un tablero de paletas cada vez que cambia
el estado del vuelo. Cortes en múltiplos de 1,5 s (2 tiempos a 80 BPM).

    cd aeroburger/21-reels-semana && python3 src/vuelo.py out/VueloAB001.mp4
    python3 src/vuelo.py stills 0.6 4 16              # cuadros de revisión
"""
import os, sys, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); AB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(AB, '19-nuevos', 'src'))
from fx import font, ease, text  # noqa: E402

SCR = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad'; R = f'{SCR}/reels'
W, H, FPS = 1080, 1920, 30
INK = (247, 240, 230, 255); SOFT = (247, 240, 230, 185); AMB = (245, 176, 52); BG = (14, 11, 9, 255)
MONO = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 44)
MONO_S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 24)
fM = font('disp', 64); fS = font('med', 38); fSm = font('semi', 30)

# (carpeta, primer cuadro, último, estado del vuelo, texto de abajo)
SEGS = [(f'{R}/fuego/b_plancha', 1, 90, 'MOTORES ON', 'Encendemos motores'),
        (f'{R}/fuego/d_queso', 46, 90, 'CARGANDO', 'Carga a bordo: queso'),
        (f'{SCR}/sr19', 46, 135, 'ABORDANDO', 'Todo listo para el abordaje'),
        (f'{R}/fuego/f_ventanilla', 46, 135, 'DESPEGANDO', 'Despegue desde la ventanilla'),
        (f'{SCR}/sr23', 1, 135, 'EN TU MESA', 'Aterrizaje en tu mesa')]
TEND = 3.0
lens = [(b - a + 1) / FPS for _, a, b, _, _ in SEGS]; starts = np.cumsum([0] + lens); TV = starts[-1]; DUR = TV + TEND
PREVIEW = sys.argv[1] == 'stills'

CW, CH, GAP = 48, 72, 4                       # celda de una paleta
CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-'


def flap(base, s, x, y, t_since, n, col=AMB):
    """Dibuja `s` en paletas de `n` celdas; las letras giran ~0,5 s (escalonadas) tras un cambio."""
    d = ImageDraw.Draw(base)
    s = s.ljust(n)
    for i, ch in enumerate(s):
        cx = x + i * (CW + GAP)
        d.rounded_rectangle((cx, y, cx + CW, y + CH), 6, fill=(22, 22, 24, 255))
        settle = 0.18 + i * 0.045
        if t_since < settle and ch != ' ':
            rnd = random.Random(int(t_since * 30) * 131 + i * 7 + hash(s) % 997)
            ch = rnd.choice(CHARS)
        if ch != ' ':
            d.text((cx + CW / 2, y + CH / 2 + 2), ch, font=MONO, fill=col + (255,), anchor='mm')
        d.line((cx, y + CH / 2, cx + CW, y + CH / 2), fill=(0, 0, 0, 255), width=2)


def board(base, status, t_status, t0=99, rows=None):
    """Tablero de salidas en la parte de arriba."""
    x0, y0 = 60, 150
    L = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x0 - 24, y0 - 70, W - x0 + 24, y0 + 2 * (CH + 46) + 20), 22, fill=(8, 8, 9, 225))
    base.alpha_composite(L)
    d = ImageDraw.Draw(base)
    for lbl, cx in (('VUELO', x0), ('DESTINO', x0 + 7 * (CW + GAP)), ):
        d.text((cx, y0 - 34), lbl, font=MONO_S, fill=(170, 170, 170, 255), anchor='lm')
    flap(base, 'AB-001', x0, y0, t0, 6)
    flap(base, 'TU MESA', x0 + 7 * (CW + GAP), y0, t0, 11)
    y1 = y0 + CH + 46
    d.text((x0, y1 - 22), 'ESTADO', font=MONO_S, fill=(170, 170, 170, 255), anchor='lm')
    flap(base, status, x0, y1 + 10, t_status, 18, (120, 214, 140) if status == 'EN TU MESA' else AMB)


gy = np.linspace(0, 1, H)[:, None]
def grad(top, amt, span):
    a = np.clip(1 - gy / span, 0, 1) ** 1.6 if top else np.clip((gy - (1 - span)) / span, 0, 1) ** 1.6
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = (a * 255 * amt).astype(np.uint8).repeat(W, 1); return Image.fromarray(g)
GB = grad(False, .62, .3)
def fade(t, a, b, fi=.25, fo=.25): return min(1, max(0, (t - a) / fi)) * min(1, max(0, (b - t) / fo))


def st(im, s, f, y, col, al, tr=0):
    if al <= 0: return
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); text(L, s, f, 540, y, (0, 0, 0, 150), al, tr)
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); text(im, s, f, 540, y, col, al, tr)


def getframe(d, i):
    p = f'{d}/hi/{i:04d}.png'
    if not os.path.exists(p):
        if not PREVIEW: raise SystemExit('falta ' + p)
        p = f'{d}/lo/{i:04d}.png'
    im = Image.open(p).convert('RGBA'); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)


def vid(t):
    k = min(len(SEGS) - 1, int(np.searchsorted(starts, t, side='right') - 1)); d, a, b, status, cap = SEGS[k]; u = t - starts[k]
    im = getframe(d, min(b, a + int(u * FPS))); im.alpha_composite(GB)
    board(im, status, u, t0=t)
    st(im, cap, fM, 1660, INK, fade(u, 0.15, lens[k] - 0.05), -1)
    if k == len(SEGS) - 1: st(im, 'Terraza al aire libre · Santa Elena', fS, 1735, SOFT, fade(u, 0.6, 99))
    return im


logo = Image.open(os.path.join(AB, '06-nuevo/assets/logo_crop.png')).convert('RGBA'); logo.thumbnail((240, 240), Image.LANCZOS)
_m = Image.new('L', logo.size, 0); ImageDraw.Draw(_m).ellipse((4, 4, logo.width - 5, logo.height - 5), 255)
logo.putalpha(Image.fromarray(np.minimum(np.asarray(logo.getchannel('A')), np.asarray(_m))))


def end(u):
    im = Image.new('RGBA', (W, H), BG)
    x0 = (W - 14 * (CW + GAP)) // 2
    d = ImageDraw.Draw(im)
    d.text((W // 2, 560), 'PRÓXIMO VUELO', font=MONO_S, fill=(170, 170, 170, 255), anchor='mm')
    flap(im, 'AB-002', x0 + 4 * (CW + GAP), 610, u, 6)
    d.text((W // 2, 740), 'PASAJERO', font=MONO_S, fill=(170, 170, 170, 255), anchor='mm')
    flap(im, 'TU COPILOTO', x0 + int(1.5 * (CW + GAP)), 790, u - 0.2, 11)
    text(im, '¿Con quién vuelas?', font('disp', 84), 540, 1060, INK, fade(u, 0.6, 99), -1.5)
    text(im, 'Etiquétalo', fM, 540, 1150, AMB + (255,), fade(u, 0.8, 99), -1)
    L = logo.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * fade(u, 1.0, 99)))); im.alpha_composite(L, (540 - L.width // 2, 1300))
    text(im, 'Santa Elena · Petfriendly · @aero.burger', fSm, 540, H - 190, SOFT, fade(u, 1.1, 99), 1)
    return im


def frame(t):
    if t < TV: return vid(t).convert('RGB')
    im = end(t - TV); x = 1 - min(1, (t - TV) / 0.3)
    if x > 0: im = Image.blend(im, vid(TV - 1 / FPS), x)
    return im.convert('RGB')


if __name__ == '__main__':
    if PREVIEW:
        for t in map(float, sys.argv[2:]): frame(t).save(f'{SCR}/v_{t}.jpg', quality=85)
        raise SystemExit
    out = os.path.abspath(sys.argv[1]); os.makedirs(os.path.dirname(out), exist_ok=True)
    raw, wav = out[:-4] + '_raw.wav', out[:-4] + '_musica.wav'
    subprocess.run(['python3', os.path.join(AB, 'music/cozy.py'), 'menu', raw], check=True, cwd=AB, stdout=subprocess.DEVNULL)
    subprocess.run(['bash', os.path.join(AB, 'common/loudnorm.sh'), raw, wav], check=True, cwd=AB, stdout=subprocess.DEVNULL)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-filter_complex', f'[1:a]atrim=0:{DUR},afade=t=out:st={DUR - 1.3}:d=1.3[a]', '-map', '0:v', '-map', '[a]',
                          '-t', f'{DUR}', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(raw); os.remove(wav); print('dur', round(DUR, 2))
