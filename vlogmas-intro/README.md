# Vlogmas by Britzy · intro animada

Intro de 8 s, vertical 1080×1920, 30 fps, MP4 (H.264 + AAC, −14 LUFS) para Reels y TikTok.
Ilustraciones originales recortadas y animadas por capas (recortes de papel, parallax 2.5D).

Las ilustraciones (`assets/original/`) y el video final no se suben al repositorio; quedan en local.

| Escena | Tiempo | Qué pasa |
|---|---|---|
| 1 · Britzy y el regalo (gancho) | 0–2 s | Britzy entra caminando (pasos con las piernas) con el regalo en las manos, se detiene y lo levanta (antebrazos animados); el regalo tiembla, la tapa sale volando, estallan estrellas y adornos; la cámara entra en la luz. |
| 2 · La magia | 2–4 s | Esferas colgando que se balancean, la carta a Santa vuela →, el carrito rosado cruza ←, barrido final. |
| 3 · El mundo Vlogmas | 4–6 s | El árbol se dibuja en zig-zag, estrella con destello, regalos, taza, campana y lazo animados. |
| 4 · Britzy y el título | 6–8 s | Hoja de papel rasgada sube, Britzy entra caminando con regalos, «VLOGMAS / by Britzy» en burgundy. |

## Regenerar

```bash
cd vlogmas-intro
python3 src/prep.py        # recortes → assets/cut/ + papel de fondo
python3 src/rig.py         # Britzy en piezas (cuerpo, antebrazos, piernas) para animarla
python3 src/audio.py       # música + efectos → assets/audio.wav
node src/render.js         # 240 cuadros → frames/
ffmpeg -y -framerate 30 -i frames/f%04d.jpg -i assets/audio.wav -c:v libx264 -preset slow -crf 17 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest vlogmas-britzy-intro.mp4
```

Requiere numpy, scipy, Pillow, opencv-python-headless, Playwright y ffmpeg. Tipografías DM Serif Display y Playfair Display Italic (OFL).
