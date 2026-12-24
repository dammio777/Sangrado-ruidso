#!/bin/bash
# Máquina de apoyo: rinde los pedazos que diga cola/<letra>.txt y los sube a su propia rama.   bash ayudante.sh A
# Cada línea de la cola: escena  cuadro_inicial  cuadro_final  versión.   La palabra FIN termina el trabajo.
set -u
L=$1; l=$(echo "$L" | tr 'A-Z' 'a-z'); BASE=ccr-2da270d0-9nxe1b; RAMA=ccr-2da270d0-render-$l
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); U=$(git -C "$REPO" remote get-url origin); T=$HOME/ab; mkdir -p "$T/c"
if [ ! -x "$T/bl/bin/python" ]; then uv venv -q -p 3.13 "$T/bl" && uv pip install -q -p "$T/bl/bin/python" bpy==5.3.1 numpy || exit 3; fi
RES=$T/res
if [ ! -d "$RES/.git" ]; then git init -q -b "$RAMA" "$RES"; cd "$RES" || exit 4; git remote add origin "$U"; git config user.name Claude; git config user.email noreply@anthropic.com; git fetch -q --depth 1 origin "$RAMA" 2>/dev/null && git reset -q --hard FETCH_HEAD; fi
FIN=$((SECONDS+6300))
while [ $SECONDS -lt $FIN ]; do
  cd "$REPO" && git fetch -q --depth 1 origin "$BASE" && git checkout -q --detach FETCH_HEAD
  hecho=0; Q=$REPO/aeroburger/40-quince-reels/cola/$L.txt; cp "$Q" "$T/cola.txt" 2>/dev/null || : > "$T/cola.txt"
  while read -r e a b v <&9; do
    [ -z "${e:-}" ] && continue
    if [ "$e" = FIN ]; then echo TERMINADO; exit 0; fi
    n=${e}_${v}_$(printf %04d "$a")_$(printf %04d "$b"); [ -f "$RES/$n.mp4" ] && continue
    D=$T/c/${e}_$v; cd "$REPO/aeroburger/40-quince-reels/src3d" || exit 5; echo "$(date +%T) empieza $n"
    "$T/bl/bin/python" rueda.py "$e" "$D" "$a" "$b" > "$T/$n.log" 2>&1 </dev/null
    if ! ffmpeg -v error -y -framerate 24 -start_number "$a" -i "$D/%04d.png" -frames:v $((b-a)) -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset medium -crf 7 -pix_fmt yuv444p -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$T/$n.mp4" </dev/null || [ "$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$T/$n.mp4")" != $((b-a)) ]; then echo "FALLO $n"; tail -5 "$T/$n.log"; exit 6; fi
    cp "$T/$n.mp4" "$RES/$n.mp4"; cd "$RES" && git add "$n.mp4" && git commit -qm "Cuadros $n"
    for i in 1 2 3 4; do git push -q -u origin "$RAMA" && break; sleep $((i*8)); done
    echo "$(date +%T) listo $n $(grep -c '^R ' "$T/$n.log") cuadros, $(awk '/^R /{s+=$4;k++}END{if(k)printf "%.1f s c/u",s/k}' "$T/$n.log")"; hecho=1; break
  done 9< "$T/cola.txt"
  [ $hecho = 0 ] && sleep 40
done
echo SIGUE
