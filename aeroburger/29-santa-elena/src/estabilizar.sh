#!/bin/bash
# Corta y estabiliza los planos de día del video F. Uso: OUT=carpeta DR=carpeta_de_originales_4K bash estabilizar.sh [números]
# Originales del 6 de diciembre (Drive, 4K a 60 cps): 160126 (curva verde) y 164121 (letrero y mural). Lento 2 = mitad de velocidad.
cd "$OUT" || exit 1; Q=" ${*:-1 2 3} "
seg(){ # original inicio duración número suavizado lento
 [[ $Q == *" $4 "* ]] || return
 ffmpeg -v error -y -ss $2 -t $3 -i $DR/$1.mp4 -vf "scale=1620:2880:flags=lanczos,fps=60" -c:v libx264 -crf 8 -preset ultrafast -pix_fmt yuv420p -an s_$4.mp4
 ffmpeg -v error -y -i s_$4.mp4 -vf vidstabdetect=shakiness=6:accuracy=9:stepsize=8:result=s_$4.trf -f null -
 ffmpeg -v error -y -i s_$4.mp4 -vf "vidstabtransform=input=s_$4.trf:smoothing=$5:optzoom=1:zoomspeed=0:interpol=bicubic,scale=1080:1920:flags=lanczos,unsharp=5:5:.30,setpts=$6*PTS,fps=30" -c:v libx264 -crf 10 -preset veryfast -pix_fmt yuv420p -an v_$4.mp4; }
seg 160126 0.9 1.3 1 60 1 & seg 164121 40.18 1.35 2 60 2 & seg 164121 38.80 0.77 3 12 2 & wait
