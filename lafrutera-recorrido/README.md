# La Frutera: recorrido por 20 localidades

Vídeo vertical de 30 s (1080 × 1920, 30 fps, 120 BPM) programado en canvas: mapa animado de Puerto Rico, una localidad por segundo y cierre.

- `datos.js`: nombre, dato y posición aproximada de cada localidad (la posición cae dentro del municipio; no es la dirección).
- `film.html`: la animación (`film.html#ver` la reproduce si se sirve la carpeta por HTTP).
- `render.cjs`: `node render.cjs salida video con-fotos`, `... video base` (sin fotos, panel negro) o `node render.cjs salida png` (mapa y rótulos transparentes). Necesita Playwright y ffmpeg.
- `sonido.py`: `python3 sonido.py salida` genera efectos, guía de ritmo y mezcla (numpy).
- `fotos/`: 4:3, 1080 × 810. Para usar las originales, reemplaza los archivos con el mismo nombre. `recortar_fotos.py` es el recorte hecho desde el vídeo anterior.
- `municipios-pr.json`: límites municipales del Censo de EE. UU. (paquete `us-atlas`).

Falta: voz en off, música definitiva y logo oficial en PNG.

`mezcla_final.py` hace la mezcla con voz. Los efectos definitivos son de Pixabay (Pixabay Content License) y sustituyen a los sintetizados por `sonido.py`; la voz y los efectos no se guardan en el repositorio.
