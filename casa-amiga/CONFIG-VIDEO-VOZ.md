# Configuración técnica — videos con voz de Casa Amiga (estilo "Sarah + iPhone")

Pega este documento completo en otra sesión de Claude para que haga videos con el mismo estilo.

## 1. Formato del video
- Vertical 1080x1920, 60 fps, H.264 (libx264, yuv420p), `-movflags +faststart`.
- Audio AAC 320 kbps, 48 kHz, estéreo. Volumen final ≈ −14 LUFS integrado y pico máximo −1 dB (limitador).
- Duración: 30–40 s.

## 2. Voz (ElevenLabs)
- Endpoint: `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps` (devuelve el audio junto con los tiempos de cada letra, que sirven para sincronizar los subtítulos).
- Voz: **Sarah**, `voice_id = EXAVITQu4vr4xnSDxMaL`
- Modelo: `eleven_v3`, `language_code: "es"`
- `voice_settings`: `stability 0.5`, `similarity_boost 0.8`, `style 0`, `use_speaker_boost true`
- `output_format`: `mp3_44100_128` (el formato de 192 kbps requiere el plan Creator o superior).
- La API key se manda en el header `xi-api-key`. Nunca la pegues en el chat: guárdala como credencial o secreto del entorno.
- La voz empieza **0,35 s** después del inicio del video (`adelay=350`).
- Texto: frases cortas, tono cálido y cercano, con tuteo. Empieza con una pregunta gancho ("¿Sabías que…?") y cierra con "Casa Amiga. Arte que se siente en casa. Te esperamos."
- Para quitar una frase sin regenerar la voz: corta en los silencios (RMS < 20) con `atrim` y `concat`, dejando unos 0,45 s de pausa total.

## 3. Tipografía y emojis
- Fuente: **Inter**, pesos 400/600/800. Es la alternativa libre más parecida a San Francisco de Apple, que tiene licencia restringida.
  - Títulos y subtítulos: peso 800, `letter-spacing: -0.02em`. Títulos grandes: `-0.035em`.
- Emojis de Apple: `AppleColorEmoji-Linux.ttf` del repositorio github.com/samuelngs/apple-emoji-ttf (release `macos-26-*`).
  - Recórtalo solo a los emojis que vas a usar con `pyftsubset` (fonttools) para que pese unos 500 KB en lugar de 116 MB.
  - Cárgalo como `@font-face { font-family: 'AppleEmoji'; }` y espera `document.fonts.load('70px AppleEmoji', '…')` antes de renderizar.
  - Uso: publicaciones orgánicas. Los emojis son propiedad de Apple.

## 4. Subtítulos (karaoke estilo iOS)
- Posición: `top: 1280px`, márgenes laterales de 70 px, centrados.
- Texto blanco, 70 px, peso 800, `line-height 1.12`, sombra `0 3px 18px rgba(0,0,0,.45), 0 1px 3px rgba(0,0,0,.35)`.
- Bloques de 1 a 7 palabras, cortados donde la frase hace una pausa natural.
- Cada palabra empieza con opacidad 0,38 y pasa a 1 cuando la voz la dice (sale de los timestamps, 0,04 s antes).
- Entrada de cada bloque en 0,22 s: sube 26 px y escala de 0,94 a 1 (curva ease-out cúbica).
- Al final del bloque puede ir 1 emoji que aparece con rebote: escala de 0,3 a 1 en 0,35 s (easeOutBack, c = 1.6).

## 5. Elementos fijos
- **Píldora de ubicación** "📍 Santa Elena · Medellín", arriba al centro, de 0,5 a 4,1 s.
- **Píldora de marca**, con el logo circular y "@galeria.casaamiga":
  - Arriba a la izquierda (`left 44px`, `top 150px`, 28 px).
  - Visible desde 4,3 s hasta el cierre.
- Estilo de las píldoras: fondo blanco, bordes totalmente redondeados y sombra suave.
- **Cierre** (unos 7 s, sobre el clip de la llegada a la cabaña en cámara lenta ×0,5):
  - Logo de 300 px en `top 560` que aparece con rebote.
  - "Casa Amiga" en 120 px/800 (`top 910`).
  - "Arte que se siente en casa" en 54 px/600.
  - "Te esperamos 🧡" en 60 px/800, color #FFD9A8.
  - Píldoras "📍 Vereda El Placer, Santa Elena" y "💬 Escríbenos por DM".
  - Cada texto entra subiendo 40 px en 0,45 s, sincronizado con la voz.

## 6. Tomas y animación
- Cada toma dura de 1 a 3 s y cambia al ritmo de la frase.
- Fundido cruzado entre tomas de **0,28 s** (easeInOut cúbico).
- Clips con zoom lento de 1,07 a 1,0. Fotos con Ken Burns de 1,12 a 1,02.
- Para fotos horizontales hay dos opciones:
  - Recortarlas a vertical.
  - Ponerlas como tarjeta: `left/right 60px`, `top 420px`, alto 720 px, radio 44 px, sobre un fondo de la misma foto desenfocada. La tarjeta nunca debe tapar los subtítulos.
- **Reglas de calidad (obligatorias):**
  - Revisa el video cada 0,5 s en hojas de contacto antes de entregarlo.
  - Mide la nitidez con la varianza del Laplaciano en grises a 300x533:
    - Menos de 300: es borroso y se descarta.
    - Entre 500 y 700: se puede usar.
    - Más de 1000: es nítido.
  - Nada de caras: ni la dueña ni visitantes. Tampoco barbas, piernas tapando el tema principal, manos movidas ni primeros planos raros.
  - No uses los videos viejos de la feria (clips v1–v5: fachada con gente, interior lleno, sofá turquesa) ni el material del taller de barro.
  - Si un clip sale feo, cámbialo por una foto nítida del Drive.

## 7. Upscale a 1080p
- Clips (frames JPG a 900x1600, 30 fps):
  `ffmpeg -i %04d.jpg -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:3:3:0,hqdn3d=1:1:2:2" -q:v 2 %04d.jpg`
- Fotos con PIL:
  - Primero `ImageOps.exif_transpose`.
  - Escala tipo cover a 1080x1920 con LANCZOS.
  - Luego `UnsharpMask(radius=2, percent=60, threshold=2)` y guarda en JPG calidad 92.

## 8. Música
- Música instrumental suave, generada por código y sin derechos de autor (ukelele, 104 BPM, semilla distinta en cada video). Sirve cualquier pista acústica cálida.
- Va unos **15 dB por debajo de la voz**: la música queda alrededor de −27 LUFS y la voz en −14 LUFS (en ffmpeg, `volume=0.21` sobre la pista).
- Fade in de 1,2 s y fade out de 2,5 s.
- Mezcla:
  `amix=inputs=2:normalize=0` seguido de `alimiter=limit=0.89:level=false`
  No uses loudnorm sobre la mezcla.

## 9. Render
- La página HTML expone `window.DUR` y `window.render(t)`, que es asíncrona y debe esperar fuentes e imágenes.
- Se renderiza con Playwright y Chromium, viewport 1080x1920, cuadro por cuadro a 60 fps, y se pasa a ffmpeg.
- Para ir más rápido se divide en 4 partes que se renderizan en paralelo y se unen con `-c copy`. Así tarda unos 3–4 min para 35 s de video.
- El audio se une al final con `-c:v copy`.
- Los videos se separan en capas con `#shots { isolation: isolate; z-index: 0 }` para que los textos siempre queden encima.

## 10. Marca
- Usa solo datos reales de Casa Amiga. Si Claude escribe una frase propia, debe avisarte para que la confirmes.
- Usa como máximo 5 hashtags y nunca escribas "hecho por la dueña".
- Look claro y cálido.
- Todos los textos van en español.

## 11. Versión final en 2K (actualización)
- Upscale con IA: OpenCV `dnn_superres` con **FSRCNN x2** (modelo `FSRCNN_x2.pb` de github.com/Saafke/FSRCNN_Tensorflow), usando `opencv-contrib-python-headless==4.10.0.84` (la versión 5 no carga el modelo). Script: `build/tools/upscale_ia.py`. Después del upscale se ajusta a 1440x2560 y se aplica un enfoque suave.
- Render final a **1440x2560 (2K)**: viewport 1080x1920 con `deviceScaleFactor 1.3333333`, x264 nivel 5.1, maxrate 30M, CRF 16.
- Video de Gordo, versión tierna:
  - **Sin música**: solo la voz de Sarah con `adelay=500` y −14 LUFS.
  - Subtítulos en **burbuja crema**: fondo #FFF8EE al 95 %, texto café #4A2A14, 58 px peso 700, radio 42 px. Las palabras que aún no se dicen van al 30 %.
  - Fundidos de 0,5 s, tono cálido (soft-light naranja al 16 %) y viñeta suave.
  - Corazones 🧡 que suben mientras lo consienten.
  - Cierre con la foto de la cabaña al atardecer en tarjeta sobre fondo desenfocado.

## 12. Versión final en 4K con jazz (actualización)
- Upscale con IA a 2160x3840: `RES=4k python3 tools/upscale_ia.py`, que genera `assets/clips-4k` y `assets/fotos-4k`.
- Render: `DSF=2 LEVEL=5.2 MAXRATE=60M BUFSIZE=120M bash par_render.sh <pagina> salida.mp4 4 60`. Tarda unos 25 min por video de 30 s.
- Música: jazz suave que pasó el usuario. Es una pista de 4 min a 105 BPM, repetida 15 veces en el MP3.
  - **Casa Amiga:** desde el segundo 0 de la canción, a −6,5 dB.
  - **Gordo:** desde el segundo 213,5, a −9,4 dB, para que el acorde final de la canción caiga justo cuando aparece la tarjeta de cierre (23 s).
  - En los dos: fade in, fade out de 2,5 s, música unos 14–15 dB por debajo de la voz y mezcla final en −14 LUFS.

## 13. Voz oficial y música con Eleven Music (actualización)
- **Voz oficial de Casa Amiga:** Lina, `voice_id = yfUfwZTRubVrsUZWqzwp`, modelo `eleven_multilingual_v2`, `language_code: "es"`.
  - `voice_settings`: `stability 0.35`, `similarity_boost 0.8`, `style 0.45`, `use_speaker_boost true`, `speed 1.1`.
  - Salida `mp3_44100_128`. El guion completo se genera en una sola pasada (no frase por frase).
- **Mezcla:**
  - Voz: `highpass=f=70`, luego `acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90`. Sin reducción de eco, sin ecualización extra y sin aislamiento de voz.
  - Música de fondo a −24 LUFS. Cuando termina la voz, sube 7 dB para que el acorde final suene.
  - Volumen final −14 LUFS, pico −1,2 dB (`alimiter=limit=0.855`).
- **Música:** Eleven Music, `POST https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192` con `model_id: "music_v1"` y un `composition_plan`.
  - El plan tiene estilos globales y secciones con su duración en ms. Cada sección dura lo mismo que una parte del video (antes, luces, recorrido, Gordo, final).
  - Pide siempre "instrumental" y pon "vocals" en `negative_global_styles`. Al final, pide un acorde sostenido con cola larga para que no se corte.
  - Archivo de ejemplo: el video "Historia" (`build/ca-historia.html`, música en `build/assets/voz-ca/musica-eleven-historia.mp3`).
- **Marcas que ya no están:** Rhipsalis y Arcoíris Negro salieron de Casa Amiga. No pueden aparecer en ningún momento, tampoco al fondo de una toma. Las fotos de Gordo en la puerta (Navidad) y las del interior de noviembre los muestran al fondo, así que no se usan.
