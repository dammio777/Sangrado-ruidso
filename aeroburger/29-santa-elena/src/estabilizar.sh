#!/bin/bash
# Corta y estabiliza los planos de día del video F. Uso: OUT=carpeta bash estabilizar.sh
C="$(cd "$(dirname "$0")/../../25-biblioteca-hd/clips" && pwd)"; cd "$OUT" || exit 1
seg(){ # clip inicio duración número suavizado
 ffmpeg -v error -y -ss $2 -t $3 -i $C/$1.mp4 -c:v libx264 -crf 8 -preset ultrafast -an s_$4.mp4
 ffmpeg -v error -y -i s_$4.mp4 -vf vidstabdetect=shakiness=8:accuracy=15:stepsize=4:result=s_$4.trf -f null -
 ffmpeg -v error -y -i s_$4.mp4 -vf "vidstabtransform=input=s_$4.trf:smoothing=$5:optzoom=1:zoomspeed=0:interpol=bicubic,unsharp=5:5:.35" -c:v libx264 -crf 11 -preset veryfast -pix_fmt yuv420p -an v_$4.mp4; }
seg ruta_dia 0.3 2.1 1 40 & seg llegada_letrero 0.0 2.65 2 40 & seg llegada_letrero 3.62 1.62 3 40 & seg llegada_letrero 6.45 1.7 4 9 & wait
