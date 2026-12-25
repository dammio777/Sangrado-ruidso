#!/bin/bash
# «El Silletero» · edición especial en 4K. Uso: bash silletero.sh <carpeta de trabajo> <video original> <salida.mp4>
# 1) tramos 2–24 s y 56–88 s del original al doble de velocidad (60 cuadros, todos los cuadros reales), fundido entre ambos
# 2) estabilización (vidstab)  3) Real-ESRGAN x4 en CPU (ncnn, realesr-animevideov3) → 2160x3840, color cálido y nitidez
# 4) capas de texto (ca-silletero-capas.html, fotografiadas con silletero_capas.js) con fundidos  5) música a −14 LUFS
set -e
W=$1; IN=$2; OUT=$3; B=$(cd "$(dirname "$0")" && pwd)
cd "$W"
if [ ! -f estab.mp4 ]; then
  ffmpeg -v error -y -ss 2 -t 22 -i "$IN" -ss 56 -t 32 -i "$IN" -filter_complex "[0:v]setpts=(PTS-STARTPTS)/2,fps=60,format=yuv420p[a];[1:v]setpts=(PTS-STARTPTS)/2,fps=60,format=yuv420p[b];[a][b]xfade=transition=fade:duration=0.5:offset=10.5[v]" -map "[v]" -an -c:v libx264 -crf 8 -preset fast base.mp4
  ffmpeg -v error -y -i base.mp4 -vf vidstabdetect=shakiness=6:accuracy=15:result=tr.trf -f null -
  ffmpeg -v error -y -i base.mp4 -vf "vidstabtransform=input=tr.trf:smoothing=24:optzoom=1:interpol=bicubic,format=yuv420p" -c:v libx264 -crf 8 -preset fast estab.mp4
fi
if [ ! -f up4k.mp4 ]; then
  ffmpeg -v error -i estab.mp4 -f rawvideo -pix_fmt rgb24 - | python3 -I py/tubo.py "$W/py" "$W/m/models" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 2304x4096 -r 60 -i - \
    -vf "scale=2160:3840:flags=lanczos,eq=contrast=1.04:saturation=1.06:gamma=1.02,colorbalance=rm=0.025:bm=-0.02:rh=0.02:bh=-0.015,cas=0.35,format=yuv420p" \
    -c:v libx264 -preset medium -crf 15 -profile:v high -level 5.2 -r 60 -movflags +faststart up4k.mp4
fi
mkdir -p capas; node "$B/silletero_capas.js" "$W/capas"
D=26.5
ffmpeg -v error -y -i up4k.mp4 \
  -loop 1 -framerate 60 -t $D -i capas/capa0.png -loop 1 -framerate 60 -t $D -i capas/capa1.png -loop 1 -framerate 60 -t $D -i capas/capa2.png \
  -loop 1 -framerate 60 -t $D -i capas/capa3.png -loop 1 -framerate 60 -t $D -i capas/capa4.png -i musica.wav \
  -filter_complex "[2]format=rgba,fade=t=out:st=3.5:d=0.6:alpha=1[c1];[3]format=rgba,fade=t=in:st=5.0:d=0.6:alpha=1,fade=t=out:st=9.2:d=0.6:alpha=1[c2];\
[4]format=rgba,fade=t=in:st=12.0:d=0.6:alpha=1,fade=t=out:st=16.6:d=0.6:alpha=1[c3];[5]format=rgba,fade=t=in:st=21.5:d=0.7:alpha=1[c4];\
[0][1]overlay[v0];[v0][c1]overlay[v1];[v1][c2]overlay[v2];[v2][c3]overlay[v3];[v3][c4]overlay=shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 6:a -c:v libx264 -preset slow -crf 16 -profile:v high -level 5.2 -r 60 -c:a aac -b:a 320k -shortest -movflags +faststart "$OUT"
echo listo "$OUT"
