#!/bin/bash
# Clips nuevos del 6 de diciembre (originales 4K del Drive) → biblioteca HD 1080x1920 a 30 fps (velocidad real).
# Las tomas caminando se estabilizan con vid.stab (2 pasadas). Origen: scratchpad/drive/<nombre>.mp4
set -eu
cd "$(dirname "$0")/.."
D=/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad/drive
mk() {  # nombre origen inicio duración estabilizar(0/1)
  [ -s clips/$1.mp4 ] && { echo "ya está $1"; return; }
  local base="fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920"
  if [ "$5" = 1 ]; then
    ffmpeg -v error -y -ss $3 -t $4 -i $D/$2.mp4 -vf "$base,vidstabdetect=shakiness=6:accuracy=12:result=/tmp/$1.trf" -f null -
    vf="$base,vidstabtransform=input=/tmp/$1.trf:smoothing=18:zoom=4:optzoom=0:interpol=bicubic,unsharp=5:5:0.35"
  else vf="$base"; fi
  ffmpeg -v error -y -ss $3 -t $4 -i $D/$2.mp4 -vf "$vf,format=yuv420p" -an -c:v libx264 -preset slow -crf ${CRF:-17} -movflags +faststart clips/$1.mp4
  echo "ok $1"
}
mk ruta_dia          164121  0    13   1   # caminando por la vía de Santa Elena (de día)
mk llegada_letrero   164121  36.5 9.6  1   # llegada: letrero AERO BURGER y terraza
mk patacones_4k      194354  0    2.09 0   # canasta de patacón en la mesa (sin cocina)
