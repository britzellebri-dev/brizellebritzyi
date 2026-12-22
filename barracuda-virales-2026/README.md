# Barracuda · 4 videos sobre los temas de 2026

Verticales 1080×1920, 30 fps, montados con ffmpeg a partir de los clips de la carpeta de Drive «baracuda fotos y videos».

| Video | Tema de 2026 | Hook |
|---|---|---|
| Manos | Hecho por humanos frente a la IA | Esto no lo hizo una inteligencia artificial |
| Con-o-sin-cabeza | Detrás de cámaras sin filtro, ASMR y debate | ¿Tú te comes el pescado con cabeza? |
| No-grabes-el-atardecer | Vida análoga, soltar el celular | No grabes este atardecer |
| Le-debes-una-cena | Conexión, videos para mandarle a alguien (Navidad) | ¿A quién le debes una cena? |

- `videos.py`: tomas (número de `IMG_####` en Drive, segundo de entrada, pulsos, velocidad) y textos.
- `python3 build.py <clips> <temporal> [video]`: genera `_Textos_` (textos, sonido real y música original) y `_Limpia_` (solo imagen y sonido real, para poner audio trending). Los clips van como `6205.mov`; la foto final del pescado, como `f6211.jpg`.
- `python3 voz.py <video> <audio>`: añade la voz de Bri. Guiones en [GUIONES.md](GUIONES.md).
- Los MP4 y los clips no se guardan en Git por su peso.
- Marca: Montserrat y la paleta de la guía de Barracuda; sin cursivas.
