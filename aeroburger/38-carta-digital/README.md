# Carta digital con QR para las mesas

**En internet:** https://aeroburger-carta.vercel.app (proyecto `aeroburger-carta` en Vercel).

- `publica/`: lo que está publicado. `AeroBurger_carta_digital.html`: lo mismo en un solo archivo.
- `CARTEL_MESA_QR.pdf` (A6 con 3 mm de sangrado) y `.jpg`: el cartel, con el QR del enlace de arriba.
- `assets/carta-original/`: las cinco cartas del sitio del cliente (aero-burger-design.lovable.app). De ahí salen el diseño, los platos, los ingredientes y los precios.

**Ojo:** en ese sitio, las tarjetas de texto que se abren al tocar una carta traen ingredientes distintos a los de la carta impresa (la CTA sale de pollo, la Learjet con tocineta). Aquí manda la carta impresa.

**Por confirmar con el dueño:** precio de la cerveza artesanal (sale «Pregunta») y qué salsa lleva la Torre de Control (en la carta la frase quedó cortada).

## Cambiar algo
1. Editar `src/datos.json` y correr `python src/construir.py`.
2. Subir los cambios y volver a publicar el proyecto `aeroburger-carta` con lo que haya en `publica/`. El enlace no cambia, así que el QR impreso sigue sirviendo.

`src/texturas.py` saca la madera, las franjas, la cinta, el logo y las estampillas; `src/fotos.py` prepara las fotos; `src/cartel.py https://enlace` hace el cartel y comprueba que el QR se lea. Python necesita `opencv`, `pillow`, `fonttools`, `brotli` y `segno`. Letras: Rye, Philosopher y Libre Franklin (licencia OFL).
