#!/bin/bash
# Render de máxima calidad para Instagram/pauta: captura PNG (sin pérdida), maestro casi sin pérdida,
# sin grano agregado (el grano se ve borroso cuando Instagram recomprime), 1080x1920, 60 fps, ~12 Mbps.
# Uso: bash hq_render.sh <pagina> <musica.wav> <salida.mp4>
set -e
cd "$(dirname "$0")"
TMP=$(mktemp -d)
FAST=1 PNG=1 CRF=6 PRESET=veryfast PAGE="$1" node render.js video "$TMP/master.mp4" 60 > "$TMP/log" 2>&1
ffmpeg -v error -i "$TMP/master.mp4" -i "$2" -map 0:v -map 1:a \
  -vf "unsharp=3:3:0.25:3:3:0,format=yuv420p" -c:v libx264 -preset slow -crf 16 -maxrate 16M -bufsize 32M -profile:v high -level 4.2 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 60 \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart -y "$TMP/out.mp4"
mv "$TMP/out.mp4" "$3"; rm -rf "$TMP"; echo "listo $3"
