# 30 cosas antes de los 30

Vídeo vertical 9:16 (1080×1920, 30 fps, 7,5 s, loop) a partir del GIF de 9 poses (selfie → ✌️ → guiño → sonrisa → corazones).

- **Calidad**: cada pose del GIF (309×553) escalada ×4 con Real-ESRGAN x4plus anime 6B (`src/upscale.py`) y llevada a 1080×1920 (`keyframes/`).
- **Movimiento**: cada pose se mantiene su tiempo y pasa a la siguiente con un fundido corto; zoom de respiración muy suave y destellos que titilan en los márgenes.
- **Texto**: «30 cosas» en Fredoka Bold dorado, letra por letra con rebote; «antes de los 30» en Pacifico, escrito de izquierda a derecha; destellos y un brillo que recorre las letras. Se desvanece justo antes del loop.

## Regenerar

```bash
# 1) escalar las poses (una vez): venv con torch CPU + torchvision CPU + spandrel, y el modelo RealESRGAN_x4plus_anime_6B.pth
python upscale.py <gif>          # escribe up/k0..k8.png → copiarlas a keyframes/
# 2) componer el vídeo (~20 s)
cd src && python3 componer.py     # escribe ../30-cosas_9x16.mp4
```

Fuentes: Fredoka y Pacifico (Google Fonts, licencia SIL Open Font License).
