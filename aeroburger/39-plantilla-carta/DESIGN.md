# DESIGN.md · Carta digital con QR

Solo lo visual. Sirve para cualquier restaurante: la estructura no cambia, cambia la ropa (colores, letras, formas y fotos). Todo se controla desde el bloque `tema` de `carta.js`; el CSS ya está escrito en TEMPLATE.md.

**La idea:** la carta del restaurante, con su misma cara, abierta en el celular de alguien que tiene hambre. Se lee de un vistazo y se nota dónde tocar.

---

## 1. Reglas que no se negocian

1. **Aire.** La carta es larga y se baja con el dedo; no se comprime para que «quepa más». 76 px entre platos, 76 px arriba de cada sección, 24 px arriba y abajo de cada bebida.
2. **Un precio por renglón.** Tamaño y precio a la izquierda, botón a la derecha. Nunca dos precios en la misma línea.
3. **El botón se entiende solo.** Dice «Pedir +», no un ícono suelto. Al tocarlo se vuelve «− 1 +» en el mismo sitio.
4. **Cómo se pide se explica antes de la carta**, en un recuadro claro con tres pasos.
5. **La marca es del restaurante.** Sus colores, su logo y una letra parecida a la de su carta impresa o su letrero. No se copia la de otro cliente.
6. **Una sola cosa llama la atención en cada plato:** la foto si es buena; si no, el nombre. Nunca foto, sello, ícono y dibujo a la vez.
7. **Sin adornos genéricos:** nada de degradados morados, íconos en circulitos, tarjetas con sombra por todos lados ni emojis en la carta.
8. **Nada se mueve solo.** Sin animaciones de entrada, sin carruseles, sin ventanas que saltan.

---

## 2. Los cinco colores

| Campo | Dónde sale | Cómo elegirlo |
|---|---|---|
| `fondo` | Toda la hoja | El fondo de su carta impresa. Si no tiene, el color más oscuro o más claro de la marca |
| `tinta` | Textos | Blanco roto sobre oscuro; casi negro, con un toque del color de la marca, sobre claro |
| `papel` | Títulos de sección, recuadro «Toca para pedir», barra del pedido, sellos | Un claro que resalte: crema sobre oscuro, blanco sobre claro |
| `acento` | Rótulo con el nombre de cada plato | El color principal del logo |
| `acento2` | Botones, pasos y todo lo que se toca | El segundo color de la marca. **Solo para lo que se toca** |

- Los colores se **miden** sobre el logo o la carta (cuentagotas o código), no se adivinan. Siempre en formato de seis cifras: `#D97A04`.
- La letra que va encima de `papel`, `acento` y `acento2` la calcula el sistema (blanca o casi negra, la que más contraste dé).
- Si la marca tiene un solo color, `acento2` es la `tinta`.

**Contraste mínimo:** texto sobre fondo 4.5; con `forma: 'subrayado'`, el `acento` sobre el fondo 3; el botón debe distinguirse del fondo. `revisar.cjs` lo mide y avisa.

---

## 3. Las letras

- **Título** (`letraTitulo`): con personalidad, parecida a la del letrero o la carta. Solo para nombres y títulos.
- **Texto** (`letraTexto`): tranquila y fácil de leer. Descripciones a 19 px, nunca menos de 17.
- **Números** (`letraNumeros`): una letra sin adornos, en peso 900. El precio se lee de lejos. Puede ser la misma del texto si trae el peso 900.
- Todas de Google Fonts, con tildes y ñ. Máximo tres familias, y solo los pesos que se usan: título 400, texto 400 y 700, números 700 y 900.
- `mayusculas: true` solo con letras hechas para eso (rótulo, cartel). Con letras finas o de libro, `false`.
- Un nombre largo primero se achica un poco y después pasa a dos renglones. No se abrevia el nombre del plato.

---

## 4. Las formas

| Campo | Opciones | Va bien con |
|---|---|---|
| `forma` (rótulos) | `cinta` | Vintage, parrilla, mar, bar |
| | `placa` | Mercado, taquería, comida popular |
| | `pildora` | Heladería, postres, infantil |
| | `subrayado` | Café, panadería, cocina de autor |
| `marco` (borde de la hoja) | `franjas` | Solo con estilo vintage |
| | `doble` | Tradicional, de barrio |
| | `ninguno` | Todo lo demás. Es la opción segura |
| `foto` | `estampilla` | Vintage o viajero |
| | `redonda` | Cálido y cercano |
| | `recta` | Sobrio |
| `radio` | `99` · `12` · `0` | Píldora, suave, recto. El mismo en toda la carta |

La tabla orienta, no obliga: **manda lo que el restaurante ya usa**. Si su carta impresa subraya los títulos, va `subrayado` aunque sea una parrilla.

`textura` acepta una imagen que se repite en el fondo (madera, papel, baldosa). Tiene que ser casi invisible: si compite con el texto, se quita.

---

## 5. Las piezas, de arriba abajo

1. **Portada:** logo centrado, título de la carta y una frase corta. Sin foto gigante: quien escaneó ya está en la mesa.
2. **Recuadro «Toca para pedir»:** fondo `papel`, tres pasos numerados. Los nombres de los botones salen dibujados como el botón real.
3. **Índice:** un rótulo por categoría, que lleva a su sección.
4. **Menú fijo:** las categorías en una línea que se desliza y marca dónde va uno.
5. **Plato:** foto (si hay), rótulo con el nombre, subtítulo, descripción a todo el ancho con lo principal en negrilla, selector de opciones (sabor, término) si lo necesita, y los precios.
6. **Lista** (`vista: 'lista'`): bebidas, adiciones y cafés. Renglones sin rótulo, separados por una línea fina.
7. **Barra de abajo:** vacía explica qué hacer; con productos muestra cuántos van y el total.
8. **Mi pedido:** sube desde abajo en el celular y sale centrado en computador. Orden: productos, total, cómo lo quiere, nota, enviar.

Medidas: botón «Pedir» de 138 × 52 px, y nada que se toque por debajo de 44 px. En computador, dos columnas y 1060 px de ancho máximo.

---

## 6. Las fotos

- **Mejor sin foto que con una mala.** Una carta con cuatro fotos buenas se ve mejor que una con veinte regulares.
- Entre 1 y 3 fotos por categoría, en los platos que el restaurante más quiere vender. Nunca la misma dos veces.
- El plato completo, enfocado, apetitoso y visto un poco desde arriba, para que el empaque o la canasta no lo tapen. Sin zoom exagerado.
- Color natural. Ni quemadas, ni borrosas, ni pasadas de nitidez.
- Cuadradas, de 800 × 800 px, en `.webp` y por debajo de 250 KB. Con otra forma, se usa `proporcion: '4/3'`.
- **Solo fotos reales del restaurante.** Nada de bancos de imágenes ni comida hecha con IA: el cliente va a comparar la foto con el plato.
- El logo, en `.svg` o `.png` con fondo transparente. Si viene en un cuadro blanco, se le quita el fondo: a un logo redondo se le recorta el círculo; a los demás se les vuelve transparente el blanco **de afuera**, sin tocar el de adentro. Se mira sobre el `fondo` de la carta para ver que no quede un borde claro.

---

## 7. Seis estilos listos

Se copia el bloque que más se parezca y se cambian los colores por los del restaurante. Los contrastes ya están medidos.

### 1. Rótulos antiguos
Hamburguesería, parrilla, bar, comida viajera. Contraste: texto 19.7, rótulo 6.0, botón 4.3.

```js
  tema: {
    fuentes: 'https://fonts.googleapis.com/css2?family=Philosopher:wght@400;700&family=Rye&family=Libre+Franklin:wght@700;900&display=swap',
    letraTitulo: 'Rye, Georgia, serif', letraTexto: 'Philosopher, Georgia, serif', letraNumeros: '"Libre Franklin", Arial, sans-serif',
    fondo: '#0B0B0D', tinta: '#FFFFFF', papel: '#F1ECE0', acento: '#D97A04', acento2: '#447FA7',
    textura: '',
    forma: 'cinta',
    marco: 'franjas',
    foto: 'estampilla',
    mayusculas: true, radio: 99
  },
```

### 2. Mercado
Taquería, comida popular, arepas. Contraste: texto 12.4, rótulo 5.5, botón 10.3.

```js
  tema: {
    fuentes: 'https://fonts.googleapis.com/css2?family=Bowlby+One&family=Work+Sans:wght@400;700;900&display=swap',
    letraTitulo: '"Bowlby One", Impact, sans-serif', letraTexto: '"Work Sans", Arial, sans-serif', letraNumeros: '"Work Sans", Arial, sans-serif',
    fondo: '#12372A', tinta: '#FFF8E7', papel: '#FFF1CF', acento: '#E8603C', acento2: '#F2B632',
    textura: '', forma: 'placa', marco: 'doble', foto: 'recta', mayusculas: true, radio: 12
  },
```

### 3. Café de barrio
Café, panadería, desayunos. Contraste: texto 14.3, rótulo 5.9, botón 7.5.

```js
  tema: {
    fuentes: 'https://fonts.googleapis.com/css2?family=Fraunces:wght@400;600&family=DM+Sans:wght@400;700;900&display=swap',
    letraTitulo: 'Fraunces, Georgia, serif', letraTexto: '"DM Sans", Arial, sans-serif', letraNumeros: '"DM Sans", Arial, sans-serif',
    fondo: '#F6EFE4', tinta: '#2B1D14', papel: '#FFFFFF', acento: '#8C4A2F', acento2: '#2F5D50',
    textura: '', forma: 'subrayado', marco: 'ninguno', foto: 'redonda', mayusculas: false, radio: 14
  },
```

### 4. Sobrio
Cocina de autor, sushi, vinos. Contraste: texto 17.6, rótulo 6.3, botón 18.4.

```js
  tema: {
    fuentes: 'https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@400;600&family=Zen+Kaku+Gothic+New:wght@400;700;900&display=swap',
    letraTitulo: '"Shippori Mincho", Georgia, serif', letraTexto: '"Zen Kaku Gothic New", Arial, sans-serif', letraNumeros: '"Zen Kaku Gothic New", Arial, sans-serif',
    fondo: '#FAFAF7', tinta: '#141414', papel: '#FFFFFF', acento: '#B3261E', acento2: '#141414',
    textura: '', forma: 'subrayado', marco: 'ninguno', foto: 'recta', mayusculas: false, radio: 0
  },
```

### 5. Dulce
Heladería, postres, malteadas. Contraste: texto 12.7, rótulo 9.6, botón 5.9.

```js
  tema: {
    fuentes: 'https://fonts.googleapis.com/css2?family=Chango&family=Nunito:wght@400;700;900&display=swap',
    letraTitulo: 'Chango, Verdana, sans-serif', letraTexto: 'Nunito, Arial, sans-serif', letraNumeros: 'Nunito, Arial, sans-serif',
    fondo: '#FFE8EE', tinta: '#4A1230', papel: '#FFFFFF', acento: '#FF9DBB', acento2: '#C2185B',
    textura: '', forma: 'pildora', marco: 'ninguno', foto: 'redonda', mayusculas: false, radio: 99
  },
```

### 6. Costa
Pescado, ceviche, mariscos. Contraste: texto 9.8, rótulo 7.3, botón 13.0.

```js
  tema: {
    fuentes: 'https://fonts.googleapis.com/css2?family=Lilita+One&family=Nunito+Sans:wght@400;700;900&display=swap',
    letraTitulo: '"Lilita One", Impact, sans-serif', letraTexto: '"Nunito Sans", Arial, sans-serif', letraNumeros: '"Nunito Sans", Arial, sans-serif',
    fondo: '#0E4A5C', tinta: '#FFFFFF', papel: '#FFF6E0', acento: '#FF7A59', acento2: '#FFD166',
    textura: '', forma: 'cinta', marco: 'ninguno', foto: 'estampilla', mayusculas: true, radio: 99
  },
```

---

## 8. Armar un estilo desde el logo

1. Mide los dos o tres colores que más ocupan en el logo.
2. Decide si la hoja es oscura o clara según su carta impresa o su local.
3. Pon el color fuerte en `acento` y el segundo en `acento2`.
4. Escoge **una** forma. Primero mira cómo separa los títulos su carta impresa y usa la más parecida. Si no tiene carta, sale del logo: con cinta, `cinta`; en letrero o recuadro, `placa`; redondo y juguetón, `pildora`; solo letra, `subrayado`.
5. Busca en Google Fonts una letra del mismo tipo que la de su letrero.
6. Corre `node revisar.cjs` y mira las pantallas de la carpeta `revision/`.

**Prueba final:** pon la carta al lado de una foto del local. Si no parecen del mismo sitio, falta algo.

---

## 9. Las tarjetas con el QR

- Tamaño A6 (105 × 148 mm) más 3 mm de sangrado por lado. Tres diseños: rótulo, foto y tiquete.
- El QR siempre negro sobre blanco, con margen y sin logo encima. Mínimo 4 cm en la mesa.
- Una frase que diga qué hacer y el nombre del restaurante. Nada más.
- Impresión mate o plastificada mate: el brillo de las lámparas no deja leer el QR.

---

## 10. Sí y no

| Sí | No |
|---|---|
| La carta larga y con aire | Todo apretado para que quepa |
| «Pedir +» en cada precio | Un carrito o un ícono sin explicar |
| Los colores del restaurante | Los colores de otro cliente |
| Cuatro fotos buenas | Veinte fotos regulares |
| Decir «Pregunta el precio» | Inventar un precio o dejar el hueco |
| Un sello en uno o dos platos | «El más pedido» en todos, o sin que el dueño lo diga |
