#!/bin/bash
# Planos reales quietos y a media velocidad (con cuadros intermedios). Uso: OUT=carpeta DR=carpeta_de_originales_4K bash planos.sh [nombres]
# Fuentes: 25-biblioteca-hd/clips (30 cps) y el original 164121 (4K a 60 cps).
CL="$(cd "$(dirname "$0")/../../25-biblioteca-hd/clips" && pwd)"; mkdir -p "$OUT"; cd "$OUT" || exit 1; Q=" $* "
p(){ # nombre archivo inicio duración lento suavizado
 [[ $Q == "  " || $Q == *" $1 "* ]] || return
 ffmpeg -v error -y -ss $3 -t $4 -i "$2" -vf "scale=1188:2112:flags=lanczos" -c:v libx264 -crf 6 -preset ultrafast -pix_fmt yuv420p -an s_$1.mp4
 ffmpeg -v error -y -i s_$1.mp4 -vf vidstabdetect=shakiness=7:accuracy=12:stepsize=6:result=s_$1.trf -f null -
 ffmpeg -v error -y -i s_$1.mp4 -vf "vidstabtransform=input=s_$1.trf:smoothing=$6:optzoom=1:zoomspeed=0:interpol=bicubic,scale=1080:1920:flags=lanczos,setpts=$5*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none" -c:v libx264 -crf 9 -preset veryfast -pix_fmt yuv420p -an $1.mp4 && rm -f s_$1.mp4 s_$1.trf; }
p letrero_noche $CL/noche_letrero_recorrido.mp4 0 1.15 2 60 & p terraza_noche $CL/noche_terraza.mp4 2.55 1.35 2 60 & p barra $CL/salon_neon.mp4 2.0 1.05 2 60 & wait
p lampara $CL/noche_lampara_luna.mp4 0 1.75 1.7 60 & p gente $CL/noche_letrero_recorrido.mp4 9.2 1.5 2 60 & wait
p patacones $CL/patacones_4k.mp4 1.0 1.08 2 30 & p brochetas $CL/mesa_chuzos.mp4 3.2 1.7 2 60 & p letrero_dia $DR/164121.mp4 40.18 1.35 2 60 & wait
# los murales: sin estabilizar (el recorte acercaba demasiado), solo más lentos
l(){ [[ $Q == "  " || $Q == *" $1 "* ]] || return
 ffmpeg -v error -y -ss $3 -t $4 -i "$2" -vf "scale=1080:1920:flags=lanczos,setpts=$5*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none" -c:v libx264 -crf 9 -preset veryfast -pix_fmt yuv420p -an $1.mp4; }
l mural_dia $DR/164121.mp4 38.85 0.62 7 & l mural_noche $CL/noche_letrero_recorrido.mp4 7.30 0.68 5 & wait
