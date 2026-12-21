#!/bin/bash
# Música (pista de Eleven Music ya pagada) para un video orgánico sin voz: corta desde <inicio>, dura <dur>,
# fundido de salida de 0,6 s, -14 LUFS y pico por debajo de -1,2 dB. Une con el video mudo.
# Uso: bash mezcla_org.sh <musica.mp3> <inicio_s> <dur_s> <video_mudo.mp4> <salida.mp4>
set -e
M="$1"; ST="$2"; D="$3"; V="$4"; OUT="$5"; T=$(mktemp -d)
FO=$(python3 -c "print($D-0.6)")
ffmpeg -v error -y -ss "$ST" -i "$M" -af "afade=t=in:st=0:d=0.03,apad=whole_dur=$D,afade=t=out:st=$FO:d=0.6" -t "$D" -ar 48000 -ac 2 "$T/a.wav"
I=$(ffmpeg -hide_banner -nostats -i "$T/a.wav" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(-14-($I))")
ffmpeg -v error -y -i "$T/a.wav" -af "volume=${G}dB,alimiter=limit=0.82:level=false" -ar 48000 "$T/b.wav"
ffmpeg -v error -y -i "$V" -i "$T/b.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "$OUT"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
rm -rf "$T"
