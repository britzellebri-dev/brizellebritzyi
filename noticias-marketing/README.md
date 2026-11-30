# Noticias de marketing en 30 segundos (HyperFrames)

Motion graphics vertical 1080×1920, 30 fps, 30 s, voz en off en español (edge-tts `es-DO-RamonaNeural`, guion en `lines.json`, palabras alineadas con Whisper), subtítulos palabra a palabra, música hecha en código y efectos. −14 LUFS.

| Tiempo | Escena |
|---|---|
| 0–6 s | **Hook**: «¿Un perro repartidor de pizza?» con el perro ilustrado en su abrigo de repartidor → «Es de Domino's» + sello DOGINO'S → «Y no es lo más loco de la semana» |
| 6–8,3 s | 1/6 LinkedIn: panel con la pestaña Monetización, salen monedas |
| 8,3–11,65 s | 2/6 Datos de Meta: contador al 37 % y gráfico de barras (tiendas online, buscadores, redes, amigos) |
| 11,65–14,4 s | 3/6 Cheetos: cae el micro con forma de Cheeto, ondas de sonido, «publi gratis en tus vídeos» |
| 14,4–17,45 s | 4/6 Häagen-Dazs: bolas de helado colgadas como adornos de Navidad, nieve |
| 17,45–21,25 s | 5/6 Babybel × Anya Hindmarch: el llavero se balancea, etiqueta que cuenta hasta 195 € |
| 21,25–24,6 s | 6/6 The North Face: la valla se infla panel a panel y baja la cremallera |
| 24,6–30 s | Lección: «Tu marca tiene que vivir FUERA del anuncio» (la palabra salta fuera del recuadro) → logo Tambor Media + «Síguenos» |

Fuente: carrusel de noticias de marketing del 30 de noviembre. Las ilustraciones son propias (no se usan fotos ni logotipos de las marcas). Se quedaron fuera por tiempo: Goose, TikTok Navidad, Stabilo y Starbucks × BEAMS.

## Archivos
- `Noticias-marketing-30s_9x16.mp4`: el vídeo final.
- `compositions/*.html`: una escena por archivo (editables a mano). `captions.html` e `index.html` los genera `tools/build.py`.
- `assets/vo/` (voz y tiempos), `assets/audio/music.wav` (`tools/music.py`), `assets/sfx/` (efectos de Pixabay, ver CREDITS.md).
- Variables editables en el estudio: marca del hook, frases de la lección y textos del cierre.

## Regenerar
1. Voz: `tts_zh.py lines.json assets/vo` de Lemo-Opuscar (tras el proxy de esta sesión hay que apuntar `certifi` al certificado del proxy), luego Whisper para `assets/vo/words.json`.
2. `python3 tools/build.py` y `python3 tools/music.py`.
3. `npx hyperframes render -q delivery -o out/raw.mp4` y `ffmpeg -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k Noticias-marketing-30s_9x16.mp4`.
