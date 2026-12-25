# DESIGN-2026.md · Casa Amiga (ARCHIVO)
> **Este documento ya no marca el estilo.** Desde el 25 de diciembre de 2026 manda `DESIGN.md`. Aquí solo se consultan datos técnicos: logo, colores, letras, conexión con Meta (sección 12) y archivos de los videos viejos.

Guía de diseño para hacer los videos de **@galeria.casaamiga**, con un estilo **integral y natural**: tomas reales, voz cercana y textos limpios tipo iPhone.
Léela completa antes de editar y úsala como regla en cada video.

---

## 1. Contexto: qué es Casa Amiga
- **Galería de arte y diseño** en una **cabaña de madera** en **Santa Elena (Medellín, Antioquia)**, en la **Vereda El Placer, Sector Amor y Amistad**.
- Ahí se encuentran obras, objetos y talleres de artistas locales. También están las **marcas aliadas** (locales) y las **marcas originales de Casa Amiga**. A veces hay ferias con talleres, música en vivo y DJ.
- **Lema:** "Arte que se siente en casa."
- **Instagram:** @galeria.casaamiga · **Web (promocionarla siempre):** casa-amiga-henna.vercel.app
- **Ambiente:** madera, plantas, luz cálida de bombillos, tapete de colores, lámpara de araña y Gordo recibiendo a la gente.
- **Repositorio con todo el material:** https://github.com/dammio777/Sangrado-ruidso. Todo está en la carpeta `casa-amiga/`.
  - Fotos en `material/`, logos y fuentes en `build/assets/`, videos entregados en `exports/`.
  - Hay más contexto en `MEGA-PROMPT.md`, `GUIA-DE-MARCA.md` y `CONFIG-VIDEO-VOZ.md`.

## 2. Gordo, el anfitrión
- **Gordo es el perro de la casa:** un **malamute de Alaska macho**. Es la mascota y el "anfitrión" de la galería.
- Siempre se habla de él en **masculino**. Si tiene voz, es una **voz masculina**, tierna y **calmada**, nunca chillona ni apurada.
- **Personalidad:** feliz, tierno y consentido. Le encanta que lo saluden, que lo consientan y que le rasquen la pancita. Recibe a la gente, aúlla de felicidad y hace siesta.
  - **Nada de tristeza** en sus textos.
- **Gordo real:** las fotos de Gordo en la puerta con el tapete "Bienvenido" sirven para abrir o cerrar videos.
  - Revisa que al fondo no aparezcan marcas que ya no están (ver sección 8).
- **Gordo caricatura:** existe en 3D, en dos versiones: de 2 patas, tipo peluche, y de 4 patas, en tinta blanco y negro.
  - Para el contenido natural, **prioriza al Gordo real** y deja la caricatura solo como guiño (por ejemplo, un sticker o un cierre).
- **Voz que ya se usó para Gordo:** ElevenLabs, voz "Santy" (`4q9aciHyS16Z2JcJdFKH`), modelo `eleven_v3`, stability 0.5, similarity 0.8, con la etiqueta `[softly]` y tempo 0.92.

## 3. Logo
- **Logo oficial:** círculo **naranja** con una casita, hojitas y "Casa Amiga" en letra caligráfica café. Usa siempre el **archivo original**: no lo recrees con una fuente ni lo cambies de color.
- **Archivos** en `casa-amiga/build/assets/`:
  - `logo-circulo.png`: el principal, círculo naranja.
  - `logo-trazo-cafe.png`: solo el trazo, en café, para fondos claros.
  - `logo-trazo-blanco.png`: solo el trazo, en blanco, sobre fotos o fondos oscuros.
  - `logo-trazo-naranja.png`: solo el trazo, en naranja.
  - También hay una copia en `casa-amiga/marca/logo-circulo-naranja.jpg`.
- **Cómo se pone:** en una píldora blanca con "@galeria.casaamiga" arriba a la izquierda, y grande en el cierre, con un rebote suave.

## 4. Colores
| Rol | HEX |
|---|---|
| Naranja Casa Amiga (principal, el círculo del logo) | `#F29021` |
| Café ladrillo (trazo del logo) | `#7A2E17` |
| Café oscuro para texto | `#4A1F0E` |
| Naranja para texto sobre fondo claro | `#C4570E` |
| Crema de fondo | `#FFF3E0` |
| Crema de burbujas de texto | `#FFF8EE` |
| Durazno cálido (acentos, "Te esperamos") | `#FFD9A8` |
| Ámbar de los textos elegantes | `#F2B266` (con crema `#FBE8CB`) |

**Paleta:** cálida y terrosa (madera, luz de bombillo, plantas). **Nada de colores fríos.**

## 5. Tipografía y emojis (estilo iPhone)
- **Letra principal: Inter.** Es la alternativa libre más parecida a **San Francisco (SF Pro), la letra de Apple**. SF Pro tiene licencia restringida y no se puede usar en los videos, por eso se usa Inter.
  - Archivos: `build/assets/Inter-400.woff2`, `Inter-600.woff2` e `Inter-800.woff2`.
  - Descarga libre en Google Fonts: https://fonts.google.com/specimen/Inter
  - Títulos y subtítulos en peso **800**, con `letter-spacing: -0.02em` (los títulos grandes en `-0.035em`). Texto normal en 400 o 600.
- **Emojis de iPhone (Apple Color Emoji):** repositorio **https://github.com/samuelngs/apple-emoji-ttf**. Usa el archivo `AppleColorEmoji-Linux.ttf` de la versión (release) `macos-26-*`.
  - Recórtalo solo a los emojis que vas a usar con `pyftsubset` (de fonttools). Así pesa unos 500 KB en vez de 116 MB.
  - Cárgalo como `@font-face { font-family: 'AppleEmoji'; }` y espera a que cargue antes de renderizar.
  - Los emojis son propiedad de Apple: úsalos para publicaciones orgánicas.
- **Letras de apoyo** (ya están en `build/assets/`):
  - **Anton:** titulares condensados en MAYÚSCULAS, como en los afiches de la marca.
  - **Space Mono:** etiquetas pequeñas en mayúsculas con mucho espaciado ("CASA AMIGA · EDICIÓN ESPECIAL").
  - **Cormorant Garamond itálica** y **Caveat:** títulos elegantes de piezas especiales ("El Silletero").
  - **Great Vibes:** firma o frase emotiva, con moderación.

## 6. Estética de los videos (natural e integral)
**Formato**
- Vertical **1080×1920** (9:16), **60 fps**, H.264. Si se pide, 4K (2160×3840).
- Duración de **20 a 40 s**. Mejor corto y con ritmo que largo.
- Deja zona segura: unos **150 px libres arriba** y **300 px abajo**.

**Luz y color**
- **Claro, cálido y acogedor. Nada oscuro:** la audiencia no responde a imágenes oscuras.
- Prefiere tomas de día. Dale un toque cálido suave: un velo naranja muy leve, sombras café y una viñeta suave.

**Tomas**
- **Material real** de la cabaña, las piezas y Gordo. Cada toma dura de **1 a 3 s** y cambia al ritmo de la voz o la música.
- Zoom lento en clips (de 1,07 a 1,0) y Ken Burns en fotos (de 1,12 a 1,02).
- Fundidos cortos de **0,28 s** entre tomas.
- **Fotos completas y grandes.** Nada de marquitos pequeños tipo polaroid ni recortes diminutos.
- Las fotos horizontales van recortadas a vertical, o en tarjeta grande con bordes redondeados sobre la misma foto desenfocada.
- Revisa la nitidez de cada toma: si sale borrosa, cámbiala por una foto nítida.
  - Medida: varianza del Laplaciano en grises a 300×533. Menos de 300 es borroso; más de 1000 es nítido.
- Si el material viene de WhatsApp (pequeño y comprimido), mejóralo:
  - Estabiliza la toma.
  - Escálalo con IA (Real-ESRGAN o FSRCNN).
  - Ajusta el color a cálido y aplica nitidez suave.

**Textos en pantalla (estilo iPhone)**
- **Subtítulos tipo karaoke de iOS:** Inter 800, blancos, 70 px, con sombra suave.
  - Van en bloques de 1 a 7 palabras, cortados donde la frase hace una pausa.
  - Cada palabra se ilumina cuando la voz la dice.
  - Al final del bloque puede ir un emoji con rebote.
- **Versión tierna:** burbuja crema `#FFF8EE` con texto café `#4A2A14`. Las palabras que aún no se dicen van más transparentes.
- **Píldoras blancas redondeadas:**
  - "📍 Santa Elena · Medellín" al inicio.
  - Logo con "@galeria.casaamiga" arriba a la izquierda.
  - "💬 Escríbenos por DM" en el cierre.
- **Animaciones suaves, estilo Apple:** las entradas suben y frenan al final, los logos tienen un rebote leve y los elementos aparecen escalonados.
  - Ante la duda, **más pausado**: la dueña pidió "más despacio, que transmita paz, pero comercial y con gancho".
- **Texto pequeño en café oscuro**, nunca naranja sobre naranja. Ortografía cuidada: tildes, ¿ ¡ y mayúsculas correctas.

**Cierre**
- Logo con rebote, "Casa Amiga", "Arte que se siente en casa", "Te esperamos 🧡", y las píldoras "📍 Vereda El Placer, Santa Elena" y "💬 Escríbenos por DM".
- Si cabe, la web **casa-amiga-henna.vercel.app**.

## 7. Música y voz
**Música**
- **Gusto de la dueña:** jazz **cozy, artesanal, calmado y moderno**, entre 70 y 85 BPM:
  - piano eléctrico suave, contrabajo y **guitarra de nylon** con la melodía;
  - escobillas muy al fondo;
  - sin crujido de vinilo.
- **Otros estilos que gustaron:** bossa nova vintage, música mística con handpan y kalimba, ukelele alegre y lo-fi jazz con Rhodes. Para Navidad, música navideña conocida con cortes en los compases.
- Usa una variante distinta por video (otra tonalidad o tempo) y **música instrumental sin derechos**.
- **Efectos siempre por debajo de la melodía:** un whoosh suave en las transiciones, campanitas y un toque al aparecer el logo.
- **Si el video tiene voz:**
  - Música alrededor de 14 a 15 dB por debajo de la voz (la música cerca de −24 a −27 LUFS).
  - Fade in de 1,2 s y fade out de 2,5 s.
  - Mezcla final en **−14 LUFS** con pico máximo de −1,2 dB.
- La música entra **desde el primer segundo**: nada de silencio al inicio.

**Voz**
- **Voz oficial de Casa Amiga:** "Lina" en ElevenLabs.
  - `voice_id yfUfwZTRubVrsUZWqzwp`, modelo `eleven_multilingual_v2`, en español.
  - stability 0.35, similarity 0.8, style 0.45, speed 1.1.
  - Filtro de 70 Hz y un compresor suave; nada más.
- **Tono:** cálido, cercano, con tuteo y en español colombiano natural. Frases cortas, sin sonar a comercial de radio. Debe sonar natural, sin pausas raras ni tono forzado.
- La llave (API key) de ElevenLabs **nunca** se pega en el chat: se guarda como credencial del entorno.
- Clonar la voz de la dueña solo con su autorización expresa.

## 8. Reglas de la dueña (obligatorias)
- **No cambiar nada que no se pida:** ni textos, ni fotos, ni orden.
- **No inventar datos:** precios, cifras, nombres o ingredientes. Si escribes una frase propia, **avisa cuál es** para que la dueña la confirme.
- **Nunca escribir "hecho por la dueña"** ni nada parecido.
- **Nada de caras:** ni la dueña ni visitantes. Tampoco barbas, manos movidas ni piernas tapando la pieza.
- **Solo mostrar cosas que están a la venta.** Si no se sabe, preguntar antes de usarlas.
- **Rhipsalis y Arcoíris Negro ya no están en Casa Amiga:** no pueden aparecer en ningún momento, ni siquiera al fondo de una toma.
- **Material que no se usa:**
  - Los videos viejos de la feria (fachada con gente, interior lleno, sofá turquesa).
  - El material del taller de barro.
  - Los muebles viejos: estantes de metal negro y mesa de patas negras con tabla de madera.
  - La maceta luna del Principito.
- **Hongos (marca aliada):** no mostrar frascos de psilocibina ni la palabra "microdosis", porque Meta lo prohíbe. Usar el logo, Cordyceps y Tremella.
- **Máximo 5 hashtags** por publicación.

## 9. Cómo hacer un video que retenga (sistema de 4 pasos)
La dueña pidió aplicarlo en **todos** los videos.
1. **Gancho:** desde el **cuadro 0** se ve algo que se lee y se mueve. Nada de pantalla vacía ni fundidos lentos al inicio: los primeros 2 segundos deciden.
2. **Valor:** decir y mostrar algo concreto: qué es, por qué importa y dónde está.
3. **Ritmo:** un cambio visual cada 1 a 2 segundos, sin relleno ni tomas repetidas.
4. **Cierre:** una llamada a la acción clara antes del final, y el video termina poco después.

**Ganchos que ya funcionaron o se aprobaron**
- Pregunta que toca un problema: "¿Otra vez medias y perfume?" · "¿Qué le regalas a…?"
- Una sola palabra fuerte: "Retratos"
- Promesa emocional: "Tu mascota, convertida en obra de arte."
- Novedad: "El Silletero llegó a nuestra galería" · "Una maceta de edición especial"
- Pregunta para participar: "¿Cuál es tu Gordo de hoy?" · "¿Cuál de estas materas se iría contigo a casa?"
- Curiosidad del lugar: "Una joya escondida en Santa Elena"

**Llamadas a la acción (cierres)**
- "Comenta **RETRATO** y te enviamos la información" (sirve con cualquier palabra clave: SILLETERO, REGALO…)
- "Comenta 🐾 si vienes a conocerme"
- "Comenta el número de tu favorito"
- "Guarda este video para tu próximo plan 🔖" · "Envíaselo a quien te va a acompañar"
- "💬 Escríbenos por DM" · "Te esperamos 🧡"

**Palabras que suenan a Casa Amiga:**
- arte local, artistas locales, diseño;
- hecho a mano (solo si es verdad), pieza única o pieza especial (solo si es verdad);
- cabaña, montaña, Santa Elena, Vereda El Placer;
- plantas, suculentas, cálido, acogedor, con calma, regalo con significado;
- "Arte que se siente en casa", "Te esperamos", "Ven a conocer".

**Tono:** tuteo, cálido y cercano, como una amiga que te invita a su casa. Alegre pero en paz, comercial pero sin gritar. Nada de tristeza, presión ni urgencia falsa.

## 10. Descripción del post (modelo)
```
[Gancho corto con emoji]
[1–2 frases de valor: qué es y por qué importa]
[Llamada a la acción: Comenta PALABRA… / Guarda… / Escríbenos por DM]
📍 Casa Amiga · Vereda El Placer, Santa Elena
🌐 casa-amiga-henna.vercel.app
#CasaAmiga #SantaElena #[tema] #[tema] #Medellin
```
Usa máximo 5 hashtags, elegidos según la tendencia del momento. Entrega el texto en un bloque listo para copiar.

## 11. Lista de control antes de entregar
- [ ] Gancho visible desde el cuadro 0 y música desde el segundo 0.
- [ ] Todo claro y cálido, sin tomas oscuras ni borrosas, y sin caras.
- [ ] Nada de Rhipsalis, Arcoíris Negro, muebles viejos, feria vieja ni taller de barro.
- [ ] Logo original, Inter y emojis de iPhone bien cargados.
- [ ] Textos reales, con ortografía revisada y sin "hecho por la dueña". Las frases nuevas están marcadas para que la dueña las confirme.
- [ ] Cierre con llamada a la acción y el video termina poco después.
- [ ] 1080×1920, 60 fps, −14 LUFS. El archivo se revisó completo (hoja de cuadros cada 0,5 s).
- [ ] Dije cuánto iba a tardar, avisé al terminar y entregué la descripción con máximo 5 hashtags.

## 12. Conexión con Meta (anuncios) y análisis de estadísticas
**Cómo está conectado**
- El chat tiene el conector **Meta Ads** (herramientas `mcp__Facebook_MCP__*`), con acceso al portafolio comercial **Damm.os**.
- Dentro de ese portafolio está la cuenta publicitaria **"damm os"** (ID `1714361313753075`, en pesos COP).
  - El Instagram **@galeria.casaamiga** está vinculado a esa cuenta (ID de Instagram `17841427328597594`).
  - En la misma cuenta están @damm.os.co y @get.damm.os, que **no son de Casa Amiga**. Trabaja solo con @galeria.casaamiga.
- Hay otra cuenta publicitaria sin portafolio (`1342249054708774`). Solo tiene @damm.os.co, así que **no es la de Casa Amiga**.
- **Estado comprobado el 20-dic-2026:**
  - La cuenta "damm os" está activa, pero **no tiene método de pago**. Antes de lanzar un anuncio pagado hay que agregarlo en el Administrador de anuncios.
  - @galeria.casaamiga **no tiene una página de Facebook enlazada** en esa cuenta. Para promocionar una publicación puede pedirse una página: pregúntale a la persona cuál usar.

**Cómo analizar las estadísticas (paso a paso)**
1. `ads_get_ad_accounts`: confirma que "damm os" sigue activa y que se puede consultar (`is_queryable`).
2. `ads_get_ig_accounts` con la cuenta `1714361313753075`: confirma que @galeria.casaamiga sigue vinculada.
3. `ads_get_ig_media` con esa cuenta y el ID de Instagram: lista los reels y publicaciones de Casa Amiga, para saber cuáles se pueden promocionar.
4. `ads_get_ad_entities`: trae los resultados de los anuncios con `level: campaign` o `ad` y un periodo (`date_preset: last_28d`, `last_90d`, etc.).
   - Métricas útiles para Casa Amiga: `amount_spent`, `reach`, `impressions`, `results`, `cost_per_result`, `ctr`, `link_click`, `instagram_profile_follow_v2`, `post_save`, `comment` y `video_thruplay_watched_actions`.
   - Para ver cuánto del video se mira, usa `video_p25_watched_actions` hasta `video_p100_watched_actions`.
5. Si hay resultados, usa también `ads_insights_performance_trend` (tendencia en el tiempo) y `ads_insights_performance_vs_peers` (comparación con negocios parecidos).

**Cómo usar lo que salga**
- Compara los videos entre sí con el mismo periodo. ¿Cuál retiene más (p75/p100)? ¿Cuál trae más seguidores o mensajes?
- Lleva esa lección al siguiente video: qué gancho, qué duración y qué tema funcionaron.
- Explícalo **sencillo y en español**, con pocas cifras y una recomendación clara.
- **No inventes cifras.** Si la cuenta no tiene campañas en ese periodo, dilo tal cual.

**Reglas**
- **Solo leer, sin preguntar.** Crear, prender, pausar o cambiar anuncios, presupuestos o públicos **requiere aprobación previa** de la persona, y cuesta dinero real.
- Las estadísticas **orgánicas** (sin pauta) de Instagram se pueden ver con vidIQ (`vidiq_instagram_my_account_analytics` y `vidiq_instagram_my_post_analytics`). Esas herramientas **gastan créditos**: pide permiso antes de usarlas.

## 13. Contenido turístico de Santa Elena (orgánico y estético)
La dueña quiere contenido **más orgánico, más estético y que promocione Santa Elena como plan turístico**, con Casa Amiga como el destino.

**Datos verificados de Santa Elena (Alcaldía de Medellín)** — usa solo estos, o verifica antes:
- Es un **corregimiento de Medellín, al oriente** de la ciudad. Su cabecera está a **17 km del centro** de Medellín.
- Conocido por **sus paisajes, sus silleteros, sus flores y el turismo**.
- Es el centro de la **cultura silletera**, declarada **Patrimonio Cultural e Inmaterial de la Nación**.
- Clima **fresco** de montaña. Se llega en bus (busetas de Trasancoop desde la carrera Córdoba, en el centro) o en carro.
- Fuentes: medellin.gov.co/es/corregimientos/gerencia/santa-elena y la nota "Cinco razones para abrazar y proteger el corregimiento de Santa Elena".
- **No generes con IA paisajes de Santa Elena**: sería mostrar un lugar real que no es. Usa solo tomas reales.

**Formatos que funcionan (los 5 de la semana del 28 de diciembre)**
| Formato | Idea | Cierre |
|---|---|---|
| Plan guardable | "Un plan de montaña sin salir de Medellín": tarjeta tipo Mapas con la ruta animada, letrero, sendero, piezas, Gordo | "Guarda este plan 🔖 y envíaselo a quien te va a acompañar" |
| Contemplativo | "Así cae la tarde en Santa Elena": atardecer, cabaña iluminada, frases cortas en Cormorant itálica, sin cortes bruscos | "Te esperamos 🧡" |
| Lista | "3 razones para subir a Santa Elena": número grande, barra de progreso, una razón cada 5 s | "Comenta 1, 2 o 3 👇" |
| Personaje | "Gordo te escribió": notificación de iPhone + chat tipo iMessage con Gordo (masculino, feliz) | "Comenta 🐾 si vienes a conocerme" |
| POV + vitrina | "POV: encontraste una cabaña llena de arte en Santa Elena": cortes al ritmo con fichas de galería | "¿Cuál te llevarías? 👇" |

**Tomas reales disponibles (Drive, 6 de diciembre, 4K vertical)**
- `160126`: vía de día (0–30 s), letrero Casa Amiga + biblioteca libre (34–38 s), sendero de bambú hasta la cabaña (40–58 s).
- `164121`: vía con montañas al fondo (0–20 s). Desde el 32 s es otro cliente: no usar.
- `174218` y `174303`: atardecer en la vía y llegada a la cabaña iluminada (`174303` del 32 al 56 s es lo mejor).
- `175323`: Gordo en luz dorada (recortar para que no salgan piernas).
- Los videos de hamburguesas/ensaladas son de otro cliente: **no son de Casa Amiga**.
- Fotos de paisaje sin personas: `material/zip-montaje/montaje-03`, `-06`, `-08`, `-17`. Las demás de ese zip tienen caras.

**Material que falta para que el contenido turístico crezca** (pedírselo a la dueña):
- Tomas de día soleado: la vista desde la vereda, niebla en la mañana, flores y jardines, la cabaña por fuera con sol.
- Silleteros o flores de la zona (solo si se pueden mostrar sin caras o con permiso).
- Un recorrido lento dentro de la galería con los muebles nuevos (sin estantes negros).
- Gordo caminando por el sendero, de día.

## 14. Estudio de edición (motor nuevo: `build/estudio/`)
Todo es código que se puede repetir. Cada video es un **guion** (`guiones/vN.py`) + una **capa de textos** (`vN-*.html`).
- `estudio.py`: monta el video cuadro a cuadro a 60 fps. Uso: `python3 estudio.py guiones/v1.py salida.mp4 [borrador]`.
- `capas.js`: fotografía la capa HTML (fondo transparente) en cada cuadro con Playwright.
- `kit.css` y `kit.js`: el kit de diseño y animación compartido. `vista.js`: hoja rápida de la capa en varios tiempos.
- `emoji.ttf`: subconjunto de Apple Color Emoji (macOS 26). Para añadir emojis, recórtalo de nuevo con `pyftsubset`.

**Preparar tomas:** estabilizar (`vidstabdetect` + `vidstabtransform`, smoothing 40), escalar a 1440×2560 con lanczos y nitidez suave (`unsharp 5:5:0.35`).

**Efectos de imagen** (en `estudio.py`):
- **Rampa de velocidad** (`ramp([(dur, vel), ...])`) con **mezcla de cuadros** (`mb=True`): desenfoque de movimiento real al acelerar.
- **Barrido** (whip) lateral o vertical con desenfoque direccional; **golpe de zoom** (punch); **destello cálido** (flash).
- **Fundido** cuando dos planos se cruzan en el tiempo. **Desenfoque animado** del fondo (`bl`) bajo tarjetas y cierres.
- **Tarjeta** (`modo='tarjeta'`): foto horizontal en tarjeta redondeada con sombra sobre la misma foto desenfocada.
- **Color**: gradación cálida general + gradación por plano. Para el atardecer: `e=1.28, gam=.88, lift=.10, w=.35` (aclara sin perder la luz de los bombillos).
- **Luz**: manchas de luz cálida (light leaks) en modo pantalla, brillo en altas luces (bloom), viñeta suave y grano fino.

**Animaciones de texto** (en `kit.js`, estilo Apple):
- `sube` (sube, frena y se enfoca), `brota` (resorte con rebote leve), `karaoke` (palabras que se iluminan), `palabras` (divide respetando emojis).
- Componentes en `kit.css`: subtítulos iOS, píldoras blancas, **tarjeta tipo Mapas** con ruta que se dibuja y pin que cae, **notificación de iPhone**, **chat tipo iMessage** con "escribiendo…", **ficha de galería**, número grande de lista con barra de progreso, cierre con velo cálido.
- El 🐾 de Apple es gris oscuro: sobre video usa la clase `paw` (contorno blanco tipo sticker).

**Sonido:** efectos sintetizados suaves (whoosh, golpe grave, campana, pop de burbuja, toque, ding de notificación) siempre por debajo de la música. Mezcla final a −14 LUFS.

**Estado de ElevenLabs (22 de diciembre de 2026):** quedan menos de 100 caracteres del plan; se renueva el **14 de enero de 2027**. Mientras tanto se reutiliza la música de Eleven ya generada (`build/assets/voz-ca/musica-eleven-*.mp3`), una pista distinta por video.

## 15. Estilo «orgánico casero» (pedido del 22 de diciembre de 2026)

La dueña siente que los videos con animaciones se volvieron repetitivos. La dirección nueva es **más sencilla, orgánica y casera**:

- **Tomas reales y bonitas, nada más.** Cortes secos de 1,5 a 2 s mientras se lee la frase; luego una toma principal larga (5 a 7 s). Solo las tomas más limpias y estéticas: la cabaña al atardecer, la ventana iluminada, el camino de bambú, las materas blancas sobre musgo, Gordo. **Nada de carretera, asfalto, conos ni suelo con raíces.**
- **Una frase grande en amarillo pastel** (`#F4EFA2`, letra condensada Anton en mayúsculas, sombra suave) que aparece línea por línea, rápido, sin efectos. Después, una nota corta entre paréntesis sobre la toma principal. Por ejemplo: «Mi terapia de fin de semana es subir a Santa Elena», luego «(y terminar en Casa Amiga)».
- **Cierre:** la imagen se oscurece y aparecen el logo, @galeria.casaamiga y «Vereda El Placer · Santa Elena».
- **Con música y cortes al ritmo** (versión 2, pedida el mismo día: «con más esfuerzo, más detalle y música»). Cada video tiene su propia canción, y cada corte y cada línea de texto caen en un pulso. El volumen queda en −14 LUFS, con salida suave al final. No se usa el minuto 1:12 de «Be Like a Woman», que es el del video de referencia. Las canciones comerciales pueden silenciarse en cuentas de empresa: si pasa, se elige la misma canción (u otra) desde Instagram.
- **Sin estantes viejos ni barro:** con las fotos de Gordo en la puerta se recorta bien cerca, porque al fondo se ven estantes de metal negro y vasijas de barro.
- **Fotos vivas:** las fotos no van quietas. Se mejoran, se les corrige el blanco, se desenfoca el fondo como en modo retrato y se mueven con profundidad (lo cercano se mueve más que lo lejano). Arriba se alargan con su propio fondo desenfocado para que el texto tenga espacio y no tape el producto.
- **Texto:** la frase va en el tercio de arriba (o abajo, si el dibujo está arriba); la nota puede cambiar con cada toma: «(un silletero con suculentas)», «(tu mascota, a lápiz)».
- **La foto `cabana-atardecer.jpg` trae una unión en la tarima** (las patas de Gordo salen dobles) y una repisa negra vieja adentro. Para los videos se usa `fotos-org/cabana-limpia.jpg`, que sale de `mejorar/cabana_limpia.py`.
- **Archivos (versión 2, la vigente):** `build/estudio/casero/casero.py` (montaje a 30 fps), `casero/capas-texto.js` (textos) y `casero/guiones/c1.py` a `c5.py`. Para una hoja de control rápida: `python3 casero.py guiones/c1.py hoja.jpg 0,2,5`. Las tomas se preparan con `build/estudio/mejorar/` (`subir.py` mejora la resolución, `fotos_vivas.py` las fotos, `lenta.py` la cámara lenta, `camino.py` quita el cono del camino).
- **Versión 1 (sin música):** `organico.html`, `organico-textos.js` y `guiones/o1.py` a `o5.py`, con el motor `estudio.py`.

**Afiche ilustrado en loop** (`build/estudio/ilustrado/`): Santa Elena de mañana a noche (neblina, tarde naranja, noche con luces de Medellín) con la cabaña dibujada, Gordo durmiendo en el deck y flores silleteras al frente. El sonido es de ambiente sintetizado (pajaritos y grillos). Se renderiza con `python3 hacer.py santa-elena.html salida.mp4`.

**Mundo 3D** (`build/blender/mundo.py`): diorama en miniatura de la cabaña a la hora dorada, hecho en Blender. Se renderiza con `MOTOR=EEVEE`, que necesita las librerías de Mesa/EGL, o con Cycles, que es más lento.

## 16. Línea «Santa Elena ilustrada y en maqueta 3D» (pedido del 22 de diciembre de 2026)
Es la línea creativa que reemplaza a los videos orgánicos anteriores, que no gustaron. La inspiración es el afiche animado de Aero Burger hecho por la misma cuenta. Nunca se muestra la marca Aero Burger.
- **La casita siempre es la real:** pared de tablas de madera rojiza, techo de lámina inclinado que sube hacia la derecha, vigas a la vista, puerta casi al centro, dos vitrinas alargadas con repisa, letrero tallado colgado de cadenas, guirnalda de bombillos, matera gris cuadrada a la izquierda y negra grande a la derecha, guaduas, y Gordo echado en la tarima.
- **Letrero tallado:** `build/assets/letrero-tallado.png`, armado con el logo original (`logo-trazo-cafe.png`). No se redibuja la letra.
- **Afiche animado (2D):** `build/estudio/afiche/` (`dibujo.py`, `pinta.js`, `afiche.py`). Conserva paisaje, flores, avión, luna, tiempos y sonido del video de referencia; cambia la casa, el letrero redondo y el nombre («De noche, Casa Amiga.»), y suma a Gordo.
- **Maqueta 3D:** `build/blender/maqueta.py` (el mundo), `maqueta_video.py` (la animación, 44 pulsos de «Be Like a Woman») y `maqueta_montaje.py` (nitidez a 1080, texto y canción). Aspecto de fieltro, plastilina y madera; el día completo de la mañana a la noche; queda en bucle.
- **Texto:** Inter 800, crema o amarillo con canto terracota, en minúscula, una frase corta por toma, palabra por palabra al ritmo.
- **Canción:** «Be Like a Woman» desde el segundo 85,5. No usar el tramo del 72,6, que es el del video del restaurante vecino.
- **«Hoy maneja Gordo» (2D):** `build/estudio/subida/` (`subida.html`, `render.js`, `montar.py`). Una sola toma: Gordo maneja un carrito naranja con silleta de flores de Medellín a la cabaña. Canción desde el segundo 147,73.
- **«Gordo se metió al tinto» (3D):** `build/blender/cafe.py` y `cafe_montaje.py`. Pocillo esmaltado con el logo y la cabaña adentro, a 24 cuadros por segundo reales.
- **Fluidez:** mínimo 24 imágenes distintas por segundo en todos los videos. El efecto cuadro a cuadro a 12 se probó y se siente trabado en el celular: no usarlo.
- **No repetir tramos de canción** entre videos: 85,5 (maqueta) y 147,7 (subida) ya están usados.

## 17. Semana 5: la subida a Santa Elena, carruseles nuevos y exposiciones (aprobado el 23 de diciembre de 2026)
Pedido: hacer más cosas con Casa Amiga, con material sin usar, ideas nuevas y otra vibra. Textos listos para publicar en `exports/semana-5/descripciones.txt`.
- **Marcas que no van en ninguna pieza de esta tanda:** Loren's, Entreverde, London Speak, Los Perritos de Santa, Montaña Frío & Café, La Samaria, Artesano, Soul, CandeLatte y Cumini. Tampoco se habla de café.
- **Letras de los reels:** Shrikhand amarilla `#FFD84A` con canto café y sombra suave (`build/estudio/letras/`: un guion `.json` por video). `node letras.js guion.json carpeta` avisa si un renglón no cabe.
- **Montaje de reels 3D:** `build/tools/reel3d.py` sube los cuadros de 540x960 a 1080x1920, pone las letras y deja la canción en -14 LUFS.
- **Reel 1, «La montaña en espiral»:** `build/blender/montana.py`. Una sola toma: un carrito naranja sube la montaña desde la ciudad hasta la cabaña. «What a Lovely Little Day» desde el segundo 185,36; la canción estalla al llegar.
- **Reel 2, «Cuento corto para subir a Santa Elena»:** `build/blender/popup.py`. Libro pop-up con mecánica real: cada escena se dobla al cerrar la hoja. Jazz desde el segundo 519,4; cada página cae en un golpe (`popup_tiempos.json`).
- **Reel 3, «Lo que ve Gordo cuando subimos»:** `build/blender/ventana.py`. Gordo en la ventana de la camioneta y sus pensamientos en texto. «Be Like a Woman» desde el segundo 218,87, el final de la canción.
- **Tramos de canción ya usados:** «Be Like a Woman» 85,5 · 147,7 · 161,5 · 218,9; «What a Lovely Little Day» 122,0 · 185,4; jazz 88,0 · 162,7 · 519,4 (el jazz se repite cada 248,4 s).
- **Carruseles:** `build/carruseles/` (`cuento.html`, `cartas.html`, `album.html`) y `exportar.js`. Las láminas del cuento salen de `popup.py` con `CAM=carrusel` y `CAM=mesa`.
- **Nombres con personalidad:** las cartas no llevan el nombre literal del objeto («El Gato»), sino un apodo divertido ligado a su mensaje: La Trasnochona, El Abrazo Difícil, Don Sin Afán, Cinco Minuticos, Comité de Bienvenida y Doña Domingo.
- **«Joya escondida»:** la toma del letrero ahora es `ruta-2-letrero`, donde solo se ve el letrero de Casa Amiga.
- **Sección «Exposiciones» de la web:** `casa-amiga/web/exposiciones/`. Se inserta con `insertar.py`; no se publica sin el visto bueno de la persona encargada.
