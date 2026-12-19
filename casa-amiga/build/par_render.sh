#!/bin/bash
# Render rápido: UN solo video (sin música), partido en N pedazos que se renderizan al mismo tiempo,
# unidos sin recodificar. La música se pega después con mux.sh (tarda segundos).
# Uso: bash par_render.sh <pagina> <salida-sin-audio.mp4> [pedazos=4] [fps=60]
set -e
cd "$(dirname "$0")"
PAGE_F="$1"; OUT="$2"; N="${3:-4}"; FPS="${4:-60}"
TMP=$(mktemp -d)
DUR=$(PAGE="$PAGE_F" node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/'+process.env.PAGE);console.log(await p.evaluate(()=>window.DUR));await b.close()})()")
echo "duración $DUR s, $N pedazos"
# límites en segundos enteros (varios de 60 cuadros) para que los pedazos encajen sin recodificar
PER=$(python3 -c "import math;print(math.ceil($DUR/$N))")
LIST="$TMP/list.txt"; : > "$LIST"; PIDS=""
for i in $(seq 0 $((N-1))); do
  ST=$((i*PER)); EN=$(((i+1)*PER)); [ $i -eq $((N-1)) ] && EN="$DUR"
  python3 -c "import sys;sys.exit(0 if $ST<$DUR else 1)" || continue
  FINAL=1 FAST=1 PNG=1 PAGE="$PAGE_F" START=$ST END=$EN node render.js video "$TMP/p$i.mp4" "$FPS" > "$TMP/log$i" 2>&1 &
  PIDS="$PIDS $!"; echo "file '$TMP/p$i.mp4'" >> "$LIST"
done
for p in $PIDS; do wait $p; done
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" -c copy -movflags +faststart "$TMP/all.mp4"
mv "$TMP/all.mp4" "$OUT"; rm -rf "$TMP"; echo "listo $OUT"
