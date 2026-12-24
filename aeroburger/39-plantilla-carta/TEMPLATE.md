# TEMPLATE.md · Carta digital con QR

El sistema completo y ya probado. No hay que programarlo otra vez: se sacan los archivos, se llena `carta.js` y se publica.

**Qué hace:** el cliente escanea el QR, mira la carta, toca «Pedir», ve el total y muestra el pedido en la mesa o lo manda por WhatsApp. No necesita descargar nada ni registrarse.

**Qué no hace:** no cobra, no maneja inventario y no guarda los pedidos en ningún servidor. El pedido vive en el celular del cliente y llega por WhatsApp como un mensaje; el restaurante lo confirma.

---

## 1. Los archivos

| Archivo | Para qué | ¿Se toca? |
|---|---|---|
| `carta.js` | Todo lo del negocio: platos, precios, colores, WhatsApp | **Sí, es el único** |
| `index.html` | El sistema | Solo el título y la descripción del principio |
| `fotos/` | Logo y fotos de los platos | Se llena |
| `revisar.cjs` | Revisa precios, fotos, contraste, pantallas y pedido. Si todo está bien, deja en `publicar/` lo que se sube | No |
| `tarjetas.cjs` | Hace las tarjetas con el QR | No |

### Sacarlos de este documento

Con terminal, en la carpeta donde está este archivo. Los copia exactos y no pisa los que ya existan:

```bash
node -e "const fs=require('fs');fs.mkdirSync('fotos',{recursive:true});for(const m of fs.readFileSync('TEMPLATE.md','utf8').matchAll(/^~~~~\w+ archivo=(\S+)\n([\s\S]*?)^~~~~$/gm)){if(fs.existsSync(m[1]))console.log('ya estaba: '+m[1]);else{fs.writeFileSync(m[1],m[2]);console.log('listo: '+m[1]);}}"
```

Los dos programas necesitan esto, una sola vez (si Playwright ya viene instalado, se quita de la línea):

```bash
npm i qrcode jsqr pngjs playwright && npx playwright install chromium
```

Sin terminal: se copia cada bloque del punto 7 en un archivo con su nombre. El código se copia tal cual, sin «mejorarlo».

Para verla basta con abrir `index.html` en el navegador.

---

## 2. Cómo se llena `carta.js`

**El negocio y el pedido**

| Campo | Qué va | Si no hay |
|---|---|---|
| `negocio.nombre` | El nombre como lo escribe el restaurante | Obligatorio |
| `negocio.logo` | `'fotos/logo.svg'` | `''` y sale el nombre escrito |
| `negocio.frase` | Una frase que ya usen | `''` |
| `negocio.avisos` | Dirección, zona de domicilios, si admiten mascotas | `[]` |
| `pedido.whatsapp` | Número con código del país, solo cifras: `573000000000` | `''` y el pedido solo se muestra en la mesa |
| `pedido.modos` | `'mesa'`, `'llevar'`, `'domicilio'`: solo los que ofrecen | `[]` y no pregunta nada |
| `pais`, `moneda`, `decimales` | `'es-CO'`, `'COP'`, `0` | Obligatorio |

**Cada categoría** lleva `id`, `nombre` y `productos`. Opcionales: `corto` (nombre para el menú de arriba), `vista: 'lista'` (bebidas y adiciones), `aviso` (una frase al final) y `foto`.

**Cada producto**

| Campo | Ejemplo |
|---|---|
| `id` | `'arroz-mar'`: sin espacios, tildes ni mayúsculas, y sin repetir en toda la carta |
| `nombre` | `'Arroz de mar'` |
| `texto` | `'**Camarón, calamar y mejillón,** con ají dulce y limón.'` Entre dobles asteriscos sale en negrilla |
| `precio` | `32000`: solo el número, sin puntos ni signo |
| `precios` | `[['Personal', 32000], ['Para dos', 58000]]`: en lugar de `precio` cuando hay tamaños |
| `opciones` | `['Mora', 'Lulo', 'Mango']`: lo que el cliente escoge antes de pedir y no cambia el precio (opcional) |
| `elige` | `'Elige el sabor'`: lo que dice el selector (opcional) |
| `sub` | `'Para compartir'` (opcional) |
| `foto` | `'fotos/arroz-mar.webp'` (opcional) |
| `sello` | `'El más pedido'` (opcional, solo si el dueño lo confirma) |
| `pedido` | `'Limonada'`, si en la carta dice «Limonadas» (opcional) |
| `agotado` | `true`: se ve, pero no se puede pedir |

---

## 3. Casos que siempre salen

| Pasa esto | Se hace esto |
|---|---|
| Falta un precio, no se lee o dice «S/C», «P/V», «según peso» | `precio: null`. Sale «Pregunta el precio» y no se puede pedir |
| Un dato está puesto, pero hay duda | Al lado se escribe `// [CONFIRMAR] qué falta`. `revisar.cjs` lo lista y en `publicar/` ya no sale |
| Un plato se acabó hoy | `agotado: true` |
| Un plato ya no va | Se borra su bloque |
| Adiciones (tocineta, queso) | Una categoría con `vista: 'lista'` |
| Sabores, término de la carne, tipo de salsa, al mismo precio | `opciones`. Llega a la cocina: «Jugo (En leche, Mora)» |
| Sin cebolla, bien tostado | La casilla de nota (`pedido.nota: true`) |
| El plato que más quieren vender | Va de primero en su categoría y con foto si la hay. El sello, solo con el texto que apruebe el dueño |
| Plato que cambia a diario | El `aviso` de la categoría: «Pregunta por el plato del día» |
| Combo | Una opción dentro de `precios`: `['Combo', 35000]`, y en `texto` qué trae |
| No reciben pedidos por WhatsApp | `whatsapp: ''` |
| Cuesta más a domicilio | Se avisa en `avisoDomicilio`; el sistema no lo suma |

---

## 4. Los QR

Primero se publica, para tener el enlace definitivo. **Un QR impreso no se puede corregir.**

```bash
node tarjetas.cjs https://enlace-final             # rotulo, foto (si hay fotos) y tiquete, en PDF y PNG
node tarjetas.cjs https://enlace-final --mesas 12  # además, una tarjeta por mesa
```

- Con `--mesas`, cada tarjeta abre la carta con su número: el pedido llega diciendo «En la mesa: 4». Necesita `'mesa'` en `pedido.modos`.
- El programa lee cada QR antes de guardarlo; si alguno no se lee, se detiene.
- Cambiar platos o precios **no** cambia el QR, mientras el enlace sea el mismo.

---

## 5. Otro idioma, o tratar de usted

En `textos` se pone solo lo que cambia. Por ejemplo, de usted: `textos: { vacia: 'Toque «Pedir» para armar su pedido' }`. Dentro de los textos, `{pedir}`, `{ver}` y `{n}` se dejan tal cual: el sistema los reemplaza.

Todos los textos, en inglés:

```js
  textos: {
    tituloComo: 'Tap to order', paso1: 'Tap {pedir} on anything you like.', paso2: 'Open {ver} below and check the total.',
    paso3wa: 'Show it to your server or send it on WhatsApp.', paso3: 'Show it to your server.',
    pedir: 'Add', ver: 'My order', vacia: 'Tap “Add” to start your order', pregunta: 'Ask for the price', agotado: 'Sold out', elige: 'Choose one', eligeAntes: 'Choose one first, then tap “Add”.',
    mio: 'My order', ultimo: 'Last step: show this screen to your server.', ultimowa: 'Last step: show this screen to your server or send the order on WhatsApp.',
    total: 'Total', enviar: 'Send on WhatsApp', borrar: 'Clear all', seguir: 'Keep browsing', como: 'How would you like it?', nota: 'Anything we should know?', notaEj: 'Example: no onions',
    mesa: 'At my table', llevar: 'To go', domicilio: 'Delivery', cMesa: 'Table number', cLlevar: 'Name for the order', cDomicilio: 'Delivery address', falta: 'We need this to send your order.',
    hola: 'Hi, {n}! I would like to order:', categorias: 'Categories', quitar: 'Remove', agregar: 'Add another',
    qrCarta: 'Scan for the menu', qrMesa: 'Table', qrComo: 'Point your phone camera, browse the dishes and build your order.', qrAntojo: 'What are you craving?',
    qrPide: 'Scan & order', qrPlatos: 'Dishes, prices and your order.', qrTodo: 'The full menu, with prices.'
  }
```

---

## 6. Publicar y mantener

1. `node revisar.cjs`. Tiene que terminar en «Todo en orden»; no pasa si quedó un dato de ejemplo. Lo que salga en «FALTA CONFIRMAR» se resuelve con el dueño.
2. Se sube **solo la carpeta `publicar/`** a cualquier hosting de páginas estáticas (Vercel, Netlify, Cloudflare Pages, GitHub Pages). No hay nada que compilar. Así nunca se suben las notas ni el material del cliente. Sin terminal, se suben `index.html`, `carta.js` y `fotos/`, quitando antes los comentarios con dudas.
3. `node revisar.cjs https://enlace-final`, para revisar la que quedó publicada.
4. Un pedido de prueba desde un celular, hasta que el mensaje le llegue al WhatsApp del restaurante.
5. Las tarjetas con el QR.

**Cambiar un precio:** se edita el número en `carta.js`, se corre `node revisar.cjs` y se vuelve a subir `publicar/`. El cliente lo ve al recargar. En `publicar/` no se edita nada a mano: se reemplaza en cada revisión.

**Un restaurante nuevo:** carpeta nueva y enlace propio. Nunca dos restaurantes en la misma carpeta.

---

## 7. El código

### `carta.js`

~~~~js archivo=carta.js
// TODO LO DEL NEGOCIO VA AQUÍ. Es el único archivo que se toca para cambiar platos, precios, colores o letras.
window.CARTA = {
  negocio: {
    nombre: 'Restaurante Ejemplo',        // [PONER]
    titulo: 'Nuestra carta',              // el rótulo grande de la portada
    frase: 'Cocina de la casa.',          // [PONER] su frase real; '' = no sale
    logo: '',                             // 'fotos/logo.svg' o .png transparente; '' = sale el nombre escrito
    instagram: '',                        // sin la @; '' = no sale
    avisos: ['[PONER] dirección', '[CONFIRMAR] hasta dónde llegan los domicilios']   // líneas del pie
  },

  pedido: {
    whatsapp: '573000000000',             // [PONER] con el código del país, sin + ni espacios; '' = solo se muestra en la mesa
    modos: ['mesa', 'llevar', 'domicilio'],   // deja solo los que el negocio ofrece; [] = no pregunta
    nota: true,                           // casilla para «sin cebolla», «bien asada»…
    avisoDomicilio: 'El valor del domicilio te lo confirman por WhatsApp.'
  },

  pais: 'es-CO', moneda: 'COP', decimales: 0,   // México: 'es-MX','MXN',0 · España: 'es-ES','EUR',2 · EE. UU.: 'en-US','USD',2

  tema: {                                 // ver DESIGN.md
    fuentes: 'https://fonts.googleapis.com/css2?family=Philosopher:wght@400;700&family=Rye&family=Libre+Franklin:wght@700;900&display=swap',
    letraTitulo: 'Rye, Georgia, serif', letraTexto: 'Philosopher, Georgia, serif', letraNumeros: '"Libre Franklin", Arial, sans-serif',
    fondo: '#0B0B0D', tinta: '#FFFFFF', papel: '#F1ECE0', acento: '#D97A04', acento2: '#447FA7',
    textura: '',                          // imagen que se repite en el fondo; '' = color liso
    forma: 'cinta',                       // rótulos: 'cinta' | 'placa' | 'pildora' | 'subrayado'
    marco: 'franjas',                     // borde de la hoja: 'franjas' | 'doble' | 'ninguno'
    foto: 'estampilla',                   // 'estampilla' | 'redonda' | 'recta'
    mayusculas: true, radio: 99           // radio de los botones en px: 99 = píldora, 12 = suave, 0 = recto
  },

  grupos: [
    { id: 'fuertes', nombre: 'Platos fuertes', corto: 'Fuertes', aviso: 'Pregunta por el plato del día', productos: [
      { id: 'especial', nombre: 'El especial', sub: 'Para 2 personas', texto: '**Lo más importante en negrilla,** y luego el resto de los ingredientes tal como salen en su carta.',
        precios: [['Personal', 28000], ['Grande', 42000]], foto: '', sello: 'El más pedido' },
      { id: 'sencillo', nombre: 'El sencillo', texto: 'Un plato con un solo precio.', precio: 24000 },
      { id: 'agotado', nombre: 'El que se acabó', texto: 'Con «agotado: true» se ve, pero no se puede pedir.', precio: 30000, agotado: true }
    ] },
    { id: 'bebidas', nombre: 'Bebidas', vista: 'lista', productos: [      // vista 'lista': renglones, sin rótulo ni descripción larga
      { id: 'limonada', nombre: 'Limonadas', pedido: 'Limonada', precio: 9000 },   // «pedido» = cómo sale en el pedido
      { id: 'jugo', nombre: 'Jugos', pedido: 'Jugo', precios: [['En agua', 9000], ['En leche', 10000]],
        opciones: ['Mora', 'Lulo', 'Mango'], elige: 'Elige el sabor' },          // el cliente escoge antes de pedir y sale en el pedido
      { id: 'cerveza', nombre: 'Cerveza artesanal', precio: null }        // null = «Pregunta el precio»
    ] }
  ],

  textos: {}                              // para otro idioma o para tratar de usted: ver TEMPLATE.md, punto 5
};
~~~~

### `index.html`

~~~~html archivo=index.html
<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<!-- CAMBIA ESTAS LÍNEAS: es lo que se ve en Google y al mandar el enlace por WhatsApp -->
<title>NOMBRE DEL NEGOCIO · Carta</title>
<meta name="description" content="La carta de NOMBRE DEL NEGOCIO, en CIUDAD. Mira los platos y arma tu pedido.">
<meta property="og:title" content="NOMBRE DEL NEGOCIO · Carta">
<meta property="og:image" content="https://ENLACE-FINAL/fotos/portada.jpg">
<!-- de aquí para abajo no hace falta tocar nada -->
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="data:,">
<style>
*{box-sizing:border-box;margin:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%;background:var(--fondo)}
body{color:var(--tinta);font:400 19px/1.5 var(--texto);background:var(--fondo) var(--textura,none) 50% 0;padding-bottom:calc(96px + env(safe-area-inset-bottom));--linea:color-mix(in srgb,var(--tinta) 20%,transparent);--suave:color-mix(in srgb,var(--tinta) 80%,var(--fondo));--caja:color-mix(in srgb,var(--tinta) 7%,var(--fondo))}
button,input,textarea{font:inherit;color:inherit}
button{border:0;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent}
a{color:inherit}ol,ul{list-style:none;padding:0}
:focus-visible{outline:3px solid var(--tinta);outline-offset:2px}
.may{text-transform:uppercase}
/* marco de la hoja */
.hoja{position:relative;max-width:1060px;margin:auto}
[data-marco=franjas] .hoja{--b:14px;padding:var(--b)}
[data-marco=franjas] .hoja::before,[data-marco=franjas] .hoja::after{content:"";position:absolute;top:0;bottom:0;width:var(--b);background:repeating-linear-gradient(160deg,var(--papel) 0 26px,var(--fondo) 26px 52px)}
.hoja::before{left:0}.hoja::after{right:0}
[data-marco=doble] .hoja{padding:12px}[data-marco=doble] .hoja::before{content:"";position:absolute;inset:8px;border:4px double var(--acento);pointer-events:none}
/* rótulos: la letra se achica sola si el nombre es largo */
.rotulo{display:flex;align-items:center;justify-content:center;min-height:var(--h,52px);padding:7px calc(var(--p,15px) + 8px);background:var(--acento);color:var(--s-acento);text-align:center}
.rotulo>span{font:400 var(--m,27px)/1.1 var(--titulo);white-space:nowrap}.rotulo>.dos{white-space:normal;text-wrap:balance;min-width:0;padding:5px 0}
.titulo{--h:64px;--p:26px;--m:38px;width:min(100%,480px);margin:auto;background:var(--papel);color:var(--s-papel)}
[data-forma=cinta] .rotulo{clip-path:polygon(0 0,100% 0,calc(100% - var(--p,15px)) 50%,100% 100%,0 100%,var(--p,15px) 50%)}
[data-forma=placa] .rotulo{border-radius:min(var(--radio),14px);box-shadow:inset 0 0 0 4px var(--acento),inset 0 0 0 5px var(--s-acento)}
[data-forma=placa] .titulo{box-shadow:inset 0 0 0 4px var(--papel),inset 0 0 0 5px var(--s-papel)}
[data-forma=pildora] .rotulo{border-radius:99px;width:fit-content;max-width:100%}[data-forma=pildora] .titulo,[data-forma=pildora] .indice .rotulo{margin-inline:auto}[data-forma=pildora] .indice .rotulo{width:100%}
[data-forma=subrayado] .rotulo{background:none;color:var(--acento);justify-content:flex-start;text-align:left;padding:0 0 10px;min-height:0;border-bottom:2px solid var(--acento)}[data-forma=subrayado] .titulo{color:var(--tinta);justify-content:center;text-align:center}[data-forma=subrayado] .indice .rotulo{padding:12px 0;border-color:var(--linea)}
/* portada */
header{text-align:center;padding:44px 20px 16px}
.logo{width:min(56vw,230px);height:auto;max-height:230px;object-fit:contain;display:block;margin:0 auto 34px}
.marca{font:400 clamp(34px,11vw,60px)/1.05 var(--titulo);margin-bottom:34px}
.frase{font-size:20px;margin:22px auto 0;max-width:20em;text-wrap:balance}
.indice{display:grid;grid-template-columns:minmax(0,1fr);gap:18px;max-width:480px;margin:52px auto 0}.indice a{text-decoration:none;--h:50px;--m:23px}
/* cómo pedir */
.como{max-width:480px;margin:48px auto 0;padding:38px 26px 36px;background:var(--papel);color:var(--s-papel);text-align:left;scroll-margin-top:80px;border-radius:min(var(--radio),22px)}
.como h2{font:400 clamp(25px,8vw,33px)/1.1 var(--titulo);text-align:center;margin-bottom:26px}
.como ol{display:grid;gap:22px}
.como li{display:grid;grid-template-columns:44px 1fr;gap:16px;align-items:center;line-height:1.4}
.como li>b{width:44px;height:44px;border-radius:50%;background:var(--acento2);color:var(--s-acento2);display:grid;place-items:center;font:900 21px/1 var(--num)}
.como mark{background:var(--acento2);color:var(--s-acento2);border-radius:var(--radio);padding:4px 12px 5px;font:900 16px/1 var(--num);white-space:nowrap}
.como mark.v{background:var(--s-papel);color:var(--papel)}
[data-foto=estampilla] :is(.como,.foto){border-radius:0;--t:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M6 0H14A6 6 0 0 0 20 6V14A6 6 0 0 0 14 20H6A6 6 0 0 0 0 14V6A6 6 0 0 0 6 0Z'/%3E%3C/svg%3E");-webkit-mask:linear-gradient(#000 0 0) 50%/calc(100% - 14px) calc(100% - 14px) no-repeat,var(--t) 0 0/20px 20px round;mask:linear-gradient(#000 0 0) 50%/calc(100% - 14px) calc(100% - 14px) no-repeat,var(--t) 0 0/20px 20px round}
/* categorías fijas arriba */
nav{position:sticky;top:0;z-index:20;margin-top:52px;background:var(--fondo);border-block:1px solid var(--linea);display:flex;overflow-x:auto;scrollbar-width:none;padding:env(safe-area-inset-top) 6px 0}
nav::-webkit-scrollbar{display:none}
nav a{flex:none;text-decoration:none;font:400 16px/1 var(--titulo);padding:21px 14px 18px;border-bottom:3px solid transparent}
nav a[aria-current]{border-color:var(--acento)}
@media(min-width:760px){nav{justify-content:safe center}}
/* secciones y platos: el aire es parte del diseño, no lo reduzcas */
section{padding:76px 20px 34px;scroll-margin-top:20px}
.platos{display:grid;grid-template-columns:minmax(0,1fr);gap:76px;margin-top:52px}
.plato{position:relative;scroll-margin-top:92px}
.foto{max-width:400px;margin:0 auto 26px}.foto img{display:block;width:100%;aspect-ratio:var(--pr,1);object-fit:cover}
[data-foto=estampilla] .foto{background:var(--papel);padding:18px 18px 36px;position:relative;transform:rotate(-1.2deg)}[data-foto=estampilla] .foto::after{content:attr(data-pie);position:absolute;left:19px;right:19px;bottom:11px;font:700 11px/1.2 var(--num);letter-spacing:1.5px;text-transform:uppercase;color:var(--s-papel);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
[data-foto=redonda] .foto img{border-radius:22px}
.detalle{margin-top:20px;max-width:34em}.sub{font:400 18px/1.25 var(--titulo);margin-bottom:8px}
.precios{margin-top:14px}
.elige{display:block;margin-top:18px}.elige select{width:100%;height:52px;padding:0 44px 0 18px;border:2px solid var(--linea);border-radius:min(var(--radio),14px);color:var(--tinta);font:400 18px/1.2 var(--texto);appearance:none;-webkit-appearance:none;background:linear-gradient(45deg,transparent 50%,var(--tinta) 50%) calc(100% - 24px) 21px/7px 7px no-repeat,linear-gradient(-45deg,transparent 50%,var(--tinta) 50%) calc(100% - 17px) 21px/7px 7px no-repeat,var(--caja)}.elige option{color:#111;background:#fff}.elige select[aria-invalid=true]{border-color:var(--acento2);border-width:3px}.elige b:empty{display:none}.elige b{display:block;margin-top:8px}
.precio{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:16px 0}.precio+.precio{border-top:1px solid var(--linea)}
.precio small{display:block;font:700 15px/1.2 var(--num);color:var(--suave);margin-bottom:6px}
.precio strong{display:block;font:900 25px/1.1 var(--num);font-variant-numeric:tabular-nums}.precio .preg{font-size:19px;color:var(--suave)}
.pide{flex:none;width:138px;height:52px}
.boton{width:100%;height:100%;border-radius:var(--radio);background:var(--acento2);color:var(--s-acento2);display:flex;align-items:center;justify-content:center;gap:9px;font:900 19px/1 var(--num)}
.boton i{font-style:normal;font-size:24px;margin-top:-3px}.boton:active{transform:scale(.97)}
.cuenta{height:100%;border-radius:var(--radio);background:var(--papel);color:var(--s-papel);box-shadow:inset 0 0 0 2px var(--acento2);display:grid;grid-template-columns:48px 1fr 48px;align-items:center;text-align:center;font:900 21px/1 var(--num)}.cuenta button{height:52px;font-size:27px}
.fin{height:100%;display:grid;place-items:center;border:2px dashed var(--linea);border-radius:var(--radio);font:700 16px/1 var(--num);color:var(--suave)}
.sello{position:absolute;right:2px;top:-22px;z-index:2;max-width:60%;padding:9px 14px;border-radius:var(--radio);background:var(--papel);color:var(--s-papel);box-shadow:inset 0 0 0 2px var(--acento2),0 0 0 3px var(--fondo);font:900 14px/1.1 var(--num);transform:rotate(3deg)}
.foto~.sello{top:-14px}
.aviso{text-align:center;padding:84px 8px 20px;font:400 clamp(21px,6.200vw,29px)/1.35 var(--titulo);text-wrap:balance}
/* vista de lista (bebidas, adiciones) */
.lista .platos{row-gap:0;margin-top:36px}
.lista .plato{padding:24px 0;border-bottom:1px solid var(--linea)}.lista .plato:last-child{border:0}
.lista h3{font:400 20px/1.25 var(--titulo)}.lista .precio strong{font-size:21px}.lista .precio .preg{font-size:17px}.lista .detalle{margin-top:6px;font-size:17px}
.lista .uno{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px 16px;align-items:center}.lista .uno :is(.precios,.precio){display:contents}.lista .uno .precio>div:first-child,.lista .uno .detalle{grid-column:1;margin:0}.lista .uno .pide{grid-column:2;grid-row:1/4}
footer{text-align:center;padding:64px 20px 56px;line-height:2}footer a{font-weight:700}
/* barra y pedido */
#barra{position:fixed;z-index:30;left:50%;transform:translateX(-50%);bottom:calc(12px + env(safe-area-inset-bottom));width:min(calc(100% - 40px),440px);min-height:60px;border-radius:var(--radio);background:var(--papel);color:var(--s-papel);display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 24px;font:900 18px/1.2 var(--num);box-shadow:0 8px 28px rgba(0,0,0,.45),inset 0 0 0 2px var(--acento2)}
#barra[hidden]{display:none}#barra.vacia{justify-content:center;text-align:center;background:var(--fondo);color:var(--tinta);font-weight:700;font-size:16px;padding:0 14px}
dialog{border:0;padding:0;width:min(100%,500px);max-width:none;max-height:92vh;max-height:92dvh;overflow:auto;margin:auto auto 0;background:var(--fondo);color:var(--tinta);border-radius:min(var(--radio),22px) min(var(--radio),22px) 0 0}
@media(min-width:760px){dialog{margin:auto;border-radius:min(var(--radio),22px)}}
dialog::backdrop{background:rgba(0,0,0,.72)}
.dentro{padding:36px 24px calc(28px + env(safe-area-inset-bottom))}
dialog .titulo{--h:54px;--m:30px;width:min(100%,320px)}dialog p{text-align:center;margin-top:22px;text-wrap:balance}
#lista{margin:26px 0 0}#lista li{display:grid;grid-template-columns:1fr auto;gap:4px 12px;align-items:center;padding:18px 0;border-top:1px solid var(--linea)}
#lista strong{font-size:19px;line-height:1.25}#lista em{font-style:normal;color:var(--suave)}
.mas{display:flex;align-items:center;gap:4px;grid-row:1/3;grid-column:2}.mas b{min-width:28px;text-align:center;font:900 19px/1 var(--num)}.mas button{width:44px;height:44px;border-radius:min(var(--radio),50%);background:var(--acento2);color:var(--s-acento2);font:900 23px/1 var(--num)}
.total{display:flex;justify-content:space-between;border-top:3px solid var(--tinta);padding:22px 0 8px;font:900 23px/1.1 var(--num)}
fieldset{border:0;padding:0;margin-top:26px;min-width:0}legend{padding:0;font-weight:700;margin-bottom:12px}
.modos{display:flex;flex-wrap:wrap;gap:10px}.modos label{flex:1 1 auto;position:relative}.modos input{position:absolute;opacity:0;inset:0;width:100%;height:100%;cursor:pointer}.modos span{display:grid;place-items:center;height:48px;padding:0 14px;border-radius:var(--radio);box-shadow:inset 0 0 0 2px var(--linea);font:700 16px/1 var(--num);white-space:nowrap}.modos input:checked+span{background:var(--papel);color:var(--s-papel);box-shadow:inset 0 0 0 2px var(--acento2)}.modos input:focus-visible+span{outline:3px solid var(--tinta);outline-offset:2px}
.campo{display:block;margin-top:18px;font-weight:700}.campo input,.campo textarea{display:block;width:100%;margin-top:8px;padding:13px 16px;border:2px solid var(--linea);border-radius:min(var(--radio),14px);background:var(--caja);font:400 18px/1.4 var(--texto);resize:vertical}
.falta{text-align:left!important;margin-top:8px!important;font-weight:700}.falta:empty{display:none}
.pies{display:grid;gap:14px;grid-template-columns:1fr 1fr;margin-top:26px}.pies>*{min-height:56px;padding:0 10px;border-radius:var(--radio);display:grid;place-items:center;text-align:center;font:900 17px/1.1 var(--num);text-decoration:none}.pies a{grid-column:1/-1;background:var(--acento2);color:var(--s-acento2)}.pies button{box-shadow:inset 0 0 0 2px var(--linea)}
@media(max-width:359px){header,section{padding-inline:10px}.como{padding-inline:20px}.pide{width:124px}.precio strong{font-size:23px}#barra{font-size:16px;padding:0 18px}#barra.vacia{font-size:14px}}
@media(min-width:860px){.platos{grid-template-columns:repeat(2,minmax(0,1fr));column-gap:72px;align-items:start}section{padding-inline:56px}.foto{max-width:360px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
</style></head>
<body>
<noscript>Para ver la carta, activa JavaScript en tu navegador.</noscript>
<div class="hoja" id="hoja"></div>
<button id="barra" hidden aria-live="polite"></button>
<dialog id="pedido" aria-labelledby="tp"></dialog>
<script src="carta.js"></script>
<script>
const C=window.CARTA, N=C.negocio, P=C.pedido||{}, T=C.tema||{}, D=document, R=D.documentElement;
const $=(s,e=D)=>e.querySelector(s), $$=(s,e=D)=>[...e.querySelectorAll(s)];
const TX=Object.assign({
  tituloComo:'Toca para pedir', paso1:'Toca {pedir} en lo que se te antoje.', paso2:'Abre {ver} abajo y revisa el total.',
  paso3wa:'Muéstraselo a quien te atiende o envíalo por WhatsApp.', paso3:'Muéstraselo a quien te atiende.',
  pedir:'Pedir', ver:'Ver mi pedido', vacia:'Toca «Pedir» para armar tu pedido', pregunta:'Pregunta el precio', agotado:'Agotado', elige:'Elige una opción', eligeAntes:'Elige primero y luego toca «Pedir».',
  mio:'Mi pedido', ultimo:'Último paso: muéstrale esta pantalla a quien te atiende.', ultimowa:'Último paso: muéstrale esta pantalla a quien te atiende o envía el pedido por WhatsApp.',
  total:'Total', enviar:'Enviar por WhatsApp', borrar:'Borrar todo', seguir:'Seguir viendo', como:'¿Cómo lo quieres?', nota:'¿Algo que deban saber?', notaEj:'Ejemplo: sin cebolla',
  mesa:'En la mesa', llevar:'Para llevar', domicilio:'Domicilio', cMesa:'Número de la mesa', cLlevar:'¿A nombre de quién?', cDomicilio:'¿A qué dirección?', falta:'Falta este dato para enviar el pedido.',
  hola:'¡Hola, {n}! Quiero pedir:', categorias:'Categorías', quitar:'Quitar', agregar:'Agregar otro'
},C.textos);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])), negrilla=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>');
const dec=C.decimales??0, fm=new Intl.NumberFormat(C.pais||'es-CO',{style:'currency',currency:C.moneda||'COP',minimumFractionDigits:dec,maximumFractionDigits:dec}), dinero=n=>fm.format(n).replace(/^(\D+?)\s+/,'$1').replace(/\s/g,'\u00a0');
/* tema: los colores de las letras sobre cada fondo salen solos, según el contraste */
const luz=h=>{const v=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255).map(x=>x<=.03928?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2];}, sobre=h=>1.05/(luz(h)+.05)>(luz(h)+.05)/.0565?'#FFFFFF':'#121212';
for(const k of ['fondo','tinta','papel','acento','acento2']){R.style.setProperty('--'+k,T[k]);R.style.setProperty('--s-'+k,sobre(T[k]));}
R.style.setProperty('--titulo',T.letraTitulo);R.style.setProperty('--texto',T.letraTexto);R.style.setProperty('--num',T.letraNumeros||T.letraTexto);R.style.setProperty('--radio',(T.radio??99)+'px');if(T.textura)R.style.setProperty('--textura',`url("${T.textura}")`);
$('meta[name=theme-color]').content=T.fondo; Object.assign(R.dataset,{forma:T.forma||'subrayado',marco:T.marco||'ninguno',foto:T.foto||'redonda'}); R.lang=(C.pais||'es').slice(0,2);
if(T.fuentes)D.head.insertAdjacentHTML('beforeend',`<link rel="stylesheet" href="${esc(T.fuentes)}">`);
const M=T.mayusculas?' may':'', rotulo=(s,tag='h3',x='',cl='')=>`<${tag} class="rotulo${M} ${cl}" ${x}><span>${esc(s)}</span></${tag}>`;
/* platos */
const info={}, precios=p=>p.precios||[['',p.precio??null]];
function plato(p,g){
  const lista=g.vista==='lista', nom=p.pedido||p.nombre, pp=precios(p), op=!p.agotado&&pp.some(x=>x[1]!=null)&&p.opciones?.length?p.opciones:null, uno=pp.length<2&&!op;
  const pr=pp.map(([t,v],i)=>{const k=p.id+'|'+i, si=v!=null&&!p.agotado; if(si)(op||['']).forEach((o,j)=>info[op?k+'|'+j:k]={n:nom,t:[t,o].filter(Boolean).join(', '),v});
    return `<div class="precio"><div>${t?`<small>${esc(t)}</small>`:''}${v==null?`<strong class="preg">${TX.pregunta}</strong>`:`<strong>${dinero(v)}</strong>`}</div>${si?`<div class="pide" data-k="${op?'':k}" data-b="${k}" data-nom="${esc(nom+(t?' '+t:''))}"></div>`:p.agotado?`<div class="pide"><div class="fin">${TX.agotado}</div></div>`:''}</div>`;}).join('');
  const foto=p.foto?`<figure class="foto" data-pie="${esc(N.nombre)}"${p.proporcion?` style="--pr:${esc(p.proporcion)}"`:''}><img src="${esc(p.foto)}" alt="${esc(nom)}" loading="lazy" decoding="async"></figure>`:'';
  const det=p.sub||p.texto?`<div class="detalle">${p.sub?`<p class="sub${M}">${esc(p.sub)}</p>`:''}${p.texto?`<p>${negrilla(p.texto)}</p>`:''}</div>`:'';
  const el=op?`<label class="elige"><select aria-label="${esc(p.elige||TX.elige)}"><option value="">${esc(p.elige||TX.elige)}</option>${op.map((o,j)=>`<option value="${j}">${esc(o)}</option>`).join('')}</select><b role="alert"></b></label>`:'';
  return `<article class="plato${uno?' uno':''}" id="p-${p.id}">${foto}${lista?`<h3 class="${M}">${esc(p.nombre)}</h3>`:rotulo(p.nombre)}${p.sello?`<b class="sello">${esc(p.sello)}</b>`:''}${lista&&uno?`<div class="precios">${pr}</div>${det}`:`${det}${el}<div class="precios">${pr}</div>`}</article>`;
}
const pasos=[TX.paso1.replace('{pedir}',`<mark>${TX.pedir} +</mark>`),TX.paso2.replace('{ver}',`<mark class="v">${TX.ver}</mark>`),P.whatsapp?TX.paso3wa:TX.paso3];
$('#hoja').innerHTML=`<header>${N.logo?`<img class="logo" src="${esc(N.logo)}" alt="${esc(N.nombre)}">`:`<p class="marca${M}">${esc(N.nombre)}</p>`}${rotulo(N.titulo||'Nuestra carta','h1','','titulo')}${N.frase?`<p class="frase">${esc(N.frase)}</p>`:''}
<div class="como" id="como"><h2 class="${M}">${TX.tituloComo}</h2><ol>${pasos.map((s,i)=>`<li><b>${i+1}</b><span>${s}</span></li>`).join('')}</ol></div>
<div class="indice">${C.grupos.map(g=>rotulo(g.nombre,'a',`href="#${g.id}"`)).join('')}</div></header>
<nav aria-label="${TX.categorias}">${C.grupos.map(g=>`<a class="${M}" href="#${g.id}">${esc(g.corto||g.nombre)}</a>`).join('')}</nav>
<main>${C.grupos.map(g=>`<section id="${g.id}" class="${g.vista==='lista'?'lista':''}">${rotulo(g.nombre,'h2','','titulo')}${g.foto?`<figure class="foto" style="margin-top:46px${g.proporcion?';--pr:'+esc(g.proporcion):''}" data-pie="${esc(N.nombre)}"><img src="${esc(g.foto)}" alt="${esc(g.fotoTexto||g.nombre)}" loading="lazy"></figure>`:''}<div class="platos">${g.productos.map(p=>plato(p,g)).join('')}</div>${g.aviso?`<p class="aviso${M}">${esc(g.aviso)}</p>`:''}</section>`).join('')}</main>
<footer>${(N.avisos||[]).map(a=>`<p>${esc(a)}</p>`).join('')}${P.whatsapp?`<p><a href="https://wa.me/${P.whatsapp}">WhatsApp</a></p>`:''}${N.instagram?`<p><a href="https://www.instagram.com/${esc(N.instagram)}/">@${esc(N.instagram)}</a></p>`:''}</footer>`;
/* pedido: se guarda 3 horas en el celular. El QR de cada mesa puede traer ?mesa=4 */
const LL='carta:'+location.pathname, mesaQR=(new URLSearchParams(location.search).get('mesa')||'').slice(0,12), modos=P.modos||[]; let ped={}, d={modo:mesaQR&&modos.includes('mesa')?'mesa':modos[0]||'',dato:'',nota:''}, lleva=0, act=-2;
try{const g=JSON.parse(localStorage[LL]||'{}'); if(Date.now()-g.hora<108e5){for(const k in g.ped)if(info[k])ped[k]=g.ped[k]; if(modos.includes(g.d?.modo))d=g.d;}}catch(e){}
if(mesaQR&&modos.includes('mesa')){d.modo='mesa';d.dato=mesaQR;}
const cap=s=>s[0].toUpperCase()+s.slice(1), etiqueta=()=>TX['c'+cap(d.modo)];
$('#pedido').innerHTML=`<div class="dentro">${rotulo(TX.mio,'h2','id="tp"','titulo')}<p>${P.whatsapp?TX.ultimowa:TX.ultimo}</p><ul id="lista"></ul><div class="total"><span>${TX.total}</span><span id="total"></span></div>
${modos.length?`<fieldset${modos.length<2?' hidden':''}><legend>${TX.como}</legend><div class="modos">${modos.map(m=>`<label><input type="radio" name="modo" value="${m}"${m===d.modo?' checked':''}><span>${TX[m]}</span></label>`).join('')}</div></fieldset><label class="campo"><span id="et"></span><input id="dato" maxlength="120" autocomplete="off"></label><p class="falta" id="falta" role="alert"></p><p id="domi" hidden>${esc(P.avisoDomicilio)}</p>`:''}
${P.nota?`<label class="campo">${TX.nota}<textarea id="nota" rows="2" maxlength="240" placeholder="${TX.notaEj}"></textarea></label>`:''}
<div class="pies">${P.whatsapp?`<a id="wa" target="_blank" rel="noopener">${TX.enviar}</a>`:''}<button id="borrar">${TX.borrar}</button><button id="cerrar">${TX.seguir}</button></div></div>`;
const dlg=$('#pedido'), barraEl=$('#barra'), dato=$('#dato'), nota=$('#nota'); if(dato)dato.value=d.dato; if(nota)nota.value=d.nota;
function barra(){barraEl.hidden=!lleva&&act<0; barraEl.className=lleva?'':'vacia'; if(!lleva)barraEl.textContent=TX.vacia;}
function mensaje(ks,t){return [TX.hola.replace('{n}',N.nombre),...ks.map(k=>`${ped[k]} × ${info[k].n}${info[k].t?' ('+info[k].t+')':''}`),`${TX.total}: ${dinero(t)}`,d.modo?`${TX[d.modo]}${d.dato?': '+d.dato:''}`:'',d.nota?'Nota: '+d.nota:''].filter(Boolean).join('\n');}
function pinta(){
  $$('.pide[data-k]').forEach(b=>{const k=b.dataset.k,n=ped[k]||0,x=k?esc(info[k].n+(info[k].t?' '+info[k].t:'')):esc(b.dataset.nom); if(b.dataset.n===k+n)return; b.dataset.n=k+n;
    b.innerHTML=n?`<div class="cuenta"><button data-k="${k}" data-m="-1" aria-label="${TX.quitar} ${x}">−</button><span>${n}</span><button data-k="${k}" data-m="1" aria-label="${TX.agregar} ${x}">+</button></div>`:`<button class="boton" data-k="${k}" aria-label="${TX.pedir} ${x}${k?', '+dinero(info[k].v):''}">${TX.pedir}<i aria-hidden="true">+</i></button>`;});
  const ks=Object.keys(info).filter(k=>ped[k]), t=ks.reduce((a,k)=>a+ped[k]*info[k].v,0); lleva=ks.reduce((a,k)=>a+ped[k],0); barra(); if(lleva)barraEl.innerHTML=`<span>${TX.ver} (${lleva})</span><span>${dinero(t)}</span>`; $('#total').textContent=dinero(t);
  $('#lista').innerHTML=ks.map(k=>`<li><strong>${esc(info[k].n)}</strong><em>${info[k].t?esc(info[k].t)+' · ':''}${dinero(info[k].v)}</em><div class="mas"><button data-k="${k}" data-m="-1" aria-label="${TX.quitar} ${esc(info[k].n)}">−</button><b>${ped[k]}</b><button data-k="${k}" data-m="1" aria-label="${TX.agregar} ${esc(info[k].n)}">+</button></div></li>`).join('');
  if(dato){$('#et').textContent=etiqueta(); dato.inputMode=d.modo==='mesa'?'numeric':'text'; $('#domi').hidden=d.modo!=='domicilio'||!P.avisoDomicilio;}
  if($('#wa'))$('#wa').href=`https://wa.me/${P.whatsapp}?text=`+encodeURIComponent(mensaje(ks,t));
  if(!lleva&&dlg.open)dlg.close();
  try{localStorage[LL]=JSON.stringify({hora:Date.now(),ped,d});}catch(e){}
}
D.addEventListener('click',e=>{const b=e.target.closest('button[data-k]'); if(!b)return; const k=b.dataset.k,m=+(b.dataset.m||1),caja=b.closest('.pide');
  if(!k){const s=$('.elige select',b.closest('.plato')); s.setAttribute('aria-invalid','true'); s.nextElementSibling.textContent=TX.eligeAntes; s.focus({preventScroll:true}); s.scrollIntoView({block:'center'}); return;} ped[k]=Math.max(0,(ped[k]||0)+m); if(!ped[k])delete ped[k]; pinta();
  const q=caja?$(`[data-m="${m}"]`,caja)||$('button',caja):$(`#lista [data-k="${k}"][data-m="${m}"]`); if(q)q.focus({preventScroll:true});});
D.addEventListener('input',e=>{if(e.target===dato)d.dato=dato.value.trim();else if(e.target===nota)d.nota=nota.value.trim();else if(e.target.name==='modo'){d.modo=e.target.value;d.dato=d.modo==='mesa'?mesaQR:'';dato.value=d.dato;}else return; if($('#falta'))$('#falta').textContent=''; pinta();});
D.addEventListener('change',e=>{const s=e.target.closest('.elige select'); if(!s)return; s.removeAttribute('aria-invalid'); s.nextElementSibling.textContent=''; $$('.pide[data-b]',s.closest('.plato')).forEach(b=>b.dataset.k=s.value===''?'':b.dataset.b+'|'+s.value); pinta();});
if($('#wa'))$('#wa').onclick=e=>{if(dato&&!d.dato){e.preventDefault();$('#falta').textContent=TX.falta;dato.focus();}};
barraEl.onclick=()=>lleva?dlg.showModal():$('#como').scrollIntoView(); $('#cerrar').onclick=()=>dlg.close(); $('#borrar').onclick=()=>{ped={};d.nota='';if(nota)nota.value='';pinta();}; dlg.onclick=e=>{if(e.target===dlg)dlg.close();};
/* un nombre largo primero se achica un poco y, si aún no cabe, pasa a dos renglones; el nombre del negocio nunca se parte a mitad de palabra */
function ajusta(){$$('.rotulo>span').forEach(s=>{s.style.fontSize='';s.className='';const c=getComputedStyle(s.parentNode),w=s.parentNode.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight),f=parseFloat(getComputedStyle(s).fontSize),a=s.offsetWidth; if(!w||a<=w)return;
    let n=f*w/a*.98; if(n<Math.max(f*.6,19)){n=Math.max(f*.74,19);s.className='dos';s.style.fontSize=n+'px';while(s.scrollWidth>w+1&&n>13)s.style.fontSize=(n-=1)+'px';}else s.style.fontSize=n+'px';});
  const m=$('.marca'); if(m){m.style.fontSize=''; if(m.scrollWidth>m.clientWidth)m.style.fontSize=parseFloat(getComputedStyle(m).fontSize)*m.clientWidth/m.scrollWidth*.98+'px';}}
const nav=$('nav'), ls=[...nav.children], gs=$$('section');
function marca(){let i=-1; gs.forEach((g,k)=>{if(g.getBoundingClientRect().top<innerHeight*.35)i=k;}); if(i===act)return; act=i; barra(); ls.forEach((a,k)=>k===i?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')); nav.scrollTo({left:i<0?0:ls[i].offsetLeft-nav.offsetLeft-24});}
addEventListener('scroll',marca,{passive:true}); addEventListener('resize',ajusta); barraEl.addEventListener('click',()=>requestAnimationFrame(ajusta)); pinta(); marca(); ajusta(); D.fonts.ready.then(ajusta); D.fonts.addEventListener?.('loadingdone',ajusta);
</script></body></html>
~~~~

### `revisar.cjs`

~~~~js archivo=revisar.cjs
// Revisa la carta y, si todo está bien, deja en publicar/ lo que se sube: node revisar.cjs
// Para revisar la que ya está publicada: node revisar.cjs https://enlace
const fs=require('fs'),path=require('path'),{chromium}=require('playwright'); global.window={}; require(path.resolve('carta.js')); const C=window.CARTA,T=C.tema,mal=[],falta=[];
const luz=h=>{const v=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255).map(x=>x<=.03928?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2];}, con=(a,b)=>{const [x,y]=[luz(a),luz(b)].sort((p,q)=>q-p);return (x+.05)/(y+.05);};
// 1. datos
const pr=C.grupos.flatMap(g=>g.productos), ids=[...C.grupos,...pr].map(x=>x.id);
ids.filter((x,i)=>ids.indexOf(x)!==i).forEach(x=>mal.push('id repetido: '+x)); ids.filter(x=>!/^[a-z0-9-]+$/.test(x)).forEach(x=>mal.push('id con espacios, tildes o mayúsculas: '+x));
pr.forEach(p=>(p.precios||[['',p.precio]]).forEach(([t,v])=>{if(v===undefined)mal.push('sin precio: '+p.nombre);else if(v===null)falta.push('precio de '+p.nombre+' (sale «Pregunta el precio»)');else if(typeof v!=='number'||v<=0)mal.push('precio que no es un número: '+p.nombre+' '+v);}));
pr.filter(p=>p.opciones&&(!Array.isArray(p.opciones)||p.opciones.some(o=>typeof o!=='string'))).forEach(p=>mal.push('opciones mal escritas: '+p.nombre));
[C.negocio.logo,...pr.map(p=>p.foto),...C.grupos.map(g=>g.foto)].filter(Boolean).forEach(f=>{if(!fs.existsSync(f))mal.push('no está el archivo '+f);else if(fs.statSync(f).size>250e3)mal.push(f+' pesa '+Math.round(fs.statSync(f).size/1024)+' KB: déjala en menos de 250');});
for(const f of ['carta.js','index.html'])fs.readFileSync(f,'utf8').split('\n').forEach((l,i)=>{const x=`${f}:${i+1} ${l.trim().slice(0,90)}`; if(/\[PONER\]|NOMBRE DEL NEGOCIO|CIUDAD\.|Restaurante Ejemplo|573000000000/.test(l))mal.push('dato de ejemplo sin cambiar en '+x); else if(/\[CONFIRMAR\]|ENLACE-FINAL/.test(l))falta.push(x);});
// 2. contraste
for(const [n,a,b,m] of [['texto sobre fondo',T.tinta,T.fondo,4.5],['botón contra el fondo',T.acento2,T.fondo,1.5],...(T.forma==='subrayado'?[['rótulo sobre fondo',T.acento,T.fondo,3]]:[])])if(con(a,b)<m)mal.push(`contraste bajo, ${n}: ${con(a,b).toFixed(1)} (mínimo ${m})`);
// 3. pantalla y pedido
(async()=>{
  const u=process.argv[2]||'file://'+path.resolve('index.html'), b=await chromium.launch(); fs.mkdirSync('revision',{recursive:true});
  await Promise.all([[320,568],[390,844],[1280,900]].map(async([w,h])=>{
    const x=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:w<1000?2:1}), p=await x.newPage(); p.on('pageerror',e=>mal.push(w+' error: '+e.message)); p.on('requestfailed',r=>mal.push(w+' no cargó: '+r.url().slice(0,90)));
    await p.goto(u,{waitUntil:'networkidle'}); await p.addStyleTag({content:'html{scroll-behavior:auto!important}'}); await p.evaluate(()=>{document.querySelectorAll('img').forEach(i=>i.loading='eager');return document.fonts.ready;}); await p.waitForTimeout(500);
    const r=await p.evaluate(()=>({sobra:document.documentElement.scrollWidth-innerWidth,rotas:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),cortados:[...document.querySelectorAll('.rotulo>span')].filter(s=>{const a=s.getBoundingClientRect(),c=s.parentNode.getBoundingClientRect();return a.width&&(a.left<c.left-1||a.right>c.right+1);}).map(s=>s.textContent),chicos:[...document.querySelectorAll('button,nav a,.indice a')].filter(e=>{const a=e.getBoundingClientRect();return a.width&&(a.height<44||a.width<44);}).length,n:document.querySelectorAll('.plato').length}));
    if(r.sobra>0)mal.push(`${w}: se sale ${r.sobra}px a lo ancho`); r.rotas.forEach(f=>mal.push(w+' foto rota: '+f)); r.cortados.forEach(f=>mal.push(w+' rótulo cortado: '+f)); if(r.chicos)mal.push(`${w}: ${r.chicos} botones de menos de 44px`); if(r.n!==pr.length)mal.push(`${w}: salen ${r.n} productos y hay ${pr.length}`);
    await p.screenshot({path:`revision/${w}-portada.png`});
    if(await p.$('.elige select')){await p.click('.plato:has(.elige) .boton'); if(await p.$('.cuenta'))mal.push(w+': deja pedir sin elegir la opción'); for(const s of await p.$$('.elige select'))await s.selectOption({index:1});}
    const ks=await p.$$eval('.pide[data-k]',e=>e.map(x=>x.dataset.k)), pide=[ks[0],ks[0],ks[ks.length-1]]; let suma=0; for(const k of pide){await p.click(`.pide[data-k="${k}"] button:last-of-type`); const [id,i]=k.split('|'),q=pr.find(y=>y.id===id); suma+=(q.precios||[['',q.precio]])[+i][1];}
    await p.evaluate(()=>document.querySelector('.plato').scrollIntoView()); await p.waitForTimeout(200); await p.screenshot({path:`revision/${w}-plato.png`});
    await p.evaluate(()=>{const l=document.querySelectorAll('section.lista'),g=l[l.length-1]||document.querySelector('section:last-of-type');g.scrollIntoView();}); await p.waitForTimeout(200); await p.screenshot({path:`revision/${w}-lista.png`});
    await p.click('#barra'); await p.waitForTimeout(200); await p.screenshot({path:`revision/${w}-pedido.png`}); const D=C.decimales??0, dig=s=>+s.replace(/\D/g,'')/10**D; if(Math.abs(dig(await p.textContent('#total'))-suma)>.001)mal.push(`${w}: el total da ${await p.textContent('#total')} y debe dar ${suma}`);
    if(C.pedido?.whatsapp){if(await p.$('#dato')&&!(await p.inputValue('#dato'))){const antes=x.pages().length; await p.click('#wa'); if(x.pages().length!==antes||!(await p.textContent('#falta')))mal.push(w+': deja enviar sin el dato del pedido'); await p.fill('#dato','7');} const m=decodeURIComponent((await p.getAttribute('#wa','href')).split('text=')[1]); if(!m.includes('2 × ')||!m.includes(C.negocio.nombre))mal.push(w+': mensaje de WhatsApp incompleto'); if(w===390)console.log('--- mensaje de WhatsApp ---\n'+m+'\n---');}
    await p.screenshot({path:`revision/${w}-pedido-final.png`}); await p.reload({waitUntil:'networkidle'}); if(!/\(3\)/.test(await p.textContent('#barra')))mal.push(w+': el pedido se pierde al recargar'); await p.click('#barra'); await p.click('#borrar'); if(await p.$('.cuenta'))mal.push(w+': «Borrar todo» no borra');
    await p.goto(u+'?mesa=4',{waitUntil:'networkidle'}); if((C.pedido?.modos||[]).includes('mesa')&&(await p.inputValue('#dato'))!=='4')mal.push(w+': no toma la mesa del QR'); await x.close();
  })); await b.close();
  console.log(`${pr.length} productos en ${C.grupos.length} categorías. Pantallas en revision/`); if(falta.length)console.log('\nFALTA CONFIRMAR:\n- '+falta.join('\n- ')); if(mal.length){console.log('\nPOR ARREGLAR:\n- '+[...new Set(mal)].join('\n- '));process.exit(1);} if(!process.argv[2]){fs.mkdirSync('publicar',{recursive:true}); fs.copyFileSync('index.html','publicar/index.html'); fs.writeFileSync('publicar/carta.js','window.CARTA = '+JSON.stringify(C,null,1)+';\n'); if(fs.existsSync('fotos'))fs.cpSync('fotos','publicar/fotos',{recursive:true});}
  console.log('\nTodo en orden.'+(process.argv[2]?'':' Lo que se sube quedó en publicar/'));
})();
~~~~

### `tarjetas.cjs`

~~~~js archivo=tarjetas.cjs
// Tarjetas de mesa con el QR (A6 = 105×148 mm, más 3 mm de sangrado por lado).
// node tarjetas.cjs https://enlace-final            → tarjetas/rotulo.pdf, foto.pdf y tiquete.pdf (con su .png)
// node tarjetas.cjs https://enlace-final --mesas 12 → además tarjetas/mesas.pdf: una hoja por mesa; el pedido llega con el número de la mesa
const fs=require('fs'),path=require('path'),QR=require('qrcode'),jsQR=require('jsqr'),{PNG}=require('pngjs'),{chromium}=require('playwright');
const u=process.argv[2]||'',im=process.argv.indexOf('--mesas'),mesas=im>0?+process.argv[im+1]:0; if(!/^https:\/\//.test(u)){console.error('Falta el enlace final: node tarjetas.cjs https://…');process.exit(1);}
global.window={}; require(path.resolve('carta.js')); const C=window.CARTA,T=C.tema,N=C.negocio;
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const luz=h=>{const v=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255).map(x=>x<=.03928?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2];}, sobre=h=>1.05/(luz(h)+.05)>(luz(h)+.05)/.0565?'#FFFFFF':'#121212';
const foto=C.grupos.flatMap(g=>[...g.productos.map(p=>p.foto),g.foto]).find(Boolean), M=T.mayusculas?'text-transform:uppercase;':'';
// los textos se cambian (o se traducen) en «textos» de carta.js
const K=Object.assign({qrCarta:'Escanea la carta',qrMesa:'Mesa',qrComo:'Apunta la cámara de tu celular, mira los platos y arma tu pedido.',qrAntojo:'¿Qué se te antoja?',qrPide:'Escanea y pide',qrPlatos:'Platos, precios y tu pedido.',qrTodo:'La carta completa, con precios.'},C.textos);
const marca=(alto,color)=>N.logo?`<img class="logo" src="${esc(N.logo)}" style="max-height:${alto}px">`:`<div class="logo" style="font:400 ${Math.round(alto*.45)}px/1.1 var(--titulo);${M}color:${color}">${esc(N.nombre)}</div>`;
const forma={cinta:'clip-path:polygon(0 0,100% 0,calc(100% - 44px) 50%,100% 100%,0 100%,44px 50%)',placa:'border-radius:14px',pildora:'border-radius:99px',subrayado:'background:none!important;color:inherit!important;border-bottom:4px solid var(--acento)'}[T.forma||'subrayado'];
const css=`@page{size:111mm 154mm;margin:0}*{box-sizing:border-box;margin:0}html{--fondo:${T.fondo};--tinta:${T.tinta};--papel:${T.papel};--acento:${T.acento};--acento2:${T.acento2};--titulo:${T.letraTitulo};--texto:${T.letraTexto};-webkit-print-color-adjust:exact}
body{width:111mm}.hoja{zoom:.37795;width:1110px;height:1540px;position:relative;overflow:hidden;background:var(--fondo) ${T.textura?`url("${esc(T.textura)}")`:''};color:var(--tinta);text-align:center;font:400 42px/1.3 var(--texto);break-after:page}.hoja>*{position:absolute}
.r{left:130px;right:130px;height:140px;background:var(--acento);color:${sobre(T.acento)};display:grid;place-items:center;${forma}}.r span{font:400 70px/1 var(--titulo);${M}white-space:nowrap}
.qr{background:#fff;padding:34px;border-radius:${Math.min(T.radio??99,24)}px}.qr svg{display:block;width:100%;height:100%}.logo{max-width:100%;object-fit:contain}.c{left:120px;right:120px;display:grid;place-items:center}
.marco{inset:84px;border:6px double var(--acento)}`;
const svg=t=>QR.toString(t,{type:'svg',errorCorrectionLevel:'Q',margin:0,color:{dark:'#111111',light:'#ffffff'}});
const rot=(s,top)=>`<div class="r" style="top:${top}px"><span>${s}</span></div>`;
const D={
 rotulo:(q,m)=>`<div class="hoja">${(T.marco||'ninguno')==='ninguno'?'':'<div class="marco"></div>'}${rot(m?`${K.qrMesa} ${m}`:K.qrCarta,140)}<div class="qr" style="left:260px;top:340px;width:590px;height:590px">${q}</div><div class="c" style="top:972px;font-size:46px"><p style="max-width:760px;text-wrap:balance">${K.qrComo}</p></div><div class="c" style="top:1150px;height:220px">${marca(210,'inherit')}</div></div>`,
 foto:q=>`<div class="hoja" style="background:var(--fondo)"><img src="${esc(foto)}" style="left:0;top:0;width:1110px;height:900px;object-fit:cover"><div style="left:0;right:0;top:640px;height:262px;background:linear-gradient(transparent,var(--fondo))"></div>${rot(K.qrAntojo,830)}<div class="qr" style="left:90px;top:1020px;width:430px;height:430px">${q}</div><div style="left:560px;right:80px;top:1020px;height:430px;display:grid;grid-template-rows:auto auto minmax(0,1fr);text-align:left"><b style="font:400 58px/1.1 var(--titulo);${M}">${K.qrPide}</b><p style="margin-top:12px;font-size:37px;line-height:1.2">${K.qrPlatos}</p><div style="margin-top:22px;display:grid;align-items:end;justify-items:start;min-height:0">${marca(160,'inherit')}</div></div></div>`,
 tiquete:q=>`<div class="hoja" style="background:var(--acento)"><div style="inset:80px;background:var(--papel);border-radius:34px"></div><div class="c" style="top:130px;height:300px;color:${sobre(T.papel)}">${N.logo&&luz(T.papel)>.5&&luz(T.fondo)<.2?`<div style="background:var(--fondo);padding:26px 44px;border-radius:24px">${marca(210)}</div>`:marca(230,sobre(T.papel))}</div><div style="left:120px;right:120px;top:470px;border-top:6px dashed ${sobre(T.papel)}55"></div><div style="left:46px;top:436px;width:68px;height:68px;border-radius:50%;background:var(--acento)"></div><div style="right:46px;top:436px;width:68px;height:68px;border-radius:50%;background:var(--acento)"></div><div class="qr" style="left:265px;top:540px;width:580px;height:580px">${q}</div><div class="c" style="top:1165px;color:${sobre(T.papel)}"><b style="font:400 78px/1.1 var(--titulo);${M}">${K.qrPide}</b><p style="margin-top:20px;font-size:44px">${K.qrTodo}</p></div></div>`};
(async()=>{
  fs.mkdirSync('tarjetas',{recursive:true}); const b=await chromium.launch(), lista=[['rotulo',[[u]]],...(foto?[['foto',[[u]]]]:[]),['tiquete',[[u]]]];
  if(mesas)lista.push(['mesas',Array.from({length:mesas},(_,i)=>[u+(u.includes('?')?'&':'?')+'mesa='+(i+1),i+1])]);
  for(const [n,hojas] of lista){
    const h=(await Promise.all(hojas.map(async([t,m])=>D[n==='mesas'?'rotulo':n](await svg(t),m)))).join(''), f=path.resolve('_tarjetas.html');
    fs.writeFileSync(f,`<!doctype html><meta charset="utf-8">${T.fuentes?`<link rel="stylesheet" href="${esc(T.fuentes)}">`:''}<style>${css}html{background:${n==='tiquete'?T.acento:T.fondo}}</style>${h}`);
    const p=await b.newPage({viewport:{width:420,height:583},deviceScaleFactor:4}); await p.goto('file://'+f,{waitUntil:'networkidle'}); await p.evaluate(()=>document.fonts.ready);
    await p.evaluate(()=>document.querySelectorAll('.r span').forEach(s=>{const w=s.parentNode.clientWidth-120,a=s.offsetWidth;if(a>w)s.style.fontSize=70*w/a+'px';}));
    await p.evaluate(()=>document.querySelectorAll('div.logo').forEach(s=>{const w=s.parentNode.clientWidth;for(let f=parseFloat(getComputedStyle(s).fontSize);f>20&&(s.scrollWidth>w||s.offsetHeight>s.parentNode.clientHeight);f-=2)s.style.fontSize=f+'px';}));
    const e=p.locator('.hoja'); for(let i=0;i<hojas.length;i++){const x=await e.nth(i).screenshot(), g=PNG.sync.read(x), r=jsQR(new Uint8ClampedArray(g.data),g.width,g.height); if(r?.data!==hojas[i][0]){console.error('EL QR NO SE LEE:',n,i+1,r?.data);process.exit(1);} if(n!=='mesas')fs.writeFileSync(`tarjetas/${n}.png`,x);}
    await p.pdf({path:`tarjetas/${n}.pdf`,preferCSSPageSize:true,printBackground:true}); console.log(`tarjetas/${n}.pdf · ${hojas.length} hoja(s) · QR leído: ${hojas[0][0]}`); fs.unlinkSync(f); await p.close();
  }
  await b.close();
})();
~~~~
