#!/usr/bin/env bash
# Video base 1080x1920 30 fps: gancho (queso real de la Airbus) + 6 platos (fotos fijas) + mosaico, 56 cuadros por compás (128 BPM).
set -euo pipefail; cd "$(dirname "$0")/.."
GR="eq=contrast=1.05:saturation=1.1:gamma=0.98,format=yuv420p"
enc(){ ffmpeg -nostdin -v error -y "$@" -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p -r 30 -an; }
enc -i ../11-enganche/out/hR1.mp4 -frames:v 56 -vf "fps=30,$GR" out/m0.mp4
for i in 1 2 3 4 5 6; do enc -loop 1 -framerate 30 -i out/d$i.png -frames:v 56 -vf "$GR" out/m$i.mp4; done
enc -loop 1 -framerate 30 -i out/collage.png -frames:v 112 -vf "$GR" out/m7.mp4
for i in 0 1 2 3 4 5 6 7; do echo "file 'm$i.mp4'"; done > out/list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i out/list.txt -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 -an out/base.mp4
