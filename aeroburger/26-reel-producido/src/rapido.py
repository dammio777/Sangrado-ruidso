"""Render completo en paralelo (4 procesos): el mismo resultado que reel.py, unas 4 veces más rápido.

    GUION=anuncio python3 src/rapido.py salida_master.mp4            # voz del guion
    GUION=anuncio VOZ=<id de voz> python3 src/rapido.py salida.mp4   # misma edición con otra voz (para comparar)
"""
import os, sys, json, subprocess
from multiprocessing import Pool
out = os.path.abspath(sys.argv[1]); sys.argv = [sys.argv[0], 'x']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import reel
W, H, FPS, NF = reel.W, reel.H, reel.FPS, reel.NF

def hacer(i): return reel.frame(i).tobytes()

if __name__ == '__main__':
    print('guion', reel.GUION, '· duración', round(reel.DUR, 2), 's · voz', reel.VOZ, flush=True)
    wav = out[:-4] + '_mix.wav'; reel.mix_audio(wav)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                          '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, b in enumerate(pool.imap(hacer, range(NF), chunksize=6)):
            p.stdin.write(b)
            if i % 150 == 0: print(f'{i}/{NF}', flush=True)
    p.stdin.close()
    if p.wait(): raise SystemExit('falló la codificación')
    os.remove(wav)
    json.dump(dict(dur=reel.DUR, voz=reel.VOZ, lineas=[dict(t0=round(L['t0'], 2), t1=round(L['t1'], 2), say=L['say']) for L in reel.LINES]),
              open(out[:-4] + '_guion.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', out)
