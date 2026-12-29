# Briti y las tres casitas

Cuento original de 45 s con la estructura de tres intentos de «Los tres cerditos» (cuento tradicional). La Estrellita no tiene casa; Vientito tumba la de hojas y la de palitos, pero no la de piedras. Vientito soplaba porque tenía frío, y Briti lo invita a pasar. **Mensaje:** donde hay amigos, hay casita.

- `guion.py`: frases, voces y tiempos. Genera `voz.wav` y `tiempos.json`.
- `historia.html`: casitas, Estrellita, Vientito, actuación y cámara.
- `montar.py`: música y efectos originales, subtítulos y logo.
- `voces/`: una grabación por frase. `hola` y `soy` son la voz de Briti; las demás son **voz guía provisional** (Piper, voz `es_MX-claude-high`, Apache 2.0).

## Cambiar la voz guía

Reemplazar `voces/<id>.wav` (mono, 48 kHz) y correr, desde la carpeta `3d`:

    python3 casitas/guion.py
    node render.cjs casitas/historia.html RUTA/node_modules/three imagen.mp4 DURACIÓN 720 1280 24
    ffmpeg -i imagen.mp4 -vf scale=1080:1920:flags=lanczos imagen_1080.mp4
    python3 casitas/montar.py imagen_1080.mp4 casitas/briti_las-tres-casitas.mp4
