# 41 · Historias diarias

50 historias de 1080 × 1920 listas para publicar, en `salida/`, numeradas en el orden de `CALENDARIO.md`.

| Diseño | Para qué | Cuántas |
|---|---|---|
| Plano azul | Hamburguesas con nombre de avión | 7 |
| Amarilla | Solo hamburguesas | 7 |
| Combo azul y amarillo | Todo lo que va en combo | 11 |
| Verde | Todos los platos y bebidas | 11 |
| Ficha con emojis | Platos y hamburguesas con foto real | 14 |

- Fotos: las del propio Instagram del negocio, recortadas y afiladas. Emojis: solo los de Apple. Letras: Inter, Archivo condensada y JetBrains Mono.
- Precios e ingredientes: `38-carta-digital/src/datos.json`. `python src/revisa.py` los compara.
- Sin foto propia, por eso no tienen historia: Learjet 45, Dromader y Sánduche de res.
- El precio del combo de los sánduches no está en la carta, por eso esas dos no llevan precio.

Para cambiar un precio: editar `src/platos.js`, `node src/render.cjs <carpeta> 2` y `python src/calendario.py <carpeta>`.
