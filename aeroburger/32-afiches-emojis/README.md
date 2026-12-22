# Afiches de platos con emojis (historias)

Nueve afiches 1080×1920 (se exportan a 2160×3840): foto entera, nombre en pastilla blanca e ingredientes en pastillas amarillas con su emoji de Apple. Se publican a mano en historias, no se programan.

- `node src/render.js` genera `out/historia_N_plato.jpg`.
- Ingredientes: solo los confirmados en `MEGA_PROMPT.md` y `28-contenido-natural/DESIGN.md`. Falta confirmar qué llevan los patacones y el Sánduche de la casa.
- Emojis: https://github.com/iamcal/emoji-data (`img-apple-160`), agrandados con `src/emojis_sr.py`.
- Patacones, chuzo y bebidas: fotos reveladas de nuevo desde el original con `src/fotos.py` (recorte cerrado, nitidez, balance de blancos y sombras) y guardadas en `fotos/`.
