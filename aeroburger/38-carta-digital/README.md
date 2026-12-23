# Carta digital con QR para las mesas

- `AeroBurger_carta_digital.html`: la carta en un solo archivo, sin internet ni librerías. Los nueve platos, con las fotos, los ingredientes y los emojis de los afiches (`32-afiches-emojis`). «Lo quiero» arma una lista para mostrársela a quien atiende; no envía nada.
- `MUESTRA_cartel_mesa.jpg`: el cartel. El QR es de muestra: no imprimir.

**Falta del dueño:** precios, qué llevan los patacones y el Sánduche de la casa, sabores de los jugos y el enlace donde quedará publicada.

- Precios y platos: editar `src/datos.json` y correr `python src/construir.py`. Un precio vacío no se muestra.
- Cartel final: `python src/cartel.py https://enlace` genera `CARTEL_MESA_QR.pdf` (A6 con 3 mm de sangrado) y comprueba que el QR se lea.
- Fotos: `src/fotos.py`. El gabinete vacío sale de `36-en-caso-de-hambre/src/escena.py caja salida.png 1400 16 --vacia`. Python necesita `opencv`, `fonttools`, `brotli` y `segno`.
