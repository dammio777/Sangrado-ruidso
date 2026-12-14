#!/bin/bash
# Arma la biblioteca HD (clips/) con todo el material de video utilizable (sin cocina ni plancha).
# HD de origen → solo se normaliza; WhatsApp / 720p → upscale IA (src/upscale.py).
set -u
cd "$(dirname "$0")/.."
SCR=/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad
M=$SCR/sr/srvgg_mix06.onnx; UP=/root/.claude/uploads/0b5a8461-eb45-580e-9088-2514990f7124; R=../19-nuevos/raw/v
mkdir -p clips
run() { [ -s clips/$1.mp4 ] && { echo "ya está $1"; return; }; python3 src/upscale.py $M "$2" clips/$1.tmp.mp4 $3 && mv clips/$1.tmp.mp4 clips/$1.mp4; }
# HD de origen (4K / 1080): normalizar
run noche_lampara_luna      $UP/0b59460a-20261114_191542.mp4 --copy
run noche_letrero_recorrido       $UP/66b82bf9-20261114_191712_1.mp4 --copy
run noche_terraza      $UP/c23ea259-20261114_191740.mp4 --copy
run salon_neon        $UP/19bfed6a-20261115_160117.mp4 --copy
run luna           $UP/e228af8a-20261115_160127.mp4 --copy
run dia_ventana_salon           $UP/16b381ea-20261115_160132.mp4 --copy
run dia_certificado    $UP/767288cf-20261115_160317.mp4 --copy
run dia_mesa_carrete      $UP/57028f63-20261115_160501.mp4 --copy
# Upscale IA, por prioridad
run ventanilla_entrega $R/10536.mp4 --sr
run mesa_airbus        $R/10537.mp4 --sr
run mesa_chuzos        $R/10524.mp4 --sr
run mesa_patacones     $R/10527.mp4 --sr
run letrero_mural_terraza $R/10533.mp4 --sr
run dia_interior       $UP/d14d47ac-VID-20261115-WA0075.mp4 --sr
run dia_llegada        $UP/98f03849-VID-20261115-WA0074.mp4 --sr
run noche_recorrido    ../06-nuevo/src_media/VID_203312.mp4 --sr
run noche_fuego        ../06-nuevo/src_media/VID_203026.mp4 --sr
run ruta_carretera     $R/10528.mp4 --sr
echo FIN
