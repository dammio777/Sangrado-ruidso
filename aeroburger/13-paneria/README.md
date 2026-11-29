# 13 · «Del horno a tu mesa» (panes de Tairo Burger + la Airbus) · prototipo

Reel 1080×1920, 25,5 s (v2: la Airbus y la foto de la Clásica CTA, ambas fijas, sin zoom). El video va a PRIMER PLANO a pantalla completa; las animaciones y los textos pasan por encima (nada de interfaz con fondo blanco).
Material: 2 videos de la panadería Tairo Burger (392×848, escalados x4 con IA: `../07-aerosanduche/src/sr_clip.py`, recorte 392×697) + tomas de la Airbus de `../11-enganche`.
Capa de animación transparente (`src/panes.html`): línea de vuelo con avión (progreso) y logo, pase de abordar «PAN ARTESANAL · Tairo Burger», transiciones de nube con avión, textos y tarjeta final con el logo.
Música original cozy a 80 BPM (`../music/cozy.py panes2`), compases de 3 s = cortes del video (4,5 · 9,0 · 11,25 · 15,0 · 18,0 · 21,0 s). La foto de la CTA (`../06-nuevo/assets/n_cta.jpg`) se escala x4 con IA (`../11-enganche/src/sr_still.py`, recorte 95,0,889,1580) y se ajusta a 1080×1920 (`out/cta_full.png`).
Pipeline: `src/make_base.sh` (video base) → `node src/render_overlay.js video out/base.mp4 out/mus_panes.wav out/salida.mp4`.
