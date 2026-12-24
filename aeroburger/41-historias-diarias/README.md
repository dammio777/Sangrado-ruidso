# 41 · Historias diarias

68 historias de 1080 × 1920 en `salida/`. `CALENDARIO.md` las reparte en 135 publicaciones, 3 por día, del 26 de diciembre al 28 de febrero; `programacion.json` trae fecha, hora e imagen de cada una y `calendario_visual.jpg` las muestra por semana.

| Diseño | Para qué | Cuántas |
|---|---|---|
| Plano azul | Hamburguesas con nombre de avión | 6 |
| Amarilla | Solo hamburguesas | 12 |
| Combo azul y amarillo | Todo lo que va en combo | 15 |
| Verde | Todos los platos y bebidas | 16 |
| Ficha con emojis | Platos y hamburguesas con foto real | 19 |

Retiradas por la foto: ATR 45, Gavilán en la taza azul y Jugos.

- Fotos: las del propio Instagram del negocio, recortadas y afiladas. Emojis: solo los de Apple. Letras: Inter, Archivo condensada y JetBrains Mono.
- **Sin precios** porque van a subir: `PRECIOS=false` al inicio de `src/series.js`. Con `true` vuelven a salir los que están escritos en `src/platos.js`.
- Precios e ingredientes: `38-carta-digital/src/datos.json`. `python src/revisa.py` los compara.
- Sin foto propia, por eso no tienen historia: Learjet 45, Dromader y Sánduche de res.
- El precio del combo de los sánduches no está en la carta.

Para cambiar un precio: editar `src/platos.js`, `node src/render.cjs <carpeta> 2` y copiar la imagen a `salida/` en 1080 × 1920. Para otra mezcla: `python src/calendario.py [segundos] [semilla]` y `python src/hoja_calendario.py calendario_visual.jpg`.
