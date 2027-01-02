# Milo · Ep. 1: El día que desaparecieron las redes sociales

Corto de animación **3D** (Blender + Cycles, todo por código), vertical 1080×1920, 24 fps, 64,6 s, español latino, con narración, diálogos, música y efectos.

| Tiempo | Escena | Voz |
|---|---|---|
| 0–4,8 s | Cuarto de Milo por la mañana, con el teléfono · título | «Milo empieza su día como siempre: con el teléfono en la mano.» |
| 4,8–7,7 s | Primer plano, desliza la pantalla | «¡A ver qué hay de nuevo!» |
| 7,7–11,7 s | La pantalla: las apps tiemblan y estallan una a una | |
| 11,7–16,7 s | El susto (dolly zoom) | «¿Eh? ¿Y mis aplicaciones? ¡Desaparecieron todas!» |
| 16,7–23,3 s | Iconos gigantes que se apagan y caen | «Ni Instagram, ni TikTok, ni Facebook. En un segundo, todo se apagó.» |
| 23,3–28,9 s | Milo sale a la calle: nadie tiene conexión | «¿A ti te abre?» «¡No me abre nada!» |
| 28,9–32,2 s | La Tierra pierde su red de luces | «El mundo entero estaba confundido.» |
| 32,2–35,2 s | Creadora con aro de luz | «¡No puedo publicar mi video!» |
| 35,2–39,8 s | Dos amigos en una banca | «Te mandé un video… ¿te llegó?» «No… nada.» |
| 39,8–43,4 s | El panadero frente a su negocio | «¿Y ahora cómo les aviso a mis clientes?» |
| 43,4–47,7 s | La gente levanta la cabeza | «Pero sin pantallas que mirar… la gente levantó la cabeza.» |
| 47,7–53,3 s | Milo guarda el teléfono; niños jugando, vecinos conversando | «Mi calle nunca había sonado así.» |
| 53,3–60,5 s | Milo a cámara; el teléfono vuelve a brillar | «¿Qué harías tú si mañana desaparecieran todas las redes sociales?» |
| 60,5–64,6 s | CONTINUARÁ… y un icono desconocido | |

## Archivos
- `Milo_Ep1_9x16.mp4`: versión completa con subtítulos. `Milo_Ep1_SinNarrador_9x16.mp4`: sin narración ni subtítulos, para grabar la voz en off encima.
- `src/personaje.py`: el personaje paramétrico. Los rasgos de Milo (piel, pelo, ojos, gorra, sudadera, pecas) están en `MILO`; la forma de la cara en `headshape`, el pelo en `hair_style` y la gorra en `cap`.
- `src/actuacion.py` (expresiones, sincronía labial, caminata), `src/decorados.py` (escenarios y reparto), `src/planos.py` (los 14 planos y sus tiempos).
- `src/sonido.py` (música, efectos y mezcla), `src/voces.py` + `lines.json` (voces neuronales), `src/subtitulos.py`, `src/montaje.sh`.

Los iconos son genéricos; no se usan los logotipos de las plataformas.

## Regenerar
Python 3.13 con `bpy edge-tts scipy soundfile pillow`, más `ffmpeg`, `fluidsynth` y `fluid-soundfont-gm`.
```bash
cd src
python voces.py                                  # voces (necesita internet)
python render.py ../out/fotogramas 630 1120 4    # todo; o «render.py DIR 360 640 4 13:2,5» para probar fotogramas
python sonido.py && SIN_NARRADOR=1 python sonido.py
python subtitulos.py && sh montaje.sh ../out/fotogramas
```
**Usar voz grabada:** guardar los WAV como `vo/bri/n1.wav`, `n2`, `n3` y `n4` (narradora). La mezcla los toma en lugar de la voz neuronal. Conviene que duren parecido a los originales de `vo/`.
