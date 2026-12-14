# La Frutera · Despidiendo el año (20 localidades)

Reel vertical 720×1280, 30 fps, 22 s, para @lafruterapr. Recopilación de cierre de año: caen 20 pins sobre el mapa de Puerto Rico, uno cada 0,5 s, con la foto de cada tienda.

| Tiempo | Pantalla | Voz |
|---|---|---|
| 0–3,4 s | Mapa vacío, «Todo el año presentándoles nuestras localidades... una a una» | «Todo el año estuvimos presentándoles nuestras localidades, una a una.» (0,3 s) |
| 3,4–13,9 s | 20 pins con pop; tarjeta con foto, número y nombre | «Y para cerrar el año, aquí les dejamos una recopilación de todas juntas, por si aún no nos conocían.» (4,5 s) |
| 13,9–16,5 s | «¡YA NOS CONOCISTE!» · 20 localidades · Un mismo sabor fresco (campanitas al caer el pin 20) | «Ya nos conociste: somos veinte localidades...» (12,4 s) |
| 16,5–19,5 s | «Y esto no termina aquí...» · VIENEN MÁS COSAS | «Y esto no termina aquí... vienen más cosas.» (17,35 s) |
| 19,5–22 s | ¿Cuál es la tuya? · Comenta tu pueblo · ¡Feliz Año Nuevo! | «¿Cuál es la tuya? Comenta tu pueblo.» (19,75 s) |

## Entregas (`entregas/`)
- `LaFrutera_CierreAno_20Localidades_9x16.mp4` — video final con voz y sonidos (−14 LUFS).
- `LaFrutera_CierreAno_Cover_1080x1920.jpg` — portada.
- `caption.txt` — texto para publicar.

## Fotos
`fotos/` tiene las 15 fotos reales recibidas. San Germán, Mayagüez Alturas, Mayagüez Mall, Isabela y Yauco no tienen foto: salen con tarjeta verde claro y el nombre. Para añadir una, guarda `fotos/<nombre>.jpg` y pon ese nombre en `LOCS` de `render.py`.

## Regenerar
1. Voz: `lines.json` → `vo/v1..v5.wav` (Kokoro, voz `ef_dora`; v1–v2 a velocidad 1,05, v3–v5 a 1,15; comprobada con Whisper).
2. `python3 render.py video` (cuadros) y `python3 render.py cover`.
3. `python3 mix.py` → `out/mix.wav`.
4. `ffmpeg -framerate 30 -i out/frames/f%04d.jpg -i out/mix.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k -t 22 -movflags +faststart entregas/...mp4`

Mapa: contorno de Natural Earth 10m (dominio público). Fuentes: Poppins y Playfair Display (OFL). Voz: Kokoro (Apache 2.0). Efectos y fondo sintetizados en `mix.py`.
