# Barracuda · 4 videos de situaciones boricuas

Verticales 1080×1920, 30 fps, montados con ffmpeg a partir de los clips de la carpeta de Drive «baracuda fotos y videos».

| Video | Situación | Hook |
|---|---|---|
| Voy-por-ahi | La amiga que siempre llega tarde | Mi amiga me dijo: «voy por ahí» |
| Yo-no-tengo-hambre | El que no pide y se come lo tuyo | «Pide tú, que yo no tengo hambre» |
| La-mesa-calla | El silencio cuando llega el pescado | ¿Tú sabes cuándo el pescao está bueno? |
| Esto-esta-empezando | La Navidad larga de Puerto Rico | El 26, en otros sitios recogen el árbol |

- `videos.py`: tomas (número de `IMG_####` en Drive, segundo de entrada, pulsos, velocidad) y textos.
- `python3 build.py <clips> <temporal> [video]`: genera `_Textos_` (textos, sonido real y música original) y `_Limpia_` (solo imagen y sonido real, para poner audio trending). Los clips van como `6205.mov`; la foto final del pescado, como `f6211.jpg`.
- `python3 voz.py <video> <audio>`: añade la voz de Bri. Guiones en [GUIONES.md](GUIONES.md).
- Los MP4 y los clips no se guardan en Git por su peso.
- Marca: Montserrat y la paleta de la guía de Barracuda; sin cursivas.
