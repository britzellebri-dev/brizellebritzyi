# Briti y las tres casitas

Cuento original de 47 s con la estructura de tres intentos de «Los tres cerditos» (cuento tradicional). La Estrellita no tiene casa; Vientito tumba la de hojas y la de palitos, pero no la de piedras. Vientito soplaba porque tenía frío, y Briti lo invita a pasar. **Mensaje:** donde hay amigos, hay casita.

- `guion.py`: frases, voces y tiempos. Genera `voz.wav` y `tiempos.json`.
- `historia.html`: casitas, Estrellita, Vientito, actuación y cámara.
- `montar.py`: música y efectos originales, subtítulos y logo.
- `voces/`: una grabación por frase, todas con la misma voz. `hola` y `soy` salen del audio original de Briti; las demás se generaron a partir de ese audio con Chatterbox Multilingual (código abierto, licencia MIT). Vientito usa la misma voz, un poco más grave.

## Cambiar una frase

Reemplazar `voces/<id>.wav` (mono, 48 kHz) y correr, desde la carpeta `3d`:

    python3 casitas/guion.py
    node render.cjs casitas/historia.html RUTA/node_modules/three imagen.mp4 DURACIÓN 720 1280 24
    ffmpeg -i imagen.mp4 -vf scale=1080:1920:flags=lanczos imagen_1080.mp4
    python3 casitas/montar.py imagen_1080.mp4 casitas/briti_las-tres-casitas.mp4

## Dos formatos

- Vertical 9:16 (Reels, Shorts, TikTok): `render.cjs … 720 1280 24`, salida `briti_las-tres-casitas.mp4`.
- Horizontal 16:9 (YouTube): `render.cjs … 1600 900 24` y escalar a 1920×1080, salida `briti_las-tres-casitas_youtube.mp4`. La cámara, los textos y el logo se acomodan solos.
