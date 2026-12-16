# Configuración de voz (ElevenLabs) — Aero Burger

Configuración del anuncio «Finde en Santa Elena». Está en `src/reel.py` (`GUIONES['anuncio']['v4']` y la función `eleven4`).

## Ajustes exactos

| Ajuste | Valor |
|---|---|
| Modelo | **Eleven v4** (`eleven_v4`), el más nuevo y expresivo |
| Voz 1 | Lina – Colombian Warm & Confident (`yfUfwZTRubVrsUZWqzwp`), paisa, afinada para v4 |
| Voz 2 (alternativa) | Mariana – The friend from Antioquia (`YyzMdrXIPdg4iUnQfJ1D`), paisa, tono de amiga que recomienda |
| Estabilidad (stability) | **0.40** |
| Similitud (similarity) | **0.75** |
| Velocidad y estilo | No se usan: Eleven v4 no los tiene |
| Idioma | `es` |
| Semilla (seed) | 11 |
| Formato | MP3 44.1 kHz 128 kbps (el máximo del plan Starter) |
| Contexto que no se dice (`previous_text`) | «Nota de voz entre amigas, con confianza, sonriendo y antojada: —¡Parce, ya tengo el plan perfecto para este fin de semana!» |

## Texto que se le manda a la voz

Las palabras entre corchetes son dirección de actuación: no se dicen.

```
[mischievously] Oye… ¿este finde subimos a Santa Elena? [warm, friendly tone] Caigamos con el parche a Aero Burger: hamburguesas, lucecitas y aire de montaña… Está la Clásica CTA, con carne de res y cheddar. La Torre de Control personal, que trae papas, salchicha, carne de res, tocineta, guacamole, pico de gallo y queso… ¡Y la Airbus! Doble carne, doble cheddar y tocineta. Pidan unos patacones para compartir, armen el parche y traigan al perro. [warm, inviting tone] Este fin de semana los esperamos en Santa Elena.
```

## Qué cambió frente a la voz anterior y por qué

- **Modelo:** antes Multilingual v2 (generación anterior). Eleven v4 actúa el texto en vez de leerlo.
- **Sin velocidad 1.1 ni estilo 0.45:** eran controles del modelo viejo que forzaban el ritmo y exageraban el tono.
- **Dirección con etiquetas y puntuación:** en v4 el tono se pide dentro del texto, con pocas etiquetas (máximo una por frase).
- **Contexto de escena:** el modelo deduce la emoción del contexto, por eso se le dice que es una nota de voz entre amigas.
- **Una sola toma continua:** antes la frase de la Torre se generó aparte y se pegó, y eso corta la entonación.
- **Guion dicho como se habla:** «Está la Clásica CTA, con…», «La Torre…, que trae…» en lugar de una lista leída.
- **Montaje:** a las pausas de más de 0,55 s se les recorta el silencio sobrante; lo hablado no se toca.

## Control de calidad de cada toma

- Se transcribe la toma (ElevenLabs Scribe) y se compara con el guion: las tomas usadas dicen el texto exacto.
- Los tiempos por palabra de la voz coinciden con los de la transcripción (diferencia media menor de 0,02 s).
- Medición de variación de tono: Lina v4 ≈ 4,9 semitonos frente a 4,1 de la versión anterior.

La valoración final de naturalidad es de oído: estas medidas solo son un indicio.
