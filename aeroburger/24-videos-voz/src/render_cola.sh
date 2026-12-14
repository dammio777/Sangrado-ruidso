#!/bin/bash
# Renderiza los 6 Reels v2 a medida que la biblioteca HD tiene los clips que cada uno necesita.
cd "$(dirname "$0")/.."; CL=../25-biblioteca-hd/clips
need() { for c in "$@"; do [ -s $CL/$c.mp4 ] || return 1; done; }
declare -A REQ=( [cual]="mesa_airbus" [mesa]="mesa_patacones mesa_chuzos" [primera]="noche_letrero_recorrido ventanilla_entrega mesa_patacones mesa_chuzos mesa_airbus"
  [sabias]="luna dia_certificado letrero_mural_terraza dia_llegada noche_terraza" [niebla]="noche_terraza noche_fuego mesa_airbus noche_lampara_luna"
  [ruta]="ruta_carretera letrero_mural_terraza dia_llegada dia_ventana_salon ventanilla_entrega mesa_airbus noche_terraza" )
left="cual mesa primera sabias niebla ruta"
while [ -n "$left" ]; do
  nl=""
  for v in $left; do
    if need ${REQ[$v]}; then python3 src/voz2.py $v out2/$v.mp4 2>&1 | grep -E "^ok|voz|Error|falló"; else nl="$nl $v"; fi
  done
  left=$(echo $nl); [ -n "$left" ] && sleep 30
done
echo LISTOS
