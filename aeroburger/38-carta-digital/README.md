# Carta digital con QR para las mesas

**En internet:** https://aeroburger-carta.vercel.app (proyecto `aeroburger-carta` en Vercel).

- `publica/`: lo que está publicado. `AeroBurger_carta_digital.html`: lo mismo en un solo archivo.
- `qr/`: cinco tarjetas de mesa con el QR (A6 con 3 mm de sangrado, `.pdf` y `.jpg`): gabinete, estampillas, pase de abordar, foto de noche y ventanilla.
- `assets/carta-original/`: las cinco cartas del sitio del cliente (aero-burger-design.lovable.app). De ahí salen el diseño, los platos, los ingredientes y los precios.

**Ojo:** en ese sitio, las tarjetas de texto que se abren al tocar una carta traen ingredientes distintos a los de la carta impresa (la CTA sale de pollo, la Learjet con tocineta). Aquí manda la carta impresa.

**Por confirmar con el dueño:** precio de la cerveza artesanal (sale «Pregunta») y qué salsa lleva la Torre de Control (en la carta la frase quedó cortada).

## Cambiar algo
1. Editar `src/datos.json` y correr `python src/construir.py`.
2. Subir los cambios y volver a publicar el proyecto `aeroburger-carta` con lo que haya en `publica/`. El enlace no cambia, así que el QR impreso sigue sirviendo.

`src/texturas.py` saca la madera, las franjas, la cinta, el logo y las estampillas; `src/fondos.py` arregla el fondo del Airbus y el aire del Gavilán; `src/fotos.py` prepara las fotos; `src/cartel.py https://enlace` hace las cinco tarjetas de `src/carteles.html` y comprueba que cada QR se lea. Python necesita `opencv`, `pillow`, `fonttools`, `brotli` y `segno`. Letras: Rye, Philosopher y Libre Franklin (licencia OFL).

Fotos que pidió el cliente: el sánduche mordido con luz morada (`combo_close`), el Gavilán de noche y un buen Airbus. **No van** fotos de los chuzos ni de la canasta de patacones.

El cliente pidió la carta con aire, no apretada, y que se entienda cómo pedir: recuadro «Toca para pedir» arriba, cada precio en su renglón con el botón «Pedir +» (después de tocarlo se vuelve − 1 +) y una barra abajo que primero explica y luego dice «Ver mi pedido» con el total.

Antes de enviar por WhatsApp son obligatorios el número de mesa, el nombre y el apellido; salen arriba en el mensaje. Si es a domicilio se marca la casilla y no pide mesa. Esos datos solo quedan en el celular del cliente y se borran al cerrar la página.
