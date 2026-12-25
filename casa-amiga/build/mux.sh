#!/bin/bash
# Pega la música al video ya renderizado SIN recodificar el video (segundos).
# Uso: bash mux.sh <video-sin-audio.mp4> <musica.wav> <salida.mp4>
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$3" && echo "listo $3"
