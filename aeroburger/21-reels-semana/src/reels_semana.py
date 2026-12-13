"""Reel «¿Airbus o Gavilán?» (sin promociones).

Video real (cuadros con súper-resolución de los clips de WhatsApp, ver 19-nuevos/src/cortes.py)
+ textos + tarjeta final. Cortes cada 3 s / 1,5 s = compás o medio compás a 80 BPM.

    cd aeroburger/21-reels-semana && python3 src/reels_semana.py cual out/AirbusOGavilan.mp4
    python3 src/reels_semana.py cual stills 1 6       # cuadros de revisión
"""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
AB = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(AB, '19-nuevos', 'src'))
from fx import font, ease, card, put, text  # noqa: E402

SCR = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad'
R = f'{SCR}/reels'
W, H, FPS = 1080, 1920, 30
INK = (247, 240, 230, 255); SOFT = (247, 240, 230, 180); AMB = (233, 161, 59, 255); BG = (14, 11, 9, 255)
fH = font('disp', 92); fM = font('disp', 64); fS = font('med', 38); fSm = font('semi', 30)

# segmento: (carpeta, primer cuadro, último, [(texto, posición, t0, t1)])
SPEC = {
    'cual': [(f'{R}/fuego/b_plancha', 1, 90, [('¿Airbus', 'top1', 0.15, 3.0), ('o Gavilán?', 'top2', 0.35, 3.0)]),
             (f'{R}/fuego/c_chisporrotea', 1, 45, [('Tú eliges…', 'bot', 0.1, 1.45)])],
}
TEND = {'cual': 5.0}
MUSIC = {'cual': 'aerosanduche'}

REEL = sys.argv[1]; SEGS = SPEC[REEL]; PREVIEW = len(sys.argv) > 2 and sys.argv[2] == 'stills'
lens = [(b - a + 1) / FPS for _, a, b, _ in SEGS]; starts = np.cumsum([0] + lens); TV = starts[-1]; DUR = TV + TEND[REEL]

logo = Image.open(os.path.join(AB, '06-nuevo/assets/logo_crop.png')).convert('RGBA'); logo.thumbnail((260, 260), Image.LANCZOS)
_m = Image.new('L', logo.size, 0); ImageDraw.Draw(_m).ellipse((4, 4, logo.width - 5, logo.height - 5), 255)
logo.putalpha(Image.fromarray(np.minimum(np.asarray(logo.getchannel('A')), np.asarray(_m))))
gy = np.linspace(0, 1, H)[:, None]


def grad(top, amt, span):
    a = np.clip(1 - gy / span, 0, 1) ** 1.6 if top else np.clip((gy - (1 - span)) / span, 0, 1) ** 1.6
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = (a * 255 * amt).astype(np.uint8).repeat(W, 1); return Image.fromarray(g)


GT = grad(True, .55, .3); GB = grad(False, .6, .3)
def fade(t, a, b, fi=.25, fo=.25): return min(1, max(0, (t - a) / fi)) * min(1, max(0, (b - t) / fo))


def st(im, s, f, y, col, al, tr=0):
    if al <= 0: return
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); text(L, s, f, 540, y, (0, 0, 0, 150), al, tr)
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); text(im, s, f, 540, y, col, al, tr)


POS = {'top1': (300, fH, INK, -2), 'top2': (405, fH, AMB, -2), 'bot': (1650, fM, INK, -1)}


def getframe(d, i):
    p = f'{d}/hi/{i:04d}.png'
    if not os.path.exists(p):
        if not PREVIEW: raise SystemExit('falta ' + p)
        p = f'{d}/lo/{i:04d}.png'
    im = Image.open(p).convert('RGBA'); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)


def vid(t):
    k = min(len(SEGS) - 1, int(np.searchsorted(starts, t, side='right') - 1)); d, a, b, caps = SEGS[k]; u = t - starts[k]
    im = getframe(d, min(b, a + int(u * FPS))); im.alpha_composite(GT); im.alpha_composite(GB)
    for s, pos, t0, t1 in caps:
        y, f, c, tr = POS[pos]; st(im, s, f, y, c, fade(u, t0, t1), tr)
    return im


BGI = Image.new('RGBA', (W, H), BG)
if REEL == 'cual':
    PS = [card(Image.open(os.path.join(AB, '06-nuevo/assets/n_airbus_sr.png')), 420, 520, 22),
          card(Image.open(os.path.join(AB, '03-gavilan/assets/photo_top.jpg')), 420, 520, 22)]


def end(u):
    im = BGI.copy()
    k1 = ease(u / 0.7); k2 = ease((u - 0.12) / 0.7)
    put(im, *PS[0], 300, 700 + (1 - k1) * 1300, rot=-4); put(im, *PS[1], 780, 700 + (1 - k2) * 1300, rot=4)
    a = fade(u, 0.5, 99)
    text(im, '1 · Airbus', fSm, 300, 1035, SOFT, a, 1); text(im, '2 · Gavilán', fSm, 780, 1035, SOFT, a, 1)
    text(im, '¿Cuál pides?', font('disp', 84), 540, 1230, INK, a, -1.5)
    text(im, 'Comenta 1 o 2', fM, 540, 1330, AMB, fade(u, 0.8, 99), -1)
    L = logo.copy(); L.thumbnail((200, 200)); L.putalpha(L.getchannel('A').point(lambda v: int(v * fade(u, 1.0, 99))))
    im.alpha_composite(L, (540 - L.width // 2, 1440))
    text(im, 'Santa Elena · @aero.burger', fSm, 540, H - 170, SOFT, fade(u, 1.0, 99), 1)
    return im


def frame(t):
    if t < TV: return vid(t).convert('RGB')
    im = end(t - TV); x = 1 - min(1, (t - TV) / 0.3)
    if x > 0: im = Image.blend(im, vid(TV - 1 / FPS), x)
    return im.convert('RGB')


if __name__ == '__main__':
    if PREVIEW:
        for t in map(float, sys.argv[3:]): frame(t).save(f'{SCR}/s_{REEL}_{t}.jpg', quality=85)
        raise SystemExit
    out = sys.argv[2]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    wav = os.path.abspath(out)[:-4] + '_musica.wav'
    raw = wav[:-4] + '_raw.wav'
    subprocess.run(['python3', os.path.join(AB, 'music/cozy.py'), MUSIC[REEL], raw], check=True, cwd=AB, stdout=subprocess.DEVNULL)
    subprocess.run(['bash', os.path.join(AB, 'common/loudnorm.sh'), raw, wav], check=True, cwd=AB, stdout=subprocess.DEVNULL)
    os.remove(raw)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-filter_complex', f'[1:a]atrim=0:{DUR},afade=t=out:st={DUR - 1.3}:d=1.3[a]', '-map', '0:v', '-map', '[a]',
                          '-t', f'{DUR}', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print(REEL, 'dur', round(DUR, 2))
