#!/bin/bash
# Mezcla de la voz oficial con música de fondo (regla de Casa Amiga):
#   voz: filtro de graves a 70 Hz + compresor suave (-20 dB, 2.5:1, 5 ms / 90 ms), sin ecualización ni limpieza
#   música de fondo a -24 LUFS · mezcla final a -14 LUFS con pico máximo de -1.2 dB
# Uso: bash mezcla_voz.sh <voz.wav> <musica> <duracion_s> <salida.wav> [atempo_musica=1] [segundo_fin_voz]
#   segundo_fin_voz (opcional): desde ahí la música sube 7 dB en 0,8 s para que suene el acorde final del cierre
set -e
V="$1"; M="$2"; D="$3"; OUT="$4"; AT="${5:-1}"; SW="$6"; T=$(mktemp -d)
SWF=""; [ -n "$SW" ] && SWF=",volume='1+1.2387*min(1,max(0,(t-$SW)/0.8))':eval=frame"
lufs() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}'; }
ffmpeg -v error -y -i "$V" -af "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90,apad=whole_dur=$D" -t "$D" -ar 48000 -ac 2 "$T/v.wav"
FO=$(python3 -c "print($D-0.6)")
ffmpeg -v error -y -i "$M" -af "atempo=$AT,afade=t=out:st=$FO:d=0.6,apad=whole_dur=$D" -t "$D" -ar 48000 -ac 2 "$T/m.wav"
GV=$(python3 -c "print(round(-14.3-($(lufs $T/v.wav)),2))"); GM=$(python3 -c "print(round(-24-($(lufs $T/m.wav)),2))")
ffmpeg -v error -y -i "$T/v.wav" -i "$T/m.wav" -filter_complex "[0:a]volume=${GV}dB[a];[1:a]volume=${GM}dB${SWF}[b];[a][b]amix=inputs=2:normalize=0" "$T/x.wav"
GX=$(python3 -c "print(round(-14-($(lufs $T/x.wav)),2))")
ffmpeg -v error -y -i "$T/x.wav" -af "volume=${GX}dB,alimiter=limit=-1.6dB:level=false:attack=3:release=60" -ar 48000 "$OUT"
echo "voz ${GV} dB · música ${GM} dB · mezcla ${GX} dB"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|Peak:" | tail -2
rm -rf "$T"
