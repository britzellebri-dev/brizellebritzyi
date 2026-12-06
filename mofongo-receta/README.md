# Mofongo · «Así se prepara un buen mofongo» (ffmpeg)

Receta vertical 1080×1920, 30 fps, 33,3 s, a partir de un solo video original (iPhone 4K 60 fps, 59,5 s, en Drive).

Entregas en `entregas/`:
- `Bri_Mofongo_Textos_9x16.mp4`: con textos.
- `Bri_Mofongo_Limpia_9x16.mp4`: sin textos, para reutilizar.

## Estructura

| Tiempo | Tomas | Texto |
|---|---|---|
| 0–3 s | Cuchara abriendo el mofongo terminado, con zoom lento (gancho) | «¿Se te antoja un mofongo? 🤤» |
| 3–4,8 s | El plato terminado | «Así se prepara un buen mofongo» |
| 4,8–10,5 s | Pilón: mantequilla, ajo, tocineta, especias, plátano frito (cámara lenta al caer) | «Ingredientes» + nombre |
| 10,5–17,7 s | Majado en el pilón (cámara lenta en el plano de cerca) | «Se maja todo en el pilón» |
| 17,7–19,5 s | Pollo en la sartén | «Pollo dorado en la sartén» |
| 19,5–23,4 s | Sale del pilón y se forma en el plato | «Se moldea» |
| 23,4–26,4 s | Se cubre con el pollo | «Y se baña con el pollo» |
| 26,4–33,3 s | Resultado con zoom lento, luego la cuchara en cámara lenta | «Así se prepara un buen mofongo» · «¡Buen provecho! 🇵🇷» |

Todo sale del material original y sigue el orden en que se grabó. No aparecen el corte ni la fritura del plátano (el plátano llega ya frito), así que no se incluyen.

## Audio

- **El original no tiene sonido**: la pista de audio del .mov está en silencio digital (−91 dB). No hay ASMR real que rescatar.
- Música instrumental original con sabor a plena (pandero, güiro, bajo y cuatro punteado, 100 BPM), hecha por código en `musica.py` (sin derechos de autor). Los cortes caen en el pulso.
- Único efecto: un chisporroteo suave debajo de la toma de la sartén (la única toma donde se ve algo que suena). No hay golpes de pilón añadidos: el majado es de presionar y girar, y unos golpes falsos no coincidirían con la imagen.
- Mezcla a −16 LUFS, con espacio para añadir la voz.

## Guion de voz en off (para que Bri lo grabe)

Tono cercano, como hablándole a una amiga. Las pausas (…) dejan respirar la imagen.

| Tiempo | Frase |
|---|---|
| 0–3 s | «¿Se te antoja un mofongo?» |
| 3–4,8 s | «Mira cómo se prepara uno bueno.» |
| 4,8–10,5 s | «En el pilón: mantequilla, ajo, tocineta, especias… y el plátano frito.» |
| 10,5–17,7 s | «Ahora a majar… sin miedo… que se mezcle todo.» (…) |
| 17,7–19,5 s | «Mientras, el pollo se dora en la sartén.» |
| 19,5–23,4 s | «Lo moldeas con el mismo pilón…» |
| 23,4–26,4 s | «…y lo bañas con el pollo.» |
| 26,4–33,3 s | (…) «Así se prepara un buen mofongo. ¡Buen provecho!» |

Grábalo con las notas de voz del teléfono, en un cuarto pequeño o clóset, con el teléfono a un palmo de la boca. Cuando llegue, se limpia, se sincroniza y se bajan la música y los efectos solo mientras ella habla.

## Regenerar

```sh
node textos.js                      # textos/*.png (Poppins SemiBold + Playfair Italic)
python3 render.py /ruta/original.mov   # entregas/*.mp4 (requiere ffmpeg, numpy, scipy)
```

Las tomas (segundo de inicio, duración, velocidad, zoom) y los textos se editan en `edicion.json`.
