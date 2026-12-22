# 30 · Santa Elena en miniatura (3D)

Todo el corregimiento hecho maqueta sobre la mesa de carrete real de Aero Burger. Toma continua de 7,2 s: arranca dentro del pueblito (chiva con flores, avión, letrero, gente en las mesas), se hace de noche mientras la cámara se aleja y se descubre que el mundo está sobre la mesa.

Es Blender (módulo `bpy` 5.3, Cycles en procesador). Todo es procedural y sale de código; no hay modelos descargados.

| Archivo | Qué hace |
|---|---|
| `datos/relieve.npz` | relieve real de 3 km alrededor del local (Copernicus) |
| `src/terreno.py` | relieve, carretera, explanada y pintura del suelo |
| `src/texturas.py` | mural, placa, avión, aviso con el logo real, chiva |
| `src/mesa_limpia.py` | foto cenital de la mesa real, sin el tazón |
| `src/base3d.py`, `src/piezas.py` | mallas, materiales y piezas (pinos, pasto, flores, chiva, avión, gente, perro, silletero) |
| `src/mundo.py`, `src/armar.py` | arma la escena y guarda `$TMP3/mundo.blend` |
| `src/rodaje.py` | cámara, vuelo, chiva, anochecer y render cuadro a cuadro |
| `src/uno.py`, `src/pruebas.py` | un cuadro suelto o varias pruebas |

Orden: `TMP3=carpeta` → `texturas.py` (entorno con skia) → `mesa_limpia.py` → `terreno.py` → `armar.py` → `rodaje.py carpeta 720 24 2 0` (y `2 1` en otro proceso: pares e impares, reanudable).
