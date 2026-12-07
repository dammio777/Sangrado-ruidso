#!/bin/bash
# Cola de súper-resolución: espera a que termine otra SR y procesa los segmentos en orden de prioridad.
S=$1; M=$S/sr/srvgg_mix06.onnx
while pgrep -f "sr_frames.py.*sr23" >/dev/null; do sleep 10; done
for d in fuego/a_cruda fuego/b_plancha fuego/c_chisporrotea fuego/d_queso fuego/f_ventanilla \
         platos/a_plancha platos/b_ensalada platos/c_mesa platos/d_patacones \
         llegas/a_carretera llegas/b_llegada llegas/c_local; do
  python3 src/sr_frames.py $M $S/reels/$d/lo $S/reels/$d/hi && echo "listo $d $(date +%T)"
done
