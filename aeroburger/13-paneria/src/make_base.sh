#!/usr/bin/env bash
# Video base a pantalla completa (1080x1920, 30 fps) con cortes en 4,5 · 9,0 · 11,25 · 13,13 · 15,0 · 18,0 · 21,0 · 25,5 s.
# Uso: make_base.sh [preview]   (preview usa los clips originales sin escalar con IA; sin argumento usa out/sr_s1..s3.mp4)
set -euo pipefail; cd "$(dirname "$0")/.."
U=${U:-/root/.claude/uploads/0b5a8461-eb45-580e-9088-2514990f7124}; V1=$U/0b1f10bf-VID-20261127-WA0086.mp4; V2=$U/2d2f379a-VID-20261127-WA0087.mp4
E=../11-enganche/out                       # tomas de la Airbus ya hechas (macro de capas, queso estirándose, hamburguesa completa)
GR="eq=contrast=1.04:saturation=1.08:gamma=0.98,format=yuv420p"
enc(){ ffmpeg -nostdin -v error -y "$@" -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p -r 30 -an; }
if [ "${1:-}" = preview ]; then
  P="crop=392:696:0:76,scale=1080:1920:flags=lanczos,fps=30,setsar=1,$GR"
  enc -ss 1.0  -t 4.5  -i $V1 -vf "$P" out/b_s1.mp4
  enc -ss 3.2  -t 4.5  -i $V2 -vf "$P" out/b_s2.mp4
  enc -ss 14.0 -t 2.25 -i $V1 -vf "$P" out/b_s3.mp4
else
  enc -i out/sr_s1.mp4 -frames:v 135 -vf "tpad=stop_mode=clone:stop=2,$GR" out/b_s1.mp4
  enc -i out/sr_s2.mp4 -frames:v 135 -vf "tpad=stop_mode=clone:stop=2,$GR" out/b_s2.mp4
  enc -i out/sr_s3.mp4 -frames:v 68  -vf "tpad=stop_mode=clone:stop=2,$GR" out/b_s3.mp4
fi
enc -i $E/hp1.mp4 -frames:v 56 -vf "fps=30,$GR" out/b_h1.mp4
enc -i $E/hR1.mp4 -frames:v 56 -vf "fps=30,$GR" out/b_h2.mp4
enc -i $E/hp3.mp4 -frames:v 90 -vf "fps=30,$GR" out/b_h3.mp4                      # Airbus completa (foto fija, sin zoom) 3,0 s
CTA=${CTA:-out/cta_full.png}                                                       # foto de la Clásica CTA (upscale x4 con IA, ver README)
ffmpeg -nostdin -v error -y -loop 1 -framerate 30 -t 3.0 -i $CTA -vf "$GR" -c:v libx264 -crf 12 -preset slow -r 30 out/b_cta.mp4
ffmpeg -nostdin -v error -y -loop 1 -framerate 30 -t 4.5 -i $CTA -vf "$GR" -c:v libx264 -crf 12 -preset slow -r 30 out/b_end.mp4
printf "file 'b_s1.mp4'\nfile 'b_s2.mp4'\nfile 'b_s3.mp4'\nfile 'b_h1.mp4'\nfile 'b_h2.mp4'\nfile 'b_h3.mp4'\nfile 'b_cta.mp4'\nfile 'b_end.mp4'\n" > out/b_list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i out/b_list.txt -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 -an ${OUT:-out/base.mp4}
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 ${OUT:-out/base.mp4}
